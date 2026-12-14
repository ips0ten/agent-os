---
name: backend-and-database
description: عقد واجهة برمجية وحدود بيانات وخطة ترحيل قابلة للعكس مع مصفوفة توافق وقرار توقف.
composition: upstream-first
---

# عقد الـ API وخطة الترحيل

المخرج `api-migration-contract`. «صمّم عقد حجوزات وخطة نقل حقل الاسم مع الإبقاء على العميل الحالي» / “Design the booking API contract and a reversible field migration for existing clients.” تنفيذ التعديل البرمجي يملكه [software-delivery](../software-delivery/SKILL.md)، وقرار النشر يملكه [devsecops](../devsecops/SKILL.md)، وتقرير الأثر الدفاعي يملكه [defensive-review](../defensive-review/SKILL.md)، أما تدفق البيانات ونسب المقاييس فيملكهما `data-pipeline-contract`.

## 1. تصميم عقد HTTP وحدود المخرجات

1. ثبّت عقد استجابة عام (`response_model`) منفصلاً عن سجل التخزين؛ لا يظهر حقل داخلي (مثل `internal_notes` أو بيانات حساسة) في عقد الاستجابة وفق [فصل نموذج الاستجابة](references/upstream/fastapi/docs/en/docs/tutorial/response-model.md).
2. التزم بقواعد [تصميم الواجهات والـ APIs](references/upstream/addyosmani/skills/api-and-interface-design/SKILL.md): ثبات مفاتيح JSON عبر اللغات، معالجة الأخطاء الموحّدة وفق [معالجة أخطاء HTTP](references/upstream/fastapi/docs/en/docs/tutorial/handling-errors.md)، وترقيم الصفحات الحتمي.
3. افحص نصوص العرض العربية والإنجليزية مع بقاء أسماء الحقول الإنجليزية ثابتة دون ترجمة.
4. راجع حدود الجلسات والاتصالات بقواعد البيانات من [تكامل قواعد البيانات](references/upstream/fastapi/docs/en/docs/tutorial/sql-databases.md).

## 2. خطة الترحيل القابلة للعكس (`Expand / Contract`)

1. قسّم الترحيل إلى أربع مراحل منفصلة: (أ) إضافة البنية الجديدة، (ب) تعبئة البيانات على دفعات، (ج) قراءة وكتابة مزدوجة في مرحلة التداخل، (د) الإزالة اللاحقة بعد بوابة مستقلة.
2. لكل مرحلة حدّد `upgrade` و`downgrade` وخطة رجوع بيانات؛ وجود `downgrade` في المخطط ليس برهاناً على استرجاع بيانات محذوفة.
3. راجع مقارنة المخططات والفرق عبر [فحص الفروق](references/upstream/supabase-cli/apps/cli/docs/supabase/db/diff.md) و[تدقيق المخطط](references/upstream/supabase-cli/apps/cli/docs/supabase/db/lint.md).
4. لا تعتمد أمر إعادة التعيين [reset المحلي](references/upstream/supabase-cli/apps/cli/docs/supabase/db/reset.md) أو [push المباشر](references/upstream/supabase-cli/apps/cli/docs/supabase/db/push.md) كخطة تراجع إنتاجية.

## 3. مصفوفة التوافق والتحقق المحلي

1. في مرحلة التداخل يقرأ العميل القديم والجديد معاً، ولا يُحذف الحقل القديم قبل اكتمال الانتقال؛ أي إزالة لاحقة تحتاج خطة استعادة مجرّبة.
2. في قواعد البيانات العلائقية، افصل إضافة القيود أو الفهارس عن قفل الجداول الكبيرة وقت الذروة، واختبر الأداء والأقفال على نسخة معزولة.
3. هذه الشريحة تخطيط محلي فقط: لا قاعدة بيانات حية، لا نشر، لا اتصال خارجي. استخدم [العينة](references/contract.json) و[الفاحص](references/check_contract.py) و[اختبارات القبول](references/test_check_contract.py):

```sh
python3 -B skills/backend-and-database/references/check_contract.py skills/backend-and-database/references/contract.json
python3 -B -m unittest discover -s skills/backend-and-database/references -v
```

## 4. بوابات التوقف والأمثلة الثنائية

- أوقف الترحيل فوراً إذا غاب مسار قراءة متوافق للعميل القديم، أو إذا تطلب `ALTER TABLE` قفلاً حصرياً طويلاً على جدول إنتاجي حرج، أو إذا تعذر التحقق من استعادة النسخة الاحتياطية.
- لا تعتمد إضافة أعمدة إجبارية (`NOT NULL` بلا قيمة افتراضية أو تعبئة مرحلية) في خطوة واحدة مع نشر الكود الجديد.
- وثّق حالات الفشل وحدود المعدل والترقيم الثابت (`cursor` أو `keyset`) لعقود القوائم الكبيرة.
- افحص سياسات العزل على مستوى الصف (`RLS`) وأدوار الوصول في بيئة معزولة قبل ترقية المخطط.
- عند ترحيل بيانات تاريخية، نفّذ التعبئة (`backfill`) على دفعات محدودة الحجم وقابلة للاستئناف دون إغراق المخزن.
- راجع فصل الأخطاء الظاهرة للمستخدم عن تفاصيل التخزين الداخلية وفق [معالجة أخطاء HTTP](references/upstream/fastapi/docs/en/docs/tutorial/handling-errors.md).
- **AR:** «صمّم عقد API لتعديل عناوين التوصيل مع ترحيل `Expand/Contract` يحفظ توافق تطبيق الهاتف القديم».
- **AR (عقد استجابة):** «افصل نموذج العرض العام عن حقول الإدارة الداخلية في FastAPI مع اختبار توافق العقد».
- **EN:** “Design an orders response_model and a reversible four-phase database migration with rollback verification.”
- **EN (Migration safety):** “Audit PostgreSQL migration diffs and lock exposure before expanding columns and backfilling rows.”

## 5. حدود الاستيراد والتسليم

- ابدأ من [خريطة المصادر](references/composition-map.md) ثم افتح الجزء المطلوب فقط عبر `agent_os_search`.
- اقرأ التتمة عبر `offset` قبل اعتماد أي نمط ترحيل أو استعلام جديد.
- عند تعارض الوصفات أو لمس بيئة محمية طبّق [قرار التعارض](references/conflict-resolution.md) وبوابة [security-guardrails](../security-guardrails/SKILL.md).
- راجع [الإضافات المحلية](references/local-additions.md) لفجوات الأقفال والـ RLS والتعبئة الآمنة.
- اربط كل مرجع بإصداره في [قفل المصادر](references/sources.lock.json).

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [تدقيق المصادر 01](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-01.md#backend-and-database) · FastAPI، Alembic، PostgreSQL، Supabase CLI، API Design | فصل `response_model`، مراحل الترحيل الأربع مع `upgrade`/`downgrade`، وفحص الفروق قبل التطبيق | `downgrade` لا يثبت استعادة البيانات المحذوفة و`reset` ليس تراجعاً إنتاجياً؛ حماية العميل القديم في مرحلة التداخل إلزامية | [اختبارات الفاحص](references/test_check_contract.py) و[العينة](references/contract.json) |
