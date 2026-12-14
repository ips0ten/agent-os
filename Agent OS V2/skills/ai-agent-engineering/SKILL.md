---
name: ai-agent-engineering
description: مواصفة وتصميم حدود تطبيق وكيل أو صوت واسترجاع وعقود أدلة وإخراج منظم وبوابات توقف.
composition: upstream-first
---

# هندسة تطبيقات الوكلاء وعقود الأدوات

معرّف المخرج الرئيسي `agent-system-spec`. لا يدير مكتبة Agent OS نفسها ([skill-radar](../skill-radar/SKILL.md) و[skill-retro](../skill-retro/SKILL.md))، ولا يملك حلقة التشغيل التكرارية ([bounded-workflows](../bounded-workflows/SKILL.md)) أو تكامل الأحداث ([workflow-automation](../workflow-automation/SKILL.md)).

## 1. فصل العقد عن الإطار وعقود MCP

1. حدّد مخطط المخرج (`output_type`) والتبعيات المحقونة (`RunContext`) دون ربط المواصفة بمزوّد أو حزمة واحدة وفق [عقد المخرج المنظم](references/upstream/pydantic-ai/docs/output.md) و[حقن التبعيات](references/upstream/pydantic-ai/docs/dependencies.md).
2. عرّف قائمة بيضاء حصرية لأدوات MCP (`allowed_mcp_tools`) مع التفريق بين الموارد القرائية في [موارد MCP](references/upstream/mcp-python-sdk/docs/servers/resources.md) والأدوات التنفيذية في [أدوات MCP](references/upstream/mcp-python-sdk/docs/servers/tools.md).
3. اضبط تمثيل الإخراج المهيكلة ومعالجة الأخطاء الواضحة وفق [الإخراج المهيكل MCP](references/upstream/mcp-python-sdk/docs/servers/structured-output.md) و[معالجة أخطاء MCP](references/upstream/mcp-python-sdk/docs/servers/handling-errors.md) و[دليل MCP للوكلاء](references/upstream/openai-agents/docs/mcp.md).
4. صمّم بنية الوكيل والتنسيق بين الوكلاء وفق [دليل الوكلاء](references/upstream/openai-agents/docs/agents.md)، وافصل التفويض الصريح في [دليل Handoffs](references/upstream/openai-agents/docs/handoffs.md) عن استدعاء الوكيل كأداة.

## 2. حواجز الإدخال وبوابات التوقف البشري

1. ضع حواجز إدخال وإخراج (`Guardrails`) تفحص الحقن وتسرّب PII والصلاحيات وتفشل مبكراً قبل استدعاء LLM وفق [دليل Guardrails](references/upstream/openai-agents/docs/guardrails.md).
2. تحقّق من اكتمال جميع الحقول الإلزامية في `output_schema` قبل تمرير النتيجة لأي مستهلك لاحق.
3. ميّز بين ذاكرة الخيط قصيرة المدى (`Checkpointer`) والذاكرة العابرة للخيوط (`Store`)، وضع بوابة `interrupt()` إلزامية قبل أي أداة تعدّل الحالة (`mutates_state: true`) وفق [التدخل البشري](references/upstream/openai-agents/docs/human_in_the_loop.md).
4. أحِل كل إجراء خارجي أو كتابة إنتاجية عبر [بوابة الحماية](../security-guardrails/SKILL.md) (`approval-card`) ولا تقبل تنفيذ كتابة صامت.

## 3. خطوط الصوت والخصوصية والتتبع

1. في الوكلاء الصوتيين صرّح بسياسة نهاية الدور (`TurnDetector` أو `vad`) وحدود التأخير (`min_delay`/`max_delay`) ومعالجة المقاطعة الكاذبة (`resume_false_interruption`) مع وسم زمن الاستجابة الحقيقي كـ`UNVERIFIED` حتى الاختبار على ميكروفون حقيقي.
2. اضبط سياسات المراقبة وفق [دليل التتبع](references/upstream/openai-agents/docs/tracing.md) بحيث يُعطّل الإرسال الخارجي (`OPENAI_AGENTS_DISABLE_TRACING=1`) أو تُنقّى الحقول عند متطلبات ZDR.

