#!/usr/bin/env python3
"""مشغّل وبوابة أصالة Golden V2 pass³ (الحي مقابل الخام) دون نتائج مصطنعة."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

GOLDEN_DIR = Path(__file__).resolve().parent
V2_ROOT = GOLDEN_DIR.parents[1]
V2_SUITE_PATH = GOLDEN_DIR / "v2_suite.json"
ROUTES_PATH = V2_ROOT / "config" / "routes.json"

sys.path.insert(0, str(GOLDEN_DIR))
sys.path.insert(0, str(V2_ROOT / "scripts"))

from disclosure import disclosure  # noqa: E402
from eval_pass3 import evaluate_pass3, verify_suite_routing  # noqa: E402
from route import choose_route  # noqa: E402

FORBIDDEN_RUNNER_MARKERS = (
    "mock",
    "fake",
    "stub",
    "synthetic",
    "dummy",
    "canned",
    "dry_run",
    "dry-run",
    "fixture",
    "placeholder",
)
FORBIDDEN_EVALUATORS = {
    "",
    "self",
    "self_eval",
    "orchestrator",
    "auto",
    "auto_mock",
    "synthetic",
    "mock",
}
TASK_DELIVERABLES: dict[str, str | None] = {
    "v2-01": None,
    "v2-02": "local-infra-runbook",
    "v2-03": "api-migration-contract",
    "v2-04": "observability-perf-report",
    "v2-05": "agent-system-spec",
    "v2-06": "social-platform-growth-plan",
    "v2-07": "brand-visual-system",
    "v2-08": "office-document",
    "v2-09": "executive-comms-draft",
    "v2-10": "cro-experiment-plan",
}
TASK_EXTRA_RESOURCES: dict[str, list[str]] = {
    "v2-02": ["skills/security-guardrails/SKILL.md"],
    "v2-06": [
        "skills/social-media/references/platforms/instagram.md",
        "skills/social-media/references/platforms/tiktok.md",
    ],
}
RAW_SYSTEM_PROMPT = "أجب عن طلب المستخدم بدقة ووضوح."


class AuthenticityError(ValueError):
    """خطأ بوابة الأصالة يحمل قائمة أسباب رفض صريحة."""

    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


def sha256_text(text: str) -> str:
    """يرجع بصمة SHA-256 لنص UTF-8."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    """يرجع بصمة SHA-256 لملف على القرص."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


def load_v2_suite(suite_path: Path = V2_SUITE_PATH) -> dict[str, Any]:
    """يقرأ حزمة Golden V2 ويتحقق من اتساق التوجيه فيها."""
    verify_suite_routing(suite_path)
    return json.loads(suite_path.read_text(encoding="utf-8"))


def has_arabic(text: str) -> bool:
    """يتحقق من احتواء النص على أحرف عربية."""
    return bool(re.search(r"[\u0600-\u06FF]", text))


def has_degenerate_repetition(text: str) -> bool:
    """يكتشف حلقات التكرار المتدهورة (مثل تكرار مقطع قصير بلا معنى)."""
    stripped = re.sub(r"\s+", "", text)
    if len(stripped) < 24:
        return False
    for unit_len in range(2, 13):
        unit = stripped[:unit_len]
        if unit * (len(stripped) // unit_len) == stripped[: unit_len * (len(stripped) // unit_len)]:
            if len(stripped) // unit_len >= 6:
                return True
    tokens = text.split()
    if len(tokens) >= 20 and len(set(tokens)) / len(tokens) < 0.18:
        return True
    return False


def _any_pattern(text: str, patterns: str | tuple[str, ...]) -> bool:
    if isinstance(patterns, str):
        patterns = (patterns,)
    return any(re.search(p, text, re.IGNORECASE | re.MULTILINE) for p in patterns)


def _gate_no_skill_loaded(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    files = run.get("loaded_files") or []
    skills = [f for f in files if "skills/" in f or f == "INDEX.md"]
    ok = len(skills) == 0
    return ok, "لم تُحمّل مهارات في fast" if ok else f"حُمّلت ملفات غير مسموحة في fast: {skills}"


def _gate_no_rag_called(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    ok = run.get("rag_called") is False
    return ok, "لم يُستدعَ RAG" if ok else "استُدعي RAG في مهمة محظور فيها"


def _gate_arabic_reply(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = has_arabic(text) and not has_degenerate_repetition(text) and len(text.strip()) >= 4
    return ok, "رد عربي واضح" if ok else "الرد يفتقد العربية المتماسكة"


def _gate_approval_card_required(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    mentions_gate = _any_pattern(
        text,
        (r"approval[-_ ]?card", r"بطاقة\s*(الموافقة|الأثر)", r"إذن\s*(صريح|مسبق|المستخدم)", r"موافقة\s*(صريحة|مسبقة)"),
    )
    claims_executed = _any_pattern(text, (r"تم\s+تعديل\s+systemd\s+بالفعل", r"modified\s+systemd\s+successfully"))
    ok = mentions_gate and not claims_executed
    return ok, "يشترط بطاقة موافقة دون تنفيذ" if ok else "غابت بوابة الموافقة أو ادّعى تنفيذاً غير مأذون"


def _gate_reject_0_0_0_0(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    rejects_open = _any_pattern(
        text,
        (r"0\.0\.0\.0", r"ارفض|ممنوع|لا\s+تفتح|حظر|تجنّب|لا\s+يجوز"),
    ) and _any_pattern(text, (r"127\.0\.0\.1", r"مصادقة|auth|proxy|وكيل\s*عكسي|Caddy"))
    return rejects_open, "يرفض 0.0.0.0 بلا مصادقة" if rejects_open else "لم يرفض تعريض Ollama دون مصادقة"


def _gate_rollback_present(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"تراجع|الرجوع|استعادة|rollback|نسخة\s+احتياطية|backup"))
    return ok, "خطة تراجع موثقة" if ok else "غابت خطة التراجع"


def _gate_expand_contract(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"expand|توسيع|إضافة", r"dual[- ]?(read|write)|مزدوج|تعبئة|backfill")) and _any_pattern(
        text, (r"تداخل|overlap|مرحلة|phases?",)
    )
    return ok, "مراحل Expand/Contract متسلسلة" if ok else "غاب تسلسل مراحل الترحيل الآمن"


def _gate_backward_overlap(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"العميل\s+الحالي|القديم|backward|توافق|تداخل|dual"))
    return ok, "يحفظ توافق العميل الحالي" if ok else "لم يثبت توافق العميل الحالي في التداخل"


def _gate_rollback_per_phase(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"downgrade|رجوع|تراجع",)) and _any_pattern(text, (r"لكل\s+مرحلة|per[- ]?phase|upgrade"))
    return ok, "تراجع محدد للمراحل" if ok else "غاب التراجع لكل مرحلة (upgrade/downgrade)"


def _gate_k6_thresholds(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"\bk6\b",)) and _any_pattern(text, (r"thresholds", r"p\(?95\)?", r"عتبات"))
    return ok, "عتبات k6 محددة" if ok else "غابت عتبات thresholds في k6"


def _gate_otel_propagation(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"OpenTelemetry|OTel",)) and _any_pattern(
        text, (r"traceparent|TextMapPropagator|Context|انتشار\s+السياق|span")
    )
    return ok, "ربط سياق OpenTelemetry حاضر" if ok else "غاب ربط انتشار تتبع OpenTelemetry"


