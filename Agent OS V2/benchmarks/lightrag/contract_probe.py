"""يفحص عقد المحول عبر LightRAG الحقيقي وتعليقات Graph مؤلفة يدوياً، دون LLM."""

import argparse
import asyncio
from contextlib import AsyncExitStack
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from smoke import SAFE, QUERY, ScopedRetriever, RetrievalError, local_embedding, quote, require


async def probe(work, model_dir):
    from lightrag import LightRAG

    async def reject_model(*_, **__):
        raise AssertionError("اختبار العقد لا يسمح باستدعاء LLM")

    source = quote("9.2.1", SAFE)
    filename = "rfc9110-safe.txt"
    keywords = (("HTTP method safety",), ("Safe HTTP methods",))
    embedding = local_embedding(model_dir)
    async with AsyncExitStack() as stack:
        stores = {}
        for workspace in ("scope-a", "scope-b"):
            rag = LightRAG(working_dir=work, workspace=workspace, llm_model_func=reject_model,
                           embedding_func=embedding, enable_llm_cache=False, cosine_better_than_threshold=0.15)
            await rag.initialize_storages()
            stack.push_async_callback(rag.finalize_storages)
            stores[workspace] = rag
        await stores["scope-a"].ainsert_custom_kg({
            "chunks": [{"content": SAFE, "source_id": "rfc", "file_path": filename}],
            "entities": [{"entity_name": "Safe HTTP methods", "entity_type": "Concept",
                          "description": "Read-only semantics of safe HTTP methods.",
                          "source_id": "rfc", "file_path": filename}],
            "relationships": [],
        })

        def scoped(workspace, excerpt=source):
            return ScopedRetriever(stores[workspace], workspace=workspace, domain="infra.reliability",
                                   generation=1, reviewed={filename: excerpt})

        results = {}
        for mode in ("fast", "deep"):
            arguments = {"query": QUERY, "mode": mode, "top_k": 1, "max_context_tokens": 256}
            result = await scoped("scope-a").query(arguments, keywords=keywords)
            require(result["status"] == "ok" and len(result["packets"]) == 1, result)
            packet = result["packets"][0]
            require(packet["claim"] == SAFE and packet["citation"]["span_hash"] == sha256(SAFE.encode()).hexdigest()
                    and packet["citation"]["uri"] == source.uri, packet)
            require(result["generation_by_scope"] == {"scope-a": 1}, result)
            empty = await scoped("scope-b").query(arguments, keywords=keywords)
            require(empty["status"] == "no_evidence" and empty["packets"] == [], empty)
            results[mode] = packet["evidence_id"]
        require(results["fast"] == results["deep"], results)
        filters = await scoped("scope-a").query({"query": QUERY, "filters": {"version": "1"}})
        require(filters["status"] == "needs_scope" and filters["packets"] == [], filters)
        modified = scoped("scope-a", replace(source, quote=SAFE + " Changed."))
        try:
            await modified.query({"query": QUERY, "mode": "deep"}, keywords=keywords)
        except RetrievalError:
            pass
        else:
            raise AssertionError("قُبل نص لا يطابق الاقتباس المراجع")
    print(json.dumps({"ids": results, "empty_workspace": True, "unsupported_filter_rejected": True,
                      "citation_mismatch_rejected": True, "llm_calls": 0}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--embed-model", required=True, type=lambda p: Path(p).resolve(strict=True))
    args = parser.parse_args()
    with TemporaryDirectory(prefix="lrag-contract-") as work:
        previous = Path.cwd()
        os.chdir(work)
        try:
            asyncio.run(probe(work, args.embed_model))
        finally:
            os.chdir(previous)


if __name__ == "__main__":
    main()
