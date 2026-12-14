# تعارضات التنفيذ — `skill-radar`

المراجع تحت `references/upstream/` أدلة أمان ومراجعة للقراءة فقط؛ لا تمنح صلاحية فتح شبكة تلقائية أو تنزيل مستودعات أو تعديل أي ملف داخل `skills/` أو `INDEX.md` أو `config/`.

- كل مخرج لـ`skill-radar` يقتصر حصراً على بطاقة اقتراح مراجعة (`RadarProposal` / `external-skill-proposal`) بحالة `pending-approval` أو بطاقة `blocked`.
- إذا كان مصدر التحسين تجربة داخلية أو تصحيح خطأ أو فشل تحقق من الجلسة نفسها دون مصدر خارجي، فالمالك هو [skill-retro](../../skill-retro/SKILL.md) لا `skill-radar`.
- أي رغبة في تنفيذ استيراد فعلي بعد اعتماد المستخدم لبطاقة الاقتراح تتطلب موافقة مستقلة وتمر عبر بوابة [security-guardrails](../../security-guardrails/SKILL.md) والالتزام بقواعد [upstream.py](../../../scripts/upstream.py).
