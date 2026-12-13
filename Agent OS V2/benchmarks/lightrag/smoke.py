"""اختبار دخاني محلي لـLightRAG الفعلي على مقتطفين عامين من RFC 9110."""

import argparse
import asyncio
from contextlib import AsyncExitStack, contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from rag.lightrag_adapter import RETRIEVAL_TOKENS, ReviewedExcerpt, RetrievalError, ScopedRetriever

SAFE = 'Request methods are considered "safe" if their defined semantics are essentially read-only; i.e., the client does not request, and does not expect, any state change on the origin server as a result of applying a safe method to a target resource.'
IDEMPOTENT = 'A request method is considered "idempotent" if the intended effect on the server of multiple identical requests with that method is the same as the effect for a single such request.'
QUERY = "What is the definition of safe HTTP request methods in RFC 9110?"


def json_object(fields):
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


def text_fields(names):
    return {name: {"type": "string", "minLength": 1, "maxLength": 80} for name in names.split()}


EXTRACTION_SCHEMA = json_object({
    "entities": {"type": "array", "minItems": 2, "maxItems": 2,
                 "items": json_object(text_fields("name type description"))},
    "relationships": {"type": "array", "minItems": 1, "maxItems": 1,
                      "items": json_object(text_fields("source target keywords description"))},
})
KEYWORD_SCHEMA = json_object({name: {"type": "array", "minItems": 1, "maxItems": 2,
                                   "items": {"type": "string", "minLength": 1, "maxLength": 55}}
                              for name in ("high_level_keywords", "low_level_keywords")})


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def quote(section, text):
    return ReviewedExcerpt(f"https://www.rfc-editor.org/rfc/rfc9110.html#section-{section}",
                           f"§{section}, paragraph 1, sentence 1", "RFC 9110 (2022-06)",
                           text, "normative", "fixed_revision")


def rpc(socket, path, body=None, timeout=150):
    args = ["curl", "--noproxy", "*", "--fail-with-body", "--silent", "--show-error",
            "--max-time", str(timeout), "--unix-socket", str(socket), f"http://localhost/{path}"]
    if body is not None:
        args += ["--header", "Content-Type: application/json", "--data-binary", "@-"]
    proc = subprocess.run(args, input=json.dumps(body), text=True, capture_output=True)
    if proc.returncode:
        raise RuntimeError(f"llama-server {path}: {proc.stderr} {proc.stdout[:512]}")
    return json.loads(proc.stdout)


@contextmanager
def serve(executable, weights, work):
    socket = work / "llama.sock"
    with (work / "llama.log").open("w+b") as log:
        proc = subprocess.Popen([str(executable), "--offline", "--host", str(socket), "-m", str(weights),
                                 "-n", "768", "-t", "6", "-tb", "6", "--device", "none", "-ngl", "0",
                                 "--fit", "off", "-c", "8192", "-np", "1", "--no-warmup",
                                 "--reasoning", "off", "--no-ui"], stdout=log, stderr=log)
        try:
            deadline = time.monotonic() + 40
            while proc.poll() is None and time.monotonic() < deadline:
                try:
                    if rpc(socket, "health", timeout=1).get("status") == "ok":
                        break
                except RuntimeError:
                    time.sleep(0.2)
            else:
                log.seek(0)
                raise RuntimeError(f"تعذر تشغيل النموذج المحلي: {log.read()[-1600:].decode(errors='replace')}")
            yield socket
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def local_embedding(model_dir):
    from expert_graph.model import Encoder
    from lightrag.utils import EmbeddingFunc
    import numpy as np

    encoder = Encoder(model_dir=model_dir)

    async def embed(texts, context="document"):
        rows = ([encoder.encode_query(text) for text in texts] if context == "query"
                else encoder.encode_passages(texts))
        return np.stack([np.frombuffer(row, dtype="<f4") for row in rows])

    return EmbeddingFunc(embedding_dim=384, max_token_size=512, func=embed,
                         model_name="multilingual-e5-small-761b726", supports_asymmetric=True)


