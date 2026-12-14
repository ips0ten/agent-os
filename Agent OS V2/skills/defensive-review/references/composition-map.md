# خريطة الوحدات المثبتة — `defensive-review`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [OWASP/CheatSheetSeries](https://github.com/OWASP/CheatSheetSeries/tree/e7d0205f4da47495bd66fe9987ffc1535d138e43)
`upstream/owasp/` — 7 أوراق دفاعية، CC-BY-SA-4.0.
- `cheatsheets/Authorization_Cheat_Sheet.md` و`Access_Control_Cheat_Sheet.md`: فرض التفويض في الخادم، الإنكار الافتراضي، والتحقق من الدور والعلاقة.
- `cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.md`: منع الوصول المباشر غير المصرح للكائنات.
- `cheatsheets/Input_Validation_Cheat_Sheet.md` و`SQL_Injection_Prevention_Cheat_Sheet.md`: قوائم السماح والاستعلامات المعلمة.
- `cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.md` و`Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.md`: ترميز المخرجات وحماية الجلسات من تزوير الطلبات.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- التفويض والتحكم بالوصول ← `authorization` أو `access control` أو `deny by default`
- الوصول المباشر غير المصرح للكائنات ← `IDOR` أو `object reference`
- حقن SQL والاستعلامات المعلمة ← `SQL injection` أو `parameterized`
- هجمات XSS وتزوير الطلبات CSRF ← `XSS` أو `output encoding` أو `CSRF`
- التحقق من المدخلات ← `input validation` أو `allowlist`
