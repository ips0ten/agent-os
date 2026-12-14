---
name: data-analytics-and-bi
description: تقرير مؤشرات أعمال ولوحة قرار تبين وحدة السجل والمقام ومصدر المطابقة والصلاحيات وحدود الاستنتاج.
composition: upstream-first
---
# تحليلات الأعمال وذكاء الأعمال

## Gotchas
- لا تجمع نسب الفروع ولا تحسب متوسطها البسيط إذا اختلفت المقامات.
- لا تستبدل صفر المقام بنسبة صفرية؛ اعرض عدم توفر المقياس.
- الربط متعدد الأطراف قد يضاعف المبلغ دون أن يغير عدد الطلبات المميزة.
- لا تعتمد إخفاء العمود في الرسم كضابط صلاحية وصول للبيانات.

## عقد المخرج
- المخرج `analytics-bi-report`.
- فسّر هبوط التحويل حسب الفرع / Reconcile sales totals and build a BI report.
- القرار والتحليل هنا؛ نقل البيانات لخط إنتاج من اختصاص `data-engineering`، والتجربة المضبوطة لـ`growth-cro-and-analytics`.

## تعريف القياس
- اكتب قرارًا واحدًا تدعمه اللوحة، ومن يستطيع اتخاذه وموعد الحاجة إليه.
- حدّد حبة الجدول: طلب، بند، زيارة، أو عميل خلال فترة محددة.
- افصل حسابًا تجريبيًا عن حساب دافع وعن زائر غير معروف.
- حدّد العملة، معالجة الإلغاءات والاستردادات، وتوقيت الاعتراف بالإيراد.
- دوّن البسط والمقام وشروط الأهلية والنافذة والمنطقة الزمنية وتاريخ القطع.
- عرّف حد حداثة مقبولًا ومالكًا للتصعيد عند تجاوزه.
- راجع حدود صلاحية كل بعد قبل تمكين التصفية أو التصدير.
- اختر مصدرًا مستقلاً لمطابقة المجاميع مع مسؤول عن تفسير الفروق.

## استخراج دليل يمكن تكراره
- سجّل نسخة الاستعلام وبصمة البيانات المسموحة دون نسخ السجلات الشخصية.
- افحص تفرد المفتاح والقيم المفقودة قبل الربط، لا بعد بناء الرسم فقط.
- قارن أعداد الصفوف والمفاتيح ومجموع المبالغ قبل كل ربط وبعده.
- اجمع البنود لمستوى الطلب قبل ربطها بجدول المدفوعات إن تعدد الطرفان.
- اكتب معالجة السجلات التي لم تجد مفتاحًا مطابقًا؛ لا تخفها بربط داخلي.
- افحص تداخل فترات صلاحية الأبعاد التاريخية قبل إسناد فرع لعملية قديمة.
- أعِد حساب الإجمالي من السجلات لا من الأرقام المستديرة في البطاقات.
- قارن يومًا واحدًا يدويًا واستخرج أكبر مساهم في الفرق قبل تعميم السبب.
- إن اختلف مصدران بشأن أهلية عميل فاعرض النطاقين بدل دمجهما صامتًا.

## العرض والاستنتاج
- اختر خطًا للزمن وأعمدة للمقارنة وجدولًا إن لزم استخراج قيم دقيقة.
- اكتب وحدة المحور وخط الأساس وافصل الفترات غير المكتملة بصريًا.
- لا تقارن شهرًا جزئيًا بشهر كامل دون نافذة مكافئة.
- اختبر المرشح العام على كل بطاقة وتحقق من انتقاله إلى صفحة التفاصيل.
- أضف نصًا بديلًا يصف التغير بالأرقام لا بالألوان وحدها.
- عند انقلاب اتجاه الإجمالي افحص مزيج الشرائح قبل تفسير أداء كل فرع.
- سجّل ما قد يفسر التغير غير التدخل، مثل تعطل القياس أو اختلاف التغطية.
- لا تصف ارتباطًا بأنه أثر سببي بلا تصميم يسمح بهذا الاستنتاج.
- حدّد نقطة توقف التقرير إذا لم تُحل فروق المصالحة أو تجاوزت البيانات نافذة صلاحيتها.

## قرارات المرجع
- [تعريف المؤشر ↔ Metrics Overview](references/upstream/dbt-docs/website/docs/docs/build/metrics-overview.md)
- [الاستعلام المحفوظ ↔ Saved Queries](references/upstream/dbt-docs/website/docs/docs/build/saved-queries.md)
- [الكيانات والعلاقات ↔ Semantic Models](references/upstream/dbt-docs/website/docs/docs/build/semantic-models.md)
- [إنشاء النموذج ↔ Create Semantic Model](references/upstream/fabric-docs/docs/data-warehouse/create-semantic-model.md)
- [مستودع التحليل ↔ Warehouse Semantic Models](references/upstream/fabric-docs/docs/data-warehouse/semantic-models.md)
- [عمليات التحديث ↔ Semantic Model Operations](references/upstream/fabric-docs/docs/enterprise/powerbi/semantic-model-operations.md)
- [وصف العرض الدلالي ↔ Semantic Views YAML](references/upstream/fabric-docs/docs/fundamentals/semantic-views-yaml-reference.md)
- [مرشحات اللوحة ↔ Dashboard Filters](references/upstream/metabase-docs/docs/dashboards/filters.md)
- [لوحة القرار ↔ Dashboards](references/upstream/metabase-docs/docs/dashboards/introduction.md)
- [نمذجة البيانات ↔ Data Modeling](references/upstream/metabase-docs/docs/data-modeling/guide.md)
- [طبقة المقاييس ↔ Semantic Layer Metrics](references/upstream/metabase-docs/docs/data-modeling/semantic-layer/metrics.md)
- [صلاحيات الوصول ↔ Permissions](references/upstream/metabase-docs/docs/permissions/introduction.md)
راجع [خريطة الشواهد](references/composition-map.md) و[القفل](references/sources.lock.json).
طبّق [الحالات الحدية](references/local-additions.md) وفق [حدود المصدر](references/conflict-resolution.md).

## تحقق العينة قبل التسليم
- افحص [العينة الاصطناعية](references/sample.json) عبر [فاحص القرار](references/check.py).
- من جذر V2 شغّل `python3 -B skills/data-analytics-and-bi/references/check.py`.
- أعد الحالة السليمة ثم بدّل مدخلًا واحدًا. لا تقبل فاحصًا يمر بالحالتين.
- سجّل تاريخ القطع ومصدر الحقول وحالات النقص ومالك التصحيح في التقرير.
- افصل مخرجات العينة عن أي ادعاء يخص نظام العميل.
- لا ترسل التقرير خارج الفريق. سلّم النسخة الأقل كشفًا التي تحافظ على معنى القرار.
