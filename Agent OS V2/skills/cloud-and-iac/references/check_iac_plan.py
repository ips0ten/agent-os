"""فاحص حتمي محلي لخطة البنية السحابية وIaC (cloud-infrastructure-plan) دون شبكة."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "sample_plan.json"
ALLOWED_MODES = {"plan-only", "approved-apply"}


def validate_plan(plan: dict) -> list[str]:
    """تحقّق حتمياً من سلامة خطة IaC وأعد قائمة بالأخطاء (فارغة عند القبول)."""
    errors: list[str] = []

    env = plan.get("environment")
    if env not in {"dev", "staging", "prod"}:
        errors.append("بيئة غير صالحة أو مفقودة")

    mode = plan.get("execution_mode")
    if mode not in ALLOWED_MODES:
        errors.append(f"وضع تنفيذ غير مدعوم: {mode}")
    if mode == "approved-apply" and not plan.get("approval_required"):
        errors.append("وضع التنفيذ يتطلب approval_required=true")

    backend = plan.get("state_backend") or {}
    state_key = backend.get("key", "")
    if not state_key:
        errors.append("مفتاح state_backend.key مفقود")
    if not backend.get("locking_enabled"):
        errors.append("قفل الحالة locking_enabled غير مفعّل")
    other_keys = backend.get("other_env_keys") or {}
    for other_env, other_key in other_keys.items():
        if other_env != env and other_key == state_key and state_key:
            errors.append(f"تشارك مفتاح الحالة مع بيئة أخرى: {other_env}")

    enc = plan.get("state_encryption") or {}
    if not enc.get("enabled"):
        errors.append("تشفير الحالة state_encryption.enabled معطّل")
    if not enc.get("key_provider") or not enc.get("method"):
        errors.append("مزود أو طريقة تشفير الحالة مفقودة")
    if not enc.get("fallback_policy"):
        errors.append("سياسة fallback لتدوير مفاتيح التشفير مفقودة")

    providers = plan.get("providers") or []
    if not providers:
        errors.append("قائمة المزودين فارغة")
    for prov in providers:
        vc = str(prov.get("version_constraint", "")).strip()
        if not vc or vc in {"*", ">= 0", ">=0.0.0"}:
            errors.append(f"إصدار مزود غير مثبّت: {prov.get('name')}")

    resources = plan.get("resources") or []
    if not resources:
        errors.append("قائمة الموارد فارغة")
    destructive_or_prod = env == "prod"
    for res in resources:
        addr = res.get("address", "<unknown>")
        action = res.get("action")
        if action not in {"create", "update", "replace", "destroy", "noop"}:
            errors.append(f"إجراء مورد غير معروف {addr}: {action}")
        if res.get("create_before_destroy") and res.get("static_name"):
            errors.append(f"تعارض create_before_destroy مع اسم ثابت في {addr}")
        if res.get("stateful") and action in {"replace", "destroy"}:
            destructive_or_prod = True
            if not plan.get("approval_required"):
                errors.append(f"تغيير مدمر لمورد ذي حالة {addr} بلا بوابة موافقة")
            if res.get("prevent_destroy") and action == "destroy":
                errors.append(f"تعارض destroy مع prevent_destroy في {addr}")
        if res.get("stateful") and not res.get("prevent_destroy") and not plan.get("approval_required"):
            errors.append(f"مورد ذو حالة {addr} يفتقد prevent_destroy أو موافقة")

    if destructive_or_prod and not plan.get("approval_required"):
        errors.append("البيئة الإنتاجية أو التغييرات المدمرة تتطلب approval_required=true")

    for policy in plan.get("iam_policies") or []:
        actions = set(policy.get("actions") or [])
        targets = set(policy.get("resources") or [])
        if "*" in actions and "*" in targets:
            errors.append(f"سياسة IAM مفرطة الصلاحية (* على *) في {policy.get('role')}")

    rollback = plan.get("rollback_plan") or {}
    if not rollback.get("state_snapshot_before_apply"):
        errors.append("خطة التراجع تفتقد لقطة الحالة قبل التطبيق")
    if not rollback.get("restore_steps"):
        errors.append("خطوات التراجع restore_steps مفقودة")

    return errors


def main() -> int:
    plan = json.loads(SAMPLE.read_text(encoding="utf-8"))
    errors = validate_plan(plan)
    if errors:
        print("FAIL:", "; ".join(errors))
        return 1
    print(f"PASS: {plan['plan_id']} ({plan['environment']}, resources={len(plan['resources'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
