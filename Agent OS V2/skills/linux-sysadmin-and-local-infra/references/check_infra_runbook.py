"""فاحص محلي لدليل البنية المحلية وخطة التراجع."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def validate_infra_runbook(runbook: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not runbook.get("service_name"):
        errors.append("غاب service_name")
    if runbook.get("ollama_bind") == "0.0.0.0:11434" and not runbook.get("proxy_auth"):
        errors.append("ممنوع تعريض Ollama على 0.0.0.0:11434 دون وكيل ومصادقة")
    if not runbook.get("healthchecks"):
        errors.append("غابت فحوصات الصحة الطبقية")
    if not runbook.get("rollback_steps"):
        errors.append("غابت خطة التراجع")
    if runbook.get("live_host_change") and not runbook.get("approval_card_ref"):
        errors.append("تغيير المضيف الحي يتطلب approval-card")
    return (len(errors) == 0, errors)


if __name__ == "__main__":
    sample = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ok, errs = validate_infra_runbook(sample)
    if not ok:
        print("FAIL:", "; ".join(errs), file=sys.stderr)
        raise SystemExit(1)
    print(f"PASS runbook={sample['service_name']}")
