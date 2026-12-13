---
name: ai-agent-engineering
description: مواصفة وتصميم حدود تطبيق وكيل أو صوت واسترجاع وعقود أدلة وإخراج منظم وبوابات توقف.
---

# ai-agent-engineering

معرّف المخرج الرئيسي `agent-system-spec`. لا يدير مكتبة Agent OS نفسها (`skill-radar` و`skill-retro`)، ولا يملك حلقة التشغيل التكرارية (`bounded-run-plan`) أو تكامل الأحداث (`event-workflow`).

1. **فصل العقد عن الإطار والتبعيات:** حدّد مخطط المخرج (`output_type`) والتبعيات المحقونة (`RunContext`) وحدود أدوات MCP المصرح بها (قائمة بيضاء للقراءة أو الكتابة) دون ربط المواصفة بحزمة واحدة.
2. **حواجز الإدخال والإخراج (`Guardrails`):** ارفض الإدخال المحظور أو غير المصرح به قبل استدعاء LLM، وتحقق من اكتمال الحقول الإلزامية في المخرج المهيكل.
3. **حفظ الحالة وبوابات التوقف البشري:** ميّز بين ذاكرة الخيط (`Checkpointer`) والذاكرة العابرة للخيوط (`Store`)، وضع بوابة `interrupt()` قبل أي أداة كتابة أو أثر خارجي مع إحالة الإجراء المحمي إلى `approval-card`.
4. **خطوط الصوت (`Turn Detection`):** في الوكلاء الصوتيين صرّح بسياسة نهاية الدور (`inference.TurnDetector` أو `vad`) وحدود التأخير (`min_delay`/`max_delay`) ومعالجة المقاطعة الكاذبة.
5. **الاختبار المعزول والتتبع:** اختبر المواصفة عبر `TestModel` أو نموذج محاكى قبل أي ربط حي، واضبط التتبع بما يحترم سياسات ZDR وعزل البيانات الشخصية.
6. **التحقق:** شغّل [فاحص مواصفة الوكيل](references/check_agent_spec.py) للتأكد من رفض الأدوات غير المصرح بها وغياب بوابة التوقف.

## أمثلة عربية / English
- **AR:** «صمّم حدود وكيل دعم صوتي مع عقد أدوات MCP وبوابة موافقة بشرية».
- **EN:** “Design a voice/tool agent spec with MCP tool contracts, guardrails, and human-in-the-loop checkpoints.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 02](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-02.md#ai-agent-engineering) · PydanticAI، LangGraph، LiveKit Agents، OpenAI Agents SDK + MCP | فصل `output_type` عن التبعيات، `Guardrails` المبكرة، `interrupt()` قبل الكتابة، وسياسة كشف الدور الصوتي | نجاح مخطط JSON لا يثبت جودة الاسترجاع أو عزل الصلاحيات أو سلامة التتبع السحابي | [اختبارات المواصفة](references/test_agent_spec.py) |
