---
name: context-and-session-ops
description: حزمة سياق مضغوطة وقابلة للنقل بين الجلسات والوكلاء مع مؤشرات استرجاع وعزل الأسرار.
---

# context-and-session-ops

معرّف المخرج الرئيسي `session-handoff-bundle`. يملك `structured-memory` سجل القرارات الدائم في `.ai/`، وتملك `bounded-workflows` عقد الحلقات التكرارية بميزانية.

1. **العزل ومؤشرات الاسترجاع (`Context Mode`):** لا تحقن مخرجات الأدوات الخام الضخمة في حزمة التسليم؛ احفظها في مسار مرجعي وأدرج الملخص مع المسار ورقم السطر.
2. **الإسقاط الحتمي (`jq`):** صفِّ حمولات JSON الكبيرة حتمياً لاستخراج الفشل والمعرفات فقط دون تلخيص حر قد يسقط أرقاماً.
3. **ضغط السياق وحماية الثوابت (`Caveman`):** اضغط السرد التشغيلي المتكرر مع فحص بقاء جميع المسارات والإصدارات والأوامر حرفياً، وحظر لمس `.env` أو ملفات الأسرار.
4. **بنية التسليم النظيفة:** افصل «المؤكد» عن `UNVERIFIED` وأدرج قسم «ما لا يجب إعادة قراءته».
5. **التحقق:** شغّل [فاحص حزمة الجلسة](references/check_session_bundle.py) للتأكد من بقاء المعرفات ونسبة الضغط وحظر الأسرار.

## أمثلة عربية / English
- **AR:** «اضغط سياق هذه الجلسة الطويلة وأعدّ حزمة تسليم للوكيل التالي مع إمكانية استرجاع التفاصيل».
- **EN:** “Compact this long session into a portable handoff bundle with retrieval pointers for dropped details.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 03](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-03.md#context-and-session-ops) · Context Mode، Caveman، `jq`، Anthropic Context Engineering | عزل السجلات بمؤشرات استرجاع، إسقاط JSON حتمي، فحص سلامة المعرفات، وفصل `UNVERIFIED` | التلخيص الحر يسقط القيود الحادة أو يبتلع ملفات أسرار مثل `.env` | [اختبارات حزمة الجلسة](references/test_session_bundle.py) |
