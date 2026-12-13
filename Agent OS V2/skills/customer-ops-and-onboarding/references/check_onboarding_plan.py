"""فاحص محلي لخطة التهيئة والدعم ووسم المسودات وحماية PII."""

from __future__ import annotations


def validate_onboarding_plan(plan: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if len(plan.get("onboarding_stages") or []) < 2:
        errors.append("غابت مراحل التهيئة")
    sla = plan.get("sla") or {}
    if not sla.get("business_hours_calendar"):
        errors.append("يجب ربط SLA بتقويم ساعات العمل")
    for msg in plan.get("messages") or []:
        if msg.get("status") != "DRAFT":
            errors.append("يجب وسم جميع الرسائل بـ DRAFT")
        if msg.get("auto_send"):
            errors.append("ممنوع الإرسال التلقائي دون بوابة موافقة")
    if not plan.get("pii_stripped_from_reports"):
        errors.append("يجب تجريد PII من تقارير الرضا")
    return (len(errors) == 0, errors)
