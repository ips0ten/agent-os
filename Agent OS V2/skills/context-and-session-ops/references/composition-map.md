# خريطة الوحدات المثبتة — `context-and-session-ops`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كسكربتات مضغوطة تلقائياً على نصوص المستخدم النهائية. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman/tree/c5fea1e0b4f1a619f1c92f0ca5faa78d746bff97)
`upstream/caveman/` — 3 ملفات، Apache-2.0 وفق `LICENSE`.
- `skills/caveman-compress/SKILL.md`: حذف الحشو اللغوي مع الحفاظ الصارم على المسارات والأوامر والتواريخ والإصدارات وكتل الكود وحظر ملفات `.env` والأسرار.
- `skills/caveman/SKILL.md`: قواعد الاختصار السياقي الداخلية وحدود عدم تطبيقه على العقود القانونية أو ردود المستخدم.

## [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488)
`upstream/addyosmani/` — ملفان، MIT وفق `LICENSE`.
- `skills/context-engineering/SKILL.md`: إدارة نافذة السياق، العزل التدريجي، التلخيص المهيكل، ومنع تعفّن السياق (`context rot`).

## [openai/openai-agents-python](https://github.com/openai/openai-agents-python/tree/bad1b666776cb63989639ea02151fdad612818fb)
`upstream/openai-agents/` — ملفان، MIT وفق `LICENSE`.
- `docs/context.md`: التمييز بين السياق الداخلي (`local context` / dependencies) والسياق المُمرَّر إلى النموذج عبر المحادثة والأدوات.

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- ضغط السياق وحماية المعرّفات ← `caveman-compress` أو `anchors` أو `compression`
- هندسة السياق ومنع التشوش ← `context-engineering` أو `context rot` أو `compaction`
- فصل السياق المحلي عن سياق النموذج ← `local context` أو `RunContext` أو `tools`
- مؤشرات الاسترجاع وحماية `.env` ← `retrieval pointers` أو `secrets` أو `handoff`
