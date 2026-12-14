---
name: sales-proposals
description: يصوغ عرضاً تجارياً ونطاق عمل بمخرجات قابلة للقبول ودفعات مرتبطة بالإنجاز وخيارات تسعير واضحة.
composition: upstream-first
---

# العروض التجارية

المخرج `commercial-proposal`: مسودة عرض عميل وبيان نطاق العمل (SOW). نموذج التكلفة والسيولة من `finance-operations`؛ فحص الالتزامات والاختصاص القانوني من `contract-review`.

- عربي: «حوّل التقدير إلى عرض بثلاث مراحل ودفعات مربوطة بالقبول».
- English: “Draft a proposal with priced options and milestone acceptance criteria.”
- حالة قريبة: «احسب نقطة التعادل والتدفق النقدي للمشروع» ← `finance-operations`.

## Gotchas

- **تواريخ بلا معايير قبول:** لا تربط الدفعة بتاريخ تقويمي مجرد؛ اربط كل دفعة بحدث قبول محدد، مخرج قابل للفحص، وشاهد قبول مسمى.
- **خلط مجموع الدفعات والضرائب:** تحقّق من مطابقة مجموع الدفعات لسعر الخيار على أساس ضريبي موحد (قبل الضريبة أو بعدها).
- **تسريب التكلفة الداخلية:** راجع هامش كل خيار وتكاليفه داخلياً عبر `finance-operations`، ولا تدرج جدول التكلفة الداخلية في مسودة العميل ما لم يُطلب صراحة.
- **مواد العميل المعلقة:** غياب مدخلات العميل أو اعتماده يوقف عداد التنفيذ؛ دوّن شرط بدء العد ومهلة الاعتماد الضمني أو التوقف صراحة.
- **تمدد النطاق الصامت (`Scope Creep`):** لا تُدرج تعديلاً خارج الخيارات دون بوابة طلب تغيير موثقة (`Change Order`) تحدد الأثر على السعر والموعد.
- **حدّ الإرسال والعقد الملزم:** العرض مسودة غير مرسلة؛ لا ترسل للعميل ولا تقدّم SOW كعقد نهائي دون مراجعة `contract-review`.

## الوصفة

1. ثبّت النتيجة المطلوبة والمسؤول عن الاستلام والعملة. إذا غيّر الغموض العرض فاستوضح حدود النطاق، والمدخلات التي يقدمها العميل، ومعيار قبول كل مرحلة، وسقف الميزانية.
2. قارن ثلاثة خيارات تختلف في المخرجات أو الخدمة، لا في السعر وحده. اعرض المستثنيات والمراجعات المضمّنة والمدة وصلاحية العرض. راجع داخلياً تكلفة كل خيار وهامشه؛ لا تُظهر تكلفة داخلية ما لم يُطلب ذلك صراحة.
3. اربط كل دفعة بحدث محدد وبمخرج يمكن فحصه، وعيّن شاهد القبول وصاحبه. تحقّق من أن مجموع الدفعات يساوي السعر على أساس ضريبي واحد. الفجوة المعتادة: غياب مواد العميل يؤخّر التسليم؛ بيّن متى يبدأ العد وما الذي يوقفه.
4. لا ينفذ طلب خارج النطاق قبل توثيق أثره على السعر والموعد واعتماده. اترك الضرائب والالتزامات القانونية للفحص المحلي؛ العرض مسودة غير مرسلة ولا يمثل حكماً مهنياً أو عقداً ملزماً بذاته.

## ضوابط الصياغة وبوابة القبول

