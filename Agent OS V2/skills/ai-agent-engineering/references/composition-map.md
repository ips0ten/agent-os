# خريطة الوحدات المثبتة — `ai-agent-engineering`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كتبعيات تشغيلية مفروضة في اختبارات الوحدة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [openai/openai-agents-python](https://github.com/openai/openai-agents-python/tree/bad1b666776cb63989639ea02151fdad612818fb)
`upstream/openai-agents/` — 7 ملفات، MIT وفق `LICENSE`.
- `docs/agents.md`: بنية الوكيل الأساسية والتعليمات والأدوات وتمرير السياق.
- `docs/guardrails.md`: حواجز الإدخال والإخراج التي تفشل مبكراً قبل استدعاء النموذج أو تمرير الاستجابة.
- `docs/handoffs.md`: التفويض الصريح بين الوكلاء وفصل نقل التحكم عن استدعاء وكيل كأداة.
- `docs/human_in_the_loop.md`: بوابات إقرار المستخدم قبل تنفيذ أدوات تعديل الحالة أو الآثار الخارجية.
- `docs/mcp.md`: ربط خوادم MCP بالوكيل وقائمة الأدوات المسموحة ومعالجة الإخفاقات.
- `docs/tracing.md`: بنية التتبع وتعطيل الإرسال الخارجي (`OPENAI_AGENTS_DISABLE_TRACING=1`) لمتطلبات الخصوصية وZDR.

## [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai/tree/9fa31fe32c6ea2aa209e21b3f9768ca3a2b5a053)
`upstream/pydantic-ai/` — 4 ملفات، MIT وفق `LICENSE`.
- `docs/dependencies.md`: حقن التبعيات المعزولة (`RunContext`) دون تسريب أسرار الاتصال إلى موجه النموذج.
- `docs/output.md`: تحديد عقد المخرجات المنظم (`output_type`) والتحقق من المخطط وإعادة المحاولة.
- `docs/testing.md`: الاختبار الحتمي دون استدعاء حي عبر `TestModel` و`FunctionModel` و`agent.override(...)`.

## [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk/tree/51a5962b1e246802a2cca54e8fdf81799c2a30fb)
`upstream/mcp-python-sdk/` — 5 ملفات، MIT وفق `LICENSE`.
- `docs/servers/tools.md` و`docs/servers/resources.md`: الفصل بين الأدوات التنفيذية والموارد للقراءة فقط.
- `docs/servers/structured-output.md` و`docs/servers/handling-errors.md`: عقود الإخراج المهيكلة ومعالجة الأخطاء بأمان.

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- حواجز الإدخال والإخراج والتدخل البشري ← `guardrails` أو `human_in_the_loop` أو `interrupt`
- حقن التبعيات وعقد الإخراج والاختبار ← `dependencies` أو `output_type` أو `TestModel`
- عقود أدوات وموارد MCP ← `tools` أو `resources` أو `structured-output`
- التفويض بين الوكلاء وتعطيل التتبع ← `handoffs` أو `tracing` أو `mcp`
