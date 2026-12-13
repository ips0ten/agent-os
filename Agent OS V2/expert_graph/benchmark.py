"""قياس جودة الاسترجاع وزمنه وذاكرته على مجموعة Wave 1 المثبتة."""

import argparse
import asyncio
import hashlib
import json
import math
import os
import platform
import random
import resource
import sqlite3
import struct
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory
from time import perf_counter

from .gate import GateRejected, assess
from .retrieval import Retriever


DATA = Path(__file__).resolve().parent / "data"
WORKERS = 4
EXPECTED_SAMPLES = 150
DOMAINS = ("graphics.rendering", "infra.reliability", "design.accessibility")

# تصريحات مستقلة عن نصوص الـ seed، موزعة على المجالات وباللغتين.
TRIVIA = (
    ("PBR is a rendering approach.", "PBR طريقة للرسم."),
    ("A texture is an image.", "الخامة الصورية صورة."),
    ("A polygon can have edges.", "قد يحتوي المضلع على أضلاع."),
    ("3D models can be seen on a screen.", "يمكن مشاهدة النماذج الثلاثية على الشاشة."),
    ("Glass is often transparent.", "الزجاج غالبًا شفاف."),
    ("Light lets us see objects.", "يساعد الضوء على رؤية الأشياء."),
    ("Shaders can change how pixels look.", "قد تغيّر برامج shader مظهر البكسلات."),
    ("A sphere is round.", "الكرة مستديرة."),
    ("Computers can render graphics.", "يمكن للحاسوب رسم الصور."),
    ("Colors are part of an image.", "الألوان جزء من الصورة."),
    ("Materials can have different properties.", "قد تختلف خواص المواد."),
    ("A camera captures an image.", "تلتقط الكاميرا صورة."),
    ("Shadows can be dark.", "قد يبدو الظل داكنًا."),
    ("Some objects reflect light.", "تعكس بعض الأجسام الضوء."),
    ("Animation can show motion.", "تُظهر الرسوم المتحركة الحركة."),
    ("A triangle has three sides.", "للمثلث ثلاثة أضلاع."),
    ("A server serves requests.", "يستجيب الخادم للطلبات."),
    ("A cache stores information.", "يحتفظ الـcache بمعلومات."),
    ("HTTP is a protocol.", "HTTP بروتوكول."),
    ("Websites use networks.", "تستخدم المواقع الشبكات."),
    ("A timeout is a time limit.", "المهلة حد زمني."),
    ("A network may have nodes.", "قد تتكون الشبكة من عُقد."),
    ("A backup is a copy of data.", "النسخة الاحتياطية نسخة من البيانات."),
    ("A request can fail.", "قد يفشل الطلب."),
    ("Clients can contact servers.", "يمكن للعملاء الاتصال بالخوادم."),
    ("Cloud services run on computers.", "تعمل الخدمات السحابية على حواسيب."),
    ("Services may depend on other services.", "قد تعتمد الخدمات على خدمات أخرى."),
    ("An outage is an interruption.", "الانقطاع توقف للخدمة."),
    ("An update can change software.", "قد يغيّر التحديث البرنامج."),
    ("A database stores records.", "تحفظ قاعدة البيانات السجلات."),
    ("Protocols define rules for communication.", "تحدد البروتوكولات قواعد الاتصال."),
    ("A reading can be monitored.", "يمكن مراقبة القراءة."),
    ("A button is an interface element.", "الزر عنصر واجهة."),
    ("Tabs can organize information.", "قد تنظم علامات التبويب المعلومات."),
    ("People use keyboards.", "يستخدم الناس لوحات المفاتيح."),
    ("Forms accept input.", "تقبل النماذج المدخلات."),
    ("Icons can have labels.", "قد تحمل الأيقونات تسميات."),
    ("Links can lead to pages.", "قد تقود الروابط إلى صفحات."),
    ("Text communicates information.", "ينقل النص المعلومات."),
    ("A list has items.", "تحتوي القائمة على عناصر."),
    ("Menus contain choices.", "تتضمن القوائم خيارات."),
    ("A dialog is displayed on screen.", "يظهر الحوار على الشاشة."),
    ("An error message reports an error.", "تبلّغ رسالة الخطأ عن خطأ."),
    ("Navigation helps people find pages.", "يساعد التنقل في إيجاد الصفحات."),
    ("Users can scroll webpages.", "يستطيع المستخدمون تمرير صفحات الويب."),
    ("A title can name a section.", "قد يسمّي العنوان قسمًا."),
    ("A tooltip is a small overlay.", "تلميح الأداة نافذة صغيرة فوق المحتوى."),
    ("An interface can use color.", "قد تستخدم الواجهة الألوان."),
)


