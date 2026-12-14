# خريطة الوحدات المثبتة — `software-delivery`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488)
`upstream/addyosmani/` — 6 ملفات، MIT وفق `LICENSE`.
- `skills/code-review-and-quality/SKILL.md`: معايير مراجعة الجودة وقابلية الصيانة والتغطية الاختبارية.
- `skills/git-workflow-and-versioning/SKILL.md`: إدارة الفروع والتغييرات الذرية والإصدارات الدلالية.
- `skills/deprecation-and-migration/SKILL.md`: الترحيل التدريجي وحماية المستهلكين القدامى قبل الحذف.
- `skills/constraint-driven-development/SKILL.md` و`doubt-driven-development/SKILL.md`: حصر النطاق والتحقق من الافتراضات.

## [google/eng-practices](https://github.com/google/eng-practices/tree/3bb3ec25b3b0199f4940b1aa75f0ac5c5753301c)
`upstream/eng-practices/` — 6 ملفات، CC-BY-3.0 وفق `LICENSE`.
- `review/reviewer/looking-for.md` و`standard.md`: معيار رفع صحة الكود والتوازن بين الكمال والسرعة.
- `review/reviewer/comments.md` و`pushback.md` و`speed.md`: صياغة تعليقات المراجعة ومعالجة الاعتراضات وتقليل زمن الانتظار.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- مراجعة الكود وجودة التغيير ← `code review` أو `looking-for` أو `maintainability`
- الترحيل التدريجي وحماية العملاء القدامى ← `deprecation` أو `migration` أو `backward compatibility`
- حجم التغيير وتركيز طلب الدمج ← `small CLs` أو `constraint` أو `git workflow`
- معالجة تعليقات المراجعة والاعتراضات ← `comments` أو `pushback`

## عزل شجرة العمل ومراجعة التغييرات — Worktrees / Code Review
- [skills/using-git-worktrees/SKILL.md](upstream/superpowers/skills/using-git-worktrees/SKILL.md)
- [skills/requesting-code-review/SKILL.md](upstream/superpowers/skills/requesting-code-review/SKILL.md)
- [skills/requesting-code-review/code-reviewer.md](upstream/superpowers/skills/requesting-code-review/code-reviewer.md)
- [skills/receiving-code-review/SKILL.md](upstream/superpowers/skills/receiving-code-review/SKILL.md)
- [LICENSE](upstream/superpowers/LICENSE)

- [TDD وعزل التغيير — Red-Green-Refactor](production-gates.md) — - اعزل الشجرة والآثار الجانبية وطبّق Hooks حتمية؛ افصل صلاحية `draft` عن `send`.
