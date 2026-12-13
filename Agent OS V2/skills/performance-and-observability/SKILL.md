---
name: performance-and-observability
description: تشخيص أداء بملف قياس وخطة رصد OpenTelemetry وتحليل ما بعد الحادث دون إعلان جاهزية نشر.
---

# performance-and-observability

معرّف المخرج الرئيسي `observability-perf-report`. لا يملك قرار جاهزية النشر (`release-readiness`)، ولا تفسير العطل الوظيفي (`root-cause-report`)، ولا رحلة المتصفح (`browser-journey-evidence`).

1. **توحيد الإشارات (`OpenTelemetry`):** اربط Traces وMetrics وLogs عبر `Context` و`TextMapPropagator`، وثبّت أسماء الـspans والسمات الأساسية قبل جمع القياسات.
2. **فصل الميزانيات عن العتبات (`Lighthouse/LHCI` و`k6`):** في الواجهة افصل `budget.json` عن بوابات الفشل في `lighthouserc.json`؛ وفي اختبار الحمل لا تكتفِ بـ`check()` بل اربط `p(95)` ومعدل الأخطاء داخل `thresholds`.
3. **ربط الإصدار وتنقية PII (`Sentry`):** اربط التتبع بمعرّف الإصدار (`release`) وخرائط المصدر، واضبط `traces_sample_rate` ونقِّ البيانات الشخصية قبل أي إرسال.
4. **تحليل ما بعد الحادث (`Post-mortem`):** وثّق السبب، الجدول الزمني، أرقام قبل/بعد بالوحدات الصريحة، وإجراءات المنع دون تبرير قرار نشر.
5. **التحقق:** شغّل [فاحص تقرير الأداء](references/check_perf_report.py) للتأكد من وجود الوحدات الصريحة وعتبات `thresholds` وتنقية PII.

## أمثلة عربية / English
- **AR:** «شخّص بطء صفحة الدفع واضبط خطة رصد OpenTelemetry وعتبات k6».
- **EN:** “Diagnose checkout latency with a k6 threshold profile, Lighthouse budget, and OpenTelemetry plan.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 02](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-02.md#performance-and-observability) · OpenTelemetry، Lighthouse/LHCI، k6، Sentry | ربط السياق الثلاثي، فرض بوابات `thresholds`/`lighthouserc`، وربط `release` مع تنقية PII | `check()` في k6 وLighthouse CLI وحدهما لا يرجعان رمز خروج فاشل عند تجاوز الميزانية | [اختبارات تقرير الأداء](references/test_perf_report.py) |
