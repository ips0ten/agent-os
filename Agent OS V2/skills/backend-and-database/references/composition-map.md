# خريطة الوحدات المثبتة — `backend-and-database`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [fastapi/fastapi](https://github.com/fastapi/fastapi/tree/a11076c7e22a1d756f3641e7e4a8d8b4b886b229)
`upstream/fastapi/` — 4 ملفات، MIT وفق `LICENSE`.
- `docs/en/docs/tutorial/response-model.md`: فصل نموذج الاستجابة العام عن نموذج التخزين وتصفية الحقول الزائدة.
- `docs/en/docs/tutorial/sql-databases.md`: إدارة الجلسات والنماذج العلائقية.
- `docs/en/docs/tutorial/handling-errors.md`: عقود أخطاء HTTP القياسية.

## [supabase/cli](https://github.com/supabase/cli/tree/24b49f242c9fbf3a268f0b47cc15de8278f225b5)
`upstream/supabase-cli/` — 5 ملفات، MIT وفق `LICENSE`.
- `apps/cli/docs/supabase/db/diff.md` و`lint.md` و`push.md` و`reset.md`: توليد الفروق وفحص المخطط والتحذير من مخاطر `reset`.

## [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488)
`upstream/addyosmani/` — ملفان، MIT وفق `LICENSE`.
- `skills/api-and-interface-design/SKILL.md`: تصميم عقود الـ APIs والثبات وتوافق الإصدارات.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- فصل نموذج الاستجابة ومنع تسرب الحقول الداخلية ← `response_model` أو `extra fields`
- ترحيل قاعدة البيانات وفحص الفروق ← `diff` أو `migration` أو `lint`
- تصميم عقد API ومعالجة الأخطاء ← `api` أو `HTTPException` أو `error`
- جلسات قاعدة البيانات والمعاملات ← `session` أو `sql` أو `transaction`
