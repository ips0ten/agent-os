"""Tool schemas come directly from the portable contract."""

from datetime import datetime
import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

CONTRACT_PATH = Path(__file__).resolve().parents[1] / "contracts" / "query_expert_graph.schema.json"
SCHEMAS = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))["$defs"]
# فهرس SQLite التاريخي لا يدّعي دعم نطاقات LightRAG أو فلاتره الإضافية.
legacy = SCHEMAS['Input']['properties']
legacy['domain_hint']['enum'] = ['graphics.rendering','infra.reliability','design.accessibility']
legacy.pop('rerank',None)
SCHEMAS['Input'].pop('allOf',None)
allowed = {'platform','version','jurisdiction','as_of'}
legacy['filters']['properties'] = {k:v for k,v in legacy['filters']['properties'].items() if k in allowed}
FORMATS = FormatChecker()
DATETIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-9]{2})", re.I)


@FORMATS.checks("date-time", raises=ValueError)
def is_datetime(value):
    if not isinstance(value, str):
        return True
    return bool(DATETIME.fullmatch(value) and datetime.fromisoformat(value.upper()).tzinfo)


INPUT = Draft202012Validator(SCHEMAS["Input"], format_checker=FORMATS)
OUTPUT = Draft202012Validator(SCHEMAS["Output"], format_checker=FORMATS)
