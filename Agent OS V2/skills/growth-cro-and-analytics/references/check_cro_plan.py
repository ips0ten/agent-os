"""فاحص محلي لخطة التحويل وتجارب A/B وبوابة SRM ومقاييس الحماية."""

from __future__ import annotations


def validate_cro_plan(plan: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if len(plan.get("funnel_steps") or []) < 2:
        errors.append("يجب تحديد قمع من خطوتين على الأقل")
    if not plan.get("primary_oec"):
        errors.append("غاب المقياس الأساسي الواحد")
    if len(plan.get("guardrail_metrics") or []) < 1:
        errors.append("غابت مقاييس الحماية")
    srm = plan.get("srm_check") or {}
    if not srm.get("enabled"):
        errors.append("غاب فحص SRM")
    if srm.get("detected_mismatch") and plan.get("declare_winner"):
        errors.append("ممنوع إعلان فوز مع وجود عدم تطابق عينة SRM")
    return (len(errors) == 0, errors)
