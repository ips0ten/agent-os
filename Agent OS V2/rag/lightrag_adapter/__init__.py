"""محول مرحلي لاسترجاع مقاطع LightRAG المراجعة، دون توليد جواب."""

import json
from dataclasses import dataclass, field
from datetime import datetime
import re
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
from time import monotonic_ns
from types import MappingProxyType

from jsonschema import Draft202012Validator, FormatChecker

VERSION = "1.5.8"
MODES = {"fast": "hybrid", "deep": "mix"}
RETRIEVAL_TOKENS = 6000
SCHEMA_PATH = Path(__file__).resolve().parents[2] / "contracts/query_expert_graph.schema.json"
REGISTRY = json.loads((SCHEMA_PATH.parents[1]/'config/domains.json').read_text())
DOMAINS = set(REGISTRY['skills'].values()) | set(REGISTRY['additional'])
DOMAIN_MAP = {**REGISTRY['skills'], **REGISTRY['aliases'], **{d:d for d in DOMAINS}}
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
    domain: str = ''
    metadata: dict = field(default_factory=dict)

    @classmethod
    def from_record(cls, row):
        domain=DOMAIN_MAP[row['domain']]
        fields=SCHEMA['$defs']['Input']['properties']['filters']['properties']
        meta={k:row[k] for k in (*fields,'valid_from','valid_to','published_at') if k in row}
        if row['domain'] in REGISTRY['skills']:meta.setdefault('skill',row['domain'])
        return cls(*(row[k] for k in ('uri','locator','revision','quote','grade','freshness')),domain,meta)

    def matches(self,filters):
        for key,value in filters.items():
            if key=='as_of':
                start=self.metadata.get('valid_from') or self.metadata.get('published_at')
                end=self.metadata.get('valid_to')
                if not start:return False
                try:
                    cutoff=datetime.fromisoformat(value.upper())
                    if datetime.fromisoformat(start)>cutoff or (end and datetime.fromisoformat(end)<=cutoff):return False
                except (ValueError,TypeError):return False
            else:
                actual=self.grade if key=='grade' else self.metadata.get(key)
                if not isinstance(actual,str) or actual.casefold()!=value.casefold():return False
        return True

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
        if domain is not None and domain not in DOMAINS:raise ValueError('مجال غير مسجل')
        if any((v.domain or domain) not in DOMAINS or (domain and v.domain and v.domain!=domain) for v in reviewed.values()):
            raise ValueError('محتوى خارج نطاق المشغل')
        self._domain = domain
        self._generations = {workspace: generation}

    async def query(self, arguments, *, keywords=None):
        """يمكن للمشغّل تمرير (عامة، دقيقة)؛ لا تُقرأ الكلمات من طلب JSON."""
        from lightrag import QueryParam

        started = monotonic_ns()
        VALIDATORS["Input"].validate(arguments)
        result = {"schema_version": "1.0", "status": "needs_scope", "domains": [],
                  "generation_by_scope": {}, "packets": [], "gaps": [], "timing_ms": 0}
        hint=arguments.get('domain_hint',self._domain)
        filters=arguments.get('filters',{})
        eligible={path for path,item in self._reviewed.items() if (not hint or (item.domain or self._domain)==hint) and item.matches(filters)}
        if self._domain and hint!=self._domain:
            result['gaps']=['المجال خارج نطاق المشغل.']
        elif filters and not eligible:
            result['gaps']=['لا يوجد سجل موثق يطابق المرشحات المطلوبة.']
        elif hint and not self._domain and not eligible:
            result.update(status='no_evidence',gaps=['المجال مسجل دون شواهد في مساحة العمل هذه.'])
        else:
            top_k = int(arguments.get("top_k", 4))
            budget = int(arguments.get("max_context_tokens", 900))
            mode = MODES[arguments.get("mode", "fast")]
            rerank=arguments.get('rerank',False)
            pool=max(24,top_k) if rerank or filters or (hint and not self._domain) else top_k
            raw = await self._rag.aquery_data(arguments["query"], QueryParam(
                mode=mode, top_k=max(4,top_k), chunk_top_k=pool, max_total_tokens=RETRIEVAL_TOKENS,
                enable_rerank=False,  # لا تمرّر محتوى غير مُصفّى إلى مصنّف خارجي.
                hl_keywords=list(keywords[0]) if keywords else [],
                ll_keywords=list(keywords[1]) if keywords else [],
            ))
            packets,domains = self._packets(raw,mode,top_k,budget,eligible,arguments['query'] if rerank else '')
            result.update(status="ok" if packets else "no_evidence", packets=packets,
                          domains=domains, generation_by_scope=self._generations.copy())
        result["timing_ms"] = (monotonic_ns() - started) // 1_000_000
        VALIDATORS["Output"].validate(result)
        return result

    def _packets(self,raw,mode,top_k,budget,eligible,rerank_query):
        try:
            data = raw["data"]
            metadata = raw["metadata"]
            if (raw["status"] == "failure" and metadata.get("failure_reason") == "no_results"
                    and metadata.get("mode") == mode and data == {}):
                return [],[]
            if raw["status"] != "success" or metadata["query_mode"] != mode:
                raise ValueError
            chunks, references = data["chunks"], data["references"]
            if not isinstance(chunks, list) or not isinstance(references, list):
                raise ValueError
            paths = {ref["reference_id"]: ref["file_path"] for ref in references}
            if len(paths) != len(references):
                raise ValueError
            candidates=[]
            seen = set()
            for rank, chunk in enumerate(chunks, 1):
                path = chunk["file_path"]
                source = self._reviewed[path]
                if path not in eligible:continue
                chunk_id = chunk["chunk_id"]
                if (not isinstance(chunk_id, str) or not chunk_id or not chunk["reference_id"]
                        or paths[chunk["reference_id"]] != path or chunk["content"] != source.quote):
                    raise ValueError
                identity=source.packet(rank)['evidence_id']
                if identity not in seen:
                    seen.add(identity)
                    candidates.append(source)
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise RetrievalError("استجابة LightRAG غير صالحة أو تضم مقطعاً بلا إسناد مراجع") from error
        if rerank_query:
            # ترتيب محلي ثابت، يكسر التعادل بالترتيب الدلالي الأصلي.
            tokens=lambda s:set(re.findall(r'\w{3,}',s.casefold()))
            terms=tokens(rerank_query)
            candidates.sort(key=lambda item: -len(terms & tokens(item.quote)))
        packets=[item.packet(rank) for rank,item in enumerate(candidates[:top_k],1)]
        while packets and len(self._rag.tokenizer.encode(json.dumps(
            packets, ensure_ascii=False, separators=(",", ":")
        ))) > budget:
            packets.pop()
        domains=list(dict.fromkeys(item.domain or self._domain for item in candidates[:len(packets)]))
        return packets,domains
