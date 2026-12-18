---
name: defensive-review
description: مراجعة دفاعية لتغييرات الصلاحيات والبيانات ترصد نطاق الأثر وتتحقق من نتائج الفحص والسياق بالأدلة.
composition: upstream-first
---

# مراجعة الأثر الدفاعية

المخرج `defensive-impact-review` تقرير يربط نتائج المراجعة الدفاعية بفرق الشيفرة وحدود الثقة والأدلة. من محفزاته «راجع أثر هذا الفرق على عزل بيانات العملاء وفرز إنذارات الفحص» و`Review this diff for authorization regressions and false positives`. إذا كان المطلوب قرار الطرح وقياسات الرجوع، استخدم [جاهزية الإصدار](../devsecops/SKILL.md)، ولإقرار إجراء محمي راجع [بوابة الحماية](../security-guardrails/SKILL.md).

## 1. خريطة السطح وحدود الثقة

1. ثبّت الأساس والمرشح ومجال القراءة، ورتّب التغييرات بحسب الهوية، التفويض، عزل المستأجرين (`tenant_id`)، البيانات الحساسة، والآثار الدائمة.
2. اتبع الخريطة في [دليل المراجعة](references/review-ledger.md#خريطة-السياق) من نقطة الدخول عبر سياق الدور إلى موضع فرض الضابط على البيانات، وسجّل مواضع الشيفرة والحواف غير المحسومة.
3. راجع ضوابط التفويض من [ورقة التفويض](references/upstream/owasp/cheatsheets/Authorization_Cheat_Sheet.md) و[التحكم بالوصول](references/upstream/owasp/cheatsheets/Access_Control_Cheat_Sheet.md).
4. لا تفترض وجود عزل صفوف في الواجهة الأمامية أو عبر إخفاء المعرفات؛ افحص موضع فرض الضابط على الخادم.

## 2. فحص الثغرات الشائعة بأدلة دفاعية

1. تحقّق من الحماية ضد الوصول غير المصرح به للكائنات عبر [منع IDOR](references/upstream/owasp/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.md).
2. افحص حدود المدخلات والترميز والاستعلامات من [التحقق من المدخلات](references/upstream/owasp/cheatsheets/Input_Validation_Cheat_Sheet.md)، [منع SQL Injection](references/upstream/owasp/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.md)، [منع XSS](references/upstream/owasp/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.md)، و[منع CSRF](references/upstream/owasp/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.md).
3. افحص كل ادعاء بأدلة مؤيدة ومعارضة، ومنها طبقات الحماية الفعلية والإعدادات والاختبارات القائمة.
4. اجعل المراجعة للقراءة فقط باستخدام قراءة الشيفرة أو تأكيدات دفاعية ببيانات اصطناعية؛ ممنوع أي استغلال هجومي أو فحص حي غير مصرح به.

## 3. سجل النتائج والحكم النهائي

1. سلّم [سجل النتائج](references/review-ledger.md#سجل-النتائج) مصنفاً إلى «مؤكدة» و«مرفوضة» و«غير محسومة».
2. اربط الشدة بالأثر والثقة بتغطية الأدلة، وحدّد الإصلاح الدفاعي وموضع إعادة التحقق.
3. تحقّق من مسارات الخلفية (workers، مهام مجدولة، وتصدير ملفات) للتأكد من عدم تجاوز `tenant_id` أو تفويض الصفوف خارج HTTP.
4. اطلب تحققاً مستقلاً للنتائج عالية الأثر حسب التفويض، ولا تترك افتراضاً أمنياً غير مدعوم بمسار استدعاء.
5. ابدأ من [خريطة المصادر](references/composition-map.md)، وافتح المقطع المناسب عبر `agent_os_search` و`offset` عند الحاجة.
6. طبّق [قرار التعارض](references/conflict-resolution.md) عند أي لبس، وراجع [الإضافات المحلية](references/local-additions.md) و[قفل المصادر](references/sources.lock.json).

## 4. بوابة الحجب والأمثلة الثنائية

- تحجب المراجعة الموافقة على الفرق إذا وُجد مسار غير محمي لكائن أو استعلام غير معلم أو اعتماد مفقود في مسار التفويض.
- يُمنع إغلاق إنذار فحص ساكن بوصفه «إنذاراً كاذباً» قبل إثبات طبقة الحماية الفعلية بالسطر والدليل.
- عند تعديل صلاحيات الأدوار أو حدود المستأجر (`tenant_id`)، وثّق الفرق بين دور المدير والمستخدم العادي والمستهلك الخلفي.
- تحقّق من عدم وجود تسريب في رسائل الأخطاء أو عناوين إعادة التوجيه أو صلاحيات التصدير والرفع الجماعي للملفات.
- افصل بين التعديلات التي نُظر إليها في الشيفرة المصدرية وتلك التي اعتمدت على تكوين بيئة غير مقروءة.
- أرفق خطوة التحقق الدفاعية القابلة للإعادة (بيانات اصطناعية فقط) لكل ثغرة مؤكدة أو مشتبه بها.
- **AR:** «راجع أثر هذا الفرق على عزل بيانات العملاء وفحص ثغرات IDOR وSQLi بصورة دفاعية».
- **AR (توسع):** «افرز إنذارات الماسح الأمني على وحدة التصدير وأثبت مسار التفويض بالأدلة».
- **AR (تصفية مدخلات):** «دقّق نقاط نهاية استيراد الملفات وقواعد التحقق من المدخلات ومنع XSS وCSRF».
- **EN:** “Review this diff for authorization regressions, IDOR exposure, and false positives.”
- **EN (Sanitization):** “Verify server-side input validation, parameterized queries, and XSS encoding with synthetic fixtures.”
- **EN (Tenant boundary):** “Audit background workers and export handlers for missing tenant_id enforcement.”
- **AR (تغيير صلاحيات):** «افحص فرق جدول الأدوار وتحقّق من عدم منح صلاحيات عرض أو تصدير عبر واجهة قديمة».
- **EN (Regression checks):** “Confirm existing authorization unit tests isolate multi-tenant records with synthetic fixtures.”
- أرفق مقارنة واضحة بين الموضع المتوقع للضابط وموضعه الفعلي في الخادم مع إثبات عدم إمكانية تجاوزه عبر معاملات الطلب.
- راجع صلاحيات الرفع والربط مع التخزين الموضوعي والتأكد من عدم تسريب روابط موقعة خارج نطاق المستأجر.

## اختبار القبول المحلي

اربط كل إنذار SARIF بالقاعدة والملف والسطر عبر [فحص العزل](references/isolation.py). اختبر قراءة المالك والجار قبل التعديل وبعده. لا تقبل حجب الجميع أو اختفاء التنبيه دون اختبار السلوك. ارفض الموضع المجهول. شغّل `python3 -B scripts/wave6c.py` من جذر V2.

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 3](../../.ai/skill-audit/batch-3-defensive-review.md) · [Trailmark](https://github.com/trailofbits/trailmark) و[audit-context-building SKILL.md](https://github.com/trailofbits/skills/blob/main/plugins/audit-context-building/skills/audit-context-building/SKILL.md) | نقاط الدخول والعقود وحدود الثقة في [خريطة السياق](references/review-ledger.md#خريطة-السياق) | حواف ديناميكية معلّقة صراحة وتغطية مدعومة بمواضع الشيفرة عبر جدول محلي | صف لمعالج مباشر وصف لمستهلك queue غير محسوم |
| [الدفعة 3، صفّا differential-review وfp-check](../../.ai/skill-audit/batch-3-defensive-review.md) | فرز الفرق بحسب الأثر وترجيح الشواهد المتعارضة في [سجل النتائج](references/review-ledger.md#سجل-النتائج) | استخراج النمط الدفاعي فقط مع حالة للأدلة غير الكافية وتغطية طرق الاستدعاء البديلة | حالة اصطناعية يظهر فيها ضابط مثبت لكنها تبقى غير محسومة حتى يكتمل إسناد حافة |

يتحدد نطاق المراجعة بمصادر محلية مأذونة وسياق منقّح. تُستبعد السكربتات والحلقات الخارجية ومكونات الاستغلال في المصادر المدققة.
