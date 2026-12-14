# خريطة الوحدات المثبتة — `data-engineering`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كاشتراط تثبيت أو تشغيل مباشر لحزم `dbt` أو `Great Expectations` في العينة المحلية. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [dbt-labs/docs.getdbt.com](https://github.com/dbt-labs/docs.getdbt.com/tree/10a2d5c9185787ac43f805c2fcc11969cf74559e)
`upstream/dbt-docs/` — 4 ملفات، Apache-2.0.
- `website/docs/docs/build/data-tests.md`: اختبارات المفاتيح الفردية (`unique`, `not_null`) والقيود المرجعية (`relationships`) والنطاقات المقبولة.
- `website/docs/docs/build/incremental-models.md`: التحديث التزايدي الآمن ومفاتيح الدمج وحماية النوافذ المتأخرة (`lookback`).
- `website/docs/docs/build/snapshots.md`: تتبع تغير الأبعاد التاريخية (`SCD Type 2`) بدقة زمنية.
- `website/docs/docs/mesh/govern/model-contracts.md`: عقود المخطط الصارمة (`contracts`) وأنواع الأعمدة والقيود قبل النشر.

## [great-expectations/great_expectations](https://github.com/great-expectations/great_expectations/tree/a59334170ab671daf0c092e57b781634b3ec646b)
`upstream/great-expectations/` — 3 ملفات، Apache-2.0 وفق `LICENSE`.
- `docs/docusaurus/docs/core/define_expectations/define_expectations.md`: تعريف توقعات جودة الدفعة وفصلها عن منطق التجميع.
- `docs/docusaurus/docs/core/customize_expectations/row_conditions.md`: شروط الفحص المشروطة على مستوى الصف لتفادي كسر المقاييس بالبيانات الجزئية.

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- عقود المخطط وانجراف الأعمدة ← `model-contracts` أو `schema` أو `not_null`
- إعادة تحميل الفترة والنماذج التزايدية ← `incremental` أو `backfill` أو `snapshots`
- تتبع نسب المقياس ووحدة الصف ← `grain` أو `lineage` أو `data-tests`
- توقعات الدفعة والشروط الصفية ← `expectations` أو `row_conditions` أو `duplicate`