- حدّد مؤشرات الجودة وخطة فحص القبول (`QASP` / `Acceptance Criteria`) قبل تثبيت جدول الدفعات وفق [شراء خدمات التطوير](references/upstream/18f-guides/content/derisking-government-tech/home/buying-development-services.md) و[مؤشرات الجودة](references/upstream/18f-guides/content/derisking-government-tech/resources/quality-indicators.md) و[نموذج QASP](references/upstream/18f-guides/content/derisking/qasp.md).
- اضبط حوكمة المورد والتسليم وطلبات التغيير واعتمادات العميل وفق [إدارة الموردين](references/upstream/18f-guides/content/derisking-government-tech/home/vendor-management.md) و[تقييم العروض](references/upstream/18f-guides/content/derisking-government-tech/resources/evaluate-bids.md).
- استند هيكلياً في بنود SOW، وتبعيات العميل، وفترة القبول، وطلبات التغيير إلى [اتفاقية الخدمات المهنية](references/upstream/bonterms-psa/Professional-Services-Agreement%20V1.2.md).
- افحص جدوى الخيارات الثلاثة وهامشها داخلياً عبر [تحليل التعادل](references/upstream/financeskills/skills/cvp-breakeven/SKILL.md) و[اقتصاديات الوحدة](references/upstream/financeskills/skills/product-profitability/references/unit-economics.md) بالتكامل مع [خط سير التسعير](../../playbooks/proposal-pricing.md).
- ابدأ من [خريطة التركيب](references/composition-map.md) للبحث الثنائي AR↔EN عبر `agent_os_search` و`offset`.
- طبّق [الحالات العملية](references/local-additions.md) و[فضّ التعارض](references/conflict-resolution.md)، وتحقّق من بصمات المراجع في [قفل المصادر](references/sources.lock.json).
- يُرفض مخرج `commercial-proposal` إذا خلا من ثلاث مراحل مسعّرة، أو لم يطابق مجموع دفعاته السعر، أو غاب عنه شاهد القبول وبوابة التغيير.
- لا تفترض موافقة ضمنية على تغيير النطاق أو إرسال العرض للعميل؛ يظل المخرج مسودة للمراجعة وتُحال المراجعة القانونية إلى [contract-review](../contract-review/SKILL.md).
- احفظ حسابات التكلفة الداخلية ونقطة التعادل لدى [finance-operations](../finance-operations/SKILL.md) ولا تدرجها في نسخة العميل دون طلب صريح.
- فاحص السلوك من جذر `Agent OS V2` عبر [check.py](check.py):

```sh
python3 -B skills/sales-proposals/check.py
```

## أمثلة عربية / English

- **AR:** «حوّل تقدير المشروع إلى مسودة عرض تجاري بثلاث مراحل ودفعات مرتبطة بالقبول وبوابة لتغيير النطاق».
- **AR (تبعيات وطلب تغيير):** «أضف شروط بدء العد وتأخر مواد العميل وبوابة `Change Order` على مسودة SOW».
- **EN:** “Draft a commercial-proposal SOW with three scope options, milestone acceptance criteria, and change-order gates.”
- **EN (Milestone alignment):** “Verify that all three payment milestones match the selected option total on a single tax basis.”
- **AR (نطاق وبدائل):** «صغ ثلاثة خيارات متباينة المخرجات مع المستثنيات وعدد جولات المراجعة وصلاحية العرض دون كشف التكلفة الداخلية».
- **EN (Out of scope):** “Isolate unverified client dependencies and stop the delivery clock when required inputs are delayed.”

## Merged Sources & Blind-Spots Added

[الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) توثّق FAR 37.602 لوصف النتائج القابلة للقياس وSBA Break-even لمراجعة اقتصاد الخيار. تُستخدم الأولى لبناء مخرجات الخطوة 3 لا كقاعدة قانونية خارج نطاقها، والثانية لفحص الجدوى في الخطوة 2. أضيف ضبط مجموع الدفعات وربطها بالقبول حتى لا يصبح الجدول مجرد تواريخ. شاهد محلي: `python3 -B skills/sales-proposals/check.py`.

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) · `18F/guides` (5 وثائق QASP والمشتريات وإدارة المورد) · `Bonterms PSA v1.2` · `financeskills` (CVP & Unit Economics) | صياغة المخرجات القابلة للفحص، تبعيات العميل، بوابة طلبات التغيير، وفحص هامش الخيارات داخلياً | أدلة `18F` و`Bonterms` أمريكية السياق؛ نقتبس منها هيكل المخرجات والقبول دون فرض قانون أجنبي أو كشف التكاليف الداخلية للعميل | `upstream.verify` على `sources.lock.json` و[خريطة التركيب](references/composition-map.md) وفاحص [check.py](check.py) |
