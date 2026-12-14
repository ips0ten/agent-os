# خريطة الوحدات المثبتة — `structured-memory`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كذاكرة حية مفروضة تلقائياً. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [getzep/graphiti](https://github.com/getzep/graphiti/tree/d34b01a4c3931ee320ced9ac72756075f970d3d1)
`upstream/graphiti/` — 3 ملفات، Apache-2.0 وفق `LICENSE`.
- `spec/concurrent-group-ingestion.md`: استيعاب المعرفة الزمنية المتزامنة دون تضارب، وإدارة ترتيب الأحداث والتعارض بين المجموعات.
- `spec/driver-operations-redesign.md`: توحيد عمليات القراءة والكتابة الزمنية على الرسم المعرفي وفصل معاملات التخزين.

## [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488)
`upstream/addyosmani/` — ملفان، MIT وفق `LICENSE`.
- `skills/documentation-and-adrs/SKILL.md`: كتابة سجلات القرارات المعمارية (`ADR`) مع السياق والبدائل المرفوضة وما يغيّر القرار لاحقاً.

## [the-turing-way/the-turing-way](https://github.com/the-turing-way/the-turing-way/tree/c87d68e7b345958453d5752fa01740d7222a1fd4)
`upstream/turing-way/` — ملفان، CC-BY-4.0 وفق `LICENSE.md`.
- `book/website/reproducible-research/rdm/rdm-dmp.md`: خطط إدارة بيانات المشروع، سياسات الاحتفاظ، ومنع تسرب البيانات الحساسة في السجلات الدائمة.

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- سجل القرارات المعمارية ← `ADR` أو `documentation-and-adrs` أو `decision`
- المعرفة الزمنية وتضارب التحديثات ← `concurrent` أو `temporal` أو `ingestion`
- خطة حفظ البيانات وصلاحيتها ← `DMP` أو `rdm-dmp` أو `retention`
- استبدال القرار وحفظ التاريخ ← `supersedes` أو `valid_from` أو `append`
- النواة المثبتة وأرشيف الجلسات ← `Pinned Core` أو `FTS5` أو `byte-exact` أو `SHA-256` أو `consent`

## المكونات المحلية المدمجة — `Pinned Core` والأرشيف الدائم

- [دليل Pinned Core والأرشيف المفهرس FTS5](pinned-core-and-archive.md): قواعد عدم الضغط وعدم الحذف التلقائي، عزل المشاريع والتفرعات، الاسترجاع `byte-exact` لـ `CRLF`/`UTF-8`، والمخزن الخاص خارج Git.
- [temporal_memory.py](temporal_memory.py) و[test_temporal_memory.py](test_temporal_memory.py): الذاكرة الزمنية الإلحاقية `A-MEM`.
- [session_archive.py](../../../scripts/session_archive.py) و[test_session_archive.py](../../../scripts/test_session_archive.py): محرك CLI قياسي (`Python stdlib`) للأرشيف والتحقق من `SHA-256`.
- [context-and-session-ops](../../context-and-session-ops/SKILL.md): يملك لقطة ما قبل الضغط، والتمهيد بعد الضغط (`superpowers`)، والتشعب الشجري `/tree`.
