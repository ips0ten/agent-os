# تعارضات التنفيذ — `data-engineering`

المراجع تحت `references/upstream/` أدلة لنمذجة البيانات وجودتها للقراءة فقط، ولا تمنح صلاحية الكتابة على مستودع بيانات حي أو تعديل جداول الإنتاج أو تشغيل ترحيلات schema دون تفويض.

- تملك هذه المهارة `data-pipeline-contract` (وحدة الصف، نسب المقاييس، عقود الدفعة، وإعادة البناء الحتمية)؛ تقييم النماذج التنبؤية على عينة محجوبة يملكه [ml-evaluation](../../ml-evaluation/SKILL.md)، وخطة ترحيل واجهات وقاعدة بيانات التطبيق (`Expand/Contract`) تملكها [backend-and-database](../../backend-and-database/SKILL.md).
- أي استبدال ذري لجدول إنتاجي أو إعادة تعبئة (`backfill`) تمس بيانات حية تمر أولاً عبر بوابة [security-guardrails](../../security-guardrails/SKILL.md) (`approval-card`) مع موافقة المالك.
- اجتياز فحص CSV المحلي في [check.py](check.py) يثبت منطق الحجوزات والانجراف في العينة فقط، لا أداء المخزن السحابي.
