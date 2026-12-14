# تعارضات التنفيذ — `workflow-automation`

المواصفات تحت `references/upstream/` معايير تقنية مرجعية للقراءة فقط، ولا تمنح صلاحية نشر تدفقات `n8n` أو استدعاء `webhooks` خارجية حية أو تعديل مفاتيح الإنتاج.

- أي تفعيل لمشغّل حي أو تعديل اعتماد أو إعادة إرسال لأثر خارجي يمر عبر [بوابة الحماية](../../security-guardrails/SKILL.md) (`approval-card`) أولاً.
- إذا تطلب التدفق تعديل الشيفرة البرمجية للتطبيق المستهلك، يملكه [software-delivery](../../software-delivery/SKILL.md) وتبقى ملكية `event-workflow` لدى `workflow-automation`.
