"""بوابة مقارنة المرحلة B لـ LightRAG (الدقة، Recall@10، التسرب، والزمن)."""

from __future__ import annotations

THRESHOLDS = {
    "min_questions": 150,
    "min_citation_accuracy": 0.95,
    "min_recall_at_10": 0.85,
    "min_domain_accuracy": 0.95,
    "max_general_leakage": 0.02,
    "max_fast_p95_ms": 150.0,
    "max_deep_p95_ms": 300.0,
}


def evaluate_stage_b(metrics: dict) -> dict:
    """يتحقق من جميع شروط المرحلة B دون قبول زيادة الصمت على حساب التغطية."""
    failures: list[str] = []
    if metrics.get("question_count", 0) < THRESHOLDS["min_questions"]:
        failures.append("عدد الأسئلة المحجوبة أقل من 150")
    if metrics.get('citation_accuracy') is None:
        failures.append('لا توجد أحكام على صحة الاقتباسات؛ تطابق المصدر وحده غير كافٍ')
    elif metrics['citation_accuracy'] < THRESHOLDS['min_citation_accuracy']:
        failures.append("دقة الاستشهاد أقل من 95%")
    if metrics.get("recall_at_10", 0.0) < THRESHOLDS["min_recall_at_10"]:
        failures.append("Recall@10 أقل من 85%")
    if metrics.get("domain_accuracy", 0.0) < THRESHOLDS["min_domain_accuracy"]:
        failures.append("دقة المجال أقل من 95%")
    if metrics.get("general_leakage", 1.0) > THRESHOLDS["max_general_leakage"]:
        failures.append("تسرب المعرفة العامة يتجاوز 2%")
    if metrics.get("fast_p95_ms", 9999.0) > THRESHOLDS["max_fast_p95_ms"]:
        failures.append("زمن fast p95 يتجاوز 150 ms")
    if metrics.get("deep_p95_ms", 9999.0) > THRESHOLDS["max_deep_p95_ms"]:
        failures.append("زمن deep p95 يتجاوز 300 ms")
    if metrics.get("coverage_regressed"):
        failures.append("تراجع التغطية الصحيحة أو الاكتمال غير مقبول")
    return {"accepted": len(failures) == 0, "failures": failures}
