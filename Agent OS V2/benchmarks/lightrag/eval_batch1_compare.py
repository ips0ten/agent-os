"""تقييم ومقارنة المرحلة B على الدفعة الحقيقية الأولى (285 وحدة × 160 سؤالاً محجوباً عربي/إنجليزي)."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sqlite3
import sys
import urllib.request
from pathlib import Path
from time import perf_counter

import numpy as np
from lightrag import LightRAG, QueryParam
from lightrag.utils import EmbeddingFunc

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmarks/lightrag"))
from compare import evaluate_stage_b

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "what", "how", "when",
    "where", "which", "who", "are", "was", "were", "can", "must", "should",
    "into", "about", "does", "many", "between", "under", "during", "your",
    "من", "في", "على", "إلى", "عن", "ما", "هو", "هي", "مع", "أو", "كل", "تم",
    "هل", "كم", "كيف", "متى", "أين", "لماذا", "عند", "بين", "بموجب", "ضد",
}


def extract_keywords(query: str) -> tuple[list[str], list[str]]:
    tokens = [t for t in re.findall(r"[\w.:/-]{2,}", query) if t.lower() not in STOPWORDS]
    if not tokens:
        tokens = [query.strip()[:40]]
    return tokens[:4], tokens[:8]


def eval_sqlite_fts5(records: list[dict], questions: list[dict]) -> dict:
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE VIRTUAL TABLE docs USING fts5(idx UNINDEXED, domain UNINDEXED, uri UNINDEXED, quote, tokenize='unicode61')")
    for idx, rec in enumerate(records):
        conn.execute(
            "INSERT INTO docs(idx, domain, uri, quote) VALUES (?, ?, ?, ?)",
            (idx, rec["domain"], rec["uri"], f"{rec['context_prefix']} {rec['quote']}"),
        )

    recall_hits = 0
    domain_hits = 0
    citation_valid = 0
    citation_total = 0
    trivia_leaks = 0
    positives = 0
    trivias = 0
    latencies: list[float] = []

    for q in questions:
        _, ll = extract_keywords(q["query"])
        fts_query = " OR ".join(f'"{tok.replace(chr(34), "")}"' for tok in ll if tok.strip()) or '"__none__"'
        t0 = perf_counter()
        rows = conn.execute(
            "SELECT idx, domain, uri FROM docs WHERE docs MATCH ? ORDER BY bm25(docs) LIMIT 10",
            (fts_query,),
        ).fetchall()
        latencies.append((perf_counter() - t0) * 1000.0)

        if q["domain"] == "out_of_scope":
            trivias += 1
            if rows:
                trivia_leaks += 1
        else:
            positives += 1
            if rows:
                citation_total += 1
                top_idx, top_dom, _ = rows[0]
                if top_dom == q["domain"]:
                    domain_hits += 1
                    citation_valid += int(q['expected_sub'] in rows[0][2])
                expected_sub = q["expected_sub"]
                if any(expected_sub in r[2] and r[1] == q["domain"] for r in rows):
                    recall_hits += 1

    conn.close()
    metrics = {
        "question_count": len(questions),
        "positive_count": positives,
        "trivia_count": trivias,
        "recall_at_10": round(recall_hits / positives, 4),
        "citation_accuracy": None,
        "top1_source_match": round(citation_valid / citation_total, 4) if citation_total else 0.0,
        "domain_accuracy": round(domain_hits / positives, 4),
        "general_leakage": round(trivia_leaks / trivias, 4),
        "fast_p95_ms": round(float(np.percentile(latencies, 95)), 2),
        "deep_p95_ms": round(float(np.percentile(latencies, 95)), 2),
        "coverage_regressed": False,
    }
    return {"metrics": metrics, "stage_b": evaluate_stage_b(metrics)}


async def eval_lightrag(
    *,
    working_dir: Path,
    workspace: str,
    host: str,
    questions: list[dict],
    cosine_threshold: float,
    token_budget: int = 2400,
) -> dict:
    manifest = json.loads((working_dir / workspace / "reviewed_excerpts.json").read_text(encoding="utf-8"))
    model = manifest["embedding_model"]
    dim = int(manifest["embedding_dim"])
    reviewed = manifest["reviewed"]

    def embed_sync(texts: list[str]) -> np.ndarray:
        payload = json.dumps({"model": model, "input": texts}).encode("utf-8")
        req = urllib.request.Request(
            f"http://{host}/api/embed",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return np.asarray(data["embeddings"], dtype=np.float32)

    async def embed_fn(texts: list[str]) -> np.ndarray:
        return await asyncio.to_thread(embed_sync, texts)

    async def noop_llm(*_args, **_kwargs) -> str:
        return ""

    rag = LightRAG(
        working_dir=str(working_dir),
        workspace=workspace,
        llm_model_func=noop_llm,
        cosine_better_than_threshold=cosine_threshold,
        embedding_func=EmbeddingFunc(embedding_dim=dim, max_token_size=512, func=embed_fn),
    )
    await rag.initialize_storages()

    sem = asyncio.Semaphore(4)

    async def run_one(q: dict, mode_name: str, lrag_mode: str) -> dict:
        hl, ll = extract_keywords(q["query"])
        async with sem:
            t0 = perf_counter()
            raw = await rag.aquery_data(
                q["query"],
                QueryParam(
                    mode=lrag_mode,
                    top_k=10,
                    chunk_top_k=10,
                    max_total_tokens=token_budget,
                    enable_rerank=False,
                    hl_keywords=hl,
                    ll_keywords=ll,
                ),
            )
            elapsed = (perf_counter() - t0) * 1000.0
        chunks = (raw.get("data") or {}).get("chunks") or [] if raw.get("status") == "success" else []
        matched = []
        for ch in chunks:
            fp = ch.get("file_path")
            if fp in reviewed and ch.get("content") == reviewed[fp]["quote"]:
                matched.append(reviewed[fp])
        return {"q": q, "mode": mode_name, "ms": elapsed, "matched": matched}

    try:
        # Warmup single embed
        await embed_fn(["warmup"])
        fast_runs = await asyncio.gather(*(run_one(q, "fast", "hybrid") for q in questions))
        deep_runs = await asyncio.gather(*(run_one(q, "deep", "mix") for q in questions))
    finally:
        await rag.finalize_storages()

    def summarize(runs: list[dict], other_p95: float, is_fast: bool) -> dict:
        positives = 0
        trivias = 0
        recall_hits = 0
        domain_hits = 0
        citation_valid = 0
        citation_total = 0
        trivia_leaks = 0
        ar_pos, ar_hits = 0, 0
        en_pos, en_hits = 0, 0
        latencies = [r["ms"] for r in runs]

        for r in runs:
            q = r["q"]
            matched = r["matched"]
            if q["domain"] == "out_of_scope":
                trivias += 1
                if matched:
                    trivia_leaks += 1
            else:
                positives += 1
                if q["lang"] == "ar":
                    ar_pos += 1
                else:
                    en_pos += 1
                if matched:
                    citation_total += 1
                    if matched[0]["domain"] == q["domain"]:
                        domain_hits += 1
                        citation_valid += int(q['expected_sub'] in matched[0]['uri'])
                    if any(q["expected_sub"] in m["uri"] and m["domain"] == q["domain"] for m in matched[:10]):
                        recall_hits += 1
                        if q["lang"] == "ar":
                            ar_hits += 1
                        else:
                            en_hits += 1

        p95 = round(float(np.percentile(latencies, 95)), 2)
        metrics = {
            "question_count": len(questions),
            "positive_count": positives,
            "trivia_count": trivias,
            "recall_at_10": round(recall_hits / positives, 4),
            "recall_ar": round(ar_hits / ar_pos, 4) if ar_pos else 0.0,
            "recall_en": round(en_hits / en_pos, 4) if en_pos else 0.0,
            "citation_accuracy": None,
            "top1_source_match": round(citation_valid / citation_total, 4) if citation_total else 0.0,
            "domain_accuracy": round(domain_hits / positives, 4),
            "general_leakage": round(trivia_leaks / trivias, 4),
            "fast_p95_ms": p95 if is_fast else other_p95,
            "deep_p95_ms": other_p95 if is_fast else p95,
            "coverage_regressed": False,
        }
        return {"metrics": metrics, "stage_b": evaluate_stage_b(metrics)}

    fast_p95 = round(float(np.percentile([r["ms"] for r in fast_runs], 95)), 2)
    deep_p95 = round(float(np.percentile([r["ms"] for r in deep_runs], 95)), 2)
    return {
        "cosine_threshold": cosine_threshold,
        "fast_hybrid": summarize(fast_runs, deep_p95, True),
        "deep_mix": summarize(deep_runs, fast_p95, False),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--staging", type=Path, default=ROOT / "rag/corpus/batch1-staging.jsonl")
    parser.add_argument("--holdout", type=Path, default=ROOT / "benchmarks/lightrag/holdout_batch1_160.jsonl")
    parser.add_argument("--working-dir", type=Path, default=ROOT / ".expert-graph/lightrag-batch1")
    parser.add_argument("--workspace", default="batch1")
    parser.add_argument("--host", default="127.0.0.1:11434")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument('--threshold', type=float, default=0.20)
    parser.add_argument('--tokens', type=int, default=2400)
    args = parser.parse_args()

    records = [json.loads(l) for l in args.staging.read_text(encoding="utf-8").splitlines() if l.strip()]
    questions = [json.loads(l) for l in args.holdout.read_text(encoding="utf-8").splitlines() if l.strip()]

    sqlite_res = eval_sqlite_fts5(records, questions)
    lightrag_default = asyncio.run(eval_lightrag(
        working_dir=args.working_dir,
        workspace=args.workspace,
        host=args.host,
        questions=questions,
        cosine_threshold=args.threshold,
        token_budget=args.tokens,
    ))

    report = {
        "corpus_units": len(records),
        "holdout_questions": len(questions),
        "sqlite_fts5_baseline": sqlite_res,
        "lightrag_qwen3_0_6b": lightrag_default,
    }
    report['max_total_tokens'] = args.tokens
    for arm in (sqlite_res, lightrag_default['fast_hybrid'], lightrag_default['deep_mix']):
        metrics = arm['metrics']
        metrics['coverage_regressed'] = None if arm is sqlite_res else metrics['recall_at_10'] < sqlite_res['metrics']['recall_at_10']
        arm['stage_b'] = evaluate_stage_b(metrics)
    with args.out.open('x', encoding='utf-8') as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
