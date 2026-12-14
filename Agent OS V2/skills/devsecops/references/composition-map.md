# خريطة الوحدات المثبتة — `devsecops`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [OWASP/CheatSheetSeries](https://github.com/OWASP/CheatSheetSeries/tree/e7d0205f4da47495bd66fe9987ffc1535d138e43)
`upstream/owasp/` — 5 أوراق دفاعية، CC-BY-SA-4.0.
- `cheatsheets/CI_CD_Security_Cheat_Sheet.md`: عزل الـ runners وتثبيت الأفعال ومخازن الأسرار.
- `cheatsheets/Software_Supply_Chain_Security_Cheat_Sheet.md`: التحقق من الاعتماديات والبصمات وSBOM.
- `cheatsheets/Docker_Security_Cheat_Sheet.md` و`Kubernetes_Security_Cheat_Sheet.md`: تشغيل الحاويات بأقل صلاحيات وعزل الشبكات والـ namespaces.
- `cheatsheets/Cloud_Secrets_Management_Cheat_Sheet.md`: إدارة الأسرار وتدويرها ومنع تضمينها في الصور.

## [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488)
`upstream/addyosmani/` — ملفان، MIT وفق `LICENSE`.
- `skills/ci-cd-and-automation/SKILL.md`: تصميم بوابات البناء والنشر الآلي والتراجع.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- أمن خطوط البناء والنشر ← `CI/CD` أو `pipeline` أو `least privilege`
- أمن سلسلة التوريد والحزم ← `supply chain` أو `SBOM` أو `digest`
- تشديد الحاويات وعزل Kubernetes ← `Docker` أو `Kubernetes` أو `non-root`
- إدارة الأسرار السحابية ← `secrets management` أو `rotation`
