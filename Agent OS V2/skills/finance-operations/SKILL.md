---
name: finance-operations
description: يبني نموذج تكلفة وتدفق نقدي ونقطة تعادل وتسوية تشغيلية من افتراضات أو عينة اصطناعية، دون الوصول التلقائي للسجلات الحية.
composition: upstream-first
---

# العمليات المالية

## Gotchas

- **فصل النقد عن الاستحقاق:** الاعتراف بالإيراد (Accrual) لا يساوي توقيت التحصيل النقدي (Cash Receipt)؛ لا تسوّ بينهما في توقع السيولة أو الرصيد الختامي.
- **تكاليف متدرجة ومتغيرة مخفية:** لا تعتمد مسمى «رواتب» أو «لوجستيات» كتكلفة ثابتة دون فحص الساعات الإضافية وعتبات التوسع (`Step Costs`).
- **مساهمة صفرية أو سالبة:** عند `unit_price <= variable_cost_per_unit` لا تقسم على صفر أو تسلم نقطة تعادل سالبة؛ أوقف الحساب وأبلغ بعدم قابلية التعادل.
- **فرق التسوية التجريبية:** مجموع البنود غير المطابقة (`unmatched`) يختلف عن الفرق الموقّع بين رصيدي البنك والدفتر؛ اعرضهما منفصلين ولا تسمِّ العينة تدقيقاً.
- **العينات الاصطناعية والحسابات الحية:** أي أرقام غائبة تُبنى بعينة اصطناعية معلّمة بوضوح، ويُحظر لمس السجلات المصرفية أو تنفيذ تحويلات دون تفويض مستقل.
- **قوالب IFRS/GAAP الأجنبية:** مراجع `financeskills` و`18F` إرشادات تشغيلية، وليست رأياً محاسبياً أو ضريبياً محلياً ملزماً.

## المخرج الذي تملكه المهارة

المخرج الفريد `financial-operations-model`: نموذج مالي تشغيلي قابل للمراجعة يشمل افتراضات موثقة، تكلفة الخدمة، هامش المساهمة، توقعًا نقديًا، نقطة تعادل، وتسوية تجريبية. يختلف عن `commercial-proposal`: لا يصيغ عرض العميل أو SOW أو شروط دفعاته؛ يُستهلك النموذج في خطوة التسعير داخل [خط سير التسعير](../../playbooks/proposal-pricing.md)، بعد إعداد العرض بواسطة `sales-proposals`، ولا يعيد تنفيذها.

- عربي: «ابنِ توقعًا نقديًا لـ12 شهرًا بثلاثة سيناريوهات واحسب نقطة التعادل من افتراضاتي.»
- English: “Model 12-month cash flow, three scenarios, and break-even from these assumptions.”
- حالة قريبة: «حوّل التقدير إلى عرض عميل بثلاث مراحل ودفعات مرتبطة بالقبول» ← `sales-proposals`؛ هذه المهارة تمدّ التسعير بمدخلات مالية ولا تكتب العرض.

## الإجراء

1. ثبّت الفترة والعملة ومصدر كل افتراض، وافصل المدخل المرصود عن التقدير. عند غياب بيانات مأذونة استخدم عينة اصطناعية معلّمة بوضوح؛ لا تستنتج أرقامًا حقيقية.
2. افصل التكاليف الثابتة عن المتغيرة، واحسب مساهمة الوحدة = السعر − التكلفة المتغيرة، ونسبة المساهمة = المساهمة ÷ السعر. احسب نقطة التعادل بوحدات صحيحة للأعلى وبقيمة الإيراد، وبيّن إن كانت غير قابلة للحساب عند مساهمة صفرية أو سالبة.
3. أنشئ توقعًا شهريًا لـ12 شهرًا لثلاثة سيناريوهات (أساسي، منخفض، مرتفع). اعرض الإيرادات والتحصيلات والمصروفات والمدفوعات وصافي الحركة والرصيد الختامي؛ افصل توقيت النقد عن الاعتراف بالإيراد، واكشف فرضية الانخفاض 20% وحساسيتها.
4. نفّذ تسوية تجريبية فقط: طابق بنود كشف وهمي مع سجل وهمي، واعرض البنود غير المطابقة والفرق المتبقي. لا تسمِّها تسوية فعلية أو تدقيقًا.
5. وثّق حدود النموذج وما يحتاج تحققًا محليًا. لا تطبق IFRS/GAAP أو ضرائب أو قواعد محاسبية/قانونية محلية بوصفها رأيًا مختصًا؛ لا تتعامل مع سجلات حية أو حسابات أو تحويلات مالية. أي استيراد أو كتابة أو اتصال خارجي يحتاج تفويضًا مستقلاً.

## نموذج محلي واختبار سلوكي

شغّل `python3 -B skills/finance-operations/references/check_model.py` عبر [فاحص النموذج](references/check_model.py). ينشئ الاختبار بيانات مصطنعة في الذاكرة فقط، ويثبت 12 شهرًا × 3 سيناريوهات، حساسية الهامش، نقطة التعادل، وتسوية بها فرق معلوم. تفاصيل العينة وتعريفاتها في [خط السير](../../playbooks/proposal-pricing.md).

