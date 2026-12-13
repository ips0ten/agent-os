---
name: human-writing-and-comms
description: رسالة أو مذكرة تنفيذية ثنائية اللغة بأسلوب بشري مباشر خالٍ من نبرة الذكاء الاصطناعي والحشو.
---

# human-writing-and-comms

معرّف المخرج الرئيسي `executive-comms-draft`. لا يملك العرض التجاري (`commercial-proposal`)، ولا حملة التسويق (`campaign-content-pack`)، ولا توطين الواجهات (`bilingual-localization-pack`).

1. **التقديم والوضوح (`GOV.UK Plain English`):** ابدأ المذكرة بالقرار أو الطلب المباشر في السطر الأول، واجعل الفاعل صريحاً وبصيغة المبني للمعلوم.
2. **إزالة النبرة الآلية (`stop-slop` بالعربية والإنجليزية):** احذف عبارات الافتتاح الجاهزة («في ظل التحولات المتسارعة...»، `delve`، `testament`)، واكسر التناقض الثنائي المفتعل («لا يقتصر على X بل Y»، `It's not just X, it's Y`)، والـrule of three المتماثلة، ونوّع طول الجمل.
3. **حفظ الحقائق والأرقام:** حافظ على جميع التواريخ والأرقام والمسؤولين كما وردت في المصدر دون اختلاق أو تحريف.
4. **التحقق:** شغّل [فاحص خلو النص من الحشو](references/check_human_writing.py) للتحقق من غياب العبارات المحظورة وبقاء الحقائق الثابتة.

## أمثلة عربية / English
- **AR:** «اكتب مذكرة تنفيذية لمدير التقنية تشرح تأجيل الإطلاق بأسلوب بشري واضح بلا حشو».
- **EN:** “Draft an executive memo explaining the launch delay in plain, human English without AI clichés.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 03](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-03.md#human-writing-and-comms) · GOV.UK Style Guide، `stop-slop`، Vale، LanguageTool | تقديم القرار، فاعل صريح، وحذف التراكيب النمطية والـAI slop بالعربية والإنجليزية | أدوات التدقيق الإنجليزية وحدها لا تكشف القوالب الآلية العربية | [اختبارات الكتابة البشرية](references/test_human_writing.py) |