def read_jsonl(path):
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def validate_questions(questions, source_by_id):
    languages = Counter(question["language"] for question in questions)
    labels = Counter(question.get("domain") for question in questions)
    if len(questions) != EXPECTED_SAMPLES or languages != {"ar": 75, "en": 75}:
        raise ValueError("يجب أن تضم مجموعة التقييم 150 سؤالًا بالتساوي بين العربية والإنجليزية.")
    if labels != Counter({**dict.fromkeys(DOMAINS, 42), None: 24}):
        raise ValueError("توزيع المجالات أو عينات الامتناع غير مطابق لمجموعة Wave 1.")
    for key in ("id", "query"):
        if len({question[key] for question in questions}) != len(questions):
            raise ValueError(f"حقل غير فريد في بيانات التقييم: {key}")
    for question in questions:
        expected = question["expected_ids"]
        if len(set(expected)) != len(expected):
            raise ValueError(f"تسمية مكررة: {question['id']}")
        if any(source_by_id[key]["domain"] != question.get("domain") for key in expected):
            raise ValueError(f"المقطع المتوقع خارج مجال السؤال: {question['id']}")


def score_queries(results, source_by_id):
    recall, route_matches, answered_negatives = [], [], 0
    citations = valid_citations = labeled_citations = 0
    top_citations = valid_top_citations = 0
    recall_by_language = {"ar": [], "en": []}
    missing_expected, responding_negatives = [], []
    for question, output, ranked_ids, _ in results:
        expected = set(question["expected_ids"])
        packets = output.get("packets", [])
        if expected:
            route_matches.append(question["domain"] in output["domains"])
            hits = expected.intersection(ranked_ids[:10])
            score = len(hits) / len(expected)
            recall.append(score)
            recall_by_language[question["language"]].append(score)
            if missing := expected - hits:
                missing_expected.append({"id": question["id"], "missing": sorted(missing)})
        elif packets:
            answered_negatives += 1
            responding_negatives.append(question["id"])
        for index, packet in enumerate(packets):
            citations += 1
            evidence_id = packet["evidence_id"]
            source = source_by_id.get(evidence_id)
            citation = packet.get("citation", {})
            valid = bool(source and all(
                citation.get(key) == source[key] for key in ("uri", "locator", "revision")
            ) and citation.get("span_hash") == hashlib.sha256(source["evidence"].strip().encode()).hexdigest())
            valid_citations += valid
            labeled_citations += valid and evidence_id in expected
            if index == 0:
                top_citations += 1
                valid_top_citations += valid and evidence_id in expected
    return {
        "recall_at_10": mean(recall) if recall else None,
        "recall_by_language_at_10": {
            key: mean(values) if values else None for key, values in recall_by_language.items()
        },
        "citation_precision": labeled_citations / citations if citations else None,
        "answerable_with_packets": sum(bool(question["expected_ids"]) and bool(result["packets"])
                                       for question, result, _, _ in results),
        "top1_citation_precision": valid_top_citations / top_citations if top_citations else None,
        "citation_provenance_match": valid_citations / citations if citations else None,
        "citation_counts": {"emitted": citations, "matching_seed": valid_citations, "matching_qrels": labeled_citations},
        "route_accuracy": mean(route_matches) if route_matches else None,
        "negative_questions_returning_packets": answered_negatives,
        "negative_questions": len(results) - len(recall),
        "recall_failures": missing_expected,
        "negative_questions_with_packets": responding_negatives,
    }


