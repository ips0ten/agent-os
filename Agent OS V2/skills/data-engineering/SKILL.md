---
name: data-engineering
description: مواصفة خط بيانات تحدد وحدة الصف ونسب المقياس إلى مصدره وتختبر المفاتيح والعلاقات وتغير المخطط وإعادة تحميل الفترة.
composition: upstream-first
---

# عقد خط البيانات ونسب المقاييس

المخرج `data-pipeline-contract`. «أثبت مصدر مجموع المقاعد واختبر تكرار الحجوزات» / “Specify the bookings pipeline, lineage and backfill checks.” تقييم أداء نموذج على بيانات مستقبلية يملكه [ml-evaluation](../ml-evaluation/SKILL.md)، وخطة ترحيل واجهات التطبيق يملكها [backend-and-database](../backend-and-database/SKILL.md).

## 1. وحدة الصف وعقد المخطط وقواعد الجودة

1. ثبّت مالك المصدر وإصداره وحقل الوقت والمنطقة الزمنية ووحدة الصف (`grain`) والمفتاح الأساسي قبل أي ربط بين الجداول.
2. التزم بضوابط [عقود النماذج](references/upstream/dbt-docs/website/docs/docs/mesh/govern/model-contracts.md) لتعريف الحقول المطلوبة، أنواعها، والوحدات وسياسة القيم المفقودة بصورة صارمة قبل التجميع.
3. طبّق اختبارات النزاهة الأساسية (`unique`، `not_null`، `relationships`) وفق [اختبارات البيانات في dbt](references/upstream/dbt-docs/website/docs/docs/build/data-tests.md) وفحص النطاقات وفق [تعريف التوقعات](references/upstream/great-expectations/docs/docusaurus/docs/core/define_expectations/define_expectations.md).
4. عرّف فحوصات مقيّدة بحالة السجل وفق [شروط الصفوف](references/upstream/great-expectations/docs/docusaurus/docs/core/customize_expectations/row_conditions.md) حتى لا تشوّه الصفوف الملغاة صحة المقاييس.
5. اعزل الدفعة المخالفة (`quarantine`) فور رصد `schema drift` أو مفتاح فارغ أو مكرر أو قيمة شاذة قبل نشر أي ناتج للمستهلكين.

## 2. تتبع نسب المقياس (`Lineage`) وإعادة البناء الحتمية

1. مثال تطبيقي: لقطة حجوزات يومية كاملة، صف واحد لكل `booking_id` ومركز واحد لكل `center_id`؛ مقياس المقاعد = مجموع `seats` للحجوزات ذات الحالة `status == 'confirmed'` حسب `service_day`.
2. احتفظ بمعرّف كل صف مساهم وقيمته ضمن ناتج التدقيق كي يمكن إثبات نسب المقياس حتى لو تشابهت المجاميع العددية بين تشغيلين.
3. أعد بناء الفترة من اللقطة المعتمدة وفق ضوابط [النماذج التزايدية الآمنة](references/upstream/dbt-docs/website/docs/docs/build/incremental-models.md) وتتبع تغير السجلات التاريخية وفق [Snapshots](references/upstream/dbt-docs/website/docs/docs/build/snapshots.md)، لا بإضافة رقم الجديدة إلى المجموع القديم.
4. اختبر إعادة تحميل نفس الفترة مرتين للتحقق من الحتمية (`idempotency`)، واختبر تصحيح قيمة في يوم محدد للتأكد من انحصار أثره في يومه فقط.
5. في بيئة الإنتاج افحص اكتمال اللقطة الواردة وجرّب التحديث في ظل معزول قبل الاستبدال الذري بموافقة المالك و[بوابة الحماية](../security-guardrails/SKILL.md).

## 3. فحص العينة المحلي والحالات السلبية

شغّل [فاحص خط البيانات](references/check.py) على اللقطة السليمة [bookings.csv](references/bookings.csv) وتحقّق من فشل الحالتين السلبيتين [duplicate.csv](references/duplicate.csv) و[schema-drift.csv](references/schema-drift.csv):

```sh
python3 -B skills/data-engineering/references/check.py skills/data-engineering/references/bookings.csv
```

