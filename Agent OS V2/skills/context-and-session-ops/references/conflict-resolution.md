# تعارضات التنفيذ — `context-and-session-ops`

المواد المستوردة تحت `references/upstream/` أدلة لهندسة السياق وضغط التسليم للقراءة فقط؛ يُحظر تشغيل سكربتات ضغط خارجية مباشرة على ملفات المشروع دون نسخة احتياطية وتفويض، كما يُحظر لمس ملفات `.env` أو المفاتيح السرية.

- تقتصر هذه المهارة على إعداد `session-handoff-bundle` المضغوط بين الجلسات أو الوكلاء الفرعيين؛ حفظ القرارات الدائمة في `.ai/` يملكه [structured-memory](../../structured-memory/SKILL.md)، وميزانية الحلقات التكرارية تملكها [bounded-workflows](../../bounded-workflows/SKILL.md).
- تملك هذه المهارة أيضاً عمليات `Lossless Pre-Compaction Snapshot` و`post-compaction bootstrap` والتشعب الشجري `/tree` في [compaction-bootstrap-and-tree.md](compaction-bootstrap-and-tree.md)، بينما يملك [structured-memory](../../structured-memory/references/pinned-core-and-archive.md) قواعد `Pinned Core` وحفظ الأرشيف الدائم خارج Git.
- أسلوب الضغط البرقي («caveman») يخص ملاحظات السياق والتسليم التشغيلي بين الوكلاء فقط، ويُمنع تطبيقه على نصوص العقود القانونية أو المستندات النهائية أو ردود المستخدم أو نصوص `Pinned Core`.
- إذا تضمّنت الجلسة مسار كود يحتاج تعديلاً أو تحققاً في المنتج، تبقى تبعيته لمالكه لا لحزمة السياق.
- يُمنع تعديل إعدادات المضيف (`~/.pi`، `~/.omp`، `~/.codex`، `~/.claude`، أو إعدادات T3 Code) أو تفعيل جمع خلفي دون `--consent` صريح.
