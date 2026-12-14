# خريطة الوحدات المثبتة — `systematic-debugging`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195)
`upstream/superpowers/` — 5 ملفات، MIT وفق `LICENSE`.
- `skills/systematic-debugging/SKILL.md`: المراحل الأربع للتشخيص ومنع تعديل الكود قبل كشف السبب الجذري.
- `skills/systematic-debugging/root-cause-tracing.md`: التتبع العكسي في مكدس الاستدعاءات حتى مصدر القيمة الخاطئة.
- `skills/systematic-debugging/condition-based-waiting.md`: استبدال `sleep` التعسفي بالانتظار على تحقق الشرط الفعلي.
- `skills/systematic-debugging/defense-in-depth.md`: التحقق المتعدد الطبقات لمنع تكرار الخطأ.

## [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488)
`upstream/addyosmani/` — ملفان، MIT وفق `LICENSE`.
- `skills/debugging-and-error-recovery/SKILL.md`: تصنيف الأخطاء والتعافي وبناء فحص تراجع.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- التتبع العكسي للسبب الجذري ← `root cause` أو `backward` أو `stack trace`
- الاختبارات المتقطعة وسباقات التزامن ← `condition-based waiting` أو `flaky` أو `race`
- التحقق متعدد الطبقات لمنع التكرار ← `defense-in-depth` أو `validation`
- استرداد الأخطاء واختبار التراجع ← `error recovery` أو `regression`
