---
name: backend-and-database
description: عقد واجهة برمجية وحدود بيانات وخطة ترحيل قابلة للعكس مع مصفوفة توافق وقرار توقف.
---

# عقد الـ API وخطة الترحيل

المخرج `api-migration-contract`. «صمّم عقد حجوزات وخطة نقل حقل الاسم مع الإبقاء على العميل الحالي» / “Design the booking API contract and a reversible field migration for existing clients.” تنفيذ التعديل البرمجي يملكه `software-change`، وقرار النشر يملكه `release-readiness`، وتقرير الأثر الدفاعي يملكه `defensive-impact-review`، أما تدفق البيانات ونسب المقاييس فيملكهما `data-pipeline-contract`.

1. ثبّت عقد HTTP: مخطط استجابة عام (`response_model`) منفصل عن سجل التخزين؛ لا يظهر حقل داخلي (مثل `internal_notes`) في عقد الاستجابة. ثبّت مفاتيح JSON ثابتة عبر اللغات، وراجع نصًا عربيًا وآخر إنجليزيًا.
2. خطة الترحيل على مراحل: (أ) إضافة البنية الجديدة، (ب) تعبئة البيانات على دفعات، (ج) قراءة وكتابة مزدوجة في مرحلة التداخل، (د) الإزالة اللاحقة بعد بوابة مستقلة. لكل مرحلة `upgrade` و`downgrade` وخطة رجوع بيانات؛ وجود `downgrade` ليس برهانًا على استرجاع بيانات محذوفة.
3. مصفوفة التوافق: في مرحلة التداخل يقرأ العميل القديم والجديد معًا، ولا يُحذف الحقل القديم قبل اكتمال الانتقال؛ أي إزالة لاحقة تحتاج خطة استعادة مجرّبة.
4. هذه الشريحة تخطيط محلي فقط: لا قاعدة بيانات حية، لا نشر، لا اتصال xarجي. استخدم [العينة](references/contract.json) و[الفاحص](references/check_contract.py) و[اختبارات القبول](references/test_check_contract.py):

```sh
python3 -B skills/backend-and-database/references/check_contract.py skills/backend-and-database/references/contract.json
python3 -B -m unittest discover -s skills/backend-and-database/references -v
```

## Merged Sources & Blind-Spots Added

- [تدقيق المصادر](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-01.md#backend-and-database): من FastAPI اعتمدنا فصل `response_model` عن نموذج التخزين واختبار الحقول الزائدة؛ من Alembic اعتمدنا مراحل الترحيل مع `upgrade` و`downgrade` ورفضنا اعتبار `downgrade` استرجاع بيانات؛ من PostgreSQL وSupabase ثبّتنا فصل إضافة القيد عن فحص الصفوف القديمة ورفضنا اعتبار `reset` تراجعًا. الفاحص المحلي يرفض حذف الحقل القديم في مرحلة التداخل وغياب `downgrade` وتسرب حقل داخلي إلى عقد الاستجابة.
