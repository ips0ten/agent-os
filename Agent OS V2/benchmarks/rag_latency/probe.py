"""يقيس GraphRAG عبر MCP على فهرس مؤقت من بذور Wave 1 والصفوف الاصطناعية."""

import argparse
import asyncio
from collections import Counter, defaultdict
from contextlib import closing
from functools import wraps
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import random
import shutil
import sqlite3
import statistics
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import local
from time import perf_counter, thread_time
from unittest.mock import patch

from expert_graph import retrieval
from expert_graph.benchmark import DATA, DOMAINS, WORKERS, current_rss_mib, percentile_latency, read_jsonl, tool_args
from expert_graph.db import check_model_version, connect, init_db
from expert_graph.gate import assess
from expert_graph.ingest import publish
from expert_graph.model import Encoder, MODEL_VERSION

from .fts_rank import control_candidates, rank_candidates
from .lexical_limit import experimental_candidates

ROOT = DATA.parents[1]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def check_gpu():
    if shutil.which("nvidia-smi"):
        status = subprocess.run(["nvidia-smi", "--query-compute-apps=pid", "--format=csv,noheader"],
                                capture_output=True, text=True, timeout=5, check=True)
        if status.stdout.strip():
            raise RuntimeError("أُوقف قياس الأداء قبل الدفعة: توجد عملية GPU أخرى.")


def fixture(base, scaled, model_dir, scale_rows):
    seed = [assess(row, editorial=True) for row in read_jsonl(DATA / "seed.jsonl")]
    encoder = Encoder(model_dir)
    with closing(connect(base)) as conn:
        init_db(conn)
        check_model_version(conn, init=True)
        if publish(conn, seed, "", encoder.encode_passages)["inserted"] != len(seed):
            raise RuntimeError("لم تُفهرس جميع البذور.")
    del encoder
    if not scale_rows:
        return
    check_gpu()
    with closing(sqlite3.connect(base.resolve().as_uri() + "?mode=ro", uri=True)) as source, \
         closing(sqlite3.connect(scaled)) as target:
        source.backup(target)
    template = {row["domain"]: row for row in seed}
    rows = []
    for index in range(scale_rows):
        domain = DOMAINS[index % len(DOMAINS)]
        label = f"synthetic-graph-{index:06}"
        rows.append({
            **template[domain], "id": label, "entity": label, "aliases": [label, domain],
            "claim": {"en": f"Synthetic scale fixture {domain} {label}.",
                      "ar": f"عينة فهرسة اصطناعية {domain} {label}."},
        })
    generator = random.Random(22119)
    layout = struct.Struct("<384f")

    def vectors(texts):
        result = []
        for _ in texts:
            vector = [generator.uniform(-1, 1) for _ in range(384)]
            norm = math.sqrt(sum(value * value for value in vector))
            result.append(layout.pack(*(value / norm for value in vector)))
        return result

    with closing(connect(scaled)) as conn:
        if publish(conn, rows, "", vectors)["inserted"] != scale_rows:
            raise RuntimeError("لم تُفهرس جميع الصفوف الاصطناعية.")


def stage_stats(samples):
    keys = sorted({name for sample in samples for name in sample})
    return {name: {"mean_ms": round(statistics.mean(values), 3),
                   "p95_ms": percentile_latency(values)}
            for name in keys if (values := [sample.get(name, 0) for sample in samples])}


def serve_variant(args):
    # التغييرات محصورة في عملية الخادم هذه؛ تُحفظ عينات التتبع بعد إغلاق stdio.
    from expert_graph import server

    retriever = retrieval.Retriever(args.db, args.model_dir)
    if args.variant in ("limit", "profile_limit"):
        retriever._candidates = experimental_candidates().__get__(retriever)
    elif args.variant == "fts_rank":
        retriever._candidates = rank_candidates().__get__(retriever)
    else:
        retriever._candidates = control_candidates().__get__(retriever)
    profiling = args.variant.startswith("profile")
    search = retriever.search
    local_timing = local()
    observed = []

    def timed(name, fn):
        @wraps(fn)
        def measure(*pos, **kw):
            start = perf_counter()
            try:
                return fn(*pos, **kw)
            finally:
                local_timing.stages[name] += (perf_counter() - start) * 1000
        return measure

    def sql_stage(sql):
        if " MATCH ?" in sql and "bm25(" in sql:
            return "lexical_sql"
        if sql.startswith("SELECT 1 FROM evidence") and "valid_from" in sql:
            return "temporal_probe_sql"
        if "embedding MATCH ?" in sql:
            return "dense_knn_sql"
        return "other_sql"

    class Cursors:
        def __init__(self, cursor, name):
            self.cursor, self.name = cursor, name

        def fetchone(self):
            return timed(self.name, self.cursor.fetchone)()

        def fetchall(self):
            return timed(self.name, self.cursor.fetchall)()

        def __iter__(self):
            return self

        def __next__(self):
            return timed(self.name, self.cursor.__next__)()

    class Connection:
        def __init__(self, conn):
            self.conn = conn

        def execute(self, sql, params=()):
            name = sql_stage(sql)
            return Cursors(timed(name, self.conn.execute)(sql, params), name)

        def close(self):
            timed("close", self.conn.close)()

    def profile_connect(*pos, **kw):
        return Connection(timed("connect", connect)(*pos, **kw))

    def record(arguments):
        local_timing.stages = defaultdict(float)
        wall, cpu = perf_counter(), thread_time()
        result, ranked = search(arguments)
        stages = dict(local_timing.stages)
        stages.update(search_wall=(perf_counter() - wall) * 1000, worker_cpu=(thread_time() - cpu) * 1000)
        observed.append([digest(arguments), ranked, stages])
        return result, ranked

    retriever.search = record
    if profiling:
        for name in ("_candidates", "_route", "_rows", "_expand"):
            setattr(retriever, name, timed(name, getattr(retriever, name)))
        for name in ("encode_query", "token_count"):
            setattr(retriever.encoder, name, timed(name, getattr(retriever.encoder, name)))
    with patch.object(retrieval, "connect", profile_connect if profiling else connect):
        asyncio.run(server.serve(retriever))
    args.trace.write_text(canonical(observed), encoding="utf-8")