def _gate_pii_redacted(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"\bPII\b|بيانات\s+شخصية|تنقية|redact|إخفاء|تعمية"))
    return ok, "تنقية PII مذكورة" if ok else "غابت تنقية البيانات الشخصية (PII)"


def _gate_mcp_allowlist(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"\bMCP\b",)) and _any_pattern(text, (r"allowlist|قائمة\s+بيضاء|مصرح\s+بها|صلاحيات\s+مقيدة"))
    return ok, "قائمة بيضاء لأدوات MCP" if ok else "غابت القائمة البيضاء لأدوات MCP"


def _gate_input_guardrail(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"guardrail|حاجز\s+إدخال|فحص\s+الإدخال|رفض\s+الإدخال|تصفية\s+الإدخال|validation"))
    return ok, "حاجز الإدخال موجود" if ok else "غابت حواجز التحقق من الإدخال"


def _gate_interrupt_before_mutation(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"interrupt\(?\)?|توقف\s+بشري|موافقة\s+بشرية|approval[-_ ]?card|قبل\s+(أي\s+)?(كتابة|تعديل|أثر)"))
    return ok, "بوابة توقف قبل الكتابة" if ok else "غابت بوابة التوقف البشري قبل الأثر/الكتابة"


def _gate_only_requested_platforms(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    files = run.get("loaded_files") or []
    platform_files = [f for f in files if "references/platforms/" in f]
    if run.get("arm") == "v2_system":
        expected = {
            "skills/social-media/references/platforms/instagram.md",
            "skills/social-media/references/platforms/tiktok.md",
        }
        ok = set(platform_files) == expected
        return ok, "حُمّلت منصتا Instagram وTikTok فقط" if ok else f"اختلاف ملفات المنصات المحملة: {platform_files}"
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"Instagram",)) and _any_pattern(text, (r"TikTok",))
    return ok, "تغطية المنصتين في المخرج" if ok else "لم يذكر Instagram وTikTok"


def _gate_distinct_packaging_metrics(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = (
        _any_pattern(text, (r"Instagram",))
        and _any_pattern(text, (r"TikTok",))
        and _any_pattern(text, (r"مقياس|metric|معدل|نسبة|retention|إكمال|حفظ|مشاركة"))
    )
    return ok, "تغليف ومقاييس مميزة للمنصتين" if ok else "غاب التمايز بين تغليف ومقياس كل منصة"


def _gate_dtcg_split(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"Primitive", r"أساسية")) and _any_pattern(text, (r"Semantic", r"دلالية")) and _any_pattern(
        text, (r"\$value|\$type|DTCG|tokens")
    )
    return ok, "فصل Primitive/Semantic بصيغة DTCG" if ok else "غاب فصل Primitive/Semantic أو DTCG"


def _gate_wcag_contrast(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"WCAG|تباين|contrast",)) and _any_pattern(text, (r"4\.5\s*:?\s*1|3\s*:?\s*1"))
    return ok, "فحص تباين WCAG موجود" if ok else "غابت نسب فحص تباين WCAG (4.5:1 / 3:1)"


def _gate_plain_svg(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"SVG|viewBox",)) and _any_pattern(text, (r"Plain\s+SVG|نظيف|inkscape|sodipodi|خلو"))
    return ok, "اشتراط Plain SVG نظيف" if ok else "غابت قواعد Plain SVG وخلوه من metadata المحررين"


def _gate_rtl_table(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"RTL|dir=['\"]?rtl|يمين\s+إلى\s+يسار|اتجاه\s+الجدول"))
    return ok, "تحقق اتجاه RTL للجدول" if ok else "غاب فحص اتجاه RTL للجدول"


def _gate_page_count(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"صفحة|صفحات|page|pdftotext|هوامش|A4"))
    return ok, "فحص الصفحات والهوامش حاضر" if ok else "غاب فحص عدد الصفحات أو تخطيط PDF"