def gate_trivia(seed, *, disguised, editorial):
    leaked, reasons, samples = [], Counter(), 0
    for i, (en, ar) in enumerate(TRIVIA):
        partition = DOMAINS[i // 16]
        base = next(item for item in seed if item["domain"] == partition)
        candidate = {
            **base,
            "id": f"synthetic-{base['id']}-{i:02}",
            "claim": {"ar": ar, "en": en},
            "evidence": base["evidence"] if disguised else en,
            "conditions": base["conditions"] if disguised else {"ar": [], "en": []},
            "limits": base["limits"] if disguised else {"ar": [], "en": []},
            "decision_check": base["decision_check"] if disguised else "",
        }
        samples += 1
        try:
            assess(candidate, editorial=editorial)
        except GateRejected as error:
            reasons[str(error)] += 1
        else:
            leaked.append(candidate["id"])
    return {
        "samples": samples,
        "leaked": len(leaked),
        "trivia_leakage": len(leaked) / samples,
        "leaked_ids": leaked,
        "rejections": dict(reasons),
    }


def peak_rss_mib():
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss / (1024**2 if platform.system() == "Darwin" else 1024)


def current_rss_mib(pid="self", field="VmRSS"):
    proc = Path(f"/proc/{pid}/status")
    if proc.is_file():
        for line in proc.read_text().splitlines():
            if line.startswith(field + ":"):
                return int(line.split()[1]) / 1024
    return None


def percentile_latency(latencies, percentile=0.95):
    return round(sorted(latencies)[math.ceil(percentile * len(latencies)) - 1], 3)


def query_result(retriever, question, mode=None):
    args = tool_args(question, mode)
    begin = perf_counter()
    output, ranked_ids = retriever.search(args, diagnostic_k=10)
    return question, output, ranked_ids, (perf_counter() - begin) * 1000



def tool_args(question, mode=None):
    return {
        "query": question["query"],
        "language": question["language"],
        "mode": mode or ("deep" if len(question["expected_ids"]) > 1 else "fast"),
    }


async def stdio_benchmark(command, questions):
    begin = perf_counter()
    process = await asyncio.create_subprocess_exec(
        *command, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
    )

    async def send(message):
        process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}).encode() + b"\n")
        await process.stdin.drain()

    async def receive():
        while raw := await asyncio.wait_for(process.stdout.readline(), timeout=30):
            response = json.loads(raw)
            if "id" in response:
                if "error" in response:
                    raise RuntimeError(f"فشل طلب MCP رقم {response['id']}: {response['error'].get('code')}")
                return response
        raise RuntimeError("أغلق خادم MCP قناة القراءة قبل وصول النتيجة.")

    next_id = 2

    async def measure_batch(batch, mode):
        nonlocal next_id
        pending = {}
        for question in batch:
            request_id = next_id
            next_id += 1
            pending[request_id] = perf_counter()
            await send({
                "method": "tools/call", "id": request_id,
                "params": {"name": "query_expert_graph", "arguments": tool_args(question, mode)},
            })
        elapsed = []
        for _ in batch:
            response = await receive()
            result = response.get("result", {})
            if result.get("isError") or "structuredContent" not in result:
                raise RuntimeError(f"نتيجة MCP غير قابلة للقياس للطلب {response['id']}")
            elapsed.append((perf_counter() - pending.pop(response["id"])) * 1000)
        return elapsed

    try:
        await send({
            "id": 1, "method": "initialize", "params": {
                "protocolVersion": "2025-11-25", "capabilities": {},
                "clientInfo": {"name": "wave1-bench", "version": "1.0.0"},
            },
        })
        initialized = await receive()
        if initialized["id"] != 1 or "result" not in initialized:
            raise RuntimeError("فشل التهيئة الأولية لخادم MCP.")
        initialize_ms = (perf_counter() - begin) * 1000
        await send({"method": "notifications/initialized"})
        cold = (await measure_batch(questions[:1], "fast"))[0]
        ready_rss = current_rss_mib(process.pid)
        timings = {"fast": [], "deep": []}
        for mode, values in timings.items():
            for offset in range(0, len(questions), WORKERS):
                values.extend(await measure_batch(questions[offset:offset + WORKERS], mode))
        return {
            "parallel_requests": WORKERS,
            "samples_per_mode": len(questions),
            "initialize_ms": round(initialize_ms, 3),
            "first_query_ms": round(cold, 3),
            "warm_fast_p95_ms": percentile_latency(timings["fast"]),
            "warm_deep_p95_ms": percentile_latency(timings["deep"]),
            "server_rss_ready_mib": ready_rss,
            "server_rss_after_load_mib": current_rss_mib(process.pid),
            "server_rss_peak_mib": current_rss_mib(process.pid, "VmHWM"),
        }
    finally:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except TimeoutError:
            process.kill()
            await process.wait()