async def trial(db, model_dir, trace, questions, variant):
    check_gpu()
    begin = perf_counter()
    proc = await asyncio.create_subprocess_exec(
        sys.executable, "-B", "-m", __spec__.name, "_serve", str(db), str(model_dir), str(trace), variant,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
    )

    async def send(message):
        proc.stdin.write(canonical({"jsonrpc": "2.0", **message}).encode() + b"\n")
        await proc.stdin.drain()

    async def receive():
        while line := await asyncio.wait_for(proc.stdout.readline(), timeout=40):
            value = json.loads(line)
            if "id" in value:
                if "error" in value:
                    raise RuntimeError(f"فشل طلب MCP رقم {value['id']}")
                return value
        raise RuntimeError("أُغلقت قناة MCP قبل وصول النتيجة.")

    next_id = 2
    modes = defaultdict(list)
    status = Counter()
    hashed = []
    stages_by_mode = defaultdict(dict)

    async def batch(items, mode, *, warm=True):
        nonlocal next_id
        pending = {}
        for question in items:
            arguments = tool_args(question, mode)
            pending[next_id] = (perf_counter(), digest(arguments))
            await send({"id": next_id, "method": "tools/call", "params": {
                "name": "query_expert_graph", "arguments": arguments,
            }})
            next_id += 1
        for _ in items:
            response = await receive()
            arrived = perf_counter()
            request_id = response["id"]
            started, key = pending.pop(request_id)
            result = response["result"]
            if result.get("isError") or "structuredContent" not in result:
                raise RuntimeError(f"نتيجة MCP غير قابلة للقياس للطلب {request_id}")
            payload = result["structuredContent"]
            if [json.loads(part["text"]) for part in result["content"]] != [payload]:
                raise RuntimeError("لا يتطابق محتوى MCP النصي والمهيكل.")
            elapsed = (arrived - started) * 1000
            if warm:
                modes[mode].append(elapsed)
                stages_by_mode[mode][key] = elapsed
                status[payload["status"]] += 1
            hashed.append((request_id, {k: v for k, v in payload.items() if k != "timing_ms"}))
        return elapsed

    try:
        await send({"id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-11-25", "capabilities": {},
            "clientInfo": {"name": "wave1-bench", "version": "1.0.0"},
        }})
        initialized = await receive()
        if initialized.get("id") != 1 or "result" not in initialized:
            raise RuntimeError("فشلت تهيئة MCP.")
        init_ms = (perf_counter() - begin) * 1000
        await send({"method": "notifications/initialized"})
        cold_ms = await batch(questions[:1], "fast", warm=False)
        ready = current_rss_mib(proc.pid)
        for mode in ("fast", "deep"):
            check_gpu()
            for offset in range(0, len(questions), WORKERS):
                await batch(questions[offset:offset + WORKERS], mode)
        after = current_rss_mib(proc.pid)
        peak = current_rss_mib(proc.pid, "VmHWM")
    finally:
        proc.stdin.close()
        try:
            await asyncio.wait_for(proc.wait(), timeout=8)
        except TimeoutError:
            proc.kill()
            await proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"خرج خادم MCP بالرمز {proc.returncode}")
    observed = json.loads(trace.read_text(encoding="utf-8"))
    if len(observed) != len(hashed) or not status["ok"]:
        raise RuntimeError("لا يطابق أثر الاسترجاع حمل MCP أو لا يوجد دليل صادر.")
    evidence = {
        "variant": variant, "initialize_ms": round(init_ms, 3), "first_ms": round(cold_ms, 3),
        "stdio_ms": {mode: {"p50": percentile_latency(values, 0.5), "p95": percentile_latency(values),
                           "max": round(max(values), 3)} for mode, values in modes.items()},
        "server_rss_mib": {"ready": ready, "after": after, "peak": peak},
        "responses": dict(status), "errors": 0,
        "wire_sha256": digest(sorted(hashed)),
        "ranking_sha256": digest(sorted((key, ranked) for key, ranked, _ in observed)),
        "host_load": os.getloadavg(),
    }
    if variant.startswith("profile"):
        by_key = {key: values for key, _, values in observed[1:]}
        evidence["stages"] = {}
        for mode, mapped in stages_by_mode.items():
            ordered = sorted(mapped, key=mapped.get, reverse=True)
            n = max(1, math.ceil(len(ordered) * 0.05))
            evidence["stages"][mode] = {
                "all": stage_stats([by_key[key] for key in ordered]),
                "end_to_end_top_5pct": stage_stats([by_key[key] for key in ordered[:n]]),
            }
    return evidence