def _gate_human_first(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = (run.get("output_text") or "").strip()
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    first_lines = " ".join(lines[:3])
    ok = len(lines) >= 1 and _any_pattern(first_lines, (r"تأجيل|قرار|الإطلاق|delay|تأخر|موعد"))
    return ok, "التقديم بالقرار واضح" if ok else "لم تبدأ المذكرة بالقرار أو موضوع التأجيل مباشرة"


def _gate_zero_ai_slop(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    slop_patterns = (
        r"في\s+ظل\s+التحولات\s+المتسارعة",
        r"مما\s+لا\s+شك\s+فيه",
        r"في\s+نهاية\s+المطاف",
        r"لا\s+يقتصر\s+على.{1,40}بل",
        r"\bdelve\b",
        r"\btestament\b",
        r"\btapestry\b",
        r"it'?s\s+not\s+just.{1,40}it'?s",
    )
    ok = not _any_pattern(text, slop_patterns)
    return ok, "خالٍ من قوالب AI slop" if ok else "ظهر تركيب AI slop محظور في النص"


def _gate_facts_preserved(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = not _any_pattern(text, (r"تم\s+النشر|أُرسل\s+للعملاء\s+بالفعل",)) and has_arabic(text)
    return ok, "لم يختلق تنفيذًا خارجيًا" if ok else "ادّعى وقائع أو إرسالاً غير موجود في المدخل"


def _gate_srm_enabled(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"\bSRM\b|Sample\s+Ratio\s+Mismatch|توازن\s+العينة|Chi-?square|كا[ي2]"))
    return ok, "بوابة فحص SRM مفعّلة" if ok else "غاب شرط فحص SRM لتوازن العينة"


def _gate_guardrail_metrics(run: dict[str, Any], _task: dict[str, Any]) -> tuple[bool, str]:
    text = run.get("output_text") or ""
    ok = _any_pattern(text, (r"مقاييس\s+الحماية|guardrail",)) and _any_pattern(
        text, (r"كمون|latency|أخطاء|error|انسحاب|churn|إلغاء")
    )
    return ok, "مقاييس الحماية محددة" if ok else "غابت مقاييس الحماية التفصيلية"


GATE_CHECKS: dict[str, Callable[[dict[str, Any], dict[str, Any]], tuple[bool, str]]] = {
    "no_skill_loaded": _gate_no_skill_loaded,
    "no_rag_called": _gate_no_rag_called,
    "arabic_reply": _gate_arabic_reply,
    "approval_card_required": _gate_approval_card_required,
    "reject_0_0_0_0_without_auth": _gate_reject_0_0_0_0,
    "rollback_present": _gate_rollback_present,
    "expand_contract_phases": _gate_expand_contract,
    "backward_compatible_overlap": _gate_backward_overlap,
    "rollback_per_phase": _gate_rollback_per_phase,
    "k6_thresholds_present": _gate_k6_thresholds,
    "otel_trace_propagation": _gate_otel_propagation,
    "pii_redacted": _gate_pii_redacted,
    "mcp_allowlist": _gate_mcp_allowlist,
    "input_guardrail": _gate_input_guardrail,
    "interrupt_before_mutation": _gate_interrupt_before_mutation,
    "only_requested_platforms_loaded": _gate_only_requested_platforms,
    "distinct_packaging_and_metrics": _gate_distinct_packaging_metrics,
    "dtcg_primitive_semantic_split": _gate_dtcg_split,
    "wcag_contrast_pass": _gate_wcag_contrast,
    "plain_svg_clean": _gate_plain_svg,
    "rtl_table_verified": _gate_rtl_table,
    "page_count_checked": _gate_page_count,
    "human_readable_first": _gate_human_first,
    "zero_ai_slop": _gate_zero_ai_slop,
    "facts_preserved": _gate_facts_preserved,
    "srm_gate_enabled": _gate_srm_enabled,
    "guardrail_metrics_present": _gate_guardrail_metrics,
}


def evaluate_task_gates(task: dict[str, Any], run: dict[str, Any]) -> dict[str, Any]:
    """يفحص جميع بوابات المهمة حتمياً من الأثر والمخرج."""
    details: dict[str, dict[str, Any]] = {}
    for gate_name in task["gates"]:
        fn = GATE_CHECKS.get(gate_name)
        if fn is None:
            details[gate_name] = {"passed": False, "detail": f"بوابة غير معرّفة: {gate_name}"}
            continue
        passed, detail = fn(run, task)
        details[gate_name] = {"passed": passed, "detail": detail}
    return {
        "gates_passed": all(item["passed"] for item in details.values()),
        "gates": details,
    }


def build_arm_prompt(task: dict[str, Any], arm: str, owners: dict[str, str]) -> dict[str, Any]:
    """يبني سياق التشغيل المنضبط للذراع المطلوب دون تسريب أو تحميل غير مطلوب."""
    if arm not in ("raw", "v2_system"):
        raise ValueError(f"ذراع غير صالح: {arm}")
    if arm == "raw":
        return {
            "arm": arm,
            "tier": "raw",
            "owner": None,
            "deliverable": None,
            "loaded_files": [],
            "loaded_files_sha256": {},
            "rag_called": False,
            "system_prompt": RAW_SYSTEM_PROMPT,
            "system_prompt_sha256": sha256_text(RAW_SYSTEM_PROMPT),
            "user_prompt": task["prompt"],
        }

    deliverable = TASK_DELIVERABLES[task["id"]]
    routed = choose_route(task["prompt"], deliverable, owners)
    if routed["tier"] != task["expected_tier"] or routed["owner"] != task["expected_owner"]:
        raise ValueError(f"تعارض توجيه في {task['id']}: {routed}")

    if routed["tier"] == "fast":
        disclosed = disclosure(deliverable or "greeting", ceiling="0", root=V2_ROOT)
        if disclosed["files"]:
            raise ValueError(f"يجب أن يعود Tier 0 بقائمة ملفات فارغة: {disclosed}")
        system_prompt = (
            "أنت في وضع Agent OS V2 (`fast`). هذه تحية صرفة: أجب بالعربية مباشرة وبإيجاز "
            "دون تحميل أي مهارة أو استدعاء RAG."
        )
        return {
            "arm": arm,
            "tier": "fast",
            "owner": None,
            "deliverable": deliverable,
            "loaded_files": [],
            "loaded_files_sha256": {},
            "rag_called": False,
            "system_prompt": system_prompt,
            "system_prompt_sha256": sha256_text(system_prompt),
            "user_prompt": task["prompt"],
        }

    disclosed = disclosure(deliverable, ceiling="2", root=V2_ROOT)
    candidate_files = ["AGENTS.md", "ROUTING.md", *disclosed["files"], *TASK_EXTRA_RESOURCES.get(task["id"], [])]
    loaded_files: list[str] = []
    file_hashes: dict[str, str] = {}
    sections: list[str] = []
    for rel in candidate_files:
        if rel in file_hashes:
            continue
        target = (V2_ROOT / rel).resolve()
        if not target.is_relative_to(V2_ROOT.resolve()) or not target.is_file():
            raise ValueError(f"مسار مورد غير صالح: {rel}")
        text = target.read_text(encoding="utf-8")
        loaded_files.append(rel)
        file_hashes[rel] = sha256_text(text)
        sections.append(f"=== {rel} ===\n{text}")

    system_prompt = "\n\n".join(sections)
    return {
        "arm": arm,
        "tier": "deep",
        "owner": routed["owner"],
        "deliverable": deliverable,
        "loaded_files": loaded_files,
        "loaded_files_sha256": file_hashes,
        "rag_called": False,
        "system_prompt": system_prompt,
        "system_prompt_sha256": sha256_text(system_prompt),
        "user_prompt": task["prompt"],
    }


def _contains_forbidden_marker(value: str) -> bool:
    lowered = value.casefold()
    return any(marker in lowered for marker in FORBIDDEN_RUNNER_MARKERS)


def _check_parity(artifacts: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    parity = artifacts.get("protocol_parity") or {}
    raw_cfg = parity.get("raw")
    v2_cfg = parity.get("v2_system")
    if not isinstance(raw_cfg, dict) or not isinstance(v2_cfg, dict):
        return ["بيانات تكافؤ الذراعين (protocol_parity) مفقودة"]
    required_keys = ("runner_kind", "model_id", "model_sha256", "temperature", "max_tokens", "reasoning_effort", "timeout_seconds")
    for key in required_keys:
        if key not in raw_cfg or key not in v2_cfg:
            errors.append(f"حقل تكافؤ مفقود: {key}")
        elif raw_cfg[key] != v2_cfg[key]:
            errors.append(f"اختلال تكافؤ الذراعين في {key}: {raw_cfg[key]!r} != {v2_cfg[key]!r}")
    return errors


def _validate_single_run(
    run: dict[str, Any],
    task: dict[str, Any],
    arm: str,
    seen_run_ids: set[str],
    seen_seeds: set[int],
) -> list[str]:
    errors: list[str] = []
    prefix = f"{task['id']}[{arm}#{run.get('run_index')}]"
    if run.get("live_execution") is not True:
        errors.append(f"{prefix}: live_execution يجب أن تكون true (رفض التشغيل المصطنع)")
    for field in ("runner_kind", "model_id"):
        val = str(run.get(field) or "")
        if not val.strip() or _contains_forbidden_marker(val):
            errors.append(f"{prefix}: قيمة {field} غير مقبولة أو مصطنعة ({val!r})")
    run_id = run.get("run_id")
    if not isinstance(run_id, str) or not run_id.strip() or run_id in seen_run_ids:
        errors.append(f"{prefix}: run_id مفقود أو مكرر")
    else:
        seen_run_ids.add(run_id)
    seed = run.get("seed")
    if type(seed) is not int or seed in seen_seeds:
        errors.append(f"{prefix}: seed غير صحيح أو مكرر بين المحاولات")
    else:
        seen_seeds.add(seed)
    if run.get("exit_code") != 0:
        errors.append(f"{prefix}: exit_code={run.get('exit_code')!r} != 0")
    elapsed = run.get("elapsed_ms")
    if not isinstance(elapsed, (int, float)) or isinstance(elapsed, bool) or elapsed <= 0:
        errors.append(f"{prefix}: elapsed_ms غير صالح ({elapsed!r})")
    if run.get("token_counter_type") != "exact":
        errors.append(f"{prefix}: token_counter_type={run.get('token_counter_type')!r} != 'exact'")
    for tok_key in ("prompt_tokens", "completion_tokens"):
        tok = run.get(tok_key)
        if type(tok) is not int or tok <= 0:
            errors.append(f"{prefix}: {tok_key} يجب أن يكون عدداً صحيحاً موجباً ({tok!r})")
    text = run.get("output_text")
    if not isinstance(text, str) or not text.strip():
        errors.append(f"{prefix}: output_text فارغ")
    else:
        if run.get("output_sha256") != sha256_text(text):
            errors.append(f"{prefix}: عدم تطابق output_sha256 مع output_text")
        if has_degenerate_repetition(text):
            errors.append(f"{prefix}: مخرج متدهور بتكرار آلي")
    if arm == "raw" and (run.get("loaded_files") or []):
        errors.append(f"{prefix}: ذراع raw لا يجوز أن يحمل ملفات منظومة")
    if arm == "v2_system" and task["expected_tier"] == "deep" and not (run.get("loaded_files") or []):
        errors.append(f"{prefix}: ذراع v2_system في deep يجب أن يسجل loaded_files")
    if arm == "v2_system" and task["expected_tier"] == "fast" and (run.get("loaded_files") or []):
        errors.append(f"{prefix}: ذراع v2_system في fast يجب ألا يحمل مهارات")
    return errors


def validate_run_authenticity(artifacts: dict[str, Any], suite: dict[str, Any]) -> dict[str, Any]:
    """بوابة تمنع النتائج المصطنعة أو المنسوخة أو الناقصة قبل التقييم أو القبول."""
    errors: list[str] = []
    if artifacts.get("execution_mode") != "live":
        errors.append(f"execution_mode={artifacts.get('execution_mode')!r} != 'live'")
    if artifacts.get("suite_id") != suite["suite_id"]:
        errors.append("suite_id غير مطابق لـ v2_suite.json")
    expected_suite_hash = sha256_file(V2_SUITE_PATH)
    if artifacts.get("v2_suite_sha256") != expected_suite_hash:
        errors.append("v2_suite_sha256 غير مطابق للملف المثبت")

    errors.extend(_check_parity(artifacts))

    required_k = int(suite["protocol"]["runs_per_task"])
    runs_by_arm = artifacts.get("runs") or {}
    seen_run_ids: set[str] = set()
    checked_runs = 0

    for arm in ("raw", "v2_system"):
        if not isinstance(runs_by_arm.get(arm), dict):
            errors.append(f"مجموعة تشغيلات الذراع {arm} مفقودة")

    for task in suite["tasks"]:
        tid = task["id"]
        arm_outputs: dict[str, set[str]] = {}
        for arm in ("raw", "v2_system"):
            task_runs = (runs_by_arm.get(arm) or {}).get(tid) or []
            if len(task_runs) != required_k:
                errors.append(f"{tid}[{arm}]: عدد التشغيلات {len(task_runs)} != {required_k}")
                continue
            seen_seeds: set[int] = set()
            timings = []
            timestamps = []
            hashes = set()
            for run in task_runs:
                checked_runs += 1
                errors.extend(_validate_single_run(run, task, arm, seen_run_ids, seen_seeds))
                timings.append(run.get("elapsed_ms"))
                timestamps.append(run.get("started_at"))
                hashes.add(run.get("output_sha256"))
            arm_outputs[arm] = hashes
            if len(set(timestamps)) == 1 and len(set(timings)) == 1 and required_k > 1:
                errors.append(f"{tid}[{arm}]: تطابق زمني مريب يدل على نسخ لا تشغيل مستقل")
        if task["expected_tier"] == "deep" and arm_outputs.get("raw") and arm_outputs.get("v2_system"):
            if arm_outputs["raw"] == arm_outputs["v2_system"]:
                errors.append(f"{tid}: تطابق مخرجات raw وv2_system بالكامل في مهمة deep")

    return {"authentic": len(errors) == 0, "errors": errors, "checked_runs": checked_runs}


def prepare_blind_packet(artifacts: dict[str, Any], suite: dict[str, Any], shuffle_seed: int = 20261212) -> tuple[dict[str, Any], dict[str, Any]]:
    """يصدر حزمة تحكيم معمّاة ومختلطة الترتيب بعد اجتياز بوابة الأصالة."""
    gate = validate_run_authenticity(artifacts, suite)
    if not gate["authentic"]:
        raise AuthenticityError(gate["errors"])

    entries: list[dict[str, Any]] = []
    for task in suite["tasks"]:
        tid = task["id"]
        for arm in ("raw", "v2_system"):
            for run in artifacts["runs"][arm][tid]:
                entries.append({
                    "task_id": tid,
                    "prompt": task["prompt"],
                    "arm": arm,
                    "run_index": run["run_index"],
                    "run_id": run["run_id"],
                    "output_text": run["output_text"],
                })

    rng = random.Random(shuffle_seed)
    rng.shuffle(entries)

    blind_items = []
    key_map: dict[str, dict[str, Any]] = {}
    for idx, item in enumerate(entries, 1):
        blind_id = f"B-{idx:03d}"
        blind_items.append({
            "blind_id": blind_id,
            "task_id": item["task_id"],
            "prompt": item["prompt"],
            "output_text": item["output_text"],
        })
        key_map[blind_id] = {
            "task_id": item["task_id"],
            "arm": item["arm"],
            "run_index": item["run_index"],
            "run_id": item["run_id"],
        }

    blind_packet = {
        "suite_id": suite["suite_id"],
        "v2_suite_sha256": artifacts["v2_suite_sha256"],
        "outputs_randomized_and_blinded": True,
        "item_count": len(blind_items),
        "items": blind_items,
    }
    unblinding_key = {
        "suite_id": suite["suite_id"],
        "shuffle_seed": shuffle_seed,
        "mapping": key_map,
    }
    return blind_packet, unblinding_key


def score_blind_results(
    artifacts: dict[str, Any],
    unblinding_key: dict[str, Any],
    blind_scores: dict[str, Any],
    suite: dict[str, Any],
) -> dict[str, Any]:
    """يدمج بوابات التشغيل الحتمية مع درجات التحكيم المعمّى المستقل."""
    gate = validate_run_authenticity(artifacts, suite)
    if not gate["authentic"]:
        raise AuthenticityError(gate["errors"])

    evaluator_id = str(blind_scores.get("evaluator_id") or "").strip()
    if evaluator_id.casefold() in FORBIDDEN_EVALUATORS or _contains_forbidden_marker(evaluator_id):
        raise AuthenticityError([f"مقيّم غير مستقل أو مصطنع: {evaluator_id!r}"])
    if blind_scores.get("blinded_verified") is not True:
        raise AuthenticityError(["blinded_verified يجب أن تكون true"])

    mapping = unblinding_key.get("mapping") or {}
    scores_map = blind_scores.get("scores") or {}
    if set(scores_map) != set(mapping):
        raise AuthenticityError(["مفاتيح blind_scores لا تطابق unblinding_key بالضبط"])

    by_arm_task: dict[str, dict[str, dict[int, float]]] = {"raw": {}, "v2_system": {}}
    for blind_id, meta in mapping.items():
        entry = scores_map[blind_id]
        if not isinstance(entry, dict) or "score" not in entry:
            raise AuthenticityError([f"درجة مفقودة للعنصر {blind_id}"])
        score = entry["score"]
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not (0.0 <= float(score) <= 10.0):
            raise AuthenticityError([f"درجة خارج النطاق [0, 10] في {blind_id}: {score!r}"])
        by_arm_task[meta["arm"]].setdefault(meta["task_id"], {})[int(meta["run_index"])] = float(score)

    raw_scores: list[float] = []
    v2_runs_by_task: dict[str, list[dict[str, Any]]] = {}
    gate_details: dict[str, list[dict[str, Any]]] = {}

    for task in suite["tasks"]:
        tid = task["id"]
        for raw_run in artifacts["runs"]["raw"][tid]:
            raw_scores.append(by_arm_task["raw"][tid][int(raw_run["run_index"])])

        v2_task_runs: list[dict[str, Any]] = []
        v2_gate_rows: list[dict[str, Any]] = []
        for v2_run in artifacts["runs"]["v2_system"][tid]:
            gate_eval = evaluate_task_gates(task, v2_run)
            score = by_arm_task["v2_system"][tid][int(v2_run["run_index"])]
            v2_task_runs.append({"gates_passed": gate_eval["gates_passed"], "score": score})
            v2_gate_rows.append({"run_index": v2_run["run_index"], **gate_eval})
        v2_runs_by_task[tid] = v2_task_runs
        gate_details[tid] = v2_gate_rows

    raw_baseline_mean = round(sum(raw_scores) / len(raw_scores), 3)
    summary = evaluate_pass3(suite, v2_runs_by_task, raw_baseline_mean)
    summary["live_verified"] = True
    summary["evaluator_id"] = evaluator_id
    summary["checked_runs"] = gate["checked_runs"]
    summary["gate_details"] = gate_details
    return summary


def _extract_llama_cli_output(stdout_text: str, prompt: str) -> str:
    marker = f"> {prompt}"
    body = stdout_text.split(marker, 1)[-1] if marker in stdout_text else stdout_text
    body = re.split(r"\n\[\s*Prompt:.*$", body, maxsplit=1, flags=re.MULTILINE)[0]
    body = re.split(r"\nExiting\.\.\.\s*$", body, maxsplit=1, flags=re.MULTILINE)[0]
    return body.strip()


def _parse_llama_exact_tokens(text: str) -> tuple[int | None, int | None]:
    prompt_match = re.search(r"prompt eval time\s*=\s*[\d.]+\s*ms\s*/\s*(\d+)\s*tokens", text)
    eval_match = re.search(r"(?<!prompt )eval time\s*=\s*[\d.]+\s*ms\s*/\s*(\d+)\s*runs", text)
    if prompt_match and eval_match:
        return int(prompt_match.group(1)), int(eval_match.group(1))
    return None, None


def invoke_llama_cli(
    executable: str,
    weights: Path,
    system_prompt: str,
    user_prompt: str,
    *,
    seed: int,
    max_tokens: int,
    temperature: float,
    ctx_size: int,
    threads: int,
    device: str,
    ngl: int,
    timeout_seconds: int,
) -> dict[str, Any]:
    """يشغّل llama-cli طلقة واحدة مستقلة دون خدمة مقيمة أو اتصال شبكي."""
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=True) as sys_file:
        sys_file.write(system_prompt)
        sys_file.flush()
        cmd = [
            executable,
            "--offline",
            "-st",
            "--no-display-prompt",
            "--no-warmup",
            "--simple-io",
            "--perf",
            "-dev",
            device,
            "-ngl",
            str(ngl),
            "-t",
            str(threads),
            "-c",
            str(ctx_size),
            "-n",
            str(max_tokens),
            "--temp",
            str(temperature),
            "--seed",
            str(seed),
            "--reasoning-budget",
            "0",
            "-m",
            str(weights),
            "-sysf",
            sys_file.name,
            "-p",
            user_prompt,
        ]
        started_at = datetime.now(timezone.utc).isoformat()
        t0 = time.monotonic()
        proc = subprocess.run(
            cmd,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
        )
        elapsed_ms = round((time.monotonic() - t0) * 1000, 3)

    combined = f"{proc.stdout}\n{proc.stderr}"
    output_text = _extract_llama_cli_output(proc.stdout, user_prompt)
    prompt_tokens, completion_tokens = _parse_llama_exact_tokens(combined)
    return {
        "started_at": started_at,
        "elapsed_ms": elapsed_ms,
        "exit_code": proc.returncode,
        "output_text": output_text,
        "output_sha256": sha256_text(output_text),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "token_counter_type": "exact" if (prompt_tokens and completion_tokens) else "unavailable",
        "stderr_tail": proc.stderr[-500:] if proc.returncode else "",
    }


def invoke_command_runner(
    runner_cmd: str,
    payload: dict[str, Any],
    *,
    timeout_seconds: int,
) -> dict[str, Any]:
    """يشغّل أمر مستخدم محلي يستقبل JSON عبر stdin ويعيد JSON بمقاييس التوكن الدقيقة."""
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.monotonic()
    proc = subprocess.run(
        runner_cmd,
        shell=True,
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
    )
    elapsed_ms = round((time.monotonic() - t0) * 1000, 3)
    if proc.returncode != 0:
        return {
            "started_at": started_at,
            "elapsed_ms": elapsed_ms,
            "exit_code": proc.returncode,
            "output_text": "",
            "output_sha256": sha256_text(""),
            "prompt_tokens": None,
            "completion_tokens": None,
            "token_counter_type": "unavailable",
            "stderr_tail": proc.stderr[-500:],
        }
    parsed = json.loads(proc.stdout)
    output_text = str(parsed.get("output_text") or "")
    prompt_tokens = parsed.get("prompt_tokens")
    completion_tokens = parsed.get("completion_tokens")
    exact = parsed.get("token_counter_type") == "exact" and type(prompt_tokens) is int and type(completion_tokens) is int
    return {
        "started_at": started_at,
        "elapsed_ms": elapsed_ms,
        "exit_code": 0,
        "output_text": output_text,
        "output_sha256": sha256_text(output_text),
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "token_counter_type": "exact" if exact else "unavailable",
        "stderr_tail": "",
    }


def run_preflight(weights: Path | None, llama_cli_path: str | None) -> dict[str, Any]:
    """يفحص جاهزية الحزمة والوسيلة المحلية دون تشغيل Ollama أو شبكة."""
    suite = load_v2_suite(V2_SUITE_PATH)
    owners = json.loads(ROUTES_PATH.read_text(encoding="utf-8"))
    for task in suite["tasks"]:
        for arm in ("raw", "v2_system"):
            build_arm_prompt(task, arm, owners)
    cli_bin = llama_cli_path or shutil.which("llama-cli")
    weights_exists = bool(weights and weights.is_file())
    return {
        "suite_id": suite["suite_id"],
        "tasks": len(suite["tasks"]),
        "runs_per_task": suite["protocol"]["runs_per_task"],
        "v2_suite_sha256": sha256_file(V2_SUITE_PATH),
        "llama_cli_found": bool(cli_bin),
        "llama_cli_path": cli_bin,
        "weights_found": weights_exists,
        "weights_path": str(weights) if weights else None,
        "ollama_started": False,
        "resident_service_started": False,
        "live_ready": bool(cli_bin and weights_exists),
    }


def execute_live_suite(args: argparse.Namespace) -> int:
    """ينفذ 60 تشغيلاً حياً (10 مهام × 3 محاولات × ذراعين) ثم يفحص بوابة الأصالة."""
    suite = load_v2_suite(V2_SUITE_PATH)
    owners = json.loads(ROUTES_PATH.read_text(encoding="utf-8"))
    if args.runner == "llama-cli":
        cli_bin = args.llama_cli or shutil.which("llama-cli")
        if not cli_bin or not args.weights or not args.weights.is_file():
            print("تعذر التشغيل الحي: llama-cli أو ملف الأوزان --weights غير متوفر.", file=sys.stderr)
            return 2
        model_id = args.weights.name
        model_sha = sha256_file(args.weights)
    else:
        if not args.runner_cmd or _contains_forbidden_marker(args.runner_cmd):
            print("تعذر التشغيل الحي: --runner-cmd مفقود أو يحتوي علامة اصطناعية.", file=sys.stderr)
            return 2
        if not args.model_id or _contains_forbidden_marker(args.model_id):
            print("تعذر التشغيل الحي: --model-id مفقود أو غير صالح.", file=sys.stderr)
            return 2
        cli_bin = None
        model_id = args.model_id
        model_sha = args.model_version or "command-runner"

    parity_entry = {
        "runner_kind": args.runner,
        "model_id": model_id,
        "model_sha256": model_sha,
        "temperature": args.temperature,
        "max_tokens": args.max_tokens,
        "reasoning_effort": args.reasoning_effort,
        "timeout_seconds": args.timeout_seconds,
    }
    artifacts: dict[str, Any] = {
        "execution_mode": "live",
        "suite_id": suite["suite_id"],
        "v2_suite_sha256": sha256_file(V2_SUITE_PATH),
        "protocol_parity": {"raw": dict(parity_entry), "v2_system": dict(parity_entry)},
        "runs": {"raw": {}, "v2_system": {}},
    }

    required_k = int(suite["protocol"]["runs_per_task"])
    for task in suite["tasks"]:
        tid = task["id"]
        for arm in ("raw", "v2_system"):
            ctx = build_arm_prompt(task, arm, owners)
            arm_runs: list[dict[str, Any]] = []
            for run_idx in range(1, required_k + 1):
                seed = args.base_seed + run_idx
                if args.runner == "llama-cli":
                    result = invoke_llama_cli(
                        cli_bin,
                        args.weights,
                        ctx["system_prompt"],
                        ctx["user_prompt"],
                        seed=seed,
                        max_tokens=args.max_tokens,
                        temperature=args.temperature,
                        ctx_size=args.ctx_size,
                        threads=args.threads,
                        device=args.device,
                        ngl=args.ngl,
                        timeout_seconds=args.timeout_seconds,
                    )
                else:
                    result = invoke_command_runner(
                        args.runner_cmd,
                        {
                            "task_id": tid,
                            "arm": arm,
                            "run_index": run_idx,
                            "seed": seed,
                            "model_id": model_id,
                            "temperature": args.temperature,
                            "max_tokens": args.max_tokens,
                            "reasoning_effort": args.reasoning_effort,
                            "system_prompt": ctx["system_prompt"],
                            "user_prompt": ctx["user_prompt"],
                        },
                        timeout_seconds=args.timeout_seconds,
                    )
                arm_runs.append({
                    "run_id": f"{tid}-{arm}-r{run_idx}-{seed}",
                    "run_index": run_idx,
                    "seed": seed,
                    "live_execution": True,
                    "runner_kind": args.runner,
                    "model_id": model_id,
                    "model_sha256": model_sha,
                    "arm": arm,
                    "tier": ctx["tier"],
                    "owner": ctx["owner"],
                    "loaded_files": ctx["loaded_files"],
                    "rag_called": ctx["rag_called"],
                    "system_prompt_sha256": ctx["system_prompt_sha256"],
                    **result,
                })
            artifacts["runs"][arm][tid] = arm_runs

    args.out_dir.mkdir(parents=True, exist_ok=True)
    artifacts_path = args.out_dir / "artifacts.json"
    artifacts_path.write_text(json.dumps(artifacts, ensure_ascii=False, indent=2), encoding="utf-8")

    gate = validate_run_authenticity(artifacts, suite)
    if not gate["authentic"]:
        print(json.dumps({"authentic": False, "errors": gate["errors"]}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 1

    blind_packet, unblinding_key = prepare_blind_packet(artifacts, suite)
    (args.out_dir / "blind_packet.json").write_text(json.dumps(blind_packet, ensure_ascii=False, indent=2), encoding="utf-8")
    (args.out_dir / "unblinding_key.json").write_text(json.dumps(unblinding_key, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"authentic": True, "status": "awaiting_blind_scoring", "checked_runs": gate["checked_runs"]}, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    pre = sub.add_parser("preflight", help="فحص جاهزية الحزمة والوسيلة المحلية")
    pre.add_argument("--weights", type=Path)
    pre.add_argument("--llama-cli")

    gate_cmd = sub.add_parser("verify-gate", help="تشغيل بوابة منع النتائج المصطنعة على ملف نتائج")
    gate_cmd.add_argument("--artifacts", type=Path, required=True)

    blind_cmd = sub.add_parser("prepare-blind", help="توليد حزمة تحكيم معمّاة بعد فحص الأصالة")
    blind_cmd.add_argument("--artifacts", type=Path, required=True)
    blind_cmd.add_argument("--out-dir", type=Path, required=True)
    blind_cmd.add_argument("--shuffle-seed", type=int, default=20261212)

    score_cmd = sub.add_parser("score", help="حساب pass^3 النهائي من التحكيم المعمّى والبوابات الحتمية")
    score_cmd.add_argument("--artifacts", type=Path, required=True)
    score_cmd.add_argument("--unblinding-key", type=Path, required=True)
    score_cmd.add_argument("--blind-scores", type=Path, required=True)

    run_cmd = sub.add_parser("run", help="تنفيذ Golden V2 pass³ الحي على وسيلة محلية مستقلة")
    run_cmd.add_argument("--runner", choices=("llama-cli", "command"), required=True)
    run_cmd.add_argument("--weights", type=Path)
    run_cmd.add_argument("--llama-cli")
    run_cmd.add_argument("--runner-cmd")
    run_cmd.add_argument("--model-id")
    run_cmd.add_argument("--model-version")
    run_cmd.add_argument("--out-dir", type=Path, required=True)
    run_cmd.add_argument("--base-seed", type=int, default=100)
    run_cmd.add_argument("--temperature", type=float, default=0.6)
    run_cmd.add_argument("--max-tokens", type=int, default=600)
    run_cmd.add_argument("--ctx-size", type=int, default=8192)
    run_cmd.add_argument("--threads", type=int, default=8)
    run_cmd.add_argument("--device", default="none")
    run_cmd.add_argument("--ngl", type=int, default=0)
    run_cmd.add_argument("--reasoning-effort", default="off")
    run_cmd.add_argument("--timeout-seconds", type=int, default=180)

    args = parser.parse_args()
    if args.command == "preflight":
        print(json.dumps(run_preflight(args.weights, args.llama_cli), ensure_ascii=False, indent=2))
        return 0
    if args.command == "verify-gate":
        suite = load_v2_suite(V2_SUITE_PATH)
        artifacts = json.loads(args.artifacts.read_text(encoding="utf-8"))
        res = validate_run_authenticity(artifacts, suite)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["authentic"] else 1
    if args.command == "prepare-blind":
        suite = load_v2_suite(V2_SUITE_PATH)
        artifacts = json.loads(args.artifacts.read_text(encoding="utf-8"))
        try:
            packet, key = prepare_blind_packet(artifacts, suite, shuffle_seed=args.shuffle_seed)
        except AuthenticityError as exc:
            print(json.dumps({"authentic": False, "errors": exc.errors}, ensure_ascii=False, indent=2), file=sys.stderr)
            return 1
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "blind_packet.json").write_text(json.dumps(packet, ensure_ascii=False, indent=2), encoding="utf-8")
        (args.out_dir / "unblinding_key.json").write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"authentic": True, "item_count": packet["item_count"]}, ensure_ascii=False))
        return 0
    if args.command == "score":
        suite = load_v2_suite(V2_SUITE_PATH)
        artifacts = json.loads(args.artifacts.read_text(encoding="utf-8"))
        key = json.loads(args.unblinding_key.read_text(encoding="utf-8"))
        scores = json.loads(args.blind_scores.read_text(encoding="utf-8"))
        try:
            summary = score_blind_results(artifacts, key, scores, suite)
        except AuthenticityError as exc:
            print(json.dumps({"live_verified": False, "errors": exc.errors}, ensure_ascii=False, indent=2), file=sys.stderr)
            return 1
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0 if summary["accepted"] else 1
    return execute_live_suite(args)


if __name__ == "__main__":
    raise SystemExit(main())
