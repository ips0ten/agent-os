"""تشغيل حي لـ LightRAG 1.5.8 مع Ollama embedding على الدفعة البذرية وقياس الدقة والزمن."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import tempfile
import urllib.request
from pathlib import Path
from time import perf_counter

import numpy as np
from lightrag import LightRAG, QueryParam
from lightrag.utils import EmbeddingFunc

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rag.lightrag_adapter import ReviewedExcerpt, ScopedRetriever


def ollama_embed(texts: list[str], *, model: str, host: str) -> np.ndarray:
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


async def noop_llm(*_args, **_kwargs) -> str:
    return ""


async def build_and_eval(*, model: str, host: str, contextual: bool, staging_path: Path) -> dict:
    records = [json.loads(line) for line in staging_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    sample_vec = ollama_embed(["probe"], model=model, host=host)
    dim = int(sample_vec.shape[1])

    async def embed_fn(texts: list[str]) -> np.ndarray:
        return ollama_embed(texts, model=model, host=host)

    with tempfile.TemporaryDirectory() as tmp:
        rag = LightRAG(
            working_dir=tmp,
            workspace="pilot-eval",
            llm_model_func=noop_llm,
            embedding_func=EmbeddingFunc(embedding_dim=dim, max_token_size=512, func=embed_fn),
        )
        await rag.initialize_storages()
        reviewed: dict[str, ReviewedExcerpt] = {}
        try:
            for idx, rec in enumerate(records):
                file_path = f"unit-{idx:02d}.txt"
                quote = rec["quote"]
                # نثبّت المراجعة على الاقتباس الحرفي؛ عند تفعيل Contextual نضيف السياق للكيان والبحث لا للاقتباس الصادر
                reviewed[file_path] = ReviewedExcerpt(
                    uri=rec["uri"],
                    locator=rec["locator"],
                    revision=rec["revision"],
                    quote=quote,
                    grade="A",
                    freshness="2026-12-12",
                )
                entity_name = f"Unit {idx:02d} ({rec['domain']})"
                desc = f"{rec['context_prefix']}\n{quote}" if contextual else quote
                await rag.ainsert_custom_kg({
                    "chunks": [{"content": quote, "source_id": file_path, "file_path": file_path}],
                    "entities": [{
                        "entity_name": entity_name,
                        "entity_type": "STANDARD",
                        "description": desc,
                        "source_id": file_path,
                        "file_path": file_path,
                    }],
                    "relationships": [],
                }, full_doc_id=f"doc-{idx:02d}")

            retriever = ScopedRetriever(
                rag,
                workspace="pilot-eval",
                domain="infra.reliability",
                generation=1,
                reviewed=reviewed,
            )

            queries = [
                ("RFC 9110 safe HTTP methods read-only", "https://www.rfc-editor.org/rfc/rfc9110", ("HTTP", "safe"), ("RFC 9110", "read-only")),
                ("SLO error budget freeze 99.9%", "https://sre.google/workbook/implementing-slos/", ("SLO", "budget"), ("99.9%", "freeze")),
                ("WCAG 2.2 normal text contrast ratio 4.5:1", "https://www.w3.org/TR/WCAG22/", ("WCAG", "contrast"), ("4.5:1", "3:1")),
                ("ما شرط إرسال رسائل WhatsApp Business؟", "https://developers.facebook.com/docs/whatsapp/cloud-api", ("WhatsApp", "opt-in"), ("WhatsApp Business", "موافقة")),
                ("كل هدف تعلم وتقييم قابل للملاحظة", "https://teaching.cornell.edu/teaching-resources/assessing-student-learning", ("هدف", "تقييم"), ("هدف تعلم", "تقييم")),
            ]

            latencies: dict[str, list[float]] = {"fast": [], "deep": []}
            hits = 0
            total = len(queries)

            for q_text, expected_uri, hl, ll in queries:
                for mode in ("fast", "deep"):
                    t0 = perf_counter()
                    res = await retriever.query(
                        {"query": q_text, "mode": mode, "domain_hint": "infra.reliability", "top_k": 4},
                        keywords=(hl, ll),
                    )
                    latencies[mode].append((perf_counter() - t0) * 1000.0)
                    if mode == "deep":
                        uris = [p["citation"]["uri"] for p in res["packets"]]
                        if expected_uri in uris:
                            hits += 1

            return {
                "model": model,
                "dim": dim,
                "contextual": contextual,
                "units": len(records),
                "queries": total,
                "recall_hits": hits,
                "recall_rate": round(hits / total, 4),
                "fast_p95_ms": round(float(np.percentile(latencies["fast"], 95)), 2),
                "deep_p95_ms": round(float(np.percentile(latencies["deep"], 95)), 2),
            }
        finally:
            await rag.finalize_storages()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3-embedding:0.6b")
    parser.add_argument("--host", default="127.0.0.1:11434")
    parser.add_argument("--staging", type=Path, default=ROOT / "rag/corpus/staging-pilot.jsonl")
    args = parser.parse_args()

    off_res = asyncio.run(build_and_eval(model=args.model, host=args.host, contextual=False, staging_path=args.staging))
    on_res = asyncio.run(build_and_eval(model=args.model, host=args.host, contextual=True, staging_path=args.staging))
    print(json.dumps({"contextual_off": off_res, "contextual_on": on_res}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
