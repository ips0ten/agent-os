# خريطة الوحدات المثبتة — `security-guardrails`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [OWASP/CheatSheetSeries](https://github.com/OWASP/CheatSheetSeries/tree/e7d0205f4da47495bd66fe9987ffc1535d138e43)
`upstream/owasp/` — 6 أوراق دفاعية، CC-BY-SA-4.0.
- `cheatsheets/AI_Agent_Security_Cheat_Sheet.md`: تقييد صلاحيات الوكلاء ومنع الوكالة المفرطة وحقن التعليمات.
- `cheatsheets/Database_Security_Cheat_Sheet.md`: عزل صلاحيات حسابات قواعد البيانات والمصادقة الإلزامية.
- `cheatsheets/Cryptographic_Storage_Cheat_Sheet.md` و`Secrets_Management_Cheat_Sheet.md`: تشفير المفاتيح وتدوير الأسرار ومنع تخزينها نصاً واضحاً.
- `cheatsheets/Logging_Cheat_Sheet.md` و`Error_Handling_Cheat_Sheet.md`: تنقية السجلات من الأسرار ومنع تسرب مكدس الأخطاء.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- أمن وكلاء الذكاء الاصطناعي والوكالة المفرطة ← `AI Agent` أو `excessive agency` أو `tool`
- أمن قواعد البيانات وعزل الحسابات ← `database` أو `least privilege` أو `authentication`
- إدارة الأسرار والتشفير ← `secrets` أو `cryptographic` أو `encryption key`
- تنقية السجلات ومعالجة الأخطاء ← `logging` أو `error handling` أو `PII`
