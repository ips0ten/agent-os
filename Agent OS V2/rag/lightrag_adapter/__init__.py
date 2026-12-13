"""محول مرحلي لاسترجاع مقاطع LightRAG المراجعة، دون توليد جواب."""

import json
from dataclasses import dataclass
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from time import monotonic_ns
from types import MappingProxyType

from jsonschema import Draft202012Validator, FormatChecker

VERSION = "1.5.8"
MODES = {"fast": "hybrid", "deep": "mix"}
RETRIEVAL_TOKENS = 2400
SCHEMA_PATH = Path(__file__).resolve().parents[2] / "contracts/query_expert_graph.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
VALIDATORS = {
    kind: Draft202012Validator({"$defs": SCHEMA["$defs"], "$ref": f"#/$defs/{kind}"},
                                 format_checker=FormatChecker())
    for kind in ("Input", "Output")
}


class RetrievalError(RuntimeError):
    """عطل أو فقد إسناد؛ لا يعامل كعدم وجود دليل."""


@dataclass(frozen=True)
class ReviewedExcerpt:
    uri: str
    locator: str
    revision: str
    quote: str
    grade: str
    freshness: str

    def packet(self, rank):
        span_hash = sha256(self.quote.encode()).hexdigest()
        key = json.dumps([self.uri, self.locator, self.revision, span_hash], separators=(",", ":"))
        return {
            "evidence_id": sha256(key.encode()).hexdigest(),
            "claim": self.quote,
            "conditions": [],
            "limits": [],
            "score": 1 / rank,
            "citation": {"uri": self.uri, "locator": self.locator, "revision": self.revision,
                         "span_hash": span_hash},
            "assessment": {"grade": self.grade, "freshness": self.freshness},
        }


class ScopedRetriever:
    """يربط فهرساً محلياً مهيأً وقائمة مراجعة بنطاق يختاره المشغّل لا المستعلم."""

    def __init__(self, rag, *, workspace, domain, generation, reviewed):
        from lightrag import LightRAG

        if version("lightrag-hku") != VERSION:
            raise RuntimeError("إصدار LightRAG غير مثبت لهذا المحول")
        if not workspace or not isinstance(rag, LightRAG) or rag.workspace != workspace:
            raise ValueError("مساحة التخزين لا تطابق نطاق الاسترجاع")
        self._rag = rag
        self._reviewed = MappingProxyType(dict(reviewed))
        self._domain = domain
        self._generations = {workspace: generation}

    async def query(self, arguments, *, keywords=None):
        """يمكن للمشغّل تمرير (عامة، دقيقة)؛ لا تُقرأ الكلمات من طلب JSON."""
        from lightrag import QueryParam

        started = monotonic_ns()
        VALIDATORS["Input"].validate(arguments)
        result = {"schema_version": "1.0", "status": "needs_scope", "domains": [],
                  "generation_by_scope": {}, "packets": [], "gaps": [], "timing_ms": 0}
        if arguments.get("domain_hint", self._domain) != self._domain or arguments.get("filters"):
            result["gaps"] = ["النطاق أو الفلتر المطلوب غير مدعوم في الفهرس المرحلي."]
        else:
            top_k = int(arguments.get("top_k", 4))
            budget = int(arguments.get("max_context_tokens", 900))
            mode = MODES[arguments.get("mode", "fast")]
            raw = await self._rag.aquery_data(arguments["query"], QueryParam(
                mode=mode, top_k=top_k, chunk_top_k=top_k, max_total_tokens=RETRIEVAL_TOKENS,
                enable_rerank=False,
                hl_keywords=list(keywords[0]) if keywords else [],
                ll_keywords=list(keywords[1]) if keywords else [],
            ))
            packets = self._packets(raw, mode, top_k, budget)
            result.update(status="ok" if packets else "no_evidence", packets=packets,
                          domains=[self._domain], generation_by_scope=self._generations.copy())
        result["timing_ms"] = (monotonic_ns() - started) // 1_000_000
        VALIDATORS["Output"].validate(result)
        return result

    def _packets(self, raw, mode, top_k, budget):
        try:
            data = raw["data"]
            metadata = raw["metadata"]
            if (raw["status"] == "failure" and metadata.get("failure_reason") == "no_results"
                    and metadata.get("mode") == mode and data == {}):
                return []
            if raw["status"] != "success" or metadata["query_mode"] != mode:
                raise ValueError
            chunks, references = data["chunks"], data["references"]
            if not isinstance(chunks, list) or not isinstance(references, list):
                raise ValueError
            paths = {ref["reference_id"]: ref["file_path"] for ref in references}
            if len(paths) != len(references):
                raise ValueError
            packets = []
            seen = set()
            for rank, chunk in enumerate(chunks, 1):
                path = chunk["file_path"]
                source = self._reviewed[path]
                chunk_id = chunk["chunk_id"]
                if (not isinstance(chunk_id, str) or not chunk_id or not chunk["reference_id"]
                        or paths[chunk["reference_id"]] != path or chunk["content"] != source.quote):
                    raise ValueError
                packet = source.packet(rank)
                if packet["evidence_id"] not in seen:
                    seen.add(packet["evidence_id"])
                    packets.append(packet)
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise RetrievalError("استجابة LightRAG غير صالحة أو تضم مقطعاً بلا إسناد مراجع") from error
        packets = packets[:top_k]
        while packets and len(self._rag.tokenizer.encode(json.dumps(
            packets, ensure_ascii=False, separators=(",", ":")
        ))) > budget:
            packets.pop()
        return packets
