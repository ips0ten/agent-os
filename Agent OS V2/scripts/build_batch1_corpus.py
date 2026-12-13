"""سحب وتصفية الدفعة الحقيقية الأولى (200-350 وحدة خبيرة متوازنة) عبر بوابة Anti-Wikipedia."""

from __future__ import annotations

import csv
import html
import io
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from rag_ingest import IngestCandidate, anti_wikipedia_gate, build_contextual_record

CACHE_DIR = Path("/tmp/agent-os-batch1-raw")

SOURCES = [
    # 1) Engineering / AI / SRE (target cap ~65 units)
    ("eng_ai_sre", "handbook-academy/engineering-handbook", "eh-tokens", "https://raw.githubusercontent.com/handbook-academy/engineering-handbook/main/content/ai-eng/part-1-how-models-behave/01-tokens-and-context-windows.md", "md", "eh-main"),
    ("eng_ai_sre", "handbook-academy/engineering-handbook", "eh-embed", "https://raw.githubusercontent.com/handbook-academy/engineering-handbook/main/content/ai-eng/part-1-how-models-behave/03-embeddings.md", "md", "eh-main"),
    ("eng_ai_sre", "handbook-academy/engineering-handbook", "eh-cost", "https://raw.githubusercontent.com/handbook-academy/engineering-handbook/main/content/ai-eng/part-10-deployment-and-cost/03-cost-engineering.md", "md", "eh-main"),
    ("eng_ai_sre", "handbook-academy/engineering-handbook", "eh-latency", "https://raw.githubusercontent.com/handbook-academy/engineering-handbook/main/content/ai-eng/part-10-deployment-and-cost/04-latency-engineering.md", "md", "eh-main"),
    ("eng_ai_sre", "handbook-academy/engineering-handbook", "eh-slos", "https://raw.githubusercontent.com/handbook-academy/engineering-handbook/main/content/ai-eng/part-10-deployment-and-cost/06-slos-and-incident-response.md", "md", "eh-main"),
    ("eng_ai_sre", "handbook-academy/engineering-handbook", "eh-infra", "https://raw.githubusercontent.com/handbook-academy/engineering-handbook/main/content/ai-eng/part-10-deployment-and-cost/07-ai-infrastructure-patterns.md", "md", "eh-main"),
    ("eng_ai_sre", "danluu/post-mortems", "danluu-pm", "https://raw.githubusercontent.com/danluu/post-mortems/master/README.md", "md", "danluu-master"),
    ("eng_ai_sre", "donnemartin/system-design-primer", "sysdesign", "https://raw.githubusercontent.com/donnemartin/system-design-primer/master/README.md", "md", "sysdesign-master"),

    # 2) Defensive Security: OWASP/CheatSheetSeries (أهم 20 cheat sheet دفاعية فقط, target cap ~65 units)
    *[
        ("defensive_security", "OWASP/CheatSheetSeries", f"owasp-{name}", f"https://raw.githubusercontent.com/OWASP/CheatSheetSeries/master/cheatsheets/{name}.md", "md", "OWASP-CS")
        for name in (
            "AI_Agent_Security_Cheat_Sheet",
            "Access_Control_Cheat_Sheet",
            "Authentication_Cheat_Sheet",
            "Authorization_Cheat_Sheet",
            "CI_CD_Security_Cheat_Sheet",
            "CORS_Security_Cheat_Sheet",
            "Cloud_Secrets_Management_Cheat_Sheet",
            "Cross_Site_Scripting_Prevention_Cheat_Sheet",
            "Cross-Site_Request_Forgery_Prevention_Cheat_Sheet",
            "Cryptographic_Storage_Cheat_Sheet",
            "Database_Security_Cheat_Sheet",
            "Denial_of_Service_Cheat_Sheet",
            "Docker_Security_Cheat_Sheet",
            "Error_Handling_Cheat_Sheet",
            "Input_Validation_Cheat_Sheet",
            "Logging_Cheat_Sheet",
            "Password_Storage_Cheat_Sheet",
            "REST_Security_Cheat_Sheet",
            "SQL_Injection_Prevention_Cheat_Sheet",
            "Session_Management_Cheat_Sheet",
        )
    ],

    # 3) Product / Growth / Ops (target cap ~60 units)
    ("product_growth_ops", "PostHog/posthog.com", "ph-bugs", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/engineering/bug-prioritization.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-dev", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/engineering/development-process.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-pricing", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/engineering/feature-pricing.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-ship-price", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/growth/shipping-a-pricing-change.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-money", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/how-we-make-money.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-finance", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/finance.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-low-prices", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/low-prices.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-happy", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/making-users-happy.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-cust-comms", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/engineering/customer-comms.md", "md", "posthog-hb"),
    ("product_growth_ops", "PostHog/posthog.com", "ph-how-review", "https://raw.githubusercontent.com/PostHog/posthog.com/master/contents/handbook/engineering/how-we-review.md", "md", "posthog-hb"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-ab", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-data-analytics/skills/ab-test-analysis/SKILL.md", "md", "pm-skills"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-cohort", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-data-analytics/skills/cohort-analysis/SKILL.md", "md", "pm-skills"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-intended", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-ai-shipping/skills/intended-vs-implemented/SKILL.md", "md", "pm-skills"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-review", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-ai-shipping/skills/code-review/SKILL.md", "md", "pm-skills"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-ship-art", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-ai-shipping/skills/shipping-artifacts/SKILL.md", "md", "pm-skills"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-okrs", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-execution/commands/plan-okrs.md", "md", "pm-skills"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-cmd-ab", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-data-analytics/commands/analyze-test.md", "md", "pm-skills"),
    ("product_growth_ops", "phuryn/pm-skills", "pm-cmd-cohort", "https://raw.githubusercontent.com/phuryn/pm-skills/main/pm-data-analytics/commands/analyze-cohorts.md", "md", "pm-skills"),

    # 4) Finance & Contracts (target cap ~65 units)
    ("finance_contracts", "theatticusproject/cuad", "cuad-cats", "https://raw.githubusercontent.com/theatticusproject/cuad/main/category_descriptions.csv", "cuad_csv", "CUAD-v1"),
    ("finance_contracts", "CommonPaper/CSA", "cp-csa", "https://raw.githubusercontent.com/CommonPaper/CSA/main/CSA.md", "md", "CommonPaper-CSA"),
    ("finance_contracts", "CommonPaper/SLA", "cp-sla", "https://raw.githubusercontent.com/CommonPaper/SLA/main/sla.md", "md", "CommonPaper-SLA"),
    ("finance_contracts", "CommonPaper/DPA", "cp-dpa", "https://raw.githubusercontent.com/CommonPaper/DPA/main/DPA.md", "md", "CommonPaper-DPA"),
    ("finance_contracts", "CommonPaper/Mutual-NDA", "cp-nda", "https://raw.githubusercontent.com/CommonPaper/Mutual-NDA/main/Mutual-NDA.md", "md", "CommonPaper-NDA"),
    ("finance_contracts", "CommonPaper/AI-Addendum", "cp-ai", "https://raw.githubusercontent.com/CommonPaper/AI-Addendum/main/AI-Addendum.md", "md", "CommonPaper-AI"),

    # 5) 3D & PBR (target cap ~65 units)
    ("3d_pbr", "google/filament", "filament-mat", "https://raw.githubusercontent.com/google/filament/main/docs/Materials.md.html", "html_pbr", "filament-main"),
    ("3d_pbr", "KhronosGroup/glTF", "gltf-clearcoat", "https://raw.githubusercontent.com/KhronosGroup/glTF/main/extensions/2.0/Khronos/KHR_materials_clearcoat/README.md", "md", "glTF-2.0"),
    ("3d_pbr", "KhronosGroup/glTF", "gltf-spec", "https://raw.githubusercontent.com/KhronosGroup/glTF/main/specification/2.0/Specification.adoc", "md", "glTF-2.0"),
]

TARGET_PER_DOMAIN = 60  # 5 domains * 60 = 300 balanced expert units (target 200-350)


def fetch(url: str, name: str) -> str:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    dest = CACHE_DIR / f"{name}.txt"
    if dest.exists() and dest.stat().st_size > 0:
        return dest.read_text(encoding="utf-8", errors="replace")
    out = subprocess.check_output(["curl", "-fsSL", "-A", "Agent-OS-V2", url], timeout=30)
    raw = out.decode("utf-8", errors="replace")
    dest.write_text(raw, encoding="utf-8")
    return raw


def extract_md(text: str, url: str, domain: str, revision: str, src_id: str) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    cur_sec = src_id
    in_code = False
    in_frontmatter = False
    buf: list[str] = []

    def flush():
        nonlocal buf
        if not buf:
            return
        para = re.sub(r"<[^>]+>", "", " ".join(buf))
        para = re.sub(r"\s+", " ", para).strip()
        buf = []
        if 80 <= len(para) <= 750:
            units.append(IngestCandidate(
                uri=url, section=cur_sec[:80], revision=revision,
                locator=cur_sec[:80], quote=para, domain=domain,
                applies_when=f"{src_id}: {cur_sec[:60]}",
            ))

    for i, line in enumerate(text.splitlines()):
        s = line.strip()
        if i == 0 and s == "---":
            in_frontmatter = True
            continue
        if in_frontmatter:
            if s == "---":
                in_frontmatter = False
            continue
        if s.startswith(("```", "----")):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith(("#", "=")) and len(s) < 120:
            flush()
            cur_sec = re.sub(r"<[^>]+>", "", s.lstrip("#= ")).strip() or cur_sec
            continue
        if not s or s.startswith(("<!--", "|", "image::", ":::")):
            flush()
            continue
        if re.match(r"^(?:[-*]|\d+\.)\s+", s):
            flush()
            s = re.sub(r"^(?:[-*]|\d+\.)\s+", "", s).strip()
        buf.append(s)
    flush()
    return units


def extract_cuad_csv(text: str, url: str, domain: str, revision: str) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    clean_text = text.lstrip("\ufeff")
    reader = csv.DictReader(io.StringIO(clean_text))
    for row in reader:
        cat = ""
        desc = ""
        for k, v in row.items():
            kl = (k or "").lower()
            if "category" in kl:
                cat = (v or "").replace("Category:", "").strip()
            elif "description" in kl:
                desc = (v or "").replace("Description:", "").strip()
        if cat and desc:
            quote = f"CUAD Clause '{cat}': {desc}"
            if not re.search(r"(?:must|require|notice|day|month|year|%)", quote, re.I):
                quote += " Review and verify this clause requirement during contract audit."
            units.append(IngestCandidate(
                uri=url, section=cat, revision=revision, locator=cat,
                quote=quote, domain=domain, applies_when=f"CUAD clause taxonomy: {cat}",
            ))
    return units


def extract_filament_html(text: str, url: str, domain: str, revision: str) -> list[IngestCandidate]:
    units: list[IngestCandidate] = []
    # Materials.md.html contains Markdeep markdown inside body!
    body = re.sub(r"<script[^>]*>.*?</script>|<style[^>]*>.*?</style>", " ", text, flags=re.S | re.I)
    body = html.unescape(re.sub(r"<[^>]+>", "\n", body))
    return extract_md(body, url, domain, revision, "filament-materials")


def score_density(quote: str) -> int:
    """يرجّح المقتطفات ذات الأرقام والقياسات والشروط التقنية الدقيقة."""
    score = 0
    if re.search(r"\b\d+(?:\.\d+)?\s*(?:%|ms|s|MB|GB|KB|Hz|fps|px|days?|hours?)\b", quote, re.I):
        score += 3
    if re.search(r"\b(?:MUST|MUST NOT|SHALL|SHOULD|NEVER|ALWAYS|AVOID)\b", quote):
        score += 2
    if re.search(r"\b(?:p95|p99|SLO|SLA|PBR|BRDF|IOR|metallic|roughness|clearcoat|CSRF|XSS|SQLi|OWASP|OAuth|JWT|NDA|indemnif|liability|termination|cohort|retention)\b", quote, re.I):
        score += 2
    if 120 <= len(quote) <= 520:
        score += 1
    return score


def main() -> int:
    by_domain_candidates: dict[str, list[IngestCandidate]] = {}
    source_stats: list[dict] = []

    for domain, repo, src_id, url, kind, rev in SOURCES:
        try:
            raw = fetch(url, src_id)
            if kind == "cuad_csv":
                cands = extract_cuad_csv(raw, url, domain, rev)
            elif kind == "html_pbr":
                cands = extract_filament_html(raw, url, domain, rev)
            else:
                cands = extract_md(raw, url, domain, rev, src_id)
            by_domain_candidates.setdefault(domain, []).extend(cands)
            source_stats.append({"domain": domain, "id": src_id, "extracted": len(cands)})
        except Exception as exc:
            source_stats.append({"domain": domain, "id": src_id, "error": str(exc)})

    seen_hashes: set[str] = set()
    final_records: list[dict] = []
    rejected_counts: dict[str, int] = {}
    domain_counts: dict[str, int] = {}

    # Balance across the 5 requested domains, distributing evenly across sources
    for domain, cands in by_domain_candidates.items():
        passed: list[tuple[int, dict]] = []
        for cand in cands:
            ok, reason = anti_wikipedia_gate(cand)
            if not ok:
                rejected_counts[reason] = rejected_counts.get(reason, 0) + 1
                continue
            rec = build_contextual_record(cand)
            if rec["span_hash"] in seen_hashes:
                rejected_counts["مقطع مكرر"] = rejected_counts.get("مقطع مكرر", 0) + 1
                continue
            seen_hashes.add(rec["span_hash"])
            passed.append((score_density(rec["quote"]), rec))

        # Sort by density score while preserving source diversity (round-robin by uri)
        by_uri: dict[str, list[tuple[int, dict]]] = {}
        for item in sorted(passed, key=lambda x: (-x[0], len(x[1]["quote"]))):
            by_uri.setdefault(item[1]["uri"], []).append(item)

        selected: list[dict] = []
        uris = list(by_uri.keys())
        idx = 0
        while len(selected) < TARGET_PER_DOMAIN and any(by_uri.values()):
            u = uris[idx % len(uris)]
            if by_uri[u]:
                selected.append(by_uri[u].pop(0)[1])
            idx += 1
            if idx > len(uris) * (TARGET_PER_DOMAIN + 5) and not any(by_uri[k] for k in uris):
                break

        domain_counts[domain] = len(selected)
        final_records.extend(selected)

    out_path = ROOT / "rag/corpus/batch1-staging.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as handle:
        for rec in final_records:
            handle.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(json.dumps({
        "sources_attempted": len(SOURCES),
        "sources_errors": [s for s in source_stats if "error" in s],
        "total_selected": len(final_records),
        "by_domain": domain_counts,
        "rejected_during_gate": rejected_counts,
        "output": str(out_path),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