```sh
python3 -B skills/finance-operations/references/check_model.py
```

## مسارات الشاهد وبوابة القبول

- [التنبؤ والميزانية](references/upstream/financeskills/skills/budget-forecast/SKILL.md)، [أفضل ممارسات التوقع](references/upstream/financeskills/skills/budget-forecast/references/forecasting-best-practices.md)، و[تحليل السيناريوهات](references/upstream/financeskills/skills/budget-forecast/references/scenario-analysis.md): بناء التوقع القائم على المحركات والسيناريوهات الثلاثة.
- [تحليل التكلفة والحجم والربح](references/upstream/financeskills/skills/cvp-breakeven/SKILL.md) و[أنماط التعادل](references/upstream/financeskills/skills/cvp-breakeven/references/cvp-patterns.md): هامش المساهمة، التكاليف المتدرجة، وحساسية السعر مقابل الحجم.
- [التسوية الآلية](references/upstream/financeskills/skills/automated-reconciliation/SKILL.md) و[ضوابط التسوية](references/upstream/financeskills/skills/automated-reconciliation/references/rec-controls.md): مطابقة الكشوف وتصنيف البنود المعلقة وتقادم الفروق.
- [التدفق النقدي غير المباشر](references/upstream/financeskills/skills/statement-preparation/references/cash-flow-method.md)، [المستحقات والمؤجلات](references/upstream/financeskills/skills/statement-preparation/references/accruals-deferrals.md)، [اقتصاديات الوحدة](references/upstream/financeskills/skills/product-profitability/references/unit-economics.md)، [رأس المال العامل](references/upstream/financeskills/skills/working-capital-analysis/references/wc-metrics.md)، و[تحليل الانحرافات](references/upstream/financeskills/skills/variance-analysis/references/variance-math.md).
- [ميزنة المشاريع التقنية](references/upstream/18f-guides/content/derisking/state-field-guide/3-budgeting-tech.md): ضبط التكلفة المعيارية ومخاطر التخصيص في الميزانيات.
- ابدأ من [خريطة التركيب](references/composition-map.md) لاسترجاع مفاهيم النمذجة عبر `agent_os_search` و`offset`.
- طبّق [الحالات العملية](references/local-additions.md) و[فضّ التعارض](references/conflict-resolution.md)، وتحقّق من بصمات المراجع في [قفل المصادر](references/sources.lock.json).
- يُرفض النموذج إذا خلا من توثيق العملة والمصدر، أو خلط التقدير بالمرصود، أو سكت عن مساهمة غير موجبة، أو وصل بسجلات حية دون تفويض.

## أمثلة عربية / English

- **AR:** «ابنِ توقعاً نقدياً لـ12 شهراً بثلاثة سيناريوهات واحسب نقطة التعادل وهامش المساهمة من افتراضات اصطناعية».
- **AR (تسوية تجريبية):** «طابق كشفاً تجريبياً مع سجل تجريبي واعزل البنود غير المطابقة عن الفرق الموقّع».
- **EN:** “Model 12-month cash flow across low/base/high scenarios, calculate break-even units, and run synthetic reconciliation.”
- **EN (Margin check):** “Separate accrual recognition from cash collection timing and reject break-even when contribution is non-positive.”

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 6](../../.ai/skill-audit/batch-6-strategy.md)، أثر `GAJETOso` موصوف في التقرير: توقع متعدد السيناريوهات ومقارنة actuals بالميزانية | الخطوات 1–3: افتراضات موثقة، سيناريوهات شهرية، حساسية، وفصل النقد عن الإيراد | لم تُراجع كل أدوات المصدر؛ استُبعدت الأدوات والتطبيق على السجلات الفعلية، ولم تُعامل قوالب IFRS/GAAP كمرجع تلقائي | شاهد اصطناعي 12 شهرًا في `references/check_model.py` |
| [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md)، أثر SBA Break-even وIRS Recordkeeping كما لخصهما التقرير | الخطوتان 2 و4 وخط سير التسعير: هامش مساهمة ونقطة تعادل وتسوية مع تتبع فرق | عينة التقرير تثبت مراجعة الوثائق لا تطبيقها المهني؛ لا اختصاص ضريبي/محاسبي محلي ولا سجلات حية | اختبارات سلوكية لنقطة التعادل والتسوية التجريبية |
| [الدفعة 6](../../.ai/skill-audit/batch-6-strategy.md) و[الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) · `GAJETOso/financeskills` (12 وثيقة متخصصة) و`18F/guides` (`3-budgeting-tech.md`) | استيراد شواهد التوقع، السيناريوهات، التعادل، ضوابط التسوية، الاستحقاق، التدفق النقدي، اقتصاديات الوحدة، ورأس المال العامل | قُيّدت النصوص للقراءة فقط مع استبعاد أي تنفيذ تلقائي على الحسابات الحية أو إقرار معايير ضريبية محلية | `upstream.verify` على `sources.lock.json` و[خريطة التركيب](references/composition-map.md) وفاحص `check_model.py` |
