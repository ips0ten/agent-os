"""فاحص حتمي محلي لإثبات عقود API والتكامل (api-integration-evidence) دون شبكة."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample_evidence.json"
ALLOWED_ENVS = {"isolated-mock", "local-sandbox", "ci-ephemeral"}
ALLOWED_MATCH_MODES = {"type-or-regex", "schema-driven"}
MUTATING_METHODS = {"POST", "PUT", "PATCH"}
SECRET_PATTERN = re.compile(r"(?:sk_live_|pk_live_|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._-]{20,})")


def validate_evidence(evidence: dict) -> list[str]:
    """تحقّق حتمياً من سلامة إثبات التكامل وأعد قائمة بالأخطاء (فارغة عند القبول)."""
    errors: list[str] = []

    raw_text = json.dumps(evidence, ensure_ascii=False)
    if SECRET_PATTERN.search(raw_text):
        errors.append("تم رصد نمط سرّ أو رمز حقيقي داخل حزمة الإثبات")

    if not evidence.get("secrets_sanitized"):
        errors.append("حقل secrets_sanitized غير مفعّل")

    env = evidence.get("environment")
    if env not in ALLOWED_ENVS:
        errors.append(f"بيئة اختبار غير معزولة أو غير صالحة: {env}")

    if evidence.get("live_production_target") is not False:
        errors.append("يُحظر استهداف بيئة إنتاجية حية (live_production_target)")

    spec = evidence.get("contract_spec") or {}
    if not str(spec.get("openapi_version", "")).startswith("3."):
        errors.append("إصدار OpenAPI غير صالح أو مفقود")
    if not spec.get("pact_spec_version") or not spec.get("consumer") or not spec.get("provider"):
        errors.append("بيانات عقد Pact (version/consumer/provider) ناقصة")

    interactions = evidence.get("interactions") or []
    if not interactions:
        errors.append("قائمة التفاعلات فارغة")

    has_4xx = False
    has_5xx_or_timeout = False

    for item in interactions:
        iid = item.get("id", "<unknown>")
        if not str(item.get("provider_state", "")).strip():
            errors.append(f"التفاعل {iid} يفتقد provider_state")
        mode = item.get("matching_mode")
        if mode not in ALLOWED_MATCH_MODES:
            errors.append(f"وضع مطابقة غير مرن أو غير معتمد في {iid}: {mode}")
        if item.get("dynamic_fields_exact_match"):
            errors.append(f"مطابقة حرفية هشة للحقول الديناميكية في {iid}")

        req = item.get("request") or {}
        resp = item.get("response") or {}
        method = str(req.get("method", "")).upper()
        status = int(resp.get("status") or 0)

        if 400 <= status < 500:
            has_4xx = True
        if status >= 500 or item.get("timeout_ms"):
            has_5xx_or_timeout = True

        if method in MUTATING_METHODS and item.get("retry_on_timeout"):
            if not item.get("idempotency_key_required") or not item.get("duplicate_replay_safe"):
                errors.append(f"إعادة محاولة {method} في {iid} تفتقد idempotency_key أو أمان التكرار")

    if interactions and not has_4xx:
        errors.append("تغطية حالات الرفض 4xx مفقودة")
    if interactions and not has_5xx_or_timeout:
        errors.append("تغطية حالات الإخفاق 5xx أو المهلة timeout مفقودة")

    pv = evidence.get("provider_verification") or {}
    if not pv.get("verified_locally_or_ci"):
        errors.append("تحقق المزوّد محلياً أو في CI غير مكتمل")
    if not pv.get("stubbed_below_validation"):
        errors.append("يجب أن يكون stub المزوّد بعد طبقة التحقق من جسم الطلب")
    if not pv.get("all_interactions_passed"):
        errors.append("نتيجة تحقق المزوّد لم تجتز جميع التفاعلات")

    gate = evidence.get("can_i_deploy") or {}
    if not gate.get("checked") or not gate.get("compatible"):
        errors.append("بوابة التوافق can_i_deploy غير مفحوصة أو غير متوافقة")

    return errors


def main() -> int:
    evidence = json.loads(SAMPLE.read_text(encoding="utf-8"))
    errors = validate_evidence(evidence)
    if errors:
        print("FAIL:", "; ".join(errors))
        return 1
    print(
        f"PASS: {evidence['evidence_id']} ({evidence['environment']}, "
        f"interactions={len(evidence['interactions'])})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
