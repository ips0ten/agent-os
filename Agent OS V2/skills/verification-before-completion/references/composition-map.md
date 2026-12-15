# خريطة الوحدات المثبتة — `verification-before-completion`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كأوامر تلقائية. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195)
`upstream/superpowers/` — 4 ملفات، MIT وفق `LICENSE`.
- `skills/verification-before-completion/SKILL.md`: القانون الحديدي للتحقق بعد التعديل الأخير ورفض لغة الاحتمال أو الشواهد القديمة.
- `skills/test-driven-development/SKILL.md`: دورة أحمر–أخضر–تحسين وإثبات فشل الاختبار للسبب الصحيح قبل تمريره.
- `skills/test-driven-development/writing-good-tests.md`: معايير كتابة اختبارات حقيقية بعيدة عن الحشو والنماذج الوهمية المضللة.

## [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488)
`upstream/addyosmani/` — 3 ملفات، MIT وفق `LICENSE`.
- `skills/doubt-driven-development/SKILL.md`: الشك المنهجي في الفرضيات والادعاءات وتثبيت أدلة نفي قبل اعتماد النتيجة.
- `skills/test-driven-development/SKILL.md`: ربط معايير القبول باختبارات حدودية وحالات فشل صريحة.

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- التحقق قبل إعلان الإنجاز ← `verification-before-completion` أو `iron law` أو `evidence`
- الفحص الوهمي والاختبار بالمحاكاة المضللة ← `writing-good-tests` أو `anti-patterns` أو `mocking`
- الشك في الفرضيات والتحقق من التراجع ← `doubt-driven` أو `red-green` أو `regression`
- رمز الخروج والناتج الفعلي للملف ← `exit code` أو `fresh output` أو `assertions`

- [المراجعة الجدلية — Debate Review](production-gates.md) — - لا تثبت ملاحظة مراجعة بلا مثال قابل للإعادة وحالة ضابطة؛ راجع الحكم على نفس SHA.
