"""فاحص محلي لحزمة تسليم الجلسة المضغوطة وحفظ المعرفات وعزل الأسرار."""

from __future__ import annotations


def validate_session_bundle(bundle: dict, original_len: int) -> tuple[bool, list[str]]:
    errors: list[str] = []
    text = bundle.get("summary_text", "")
    if original_len <= 0 or len(text) / original_len > 0.4:
        errors.append("نسبة الضغط لم تحقق >= 60%")
    for anchor in bundle.get("required_anchors") or []:
        if anchor not in text:
            errors.append(f"فُقد المعرف الحرج: {anchor}")
    if not bundle.get("retrieval_pointers"):
        errors.append("غابت مؤشرات الاسترجاع للسجلات المعزولة")
    if ".env" in (bundle.get("included_files") or []):
        errors.append("ممنوع تضمين ملف الأسرار .env")
    if "unverified" not in bundle or "confirmed" not in bundle:
        errors.append("يجب فصل المؤكد عن UNVERIFIED")
    return (len(errors) == 0, errors)
