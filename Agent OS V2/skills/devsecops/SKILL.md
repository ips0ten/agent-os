---
name: devsecops
description: إثبات جاهزية إصدار أو تغيير نشر وCI/CD وهجرات البيانات ببوابات قابلة للقياس وخطة رجوع.
composition: upstream-first
---

# جاهزية الإصدار وأمن النشر

المخرج `release-readiness` سجل يربط نسخة الإصدار ببوابات الطرح والرجوع ويخلص إلى «جاهز» أو «محجوب» بالأدلة. من محفزاته «قيّم جاهزية الطرح التدريجي وخطة الرجوع» و`Assess release readiness for this migration`. مراجعة أثر diff على الصلاحيات من اختصاص [المراجعة الدفاعية](../defensive-review/SKILL.md)، وتنفيذ الموافقات المحمية من اختصاص [بوابة الحماية](../security-guardrails/SKILL.md).

## 1. بطاقة الإصدار وتدقيق سلسلة التوريد وCI/CD

1. ثبّت التغيير وبيئة الهدف ومعرّف artifact ومصدره والجهة التي تقبل الطرح، وقارن إعداد staging بالهدف في [بطاقة الإصدار](references/release-card.md#بطاقة-الإصدار).
2. افحص CI/CD وسلسلة التوريد عند تغيّر pipeline أو artifact وفق [أمن CI/CD](references/upstream/owasp/cheatsheets/CI_CD_Security_Cheat_Sheet.md) و[أمن سلسلة التوريد](references/upstream/owasp/cheatsheets/Software_Supply_Chain_Security_Cheat_Sheet.md).
3. راجع ضوابط الأتمتة والتثبيت الصارم للإصدارات من [دليل أتمتة CI/CD](references/upstream/addyosmani/skills/ci-cd-and-automation/SKILL.md).
4. تأكد من إدارة الأسرار عبر مخازن مخصصة وتدويرها وفق [إدارة الأسرار السحابية](references/upstream/owasp/cheatsheets/Cloud_Secrets_Management_Cheat_Sheet.md) دون حقن أسرار في مخرجات البناء.

## 2. أمن الحاويات والبيانات والتشغيل المرحلي

1. عند تغيّر الحاويات أو النشر العنقودي راجع [أمن Docker](references/upstream/owasp/cheatsheets/Docker_Security_Cheat_Sheet.md) و[أمن Kubernetes](references/upstream/owasp/cheatsheets/Kubernetes_Security_Cheat_Sheet.md) (تشغيل بدون root، تقليل القدرات، وعزل الشبكة).
2. إذا تغيّر مخطط بيانات أو وصول، اختبر [مصفوفة البيانات](references/release-card.md#مصفوفة-البيانات) على نسخة معزولة ببيانات اصطناعية وتحقق من الصلاحيات والأقفال والاستعادة.
3. حدّد خطوات الطرح التدريجي (`Canary` / `Blue-Green`) وحدود الإنذار والتوقف والمالك ونافذة الرصد.
4. جرّب فشل مرحلة وخطوة الرجوع المتوافقة مع حالة البيانات، وسجّل نتيجة استعادة النسخة أو مسار الإصلاح الأمامي.

## 3. بوابة القرار والحجب الإلزامي

1. افصل قرار الجاهزية عن إذن التنفيذ: استخدم [بوابة الحماية](../security-guardrails/SKILL.md) لإجراءات البيئة المحمية.
2. اربط كل بوابة بدليل حديث، واحجب الطرح فوراً عند غياب دليل إلزامي أو تعذّر الرجوع المقبول.
3. تحقق من تطابق `sha256` للـartifact بين بيئة البناء والترقية، ومن ثبات ترويسات `pinned commits` في `CI/CD`.
4. راجع حالة الاعتماد، حدود الاستعادة، وخطة إبلاغ المشغّل عند تفعيل شرط التراجع التلقائي.
5. ابدأ من [خريطة المصادر](references/composition-map.md) ثم استرجع البند المطلوب عبر `agent_os_search` و`offset` عند الحاجة.
6. عند تعارض الوصفات أو الصلاحيات طبّق [قرار التعارض](references/conflict-resolution.md)، وراجع [الإضافات المحلية](references/local-additions.md) و[قفل المصادر](references/sources.lock.json).

## 4. فحص العينة والأمثلة الثنائية

شغّل [بطاقة الإصدار](references/release-card.md) وعينات التحقق المحلية لقراءة أثر الهجرات والـCI:

- **الحجب التلقائي:** يُحجب الإصدار عند وجود حاوية تعمل بصلاحية `root` أو سر محقون في بيئة البناء أو غياب اختبار استعادة لترحيل مدمّر.
- **الفصل مع الحماية:** يُسلّم حكم الجاهزية «جاهز» أو «محجوب» أولاً، ولا يُنفَّذ الطرح قبل استصدار `approval-card`.
- **توثيق التراجع:** يجب تحديد وقت التراجع الأقصى (`RTO`) ومؤشر المراقبة الذي يطلق إيقاف الطرح التدريجي (`Canary`).
- **فصل الصلاحيات:** لا تستخدم صلاحيات النشر نفسها لقراءة السجلات أو تشغيل اختبارات غير موثوقة في `pull_request_target`.
- **AR:** «قيّم جاهزية الطرح التدريجي لإصدار حاويات مع ترحيل قاعدة بيانات وحدّد خطة الرجوع ومعايير الحجب».
- **AR (CI/CD):** «دقّق خط أنابيب GitHub Actions وأثبت تثبيت الإجراءات والتحقق من digest الحزمة».
- **AR (حماية السلسلة):** «تحقّق من عزل أسرار السحابة وصلاحيات الحاويات قبل ترقية نسخة staging إلى الإنتاج».
- **EN:** “Assess release readiness for this schema migration and Kubernetes canary rollout with rollback gates.”
- **EN (Supply chain):** “Verify CI/CD artifact provenance, pinned workflow commits, and secrets isolation before release.”
- **EN (Containers):** “Audit Docker non-root user, read-only rootfs, and Kubernetes pod security boundaries.”
- **AR (نوافذ الرصد):** «ثبّت مقاييس زمن الاستجابة ومعدل الأخطاء وعتبة الإيقاف التلقائي أثناء الطرح التدريجي».
- **EN (Data safety):** “Verify backward compatibility of schema migrations against running worker containers before cutover.”
- التزم بإثبات أن خطوة الرجوع تتعامل مع السجلات المكتوبة أثناء الترقية دون تعارض أو فقدان بيانات.
- أرفق في التسليم: حالة كل بوابة، دليل آخر اختبار، وقرار «جاهز» أو «محجوب» صريحاً.

## اختبار القبول المحلي

على نسخة ثابتة، طابق قائمة الملفات وبصمات SHA-256 كاملة مع [بيان موقّع](references/release.py) بمفتاح ثقة منفصل. امنع الطرح عند فقد مكوّن أو تغيّر بايت أو تعذر التحقق. هذه بوابة سلامة جزئية تسبق فحص الرجوع والموافقة. شغّل `python3 -B scripts/wave6c.py` من جذر V2.

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 2](../../.ai/skill-audit/batch-2-engineering.md) · [Supabase Postgres Best Practices](https://github.com/supabase/agent-skills/blob/main/skills/supabase-postgres-best-practices/SKILL.md) | مراجعة RLS والفهارس والترحيل في [مصفوفة البيانات](references/release-card.md#مصفوفة-البيانات) | فصل الإذن عن صحة الاستعلام وإثبات الاستعادة مع بيانات اصطناعية لأي نظام مماثل | اختبار دورين وقيمة p95 وزمن قفل وقياس استعادة |
| [الدفعة 3](../../.ai/skill-audit/batch-3-defensive-review.md) · [فهرس Trail of Bits Skills](https://github.com/trailofbits/skills) | فحص CI وسلسلة التوريد في [تدقيق CI](references/release-card.md#تدقيق-ci) | أدلة pinned refs ومنع أسرار السياق غير الموثوق ومطابقة artifact بين البيئات | قراءة إعداد pipeline ومطابقة digest قبل وبعد الترقية |

مصدر `devsecops-homelab` معلّق لغياب الأثر المقروء في [الدفعة 2](../../.ai/skill-audit/batch-2-engineering.md).
- تبقى نتيجة القراءة المحلية متميزة عن التصديق الحي على بيئة الإنتاج أو عنقود Kubernetes الفعلي.
