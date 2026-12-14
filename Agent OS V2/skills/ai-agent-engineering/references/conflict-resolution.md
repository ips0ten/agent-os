# تعارضات التنفيذ — `ai-agent-engineering`

المواصفات تحت `references/upstream/` مراجع هندسية للقراءة فقط، ولا تمنح صلاحية فتح اتصالات نموذج حيّة أو تشغيل أدوات MCP تعديلية أو تعديل ملفات Agent OS أو إعدادات T3/PI/OMP.

- تملك هذه المهارة تصميم `agent-system-spec` لتطبيقات الوكلاء؛ إدارة مهارات Agent OS وترقيتها يملكها [skill-radar](../../skill-radar/SKILL.md) و[skill-retro](../../skill-retro/SKILL.md)، وتشغيل الحلقات بميزانية يملكه [bounded-workflows](../../bounded-workflows/SKILL.md)، وأتمتة الـ`webhooks` يملكها [workflow-automation](../../workflow-automation/SKILL.md).
- تقييم دقة النموذج والانحياز على عينات محجوبة يملكه [ml-evaluation](../../ml-evaluation/SKILL.md)، والمراجعة الدفاعية للشيفرة تملكها [defensive-review](../../defensive-review/SKILL.md).
- أي بوابة `interrupt()` تستهدف أداة كتابة حقيقية أو بيئة إنتاجية تتطلب بطاقة موافقة `approval-card` من [security-guardrails](../../security-guardrails/SKILL.md).
