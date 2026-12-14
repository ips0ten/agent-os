---
name: software-delivery
description: تسليم تعديل برمجي محدود يحافظ على عقود المستهلكين ويثبت السلوك من نقطة الدخول الفعلية.
composition: upstream-first
---

# تسليم تعديل برمجي

المخرج `software-change` هو فرق قابل للتسليم مع خريطة أثر ودليل قبل التعديل وبعده. من محفزاته «أضف تصدير CSV وحافظ على عقد API» و`Implement CSV export without breaking existing clients`. عند طلب تقرير نتائج الواجهة وحده، راجع [اختبار المتصفح](../browser-testing/SKILL.md)، وعند الحاجة لتحديد سبب جذري مجهول ابدأ بـ[التشخيص](../systematic-debugging/SKILL.md).

## 1. النطاق وخريطة الأثر قبل الكتابة

1. ثبّت معيار القبول ونطاق التغيير والنسخة الأساسية ونقاط الدخول الفعلية.
2. ارسم [خريطة الأثر](references/change-record.md#خريطة-الأثر) من الملفات الحالية: نماذج البيانات، المستدعون المباشرون وغير المباشرون، الإعدادات، وعقود الأخطاء.
3. راجع ضوابط الحجم والوضوح من [دليل المراجعة الهندسية](references/upstream/eng-practices/review/reviewer/looking-for.md) ومعيار القبول في [معيار الجودة](references/upstream/eng-practices/review/reviewer/standard.md).
4. طبّق مبدأ [التغيير المقيّد بالحدود](references/upstream/addyosmani/skills/constraint-driven-development/SKILL.md) وتجنب توسيع النطاق خارج المهمة.
5. عند الإهمال التدريجي لواجهة قديمة اتبع [خطة الإهمال والترحيل](references/upstream/addyosmani/skills/deprecation-and-migration/SKILL.md) مع حماية المستهلكين القدامى.

## 2. التنفيذ والاختبار والتحقق

1. ثبّت شاهداً فاشلاً أو سلوكاً مرصوداً من نقطة الدخول الفعلية قبل التعديل، ثم نفّذ فرقاً محدوداً يغطي المعيار.
2. اختبر الفشل الجزئي وإعادة المحاولة والتزامن عندما تتأثر الحالة.
3. راجع جودة الكود وقابلية صيانته وفق [مراجعة الجودة](references/upstream/addyosmani/skills/code-review-and-quality/SKILL.md) و[تدفق Git والنسخ](references/upstream/addyosmani/skills/git-workflow-and-versioning/SKILL.md).
4. تحقق من فرق السلوك وشاهد التوافق وفق [سجل التغيير](references/change-record.md#سجل-التحقق-والتسليم)، وأرفق [مراجعة الأثر الدفاعية](../defensive-review/SKILL.md) إذا تغيّرت الصلاحيات أو البيانات.

## 3. إصلاح فشل CI ومعالجة تعليقات PR

1. **gh-fix-ci:** اقرأ سجل الفحص الفاشل أولاً، حدّد الاختبار الفاشل وسببه من رسالة الخطأ، ثم أعد تشغيل الفحص المعني فقط مع إرفاق دليل الإصلاح ونتيجة إعادة التشغيل الناجحة. لا تدمج عند أي فشل ولا تعدّل إعدادات CI بلا سبب موثق.
2. **gh-address-comments:** اربط كل تعليق مراجعة في PR بالإصلاح المحدد (commit أو سطر) مع شاهد تحقق عملي؛ أجب في التعليقات بعد إرفاق الشاهد، ولا ردود تلقائية فارغة ولا دمج بلا موافقة.
3. التزم بمبادئ [الرد المهني على المراجعة](references/upstream/eng-practices/review/reviewer/comments.md) و[معالجة الاعتراضات](references/upstream/eng-practices/review/reviewer/pushback.md) و[سرعة المراجعة](references/upstream/eng-practices/review/reviewer/speed.md).
4. تذكّر مراجعة الفرضيات غير المثبتة عبر [التطوير القائم على التحقق](references/upstream/addyosmani/skills/doubt-driven-development/SKILL.md).

## 4. بوابة القرار السريع والأمثلة الثنائية

- إذا تغيّرت واجهة مستهلكة خارجياً أو حقل مستجاب، اربط كل عميل متأثر بصف اختبار توافق قبل كتابة أي تعديل جديد.
- إذا تضمّن التغيير تفويضاً أو بيانات حساسة أو استعلامات SQL، أحِل التحقق الأمني المسبق إلى [defensive-review](../defensive-review/SKILL.md) ولا تكتفِ باختبار المسار السعيد.
- أرفق في التسليم: ملفات الفرق، الشاهد الفاشل قبل التعديل، الشاهد الناجح بعد التعديل، وحالة المسارات المتبقية دون تخمين.
- راجع [مراجعة الحجم والوضوح](references/upstream/eng-practices/review/reviewer/looking-for.md): تجنّب خلط إعادة الهيكلة غير الضرورية مع إصلاح عطل أو ميزة محددة في طلب واحد.
- افحص اختبارات الفشل الجزئي والتزامن عند أي تعديل يلمس حالة مشتركة أو مخزن بيانات أو شبكة.
- أرفق ما بقي خارج نطاق الاختبار الفعلي (مثل عميل خارجي أو مزوّد ثالث غير متاح محلياً) في تقرير التسليم بصراحة.
- **AR:** «أضف تصدير CSV لصفحة الطلبات مع الحفاظ على عقد الـ API للعملاء القدامى وتثبيت اختبار التراجع».
- **AR (CI / PR):** «أصلح اختبار التكامل الفاشل في CI وعالج تعليقات المراجعة دون كسر التوافق».
- **EN:** “Implement CSV export on the orders endpoint without breaking existing v1 JSON consumers, and fix failing CI checks.”
- **EN (Deprecation):** “Plan backward-compatible deprecation for the legacy webhook payload with caller migration checks.”

## 5. حدود الاستيراد والتسليم

- ابدأ من [خريطة المصادر](references/composition-map.md) واقرأ فقط الوثيقة التي تغيّر القرار الحالي.
- اقرأ بقية صفحات المرجع عند الحاجة عبر `offset` ولا تستنتج القاعدة من أول فقرة فقط.
- عند تعارض الوصفات أو الصلاحيات طبّق [قرار التعارض](references/conflict-resolution.md).
- استخدم [الإضافات المحلية](references/local-additions.md) لسد الفجوات العملية غير المغطاة في المصادر الأصلية.
- اربط كل إسناد بمسار الملف والتزامه في [قفل المصادر](references/sources.lock.json).
- افصل ما تم قياسه فعلياً في الخرج عمّا بقي هدفاً أو نطاقاً غير مختبر.

## TDD وعزل التغيير — Red-Green-Refactor
- اعزل الشجرة والآثار الجانبية وطبّق Hooks حتمية؛ افصل صلاحية `draft` عن `send`.
- طبّق [ TDD وعزل التغيير — Red-Green-Refactor ](references/production-gates.md) وسجّل الدليل والقيود قبل القبول.

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 2](../../.ai/skill-audit/batch-2-engineering.md) · [pstack architect](https://github.com/cursor/plugins/blob/main/pstack/skills/architect/SKILL.md) و[Archify](https://github.com/tt-a1i/archify/blob/main/archify/SKILL.md) | عقد الاستدعاء وإسناد كل حافة إلى الشيفرة في [خريطة الأثر](references/change-record.md#خريطة-الأثر) | حماية المستهلكين القدامى وإظهار الحواف غير المحسومة بقراءة محلية | صف استدعاء مباشر وآخر عبر worker مع موضعين واختبار توافق |
| [الدفعة 2](../../.ai/skill-audit/batch-2-engineering.md) · [e2e](https://github.com/e2e-inc/e2e/blob/main/skills/e2e/SKILL.md) و[CLI-Anything](https://github.com/HKUDS/CLI-Anything/blob/main/cli-anything-plugin/HARNESS.md) | فصل التفاعل عن assertions وفحص نقطة الدخول من دليل آخر في [سجل التحقق](references/change-record.md#سجل-التحقق-والتسليم) | تثبيت إصدار التسجيل وقراءة الحقول حتى عندما يكون رمز الخروج صفرًا | سجل يتضمن حالة fixture وassertion ونتيجة الحقل |
| [الدفعة 1](../../.ai/skill-audit/batch-1-registries.md) · [code-review-and-quality](https://github.com/addyosmani/agent-skills/blob/main/skills/code-review-and-quality/SKILL.md) | مراجعة صحة التغيير وقابلية صيانته وأثره على المستخدم في [سجل التحقق](references/change-record.md#سجل-التحقق-والتسليم) | تحقق مستقل يتناسب مع الخطر وتغطية صريحة للتوافق القديم والفشل الجزئي | صف توقع ونتيجة فعلية لكل معيار متأثر |
