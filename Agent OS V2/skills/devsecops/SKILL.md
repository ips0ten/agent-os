---
name: devsecops
description: إثبات جاهزية إصدار أو تغيير نشر وCI/CD وهجرات البيانات ببوابات قابلة للقياس وخطة رجوع.
---

# جاهزية الإصدار

المخرج `release-readiness` سجل يربط نسخة الإصدار ببوابات الطرح والرجوع ويخلص إلى «جاهز» أو «محجوب» بالأدلة. من محفزاته «قيّم جاهزية الطرح التدريجي وخطة الرجوع» و`Assess release readiness for this migration`. مراجعة أثر diff على الصلاحيات من اختصاص [المراجعة الدفاعية](../defensive-review/SKILL.md).

## الإجراء والتحقق

1. ثبّت التغيير وبيئة الهدف ومعرّف artifact ومصدره والجهة التي تقبل الطرح. قارن إعداد staging بالهدف، وسجّل الفروق المؤثرة في [بطاقة الإصدار](references/release-card.md#بطاقة-الإصدار).
2. افحص CI/CD عند تغيّر pipeline أو مصدر artifact. إذا تغيّر مخطط أو وصول، اختبر [مصفوفة البيانات](references/release-card.md#مصفوفة-البيانات) على نسخة معزولة ببيانات اصطناعية وتحقق من الصلاحيات والأقفال والاستعادة.
3. حدّد خطوات الطرح وحدود الإنذار والتوقف والمالك ونافذة الرصد. جرّب فشل مرحلة وخطوة الرجوع المتوافقة مع حالة البيانات، وسجّل نتيجة استعادة النسخة أو مسار الإصلاح الأمامي.
4. افصل قرار الجاهزية عن إذن التنفيذ. استخدم [بوابة الحماية](../security-guardrails/SKILL.md) لإجراءات البيئة المحمية. اربط كل بوابة بدليل حديث، واحجب الطرح عند غياب دليل إلزامي أو تعذّر الرجوع المقبول.

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 2](../../.ai/skill-audit/batch-2-engineering.md) · [Supabase Postgres Best Practices](https://github.com/supabase/agent-skills/blob/main/skills/supabase-postgres-best-practices/SKILL.md) | مراجعة RLS والفهارس والترحيل في [مصفوفة البيانات](references/release-card.md#مصفوفة-البيانات) | فصل الإذن عن صحة الاستعلام وإثبات الاستعادة مع بيانات اصطناعية لأي نظام مماثل | اختبار دورين وقيمة p95 وزمن قفل وقياس استعادة |
| [الدفعة 3](../../.ai/skill-audit/batch-3-defensive-review.md) · [فهرس Trail of Bits Skills](https://github.com/trailofbits/skills) | فحص CI وسلسلة التوريد في [تدقيق CI](references/release-card.md#تدقيق-ci) | أدلة pinned refs ومنع أسرار السياق غير الموثوق ومطابقة artifact بين البيئات | قراءة إعداد pipeline ومطابقة digest قبل وبعد الترقية |

مصدر `devsecops-homelab` معلّق لغياب الأثر المقروء في [الدفعة 2](../../.ai/skill-audit/batch-2-engineering.md).
