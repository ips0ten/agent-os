"""فاحص محلي لخلو المسودة التنفيذية من قوالب AI slop وحفظ الحقائق."""

from __future__ import annotations

import re

BANNED_SLOP_PATTERNS = (
    re.compile(r"في\s+ظل\s+التحولات\s+الرقمية\s+المتسارعة"),
    re.compile(r"لا\s+يقتصر\s+(?:الأمر\s+)?على\s+.+?\s+بل\s+يتعداه"),
    re.compile(r"ركيزة\s+(?:أساسية|استراتيجية)"),
    re.compile(r"(?i)\b(?:delve|testament|tapestry)\b"),
    re.compile(r"(?i)\bit'?s\s+not\s+just\s+.+?,\s*it'?s\b"),
)


def validate_human_draft(text: str, required_facts: list[str]) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not text.strip():
        errors.append("النص فارغ")
    for pat in BANNED_SLOP_PATTERNS:
        if pat.search(text):
            errors.append(f"عبارة آلية مرفوضة: {pat.pattern}")
    for fact in required_facts:
        if fact not in text:
            errors.append(f"غابت الحقيقة الثابتة: {fact}")
    return (len(errors) == 0, errors)
