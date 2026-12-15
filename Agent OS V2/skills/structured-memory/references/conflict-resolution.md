# تعارضات التنفيذ — `structured-memory`

المواصفات تحت `references/upstream/` أنماط تصميمية للذاكرة الزمنية وسجلات القرارات للقراءة فقط، ولا تفرض تشغيل قاعدة رسم بياني خارجية (`Neo4j` أو خدمة سحابية) لتوثيق `.ai/`.

- تملك هذه المهارة `project-handoff` وسجل `.ai/` الدائم (`STATE.md`، `DECISIONS.md`) ونظام الملاحظات الإلحاقية `temporal_memory.py`؛ أما ضغط حزمة الجلسة المنقولة قصيرة المدى فيملكه [context-and-session-ops](../../context-and-session-ops/SKILL.md)، واستخلاص قاعدة مهندسة لمهارة يملكه [skill-retro](../../skill-retro/SKILL.md).
- تملك هذه المهارة أيضاً قواعد `Pinned Core` الدائمة وأمان الأرشيف الخاص خارج Git وعقود الإلحاق والتحقق في [pinned-core-and-archive.md](pinned-core-and-archive.md)، بينما تملك [context-and-session-ops](../../context-and-session-ops/references/compaction-bootstrap-and-tree.md) لقطة ما قبل الضغط وتمهيد ما بعد الضغط والتشعب `/tree`.
- يُحظر تماماً حذف أو استبدال ذاكرة `.ai/` التاريخية أو ضغط `Pinned Core` تلقائياً؛ التحديث يتم بالإلحاق والإحلال الموثّق (`supersedes`) فقط، ويمر أي مسح واسع عبر [بوابة الحماية](../../security-guardrails/SKILL.md).
- عند تعارض نص في الذاكرة المخزنة مع شيفرة أو اختبار حالي، تكون الحقيقة في الشيفرة وشاهد الاختبار الحديث لا في ملاحظة متقادمة.
- يُحظر حفظ تفريغ الجلسات أو أي بيانات اعتماد داخل مستودع Git أو تعديل ملفات المضيف تلقائياً دون تفويض صريح.
