"""فهرسة دفعة rag/corpus/corpus-v1-staging.jsonl داخل .expert-graph/lightrag-staging على دفعات سريعة."""

from __future__ import annotations

import argparse
from datetime import date
import asyncio
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
from lightrag import LightRAG
from lightrag.utils import EmbeddingFunc

ROOT = Path(__file__).resolve().parents[1]


def ollama_embed(texts: list[str], *, model: str, host: str) -> np.ndarray:
    payload = json.dumps({"model": model, "input": texts}).encode("utf-8")
    req = urllib.request.Request(
        f"http://{host}/api/embed",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return np.asarray(data["embeddings"], dtype=np.float32)


async def noop_llm(*_args, **_kwargs) -> str:
    return ""


async def index_staging(*, staging_path: Path, working_dir: Path, workspace: str, model: str, host: str, batch_size: int) -> dict:
    records = [json.loads(line) for line in staging_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    sample_vec = ollama_embed(["probe"], model=model, host=host)
    dim = int(sample_vec.shape[1])

    async def embed_fn(texts: list[str]) -> np.ndarray:
        return ollama_embed(texts, model=model, host=host)

    working_dir.mkdir(parents=True, exist_ok=True)
    rag = LightRAG(
        working_dir=str(working_dir),
        workspace=workspace,
        llm_model_func=noop_llm,
        embedding_func=EmbeddingFunc(embedding_dim=dim, max_token_size=512, func=embed_fn),
    )
    await rag.initialize_storages()
    reviewed: dict[str, dict] = {}
    try:
        for idx, rec in enumerate(records):
            file_path = f"unit-{idx:05d}.txt"
            reviewed[file_path] = {
                "uri": rec["uri"],
                "locator": rec["locator"],
                "revision": rec["revision"],
                "quote": rec["quote"],
                "domain": rec["domain"],
                "grade": rec.get("grade", "unreviewed"),
                "freshness": rec.get("freshness", date.today().isoformat()),
                "review_status": rec.get("review_status", "candidate"),
                **{key: rec[key] for key in ('platform','version','jurisdiction','published_at','valid_from','valid_to','skill','tool','language','source_type') if key in rec},
            }

        for start in range(0, len(records), batch_size):
            chunk_batch = []
            entity_batch = []
            for offset, rec in enumerate(records[start : start + batch_size]):
                idx = start + offset
                file_path = f"unit-{idx:05d}.txt"
                quote = rec["quote"]
                entity_name = f"Unit {idx:05d} ({rec['domain']})"
                desc = f"{rec['context_prefix']}\n{quote}"
                chunk_batch.append({"content": quote, "source_id": file_path, "file_path": file_path})
                entity_batch.append({
                    "entity_name": entity_name,
                    "entity_type": "STANDARD",
                    "description": desc,
                    "source_id": file_path,
                    "file_path": file_path,
                })
            await rag.ainsert_custom_kg(
                {"chunks": chunk_batch, "entities": entity_batch, "relationships": []},
                full_doc_id=f"batch-{start:05d}",
            )
            print(f"indexed {min(start + batch_size, len(records))}/{len(records)}", flush=True)
    finally:
        await rag.finalize_storages()

    manifest = {
        "schema_version": "1.0",
        "workspace": workspace,
        "embedding_model": model,
        "embedding_dim": dim,
        "unit_count": len(records),
        "reviewed": reviewed,
    }
    manifest_path = working_dir / workspace / "reviewed_excerpts.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return {
        "workspace": workspace,
        "model": model,
        "dim": dim,
        "unit_count": len(records),
        "manifest": str(manifest_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--staging", type=Path, default=ROOT / "rag/corpus/corpus-v1-staging.jsonl")
    parser.add_argument("--working-dir", type=Path, default=ROOT / ".expert-graph/lightrag-staging")
    parser.add_argument("--workspace", default="v1-staging")
    parser.add_argument("--model", default="qwen3-embedding:0.6b")
    parser.add_argument("--host", default="127.0.0.1:11434")
    parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args()

    res = asyncio.run(index_staging(
        staging_path=args.staging,
        working_dir=args.working_dir,
        workspace=args.workspace,
        model=args.model,
        host=args.host,
        batch_size=args.batch_size,
    ))
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