- يجب أن يفشل الفحص فوراً عند تمرير `duplicate.csv` أو `schema-drift.csv` بدلاً من القبول الصامت.

## 4. حدود الاستيراد والتسليم وبوابة القبول

- ابدأ من [خريطة المصادر](references/composition-map.md) لاستخراج قواعد العقود والتزايد عبر `agent_os_search` و`offset`.
- عند تعارض الصلاحيات أو احتياج إعادة تعبئة حية طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لرصد فخ `Fan-Out Join` وعتبات العزل وإعادة البناء.
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).
- يُحجب النشر إذا غاب تعريف `grain`، أو احتوى الحقل الأساسي قيماً مكررة أو فارغة، أو تغيّر المخطط بلا مصادقة.
- تأكد من أن اختبار إعادة التحميل يعيد النتيجة نفسها وقائمة `contributors` نفسها دون تضاعف أو تسرّب لأيام أخرى.
- افصل تشغيل العينة المحلية (`bookings.csv` / `duplicate.csv` / `schema-drift.csv`) عن ادعاء جاهزية قاعدة بيانات الإنتاج الحية.

## 5. أمثلة عربية / English

- **AR:** «حدّد وحدة الصف لجدول الحجوزات وأثبت نسب مجموع المقاعد مع اختبار التكرار وانجراف المخطط عبر `check.py`».
- **AR (تعديل مقياس):** «اعزل أثر تصحيح حجوزات يوم محدد وأعد بناء الفترة من اللقطة المعتمدة في جدول ظل».
- **AR (عقد مخطط):** «ارفض الدفعة عند وصول عمود جديد أو قيمة مقاعد سالبة قبل المساس بجدول التقارير».
- **EN:** “Specify the data-pipeline-contract grain, row-level metric lineage, schema drift rejection, and idempotent backfill plan.”
- **EN (Fan-out prevention):** “Verify join granularity and dimension keys before aggregating daily center seat counts.”
- **EN (Shadow cutover):** “Validate late-arriving backfill totals in a shadow table before atomic swap with owner approval.”

## Merged Sources & Blind-Spots Added

| الأثر المدقق | الوصفة | الفجوة والقرار | الشاهد المحلي |
|---|---|---|---|
| [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) · [dbt data tests](https://docs.getdbt.com/docs/build/data-tests) | يفحص التحويل المفتاح غير الفارغ والفريد وعلاقة المركز. | لا يثبت المفتاح وحده صحة المقياس؛ ثبّتنا grain والمرشح والحقل المصدر، ورفضنا تغير المخطط قبل backfill. | [اختبار CSV يتعقب المساهمات ويعزل يوم التصحيح](references/check.py)؛ لا يتطلب تثبيت dbt. |
- تشمل بوابات الفحص أيضاً التحقق من ثبات المنطقة الزمنية ومنع إدخال أرقام `backfill` فوق المجاميع السابقة.
- **حماية التكرار في `joins`:** راجع وحدة الصف لكل طرف قبل أي دمج جدول أبعاد مع جدول حقائق لمنع تضاعف المجموع (`fan-out join`).
- **اختبار إعادة التشغيل المتماثل:** أعد تشغيل الدفعة على فترة محفوظة مرتين وأثبت تطابق مجموع المقاعد المؤكدة وقائمة المعرفات.
- **عزل اللقطات الناقصة:** افحص اكتمال المراكز المتوقعة قبل ترحيل الفترة، واحفظ اللقطة الفاسدة للمراجعة دون نشر جزئي.
- **شاهد عدم السماح بالقيم السالبة:** تأكد أن الفاحص يرفض أي سجل يحوي `seats < 0` أو `booking_id` فارغاً قبل التجميع.
- **التحقق باللغتين:** استخرج قواعد [النماذج التزايدية](references/upstream/dbt-docs/website/docs/docs/build/incremental-models.md) و[توقعات الجودة](references/upstream/great-expectations/docs/docusaurus/docs/core/define_expectations/define_expectations.md) عبر الفهرس الثنائي عند توسعة المخطط.
