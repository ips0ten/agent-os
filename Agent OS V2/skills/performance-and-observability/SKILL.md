---
name: performance-and-observability
description: تشخيص أداء بملف قياس وخطة رصد OpenTelemetry وتحليل ما بعد الحادث دون إعلان جاهزية نشر.
composition: upstream-first
---

# تشخيص الأداء والرصد

معرّف المخرج الرئيسي `observability-perf-report`. لا يملك قرار جاهزية النشر ([devsecops](../devsecops/SKILL.md))، ولا تفسير العطل الوظيفي ([systematic-debugging](../systematic-debugging/SKILL.md))، ولا رحلة المتصفح ([browser-testing](../browser-testing/SKILL.md)).

## 1. توحيد الإشارات والسياق (`OpenTelemetry`)

1. اربط الإشارات الثلاث (Traces وMetrics وLogs) وفق [نظرة OpenTelemetry العامة](references/upstream/opentelemetry/specification/overview.md) قبل بدء جمع القياسات.
2. وحّد تمرير السياق عبر الحدود باستخدام [ناشرات السياق](references/upstream/opentelemetry/specification/context/api-propagators.md) (`W3C Trace Context`).
3. التزم بعقد تسمية الـspans والسمات الأساسية في [واجهة التتبع](references/upstream/opentelemetry/specification/trace/api.md) و[واجهة المقاييس](references/upstream/opentelemetry/specification/metrics/api.md).
4. نظّم بنية السجلات المربوطة بـ`trace_id` وفق [نموذج بيانات السجلات](references/upstream/opentelemetry/specification/logs/data-model.md).

## 2. ميزانيات الأداء وبوابات الفشل (`Lighthouse CI` و`k6`)

1. للواجهة الأمامية افصل ميزانية الأداء عن بوابات الفشل الآلية وفق [إعدادات Lighthouse CI](references/upstream/lighthouse-ci/docs/configuration.md) و[معمارية LHCI](references/upstream/lighthouse-ci/docs/architecture.md).
2. عند تعثر القياس في بيئة CI راجع [تشخيص مشاكل LHCI](references/upstream/lighthouse-ci/docs/troubleshooting.md) ولا تتجاوز البوابة بصمت.
3. في اختبار الحمل (`k6`) لا تكتفِ بـ`check()` (الذي لا يفشل رمز الخروج وحده)، بل اربط `p(95)` ومعدل الأخطاء داخل `thresholds`.
4. قِس الأرقام قبل وبعد التحسين بالوحدات الصريحة (`ms`، `KB`، `RPS`) تحت حمل متزامن معلوم.

## 3. ربط الإصدار وتنقية PII وتحليل ما بعد الحادث

1. اربط التتبع والأخطاء بمعرّف الإصدار (`release`) وخرائط المصدر، واضبط نسبة أخذ العينات (`traces_sample_rate`) بما يناسب الحمل.
2. نقِّ البيانات الشخصية (PII) والأسرار من السمات والسجلات قبل أي إرسال خارجي.
3. في تحليل ما بعد الحادث (`Post-mortem`) وثّق الجدول الزمني، السبب الجذري، فجوات الرصد، وإجراءات المنع بلا لوم شخصي وبلا إعلان جاهزية نشر.
4. شغّل [فاحص تقرير الأداء](references/check_perf_report.py) و[اختباراته](references/test_perf_report.py) للتحقق من وجود الوحدات الصريحة و`thresholds` وتنقية PII.

```sh
python3 -B -m unittest discover -s skills/performance-and-observability/references -v
```

## 4. حدود الاستيراد والتسليم والقبول

- ابدأ من [خريطة المصادر](references/composition-map.md)، وافتح القسم المطلوب عبر `agent_os_search` و`offset` دون افتراض حدود غائبة.
- عند تعارض القياسات مع قرار إطلاق أو صلاحية بيئة، طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لضوابط تنقية PII وربط `thresholds` بحمل متزامن معلوم.
- اربط كل قاعدة بملف المصدر وتثبيته في [قفل المصادر](references/sources.lock.json).
- تأكد قبل تسليم تقرير الأداء من وضوح المقارنة (قبل وبعد)، حجم العينة، نسبة أخذ العينات، وما بقي خارج نطاق القياس الفعلي.
- تحقّق من عدم وجود أي قيم PII (مثل البريد أو التوكنات أو عناوين IP الخام) داخل سمات OpenTelemetry أو لقطات السجل.
- افحص أثر حجم القياس الزائد (cardinality explosion) في تسميات المقاييس وتجنّب استخدام معرّفات مستخدم أو مسارات عشوائية كـlabels.
- ثبّت خط الأساس قبل التعديل (`baseline p50/p95/p99`) في شروط حمل مطابقة لما بعد التعديل حتى تكون المقارنة صالحة.
- أرفق في تحليل ما بعد الحادث مؤشرات المنع القابلة للقياس وتاريخ مراجعتها ومالك كل إجراء.
- لا تعتمد نجاح `check()` وحده في k6 أو أداة قياس واحدة دون ربط رمز الخروج الفعلي بعتبات الفشل (`thresholds`).

## 5. أمثلة عربية / English

- **AR:** «شخّص بطء صفحة الدفع واضبط خطة رصد OpenTelemetry وعتبات k6 وميزانية Lighthouse».
- **AR (ما بعد الحادث):** «أعدّ تحليل ما بعد الحادث لارتفاع زمن الاستجابة `p95` مع ربط `trace_id` وإجراءات المنع بلا لوم».
- **EN:** “Diagnose checkout latency with a k6 threshold profile, Lighthouse CI budget, and OpenTelemetry plan.”
- **EN (Telemetry):** “Unify traces, metrics, and correlated logs via W3C Trace Context and validate release attribution.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 02](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-02.md#performance-and-observability) · OpenTelemetry، Lighthouse/LHCI، k6، Sentry | ربط السياق الثلاثي، فرض بوابات `thresholds`/`lighthouserc`، وربط `release` مع تنقية PII | `check()` في k6 وLighthouse CLI وحدهما لا يرجعان رمز خروج فاشل عند تجاوز الميزانية | [اختبارات تقرير الأداء](references/test_perf_report.py) |
- مرفق التنفيذ المحلي يفحص تنسيق التقرير فقط، ولا يُعد بديلاً عن قياس حمل حي على بيئة الهدف.
