"""جالب ومستخرج آلي لمصادر أولية موثوقة لتغذية LightRAG عبر بوابة Anti-Wikipedia."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from rag_ingest import IngestCandidate, anti_wikipedia_gate, build_contextual_record

SOURCES = [
    # 1. Infra / HTTP / Reliability / Agents / Sysadmin
    {"id": "rfc9110", "url": "https://www.rfc-editor.org/rfc/rfc9110.txt", "domain": "infra.reliability", "revision": "RFC9110", "kind": "rfc"},
    {"id": "rfc9111", "url": "https://www.rfc-editor.org/rfc/rfc9111.txt", "domain": "infra.reliability", "revision": "RFC9111", "kind": "rfc"},
    {"id": "rfc9457", "url": "https://www.rfc-editor.org/rfc/rfc9457.txt", "domain": "infra.reliability", "revision": "RFC9457", "kind": "rfc"},
    {"id": "rfc8259", "url": "https://www.rfc-editor.org/rfc/rfc8259.txt", "domain": "infra.reliability", "revision": "RFC8259", "kind": "rfc"},
    {"id": "compose-spec", "url": "https://raw.githubusercontent.com/compose-spec/compose-spec/main/spec.md", "domain": "infra.reliability", "revision": "compose-spec-main", "kind": "markdown"},
    {"id": "otel-trace-api", "url": "https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/trace/api.md", "domain": "infra.reliability", "revision": "otel-spec-main", "kind": "markdown"},
    {"id": "otel-metrics-api", "url": "https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/metrics/api.md", "domain": "infra.reliability", "revision": "otel-spec-main", "kind": "markdown"},
    {"id": "otel-context-prop", "url": "https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/context/api-propagators.md", "domain": "infra.reliability", "revision": "otel-spec-main", "kind": "markdown"},
    {"id": "otel-logs-model", "url": "https://raw.githubusercontent.com/open-telemetry/opentelemetry-specification/main/specification/logs/data-model.md", "domain": "infra.reliability", "revision": "otel-spec-main", "kind": "markdown"},
    {"id": "sre-slos", "url": "https://sre.google/workbook/implementing-slos/", "domain": "infra.reliability", "revision": "SRE-Workbook", "kind": "html_text"},
    {"id": "sre-alerting", "url": "https://sre.google/workbook/alerting-on-slos/", "domain": "infra.reliability", "revision": "SRE-Workbook", "kind": "html_text"},
    {"id": "fastapi-response-model", "url": "https://raw.githubusercontent.com/fastapi/fastapi/master/docs/en/docs/tutorial/response-model.md", "domain": "infra.reliability", "revision": "fastapi-docs", "kind": "markdown"},
    {"id": "caveman-readme", "url": "https://raw.githubusercontent.com/JuliusBrussee/caveman/main/README.md", "domain": "infra.reliability", "revision": "caveman-main", "kind": "markdown"},
    {"id": "livekit-agents", "url": "https://raw.githubusercontent.com/livekit/agents/main/README.md", "domain": "infra.reliability", "revision": "livekit-agents-main", "kind": "markdown"},
    {"id": "caddy-readme", "url": "https://raw.githubusercontent.com/caddyserver/caddy/master/README.md", "domain": "infra.reliability", "revision": "caddy-master", "kind": "markdown"},
    {"id": "ollama-api", "url": "https://raw.githubusercontent.com/ollama/ollama/main/docs/api.md", "domain": "infra.reliability", "revision": "ollama-main", "kind": "markdown"},
    {"id": "pydantic-ai-readme", "url": "https://raw.githubusercontent.com/pydantic/pydantic-ai/main/README.md", "domain": "infra.reliability", "revision": "pydantic-ai-main", "kind": "markdown"},
    {"id": "langgraph-readme", "url": "https://raw.githubusercontent.com/langchain-ai/langgraph/main/README.md", "domain": "infra.reliability", "revision": "langgraph-main", "kind": "markdown"},

    # 2. Defensive Security (OWASP ASVS v4.0.3 — جميع الفصول الرسمية)
    {"id": "asvs-v1", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x10-V1-Architecture.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v2", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x11-V2-Authentication.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v3", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x12-V3-Session-management.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v4", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x12-V4-Access-Control.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v5", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x13-V5-Validation-Sanitization-Encoding.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v6", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x14-V6-Cryptography.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v7", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x15-V7-Error-Logging.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v8", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x16-V8-Data-Protection.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v9", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x17-V9-Communications.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v10", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x18-V10-Malicious.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v11", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x19-V11-BusLogic.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v12", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x20-V12-Files-Resources.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v13", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x21-V13-API.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},
    {"id": "asvs-v14", "url": "https://raw.githubusercontent.com/OWASP/ASVS/v4.0.3/4.0/en/0x22-V14-Config.md", "domain": "security.defensive", "revision": "ASVS-4.0.3", "kind": "asvs"},

    # 3. Graphics / 3D / Rendering
    {"id": "gltf-2.0", "url": "https://raw.githubusercontent.com/KhronosGroup/glTF/main/specification/2.0/Specification.adoc", "domain": "graphics.rendering", "revision": "glTF-2.0", "kind": "asciidoc"},
    {"id": "gltf-clearcoat", "url": "https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_clearcoat/README.md", "domain": "graphics.rendering", "revision": "KHR_materials_clearcoat", "kind": "markdown"},

    # 4. Design / Accessibility / Writing
    {"id": "wcag-2.2", "url": "https://www.w3.org/TR/WCAG22/", "domain": "design.accessibility", "revision": "WCAG-2.2", "kind": "html_wcag"},
    {"id": "web-vitals", "url": "https://web.dev/articles/vitals", "domain": "design.accessibility", "revision": "web.dev-vitals", "kind": "html_text"},
    {"id": "aria-apg", "url": "https://www.w3.org/WAI/ARIA/apg/patterns/", "domain": "design.accessibility", "revision": "ARIA-APG", "kind": "html_text"},
    {"id": "govuk-style", "url": "https://www.gov.uk/guidance/style-guide/a-to-z", "domain": "design.accessibility", "revision": "GOV.UK-Style", "kind": "html_text"},
    {"id": "stop-slop", "url": "https://raw.githubusercontent.com/hardikpandya/stop-slop/main/SKILL.md", "domain": "design.accessibility", "revision": "stop-slop-main", "kind": "markdown"},

    # 5. Business / Growth / CRO
    {"id": "ms-exp", "url": "https://www.microsoft.com/en-us/research/group/experimentation-platform-exp/", "domain": "business.growth_pricing", "revision": "Microsoft-ExP", "kind": "html_text"},
    {"id": "growthbook", "url": "https://raw.githubusercontent.com/growthbook/growthbook/main/README.md", "domain": "business.growth_pricing", "revision": "growthbook-main", "kind": "markdown"},
    {"id": "growthbook-stats-readme", "url": "https://raw.githubusercontent.com/growthbook/growthbook/main/packages/stats/README.md", "domain": "business.growth_pricing", "revision": "growthbook-stats", "kind": "markdown"},
    {"id": "growthbook-stats-overview", "url": "https://docs.growthbook.io/statistics/overview", "domain": "business.growth_pricing", "revision": "growthbook-docs", "kind": "html_text"},
    {"id": "growthbook-stats-details", "url": "https://docs.growthbook.io/statistics/details", "domain": "business.growth_pricing", "revision": "growthbook-docs", "kind": "html_text"},
    {"id": "growthbook-stats-cuped", "url": "https://docs.growthbook.io/statistics/cuped", "domain": "business.growth_pricing", "revision": "growthbook-docs", "kind": "html_text"},

    # 6. Education / Academics
    {"id": "cornell-assess", "url": "https://teaching.cornell.edu/teaching-resources/assessing-student-learning", "domain": "education.academics", "revision": "Cornell-CTI", "kind": "html_text"},
    {"id": "cornell-course", "url": "https://teaching.cornell.edu/teaching-resources/preparing-teach/designing-your-course", "domain": "education.academics", "revision": "Cornell-CTI", "kind": "html_text"},
    {"id": "cornell-rubrics", "url": "https://teaching.cornell.edu/teaching-resources/assessment-evaluation/using-rubrics", "domain": "education.academics", "revision": "Cornell-CTI", "kind": "html_text"},
    {"id": "cornell-outcomes", "url": "https://teaching.cornell.edu/teaching-resources/designing-your-course/setting-learning-outcomes", "domain": "education.academics", "revision": "Cornell-CTI", "kind": "html_text"},
    {"id": "docusaurus-i18n", "url": "https://raw.githubusercontent.com/facebook/docusaurus/main/website/docs/i18n/i18n-tutorial.mdx", "domain": "education.academics", "revision": "docusaurus-main", "kind": "markdown"},
]


def fetch_url(url: str, dest: Path) -> str:
    if dest.exists() and dest.stat().st_size > 0:
        return dest.read_text(encoding="utf-8", errors="replace")
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "Agent-OS-V2-Corpus-Fetcher/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    dest.write_text(raw, encoding="utf-8")
    return raw


def extract_rfc(text: str, source: dict) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    cur_section = "General"
    paras = re.split(r"\n\s*\n", text)
    sec_re = re.compile(r"^(\d+(?:\.\d+)*)\.\s+([A-Z][^\n]{3,80})$")
    norm_re = re.compile(r"\b(?:MUST|MUST NOT|SHALL|SHALL NOT|SHOULD|SHOULD NOT)\b")
    for p in paras:
        clean = " ".join(line.strip() for line in p.splitlines()).strip()
        m = sec_re.match(clean)
        if m:
            cur_section = f"{m.group(1)} {m.group(2)}"
            continue
        if len(clean) < 60 or len(clean) > 900 or not norm_re.search(clean):
            continue
        if clean.startswith(("Table of Contents", "Copyright", "Status of This Memo")):
            continue
        units.append(IngestCandidate(
            uri=source["url"], section=cur_section, revision=source["revision"],
            locator=cur_section.split(" ", 1)[0], quote=clean, domain=source["domain"],
            applies_when=f"{source['revision']} normative requirement",
        ))
    return units


def extract_asvs(text: str, source: dict) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    cur_section = "ASVS"
    row_re = re.compile(r"^\|\s*\*\*(\d+\.\d+\.\d+)\*\*\s*\|\s*(.+?)\s*\|\s*")
    for line in text.splitlines():
        if line.startswith("#"):
            cur_section = line.lstrip("# ").strip()
            continue
        m = row_re.match(line)
        if m:
            req_id, desc = m.group(1), re.sub(r"\s+", " ", m.group(2)).strip()
            if len(desc) >= 35:
                units.append(IngestCandidate(
                    uri=source["url"], section=cur_section, revision=source["revision"],
                    locator=f"V{req_id}", quote=f"ASVS {req_id}: {desc}",
                    domain=source["domain"], applies_when=cur_section,
                ))
    return units


def extract_markdown_or_adoc(text: str, source: dict) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    cur_section = source["id"]
    in_code = False
    buf: list[str] = []

    def flush():
        nonlocal buf
        if not buf:
            return
        para = re.sub(r"\s+", " ", " ".join(buf)).strip()
        buf = []
        if 60 <= len(para) <= 900:
            units.append(IngestCandidate(
                uri=source["url"], section=cur_section, revision=source["revision"],
                locator=cur_section[:80], quote=para, domain=source["domain"],
                applies_when=cur_section[:80],
            ))

    for line in text.splitlines():
        s = line.strip()
        if s.startswith(("```", "----")):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith(("#", "=")) and len(s) < 120:
            flush()
            cur_section = s.lstrip("#= ").strip() or cur_section
            continue
        if not s or s.startswith(("|", "<!--", "---", ":::", "[!", "image::")):
            flush()
            continue
        buf.append(s)
    flush()
    return units


def extract_wcag_html(text: str, source: dict) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    sc_re = re.compile(
        r'<section[^>]*id="([^"]+)"[^>]*class="guideline"[^>]*>.*?<h4[^>]*>(.*?)</h4>(.*?)</section>',
        re.S | re.I,
    )
    for m in sc_re.finditer(text):
        sc_id = m.group(1)
        title = html.unescape(re.sub(r"<[^>]+>", " ", m.group(2)))
        title = re.sub(r"\s+", " ", title).strip()
        if "Success Criterion" not in title:
            continue
        body = html.unescape(re.sub(r"<[^>]+>", " ", m.group(3)))
        body = re.sub(r"\s+", " ", body).strip()
        quote = f"WCAG 2.2 {title}: {body[:750]}".strip()
        if len(quote) >= 60:
            units.append(IngestCandidate(
                uri=f"https://www.w3.org/TR/WCAG22/#{sc_id}", section=title[:100],
                revision=source["revision"], locator=sc_id, quote=quote,
                domain=source["domain"], applies_when=title[:100],
            ))
    return units


def extract_html_text(text: str, source: dict) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    cleaned = re.sub(r"<(script|style|nav|header|footer)[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
    for m in re.finditer(r"<p[^>]*>(.*?)</p>|<li[^>]*>(.*?)</li>", cleaned, re.S | re.I):
        raw_chunk = m.group(1) or m.group(2) or ""
        chunk = html.unescape(re.sub(r"<[^>]+>", " ", raw_chunk))
        chunk = re.sub(r"\s+", " ", chunk).strip()
        if 70 <= len(chunk) <= 850:
            units.append(IngestCandidate(
                uri=source["url"], section=source["id"], revision=source["revision"],
                locator=source["id"], quote=chunk, domain=source["domain"],
                applies_when=source["revision"],
            ))
    return units


def extract_local_social_and_audit_units() -> list[IngestCandidate]:
    """يستخرج الوصفات المؤرخة والمستندة إلى مصادر رسمية في social-media وتدقيقات المهارات."""
    units: list[IngestCandidate] = []
    platforms_dir = ROOT / "skills/social-media/references/platforms"
    for md_file in sorted(platforms_dir.rglob("*.md")):
        rel = md_file.relative_to(ROOT).as_posix()
        text = md_file.read_text(encoding="utf-8")
        for line in text.splitlines():
            s = line.strip()
            if s.startswith("- ") and len(s) >= 60:
                units.append(IngestCandidate(
                    uri=rel, section=md_file.stem, revision="2026-12-12",
                    locator=md_file.stem, quote=s[2:].strip(),
                    domain="growth.social_media", applies_when=f"platform={md_file.stem}",
                ))
    audit_map = [
        (".ai/skill-audit/SOCIAL-MEDIA-SOURCES.md", "growth.social_media"),
        (".ai/skill-audit/PRODUCTION-SKILL-SOURCES-01.md", "infra.reliability"),
        (".ai/skill-audit/PRODUCTION-SKILL-SOURCES-02.md", "infra.reliability"),
        (".ai/skill-audit/PRODUCTION-SKILL-SOURCES-03.md", "design.accessibility"),
        (".ai/skill-audit/PRODUCTION-SKILL-SOURCES-04.md", "business.growth_pricing"),
    ]
    for rel_path, domain in audit_map:
        p = ROOT / rel_path
        if not p.is_file():
            continue
        cur_sec = p.stem
        for line in p.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s.startswith("## "):
                cur_sec = s[3:].strip()
                continue
            if s.startswith("|") and not s.startswith(("| المصدر", "|---")) and len(s) >= 80:
                cols = [c.strip() for c in s.strip("|").split("|")]
                if len(cols) >= 3:
                    quote = " | ".join(cols[:3])
                    units.append(IngestCandidate(
                        uri=rel_path, section=cur_sec[:80], revision="2026-12-12",
                        locator=cur_sec[:80], quote=quote[:850],
                        domain=domain, applies_when=cur_sec[:80],
                    ))
    return units


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache-dir", type=Path, default=Path("/tmp/agent-os-corpus-raw"))
    parser.add_argument("--out-raw", type=Path, default=ROOT / "rag/corpus/fetched-candidates.jsonl")
    parser.add_argument("--out-staging", type=Path, default=ROOT / "rag/corpus/corpus-v1-staging.jsonl")
    args = parser.parse_args()

    all_candidates: list[IngestCandidate] = []
    fetch_report: list[dict] = []

    for src in SOURCES:
        dest = args.cache_dir / f"{src['id']}.txt"
        try:
            raw = fetch_url(src["url"], dest)
            if src["kind"] == "rfc":
                extracted = extract_rfc(raw, src)
            elif src["kind"] == "asvs":
                extracted = extract_asvs(raw, src)
            elif src["kind"] == "html_wcag":
                extracted = extract_wcag_html(raw, src)
            elif src["kind"] == "html_text":
                extracted = extract_html_text(raw, src)
            else:
                extracted = extract_markdown_or_adoc(raw, src)
            all_candidates.extend(extracted)
            fetch_report.append({"id": src["id"], "status": "ok", "extracted": len(extracted)})
        except Exception as exc:
            fetch_report.append({"id": src["id"], "status": "error", "error": str(exc)})

    social_units = extract_local_social_and_audit_units()
    all_candidates.extend(social_units)
    fetch_report.append({"id": "social-media-platforms", "status": "ok", "extracted": len(social_units)})

    seed_path = ROOT / "rag/corpus/seed-pilot.jsonl"
    if seed_path.is_file():
        for line in seed_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            all_candidates.append(IngestCandidate(
                uri=str(item["uri"]), section=str(item.get("section", "seed")),
                revision=str(item["revision"]), locator=str(item["locator"]),
                quote=str(item["quote"]), domain=str(item["domain"]),
                applies_when=str(item.get("applies_when", "")),
            ))

    seen_hashes: set[str] = set()
    accepted: list[dict] = []
    rejected_reasons: dict[str, int] = {}

    args.out_raw.parent.mkdir(parents=True, exist_ok=True)
    with args.out_raw.open("w", encoding="utf-8") as raw_f:
        for cand in all_candidates:
            raw_f.write(json.dumps({
                "uri": cand.uri, "section": cand.section, "revision": cand.revision,
                "locator": cand.locator, "domain": cand.domain,
                "applies_when": cand.applies_when, "quote": cand.quote,
            }, ensure_ascii=False) + "\n")
            ok, reason = anti_wikipedia_gate(cand)
            if not ok:
                rejected_reasons[reason] = rejected_reasons.get(reason, 0) + 1
                continue
            rec = build_contextual_record(cand)
            if rec["span_hash"] in seen_hashes:
                rejected_reasons["مقطع مكرر"] = rejected_reasons.get("مقطع مكرر", 0) + 1
                continue
            seen_hashes.add(rec["span_hash"])
            accepted.append(rec)

    with args.out_staging.open("w", encoding="utf-8") as st_f:
        for rec in accepted:
            st_f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    by_domain: dict[str, int] = {}
    for rec in accepted:
        by_domain[rec["domain"]] = by_domain.get(rec["domain"], 0) + 1

    print(json.dumps({
        "sources_total": len(fetch_report),
        "sources_ok": sum(1 for r in fetch_report if r["status"] == "ok"),
        "sources_err": [r for r in fetch_report if r["status"] != "ok"],
        "total_extracted": len(all_candidates),
        "accepted_count": len(accepted),
        "by_domain": by_domain,
        "rejected_reasons": rejected_reasons,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
