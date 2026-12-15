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
- اللقطات غير الفاقدة والتمهيد والتشعب ← `pre-compaction snapshot` أو `superpowers bootstrap` أو `/tree` أو `CRLF` أو `host integration`

## المكونات المحلية المدمجة — اللقطات والتمهيد والتشعب `/tree`

- [دليل اللقطة غير الفاقدة وتمهيد superpowers والتشعب /tree](compaction-bootstrap-and-tree.md): توثيق اللقطات، إعادة التوجيه الأساسي بعد الضغط، التشعب الشجري، وتكامل المضيف الصادق.
- [check_session_bundle.py](check_session_bundle.py) و[test_session_bundle.py](test_session_bundle.py): فاحص واختبارات حزمة التسليم المضغوطة.
- [session_archive.py](../../../scripts/session_archive.py) و[test_session_archive.py](../../../scripts/test_session_archive.py): التنفيذ العملي بـ `Python stdlib` مع استرجاع `byte-exact` و`FTS5` والتحقق من `SHA-256`.
- [تفعيل المضيف](../../../adapters/ACTIVATION.md) ومحولا [t3-omp](../../../adapters/t3-omp/adapter.json) و[t3-pi](../../../adapters/t3-pi/adapter.json) وفاحص [probe_hosts.py](../../../scripts/probe_hosts.py): توثيق حدود التكامل الفعلية دون تعديل إعدادات المضيف.
- [structured-memory](../../structured-memory/SKILL.md): يملك `Pinned Core` وأمان الأرشيف الدائم خارج Git.
