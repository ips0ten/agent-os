# خريطة الوحدات المثبتة — `ml-evaluation`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كاشتراط لتثبيت أو تشغيل `lm-eval` أو `evals` خارج العينة المصرّح بها. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness/tree/f79162addf1673cb441ce4212be87f89551a1370)
`upstream/lm-eval-harness/` — 5 ملفات، MIT وفق `LICENSE.md`.
- `docs/decontamination.md`: كشف تلوث بيانات التقييم وتقاطعها مع مجموعة التدريب.
- `docs/footguns.md`: الأخطاء الشائعة التي تشوه نتائج التقييم والانقسام الزمني أو الشكلي.
- `docs/task_guide.md`: تصميم مهام التقييم وتثبيت المطالبات ومعايير الاحتساب.
- `docs/interface.md`: توحيد واجهة التقييم وتسجيل المعاملات والنتائج القابلة للمقارنة.

## [openai/evals](https://github.com/openai/evals/tree/8eac7a7de5215c907fbddc30efdaf316913eccdd)
`upstream/openai-evals/` — 4 ملفات، MIT وفق `LICENSE.md`.
- `docs/build-eval.md` و`docs/custom-eval.md`: بناء مجموعات تقييم مخصصة وحساب المقاييس على عينات محجوبة.
- `docs/run-evals.md`: إعادة تشغيل التقييمات بظروف ثابتة وفصل خط الأساس.

## [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai/tree/9fa31fe32c6ea2aa209e21b3f9768ca3a2b5a053)
`upstream/pydantic-ai/` — ملفان، MIT وفق `LICENSE`.
- `docs/evals.md`: فصل حالات الاختبار، المقيمات الآلية، والتحقق من الثبات عبر التكرار.

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- تسرب بيانات التدريب والاختبار ← `decontamination` أو `leakage` أو `footguns`
- بناء التقييم والمقارنة بخط الأساس ← `build-eval` أو `custom-eval` أو `task_guide`
- تقييم الشرائح والتثبيت الحتمي ← `evals` أو `interface` أو `run-evals`
- فصل الزمن والمجموعات وتعلم التحويل ← `temporal` أو `baseline` أو `segment`