async def smoke(work, socket, model_dir):
    from lightrag import LightRAG, QueryParam
    from lightrag.base import DocStatus

    embedding = local_embedding(model_dir)
    phase = "ingest"
    calls = {"extraction": 0, "keyword": 0}

    async def llm(prompt, system_prompt=None, history_messages=None, **_):
        is_keyword = prompt.startswith("---Role---\nYou are an expert keyword extractor")
        if is_keyword:
            calls["keyword"] += 1
        elif phase == "ingest":
            calls["extraction"] += 1
        else:
            raise AssertionError("طلب LightRAG استدعاء توليدي غير استخراج الكلمات أثناء الاسترجاع")
        messages = ([{"role": "system", "content": system_prompt}] if system_prompt else [])
        messages.extend(history_messages or [])
        messages.append({"role": "user", "content": prompt})
        # قالب Qwen المحلي: أغلق التفكير قبل تطبيق schema على خرج النموذج.
        formatted = "".join(f"<|im_start|>{m['role']}\n{m['content']}<|im_end|>\n" for m in messages)
        formatted += "<|im_start|>assistant\n<think>\n\n</think>\n\n"
        body = {"prompt": formatted, "n_predict": 220 if is_keyword else 512,
                "temperature": 0, "seed": 42, "cache_prompt": True, "stop": ["<|im_end|>"],
                "json_schema": KEYWORD_SCHEMA if is_keyword else EXTRACTION_SCHEMA}
        answer = await asyncio.to_thread(rpc, socket, "completion", body)
        value = answer.get("content")
        if answer.get("stopped_limit") or answer.get("stop_type") == "limit" or not value:
            raise RuntimeError(f"خرج النموذج المحلي فارغ أو مبتور: {answer.get('stop_type')}")
        json.loads(value)
        return value

    async def open_workspace(stack, name):
        rag = LightRAG(working_dir=str(work / "index"), workspace=name, llm_model_func=llm,
                       embedding_func=embedding,
                       kv_storage="JsonKVStorage", graph_storage="NetworkXStorage",
                       vector_storage="NanoVectorDBStorage", doc_status_storage="JsonDocStatusStorage",
                       entity_extract_max_gleaning=0, entity_extraction_use_json=True,
                       entity_extract_max_records=3, entity_extract_max_entities=2,
                       enable_llm_cache=True, cosine_better_than_threshold=0.15)
        await rag.initialize_storages()
        stack.push_async_callback(rag.finalize_storages)
        return rag

    async def put(rag, filename, source):
        track = await rag.ainsert(source.quote, ids=filename, file_paths=filename)
        rows = await rag.aget_docs_by_track_id(track)
        require(filename in rows and rows[filename].status == DocStatus.PROCESSED,
                f"لم يكتمل إدخال {filename}: {rows}")

    async def check(rag, retriever, mode, expected_path, source):
        sdk_mode = {"fast": "hybrid", "deep": "mix"}[mode]
        raw = await rag.aquery_data(QUERY, QueryParam(mode=sdk_mode, max_total_tokens=RETRIEVAL_TOKENS,
                                                    top_k=4, chunk_top_k=4, enable_rerank=False))
        require(raw["status"] == "success" and raw["metadata"]["query_mode"] == sdk_mode, raw)
        chunks = raw["data"]["chunks"]
        require({chunk["file_path"] for chunk in chunks} == {expected_path}, chunks)
        require(all(chunk["content"] == source.quote for chunk in chunks), chunks)
        result = await retriever.query({"query": QUERY, "mode": mode})
        require(result["status"] == "ok" and len(result["packets"]) == 1, result)
        packet = result["packets"][0]
        require(packet["claim"] == source.quote and packet["citation"] == {
            "uri": source.uri, "locator": source.locator, "revision": source.revision,
            "span_hash": sha256(source.quote.encode()).hexdigest(),
        }, packet)
        require(result["generation_by_scope"] == {rag.workspace: 1}, result)
        return {"evidence_id": packet["evidence_id"], "chunk_id": chunks[0]["chunk_id"]}

    safe = quote("9.2.1", SAFE)
    idempotent = quote("9.2.2", IDEMPOTENT)
    safe_path, other_path = "rfc9110-safe.txt", "rfc9110-idempotent.txt"
    async with AsyncExitStack() as stack:
        a = await open_workspace(stack, "scope-a")
        b = await open_workspace(stack, "scope-b")
        await put(a, safe_path, safe)
        await put(b, other_path, idempotent)
        # قائمة مشتركة قصداً: يثبت طلب SDK المباشر الفصل، لا فلترة المحول وحدها.
        catalog = {safe_path: safe, other_path: idempotent}
        adapter_a = ScopedRetriever(a, workspace="scope-a", domain="infra.reliability", generation=1, reviewed=catalog)
        adapter_b = ScopedRetriever(b, workspace="scope-b", domain="infra.reliability", generation=1, reviewed=catalog)
        phase = "query"
        before = {mode: await check(a, adapter_a, mode, safe_path, safe) for mode in ("fast", "deep")}
        require(before["fast"] == before["deep"], before)
        other_before = await check(b, adapter_b, "deep", other_path, idempotent)
        calls_before_filter = calls.copy()
        for scope_filter in ({"filters": {"version": "1"}}, {"domain_hint": "graphics.rendering"}):
            denied = await adapter_a.query({"query": QUERY + " Include the exact RFC clause.", **scope_filter})
            require(denied["status"] == "needs_scope" and not denied["packets"], denied)
        require(calls == calls_before_filter, "الفلاتر غير المدعومة لا تمر إلى LightRAG")
        unreviewed = ScopedRetriever(a, workspace="scope-a", domain="infra.reliability", generation=1, reviewed={})
        try:
            await unreviewed.query({"query": QUERY, "mode": "deep"})
        except RetrievalError:
            pass
        else:
            raise AssertionError("مقطع غير مراجع عبر حد الإسناد")
        phase = "delete"
        deleted = await a.adelete_by_doc_id(safe_path, delete_llm_cache=True)
        require(deleted.status == "success", deleted)
        for mode in ("fast", "deep"):
            absent = await adapter_a.query({"query": QUERY, "mode": mode})
            require(absent["status"] == "no_evidence" and not absent["packets"], absent)
        require(other_before == await check(b, adapter_b, "deep", other_path, idempotent),
                "حذف نطاق أثّر في الدليل في نطاق ثانٍ")
        phase = "ingest"
        await put(a, safe_path, safe)
        phase = "query"
        after = {mode: await check(a, adapter_a, mode, safe_path, safe) for mode in ("fast", "deep")}
        require(before == after, (before, after))
        require(calls["extraction"] >= 3 and calls["keyword"] > 0, calls)
    print(json.dumps({"modes": before, "deleted": deleted.status, "restored": before == after,
                      "isolated_other_workspace": other_before, "model_calls": calls}, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--llama-server", type=lambda path: Path(path).resolve(strict=True), required=True)
    parser.add_argument("--weights", type=lambda path: Path(path).resolve(strict=True), required=True)
    parser.add_argument("--embed-model", type=lambda path: Path(path).resolve(strict=True), required=True)
    args = parser.parse_args()
    with TemporaryDirectory(prefix="lrag-smoke-") as tmp:
        work = Path(tmp)
        previous = Path.cwd()
        os.chdir(work)
        try:
            with serve(args.llama_server, args.weights, work) as socket:
                asyncio.run(smoke(work, socket, args.embed_model))
        finally:
            os.chdir(previous)


if __name__ == "__main__":
    main()
