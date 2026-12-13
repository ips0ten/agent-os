"""فاحص محلي لرموز DTCG وتباين الألوان ونظافة SVG."""

from __future__ import annotations


def _srgb_channel(c: int) -> float:
    v = c / 255.0
    return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return 0.2126 * _srgb_channel(r) + 0.7152 * _srgb_channel(g) + 0.0722 * _srgb_channel(b)


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = relative_luminance(fg), relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def validate_brand_system(tokens: dict, pairs: list[tuple[str, str, float]], svg_text: str) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if "primitive" not in tokens or "semantic" not in tokens:
        errors.append("يجب فصل primitive عن semantic")
    for fg, bg, min_ratio in pairs:
        ratio = contrast_ratio(fg, bg)
        if ratio < min_ratio:
            errors.append(f"تباين غير كافٍ {fg}/{bg}: {ratio:.2f} < {min_ratio}")
    if "viewBox=" not in svg_text:
        errors.append("غاب viewBox عن SVG")
    if "inkscape:" in svg_text or "sodipodi:" in svg_text:
        errors.append("يحتوي SVG على وسوم محرر غير نظيفة")
    return (len(errors) == 0, errors)
