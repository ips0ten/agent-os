# تعارضات التنفيذ — `bounded-workflows`

المراجع المنقولة تحت `references/upstream/` نماذج ومواصفات تشغيلية للقراءة فقط، ولا تمنح صلاحية تشغيل حلقات مفتوحة الميزانية أو تحميل خطافات (`hooks`) مضيف غير معتمدة.

- إذا احتوى مصدر أجنبي على سكربتات `Stop hook` الخاصة بمضيف محدد، تبقى الملكية المحلية لسجل المحاولات لدى [run-plan.md](run-plan.md) و[loop-engineering.md](loop-engineering.md) عبر `scripts/loop_guard.py`.
- تملك هذه المهارة `bounded-run-plan` للدفعات والحلقات المحدودة؛ معالج `webhook` المتكرر للأحداث يملكه [workflow-automation](../../workflow-automation/SKILL.md)، ومواصفة الوكيل يملكها [ai-agent-engineering](../../ai-agent-engineering/SKILL.md).
- أي أثر كتابة على بيئة إنتاجية أو نشر أو إنفاق مالي يتوقف قبل التنفيذ لإصدار `approval-card` عبر [security-guardrails](../../security-guardrails/SKILL.md).