## 4. الاختبار المعزول وفحص المواصفة المحلي

1. اختبر المواصفة دون اتصال حي عبر `TestModel` و`FunctionModel` و`agent.override(...)` وفق [دليل اختبار الوكلاء](references/upstream/pydantic-ai/docs/testing.md).
2. شغّل [فاحص مواصفة الوكيل](references/check_agent_spec.py) و[اختباراته](references/test_agent_spec.py) لإثبات رفض الأدوات غير المدرجة وغياب بوابات التوقف:

```sh
python3 -B -m unittest discover -s skills/ai-agent-engineering/references -v
```

## 5. حدود الاستيراد والتسليم وبوابة القبول

- ابدأ من [خريطة المصادر](references/composition-map.md) لاستخراج العقود والضوابط عبر `agent_os_search` و`offset`.
- عند تعارض الأذونات أو محاولات توسيع النطاق لملفات Agent OS طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لرصد وهم `TestModel` وفجوات اللهجات العربية وقائمة MCP البيضاء.
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).
- يُرفض اعتماد مواصفة الوكيل إذا خلت من `input_guardrail`، أو شملت أداة غير مصرح بها في `allowed_mcp_tools`، أو نفّذت تعديل حالة بلا `requires_interrupt`.
- لا تسوّغ نتائج اختبار وحدة على `TestModel` ادعاءً بكفاءة الاسترجاع أو دقة التعرف على الصوت في البيئة الحية.

## 6. أمثلة عربية / English

- **AR:** «صمّم حدود وكيل دعم صوتي مع عقد أدوات MCP وبوابة موافقة بشرية وتعطيل التتبع السحابي عند ZDR».
- **AR (تقييم حدود):** «تحقّق أن مواصفة الوكيل ترفض أي أداة كتابة غير مقيدة وترفق `input_guardrail` ومخطط مخرج ملزماً».
- **EN:** “Design a voice/tool agent spec with MCP tool allowlists, early guardrails, and interrupt checkpoints verified by check_agent_spec.py.”
- **EN (ZDR tracing):** “Configure RunContext dependencies cleanly and disable external telemetry for regulated customer workloads.”
- **التحقق من حدود الموارد:** افصل صلاحية القراءة (`MCP resources`) عن أدوات التغيير (`MCP tools`) ولا تمنح صلاحية `wildcard`.
- **توثيق فشل التوقف:** حدّد بوضوح ماذا يحدث إذا رفض المستخدم الموافقة عند `interrupt()` (تراجع آمن دون تغيير حالة).
- **اختبار الحقن المبكر:** مرّر مدخلاً مخالفاً عبر `input_guardrail` وتأكد من رفضه قبل وصوله إلى استدعاء النموذج اللغوي.
- **فصل تقييم الدقة عن العقد:** أحِل قياس دقة الاسترجاع والانحياز عبر العينات المحجوبة إلى [ml-evaluation](../ml-evaluation/SKILL.md).
- **شاهد الحالة السلبية:** تأكد من فشل `check_agent_spec.py` عند غياب `requires_interrupt` أو وجود أداة غير مدرجة.
- **منع الانفلات الدائري:** حدّد سقف استدعاءات الأدوات (`max_turns`) داخل مواصفة الوكيل، وأحِل الحلقات الممتدة إلى [bounded-workflows](../bounded-workflows/SKILL.md).
- **فحص التبعية المحقونة:** لا تُمرّر كلمات مرور أو مفاتيح عبر رسالة النظام؛ احقنها عبر `RunContext` محمي وفق نمط [حقن التبعيات](references/upstream/pydantic-ai/docs/dependencies.md).

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 02](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-02.md#ai-agent-engineering) · PydanticAI، LangGraph، LiveKit Agents، OpenAI Agents SDK + MCP | فصل `output_type` عن التبعيات، `Guardrails` المبكرة، `interrupt()` قبل الكتابة، وسياسة كشف الدور الصوتي | نجاح مخطط JSON لا يثبت جودة الاسترجاع أو عزل الصلاحيات أو سلامة التتبع السحابي | [اختبارات المواصفة](references/test_agent_spec.py) |