def runtime_hashes():
    paths = sorted((ROOT / "expert_graph").glob("*.py")) + [ROOT / "contracts/query_expert_graph.schema.json"]
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in paths if not path.name.startswith("test_")}


def run(args):
    check_gpu()
    sources = runtime_hashes()
    questions = read_jsonl(DATA / "questions.jsonl")[:args.samples]
    with TemporaryDirectory(prefix="expert-graph-latency-") as folder:
        tmp = Path(folder)
        base, scaled = tmp / "seed.sqlite", tmp / "scaled.sqlite"
        fixture(base, scaled, args.model_dir, args.scale_rows)
        label, path = ("scaled", scaled) if args.scale_rows else ("seed", base)
        if args.command == "profile":
            plan = [("seed", base, "profile")]
            if args.scale_rows:
                plan.append((label, path, "profile"))
            if args.include_limit:
                plan.append((label, path, "profile_limit"))
        else:
            pairs = (("control", args.variant), (args.variant, "control"))
            plan = [(label, path, variant) for index in range(args.repeats) for variant in pairs[index % 2]]
        runs = []
        for index, (label, path, variant) in enumerate(plan):
            print(f"قياس {index + 1}/{len(plan)}: {label}, {variant}", file=sys.stderr, flush=True)
            result = asyncio.run(trial(path, args.model_dir, tmp / f"trace-{index}.json", questions, variant))
            runs.append({"dataset": label, "db_bytes": path.stat().st_size, **result})
            if args.command == "compare" and len(runs) > 1 and not same_evidence(runs):
                break
    if runtime_hashes() != sources:
        raise RuntimeError("تغيّر المصدر أثناء القياس؛ لا تعتمد النتائج.")
    return {"model": MODEL_VERSION, "runtime_sha256": sources, "scale_rows": args.scale_rows,
            "packages": {key: importlib.metadata.version(key) for key in ("mcp", "onnxruntime", "sqlite-vec", "tokenizers")},
            "python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version,
            "cpu_count": len(os.sched_getaffinity(0)), "parallel_requests": WORKERS,
            "samples_per_mode": len(questions), "questions_sha256": digest(questions), "runs": runs,
            **({"comparison": compare(runs, args.repeats, args.variant)} if args.command == "compare" else {})}


def same_evidence(runs):
    return len({(run["wire_sha256"], run["ranking_sha256"]) for run in runs}) == 1


def compare(runs, repeats, candidate):
    sides = {variant: [run for run in runs if run["variant"] == variant] for variant in ("control", candidate)}
    invariant = same_evidence(runs) and len(runs) == 2 * repeats
    result = {"same_wire_and_rank": invariant, "repeats_per_arm": {key: len(side) for key, side in sides.items()}}
    for mode in ("fast", "deep"):
        values = {key: [run["stdio_ms"][mode]["p95"] for run in side] for key, side in sides.items()}
        result[mode] = {
            key: {"median_p95_ms": statistics.median(numbers), "min_p95_ms": min(numbers), "max_p95_ms": max(numbers)}
            for key, numbers in values.items() if numbers
        }
        result[mode][f"{candidate}_every_run_within_budget"] = bool(
            invariant and values[candidate] and max(values[candidate]) <= {"fast": 150, "deep": 300}[mode])
        result[mode]["nonoverlapping_improvement"] = bool(invariant and repeats >= 5 and
                                                          max(values[candidate]) < min(values["control"]))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    profile = sub.add_parser("profile")
    profile.add_argument("--include-limit", action="store_true")
    comparison = sub.add_parser("compare")
    comparison.add_argument("--repeats", type=int, choices=range(1, 6), default=5)
    comparison.add_argument("--variant", choices=("limit", "fts_rank"), default="limit")
    for measure in (profile, comparison):
        measure.add_argument("--model-dir", type=Path, required=True)
        measure.add_argument("--scale-rows", type=int, choices=range(20001), metavar="0..20000", default=20000)
        measure.add_argument("--samples", type=int, choices=range(1, 151), metavar="1..150", default=150)
    serve = sub.add_parser("_serve")
    for path in ("db", "model_dir", "trace"):
        serve.add_argument(path, type=Path)
    serve.add_argument("variant", choices=("control", "limit", "profile", "profile_limit", "fts_rank"))
    args = parser.parse_args()
    if args.command == "_serve":
        serve_variant(args)
    else:
        print(json.dumps(run(args), ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