def scaled_benchmark(options, questions, seed):
    from .db import connect
    from .ingest import publish

    with TemporaryDirectory(prefix="expert-graph-scale-") as folder:
        db_path = Path(folder) / "synthetic.sqlite"
        with (
            closing(sqlite3.connect(options.db.resolve().as_uri() + "?mode=ro", uri=True)) as source,
            closing(sqlite3.connect(db_path)) as target,
        ):
            source.backup(target)

        generator = random.Random(22119)
        vector_layout = struct.Struct("<384f")

        def make_vectors(texts):
            result = []
            for _ in texts:
                vector = [generator.uniform(-1.0, 1.0) for _ in range(384)]
                norm = math.sqrt(sum(value * value for value in vector))
                result.append(vector_layout.pack(*(value / norm for value in vector)))
            return result

        template_by_domain = {
            item["domain"]: assess(item, editorial=True)
            for item in seed if item["domain"] in DOMAINS
        }
        rows = []
        for index in range(options.scale_rows):
            domain = DOMAINS[index % len(DOMAINS)]
            shaped = template_by_domain[domain]
            label = f"synthetic-graph-{index:06}"
            rows.append({
                **shaped, "id": label, "entity": label, "aliases": [label, domain],
                "claim": {"en": f"Synthetic scale fixture {domain} {label}.",
                          "ar": f"عينة فهرسة اصطناعية {domain} {label}."},
            })
        start = perf_counter()
        with closing(connect(db_path)) as conn:
            counts = publish(conn, rows, options.workspace_profile or "", make_vectors)
        publish_ms = (perf_counter() - start) * 1000
        if counts.get("inserted") != options.scale_rows:
            raise RuntimeError("عدد الصفوف المنشورة في نسخة اختبار الحجم لا يطابق المطلوب.")

        command = [sys.executable, "-B", "-m", "expert_graph.server", "--db", str(db_path)]
        if options.model_dir:
            command.extend(["--model-dir", str(options.model_dir)])
        if options.workspace_profile:
            command.extend(["--workspace-profile", options.workspace_profile])
        measurements = asyncio.run(stdio_benchmark(command, questions))
        return {
            "synthetic_rows": counts["inserted"], "db_size_bytes": db_path.stat().st_size,
            "publish_ms": round(publish_ms, 3), "stdio": measurements,
            "scope_ar": "تجربة بنيوية إضافية في نسخة SQLite مؤقتة منفصلة. متجهات الصفوف الاصطناعية حتمية وغير دلالية. تقيس التجربة زمن خادم MCP وذاكرته على حجم أكبر، وتبقى جودة الاسترجاع مقاسة على المصادر الحقيقية فقط.",
        }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="ملف SQLite المفهرس")
    parser.add_argument("--model-dir", type=Path, help="مسار النموذج المحلي")
    parser.add_argument("--workspace-profile", help="ملف مساحة العمل الاختياري")
    parser.add_argument("--seed", type=Path, default=DATA / "seed.jsonl", help="بيانات مرجعية لإسناد الأسئلة")
    parser.add_argument("--questions", type=Path, default=DATA / "questions.jsonl", help="ملف الأسئلة المحكّمة")
    parser.add_argument("--scale-rows", type=int, default=0,
                        help="عدد صفوف اختبار الحجم الاصطناعية في قاعدة مؤقتة منفصلة (الحد 30000)")
    parser.add_argument("--mcp-command", nargs=argparse.REMAINDER,
                        help="أمر خادم stdio لقياس النقل والـRSS في عملية منفصلة؛ مرّره أخيرًا")
    options = parser.parse_args()
    if not 0 <= options.scale_rows <= 30_000:
        parser.error("عدد صفوف اختبار الحجم يجب أن يقع بين 0 و30000.")

    questions, seed = read_jsonl(options.questions), read_jsonl(options.seed)
    source_by_id = {record["id"]: record for record in seed}
    validate_questions(questions, source_by_id)
    start_rss = current_rss_mib()
    cpu_capacity = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count()
    create_begin = perf_counter()
    retriever = Retriever(options.db, options.model_dir, options.workspace_profile)
    build_ms = (perf_counter() - create_begin) * 1000
    try:
        cold = query_result(retriever, questions[0], "fast")[-1]
        ready_rss = current_rss_mib()
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            # quality takes the requested mixed modes, latencies below are isolated by mode.
            quality = list(pool.map(lambda q: query_result(retriever, q), questions))
            fast = list(pool.map(lambda q: query_result(retriever, q, "fast")[-1], questions))
            deep = list(pool.map(lambda q: query_result(retriever, q, "deep")[-1], questions))
        report = {
            "environment": {
                "system": platform.system(),
                "machine": platform.machine(),
                "cpus_available": cpu_capacity,
                "python": platform.python_version(),
                "parallel_requests": WORKERS,
                "mode": "in_process_retriever",
                "db_size_bytes": options.db.stat().st_size,
            },
            "dataset": {
                "questions": len(questions),
                "answerable": sum(bool(q["expected_ids"]) for q in questions),
                "multi_step": sum(len(q["expected_ids"]) > 1 for q in questions),
                "source_records": len(seed),
                "source_uris": len({record["uri"] for record in seed}),
            },
            "quality": score_queries(quality, source_by_id),
            "latency_ms": {
                "retriever_initialization": round(build_ms, 3),
                "first_query": round(cold, 3),
                "warm_fast_p95": percentile_latency(fast),
                "warm_deep_p95": percentile_latency(deep),
            },
            "rss_mib": {
                "baseline": start_rss,
                "ready_after_first_query": ready_rss,
                "after_load": current_rss_mib(),
                "peak_including_runner": peak_rss_mib(),
            },
            "signal_gate": {
                "external_no_evaluator": gate_trivia(seed, disguised=True, editorial=False),
                "editorial_plain": gate_trivia(seed, disguised=False, editorial=True),
                "editorial_disguised": gate_trivia(seed, disguised=True, editorial=True),
            },
            "limitations_ar": [
                "قياس وقت الاسترجاع وبناء الحزمة مباشرة داخل العملية، بدون النقل عبر stdio وبدون توليد الإجابة.",
                "دقة الاستشهاد تعتمد على تطابق معرّف الدليل ومحدد المصدر والإصدار مع أحكام مجموعة هذه الأسئلة. المطابقة مع ملف البذور وحدها لا تثبت صلة المقطع بالسؤال.",
                "مجموعة البذور صغيرة والأسئلة مكتوبة مسبقًا بعد معرفة موضوعاتها. نتائج الحمل على فهرس أكبر تحتاج إلى تجربة منفصلة.",
                "اختبار البوابة يستخدم 48 عبارة في كل حالة. الحالة المموهة تحتفظ بالإسناد والحقول التخصصية الأصلية رغم عدم إثباتها الادعاء العام. المسار التحريري يفترض مخزن بذور موثوقًا؛ اختباره هنا يحاكي كسر هذا الافتراض.",
                "العينات الخارجية تختبر المسار عندما تغيب نتيجة المقيم. لا تقيس دقة مقيم دلالي غير مشغل.",
            ],
        }
    finally:
        if hasattr(retriever, "close"):
            retriever.close()
    if options.mcp_command:
        report["stdio"] = asyncio.run(stdio_benchmark(options.mcp_command, questions))
    if options.scale_rows:
        report["synthetic_scale"] = scaled_benchmark(options, questions, seed)
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    main()
