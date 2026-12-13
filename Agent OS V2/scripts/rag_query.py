"""واجهة CLI للاستعلام وفق عقد query_expert_graph v1.0 فوق فهرس LightRAG المرحلي."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path
from time import monotonic_ns

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "contracts/query_expert_graph.schema.json"
CONFIG_PATH = ROOT / "config/rag.toml"
sys.path.insert(0, str(ROOT))

DOMAIN_MAP = {
    "infra.reliability": "infra.reliability",
    "security.defensive": "infra.reliability",
    "graphics.rendering": "graphics.rendering",
    "design.accessibility": "design.accessibility",
    "business.growth_pricing": "design.accessibility",
    "education.academics": "design.accessibility",
    "growth.social_media": "design.accessibility",
}

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "what", "how", "when",
    "where", "are", "was", "were", "can", "must", "should", "into", "about",
    "من", "في", "على", "إلى", "عن", "ما", "هو", "هي", "مع", "أو", "كل", "تم",
}


def load_validators() -> dict[str, Draft202012Validator]:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return {
        kind: Draft202012Validator(
            {"$defs": schema["$defs"], "$ref": f"#/$defs/{kind}"},
            format_checker=FormatChecker(),
        )
        for kind in ("Input", "Output")
    }


def build_unavailable_response(payload: dict, reason: str) -> dict:
    return {
        "schema_version": "1.0",
        "status": "unavailable",
        "domains": [payload["domain_hint"]] if "domain_hint" in payload else [],
        "generation_by_scope": {},
        "packets": [],
        "gaps": [reason],
        "timing_ms": 0,
    }


def _ollama_reachable(host: str) -> bool:
    try:
        with urllib.request.urlopen(f"http://{host}/api/tags", timeout=1.5) as resp:
            return resp.status == 200
    except (OSError, urllib.error.URLError):
        return False


def _extract_keywords(query: str) -> tuple[list[str], list[str]]:
    tokens = [t for t in re.findall(r"[\w.:/-]{2,}", query) if t.lower() not in STOPWORDS]
    if not tokens:
        tokens = [query.strip()[:40]]
    return tokens[:4], tokens[:8]


async def _query_live_lightrag(
    request: dict,
    *,
    working_dir: Path,
    manifest_path: Path,
    host: str,
) -> dict:
    import numpy as np
    from lightrag import LightRAG, QueryParam
    from lightrag.utils import EmbeddingFunc
    from rag.lightrag_adapter import MODES, RETRIEVAL_TOKENS, ReviewedExcerpt

    started = monotonic_ns()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    workspace = manifest["workspace"]
    model = manifest["embedding_model"]
    dim = int(manifest["embedding_dim"])
    reviewed_raw = manifest["reviewed"]

    def embed_sync(texts: list[str]) -> np.ndarray:
        body = json.dumps({"model": model, "input": texts}).encode("utf-8")
        req = urllib.request.Request(
            f"http://{host}/api/embed",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return np.asarray(data["embeddings"], dtype=np.float32)

    async def embed_fn(texts: list[str]) -> np.ndarray:
        return embed_sync(texts)

    async def noop_llm(*_args, **_kwargs) -> str:
        return ""

    rag = LightRAG(
        working_dir=str(working_dir),
        workspace=workspace,
        llm_model_func=noop_llm,
        embedding_func=EmbeddingFunc(embedding_dim=dim, max_token_size=512, func=embed_fn),
    )
    await rag.initialize_storages()
    try:
        top_k = int(request.get("top_k", 4))
        budget = int(request.get("max_context_tokens", 900))
        mode = MODES[request.get("mode", "fast")]
        hl, ll = _extract_keywords(request["query"])
        raw = await rag.aquery_data(
            request["query"],
            QueryParam(
                mode=mode,
                top_k=max(top_k, 4),
                chunk_top_k=max(top_k, 4),
                max_total_tokens=RETRIEVAL_TOKENS,
                enable_rerank=False,
                hl_keywords=hl,
                ll_keywords=ll,
            ),
        )
    finally:
        await rag.finalize_storages()

    packets: list[dict] = []
    domains_seen: list[str] = []
    if raw.get("status") == "success":
        data = raw.get("data") or {}
        chunks = data.get("chunks") or []
        references = data.get("references") or []
        ref_paths = {r["reference_id"]: r["file_path"] for r in references if "reference_id" in r and "file_path" in r}
        seen_ids: set[str] = set()
        hint = request.get("domain_hint")
        for rank, chunk in enumerate(chunks, 1):
            path = chunk.get("file_path")
            ref_id = chunk.get("reference_id")
            if not path or path not in reviewed_raw or ref_paths.get(ref_id) != path:
                continue
            entry = reviewed_raw[path]
            if chunk.get("content") != entry["quote"]:
                continue
            mapped_domain = DOMAIN_MAP.get(entry.get("domain", "infra.reliability"), "infra.reliability")
            if hint and mapped_domain != hint:
                continue
            excerpt = ReviewedExcerpt(
                uri=entry["uri"],
                locator=entry["locator"],
                revision=entry["revision"],
                quote=entry["quote"],
                grade=entry["grade"],
                freshness=entry["freshness"],
            )
            pkt = excerpt.packet(rank)
            if pkt["evidence_id"] not in seen_ids:
                seen_ids.add(pkt["evidence_id"])
                packets.append(pkt)
                if mapped_domain not in domains_seen and len(domains_seen) < 2:
                    domains_seen.append(mapped_domain)

    packets = packets[:top_k]
    while packets and len(json.dumps(packets, ensure_ascii=False, separators=(",", ":"))) > budget * 3:
        packets.pop()

    elapsed_ms = (monotonic_ns() - started) // 1_000_000
    return {
        "schema_version": "1.0",
        "status": "ok" if packets else "no_evidence",
        "domains": domains_seen,
        "generation_by_scope": {workspace: 1},
        "packets": packets,
        "gaps": [] if packets else ["لا توجد حزم أدلة مطابقة ضمن النطاق المطلوب."],
        "timing_ms": elapsed_ms,
    }


def execute_query(
    request: dict,
    *,
    config_path: Path = CONFIG_PATH,
    ollama_host: str = "127.0.0.1:11434",
) -> dict:
    """نقطة التنفيذ المشتركة بين CLI وخادم MCP لضمان تطابق المخرجات."""
    validators = load_validators()
    validators["Input"].validate(request)
    cfg = tomllib.loads(config_path.read_text(encoding="utf-8"))
    workspace_dir = ROOT / cfg["engine"]["workspace_root"]
    manifest_path = workspace_dir / "v1-staging" / "reviewed_excerpts.json"

    if not manifest_path.is_file():
        response = build_unavailable_response(
            request,
            f"فهرس LightRAG المرحلي غير مهيأ بعد في {cfg['engine']['workspace_root']}.",
        )
    elif not _ollama_reachable(ollama_host):
        response = build_unavailable_response(
            request,
            "يتطلب الاستعلام الحي تشغيل Ollama مؤقتاً عبر scripts/with_ollama.sh.",
        )
    else:
        response = asyncio.run(
            _query_live_lightrag(
                request,
                working_dir=workspace_dir,
                manifest_path=manifest_path,
                host=ollama_host,
            )
        )

    validators["Output"].validate(response)
    return response


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CLI لعقد query_expert_graph v1.0")
    parser.add_argument("--query", required=True, help="نص الاستعلام")
    parser.add_argument("--mode", choices=("fast", "deep"), default="fast")
    parser.add_argument("--domain", choices=("graphics.rendering", "infra.reliability", "design.accessibility"))
    parser.add_argument("--top-k", type=int, default=4)
    parser.add_argument("--max-tokens", type=int, default=900)
    parser.add_argument("--language", choices=("ar", "en"))
    args = parser.parse_args(argv)

    request: dict = {
        "query": args.query,
        "mode": args.mode,
        "top_k": args.top_k,
        "max_context_tokens": args.max_tokens,
    }
    if args.domain:
        request["domain_hint"] = args.domain
    if args.language:
        request["language"] = args.language

    response = execute_query(request)
    print(json.dumps(response, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
