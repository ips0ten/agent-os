"""فاحص محلي لتقرير الأداء والرصد وعتبات k6 وتنقية PII."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def validate_perf_report(report: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not report.get("target"):
        errors.append("غاب target")
    if not report.get("k6_thresholds"):
        errors.append("يجب تحديد thresholds في k6 لا الاكتفاء بـ check()")
    if not report.get("otel_trace_id_propagation"):
        errors.append("غاب ربط trace_id عبر الحدود")
    if not report.get("pii_redacted"):
        errors.append("يجب تأكيد تنقية PII قبل التتبع")
    metrics = report.get("metrics") or {}
    if "p95_ms" not in metrics or not isinstance(metrics["p95_ms"], (int, float)):
        errors.append("غاب قياس p95_ms الرقمي")
    return (len(errors) == 0, errors)


if __name__ == "__main__":
    sample = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ok, errs = validate_perf_report(sample)
    if not ok:
        print("FAIL:", "; ".join(errs), file=sys.stderr)
        raise SystemExit(1)
    print(f"PASS perf={sample['target']} p95_ms={sample['metrics']['p95_ms']}")
