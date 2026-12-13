"""فاحص محلي لعقد مواصفة الوكيل وحدود أدوات MCP وبوابات التوقف."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def validate_agent_spec(spec: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if not spec.get("agent_id"):
        errors.append("غاب agent_id")
    if not isinstance(spec.get("output_schema"), dict) or not spec["output_schema"].get("required"):
        errors.append("غابت الحقول الإلزامية في output_schema")
    allowed_tools = set(spec.get("allowed_mcp_tools") or [])
    if not allowed_tools:
        errors.append("قائمة allowed_mcp_tools فارغة")
    for call in spec.get("planned_tool_calls") or []:
        if call.get("tool") not in allowed_tools:
            errors.append(f"أداة غير مصرح بها: {call.get('tool')}")
        if call.get("mutates_state") and not call.get("requires_interrupt"):
            errors.append(f"أداة تعديل حالة بلا بوابة interrupt: {call.get('tool')}")
    if not spec.get("input_guardrail"):
        errors.append("غاب input_guardrail")
    return (len(errors) == 0, errors)


if __name__ == "__main__":
    sample = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    ok, errs = validate_agent_spec(sample)
    if not ok:
        print("FAIL:", "; ".join(errs), file=sys.stderr)
        raise SystemExit(1)
    print(f"PASS agent={sample['agent_id']} tools={len(sample['allowed_mcp_tools'])}")
