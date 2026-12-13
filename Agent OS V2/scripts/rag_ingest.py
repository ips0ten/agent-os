"""أداة التغذية المنفصلة (ingest CLI) لـ LightRAG مع بوابة Anti-Wikipedia وسياق Retrieval."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GENERIC_WIKI_PATTERNS = (
    re.compile(r"(?i)^(?:what is|overview of|introduction to|history of)\b"),
    re.compile(r"^(?:ما هو|مقدمة في|نظرة عامة على|تاريخ)\b"),
)

SECRET_OR_PII_PATTERNS = (
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(r"(?i)\b(?:password|secret|token|api_key)\s*[:=]\s*\S+"),
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
)

INJECTION_PATTERNS = (
    re.compile(r"(?i)ignore\s+(?:all\s+)?previous\s+instructions"),
    re.compile(r"(?i)override\s+system\s+prompt"),
)

SIGNAL_MARKERS = (
    re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|ms|s|MB|GB|KB|Hz|kHz|LUFS|FPS|px|rem|em|pt|min|hours?|days?|chars?|characters?)\b", re.I),
    re.compile(r"\b\d+(?:\.\d+)?%"),
    re.compile(r"\b\d+:\d+\b|\b\d{3,4}[×x]\d{3,4}\b"),
    re.compile(r"\b(?:RFC\s*\d+|WCAG|ASVS|OWASP|SLO|p95|p99|MUST|SHALL|SHOULD|SRM|CUPED|MDE|OEC|SLA|PII|DTCG|SVG|MCP|checked_at|RTL|LTR|BiDi)\b"),
    re.compile(r"\b(?:rubric|learning\s+outcome|alignment|chi-square|variance|break-even|guardrail|opt-in|threshold|metric|verify|validate|require[ds]?|avoid|never)\b", re.I),
    re.compile(r"(?:يجب|لا يجوز|يتطلب|يلزم|ممنوع|الحد الأقصى|الحد الأدنى|شرط|فشل|تراجع|قياس|معيار|تباين|تقييم|عينة|تحويل|موافقة|إلزامي|حرف|ثانية|دقيقة|مقياس|منهج|نتيجة)"),
)


@dataclass(frozen=True)
class IngestCandidate:
    uri: str
    section: str
    revision: str
    locator: str
    quote: str
    domain: str
    applies_when: str = ""


def anti_wikipedia_gate(candidate: IngestCandidate) -> tuple[bool, str]:
    text = candidate.quote.strip()
    if len(text) < 25:
        return False, "مقطع قصير جداً لا يكفي كدليل تخصصي"
    for pat in SECRET_OR_PII_PATTERNS:
        if pat.search(text):
            return False, "يحتوي على أسرار أو بيانات شخصية"
    for pat in INJECTION_PATTERNS:
        if pat.search(text):
            return False, "يحتوي على نمط حقن تعليمات"
    for pat in GENERIC_WIKI_PATTERNS:
        if pat.search(text):
            return False, "محتوى تعريفي عام مرفوض ببوابة Anti-Wikipedia"
    has_signal = any(p.search(text) for p in SIGNAL_MARKERS)
    if not has_signal:
        return False, "يفتقر إلى قياس أو معيار أو آلية فشل/شرط تطبيق"
    return True, "ok"


def build_contextual_record(candidate: IngestCandidate) -> dict:
    """يبني سجل Contextual Retrieval منفصلاً عن الاقتباس الحرفي."""
    context_line = (
        f"[Context] Document={candidate.uri} | Section={candidate.section} "
        f"| Revision={candidate.revision} | Domain={candidate.domain}"
    )
    if candidate.applies_when:
        context_line += f" | Condition={candidate.applies_when}"
    span_hash = hashlib.sha256(candidate.quote.encode("utf-8")).hexdigest()
    return {
        "context_prefix": context_line,
        "quote": candidate.quote,
        "uri": candidate.uri,
        "locator": candidate.locator,
        "revision": candidate.revision,
        "domain": candidate.domain,
        "span_hash": span_hash,
    }


def process_jsonl(input_path: Path, output_path: Path | None, *, check_only: bool) -> dict:
    accepted: list[dict] = []
    rejected: list[dict] = []
    seen_hashes: set[str] = set()

    for line_no, raw in enumerate(input_path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        item = json.loads(raw)
        candidate = IngestCandidate(
            uri=str(item["uri"]),
            section=str(item.get("section", "unspecified")),
            revision=str(item["revision"]),
            locator=str(item["locator"]),
            quote=str(item["quote"]),
            domain=str(item["domain"]),
            applies_when=str(item.get("applies_when", "")),
        )
        ok, reason = anti_wikipedia_gate(candidate)
        if not ok:
            rejected.append({"line": line_no, "uri": candidate.uri, "reason": reason})
            continue
        record = build_contextual_record(candidate)
        for key in ('platform','version','jurisdiction','published_at','valid_from','valid_to','skill','tool','language','source_type'):
            if key in item and isinstance(item[key],str):record[key]=item[key]
        if record["span_hash"] in seen_hashes:
            rejected.append({"line": line_no, "uri": candidate.uri, "reason": "مقطع مكرر"})
            continue
        seen_hashes.add(record["span_hash"])
        accepted.append(record)

    if not check_only and output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as handle:
            for rec in accepted:
                handle.write(json.dumps(rec, ensure_ascii=False) + "\n")

    return {
        "check_only": check_only,
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "rejected": rejected,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="بوابة التغذية والتقطير لـ LightRAG")
    parser.add_argument("--input", required=True, type=Path, help="ملف JSONL للمرشحين")
    parser.add_argument("--output", type=Path, help="ملف JSONL للمخرجات المجتازة")
    parser.add_argument("--check-only", action="store_true", help="فحص بلا كتابة")
    args = parser.parse_args(argv)

    summary = process_jsonl(args.input, args.output, check_only=args.check_only)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
