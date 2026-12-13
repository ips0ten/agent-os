---
name: market-research
description: تقرير سوق يقارن البدائل المباشرة وغير المباشرة بأدلة مؤرخة ويبين اعتراضات المشترين وحدود تقدير حجم القطاع.
---

# بحث السوق والمنافسين

المخرج `market-evidence-report`. «قارن أسعار البدائل لمراكز التدريب» / “Estimate the addressable segment and compare competitors.” أما «اختر رهان المنتج واكتب PRD» فلدى `product-strategy`.

1. حدّد المشتري والمهمة والقطاع والبلد وتاريخ القطع ووحدة المقارنة. سجّل البديل غير المباشر حتى لو كان إجراءً يدويًا.
2. لكل ادعاء سجّل الفئة والجهة والوثيقة والتاريخ والموضع ووحدة القياس والثقة وسببها. السعر المعلن لا يثبت سعر البيع؛ نسختان من النشرة نفسها ليستا دليلين مستقلين.
3. اكتب المعادلة بمصادر البسط والمقام والوحدات. اعرض نطاقًا عند جهل نسبة الأهلية. لا تعرض حجم الإنفاق الممكن كتوقع إيراد.
4. قابل كل اعتراض بفرضية مضادة وما قد يفصل بينهما. سلّم [تقرير العينة وخط التسليم](../../playbooks/market-research.md) دون اختيار رهان نيابة عن صاحب القرار.

## Merged Sources & Blind-Spots Added

| الأثر المدقق | الوصفة | الفجوة والقرار | الشاهد المحلي |
|---|---|---|---|
| [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) · [SBA](https://www.sba.gov/business-guide/plan-your-business/market-research-competitive-analysis) | فصل القطاع والبدائل بحسب المهمة في سجل العينة. | لا تثبت قائمة المنافسين حجمًا؛ فصلنا العدد المرصود عن الأهلية المفترضة. | [حساب النطاق من سجل المصادر](references/check.py) |
| [الدفعة 6](../../.ai/skill-audit/batch-6-strategy.md) · [Phuryn](https://github.com/phuryn/pm-skills/blob/main/pm-product-strategy/skills/product-strategy/SKILL.md) · [RefoundAI](https://github.com/RefoundAI/lenny-skills/blob/main/skills/writing-prds/SKILL.md) | المهمة والبديل ومصدر الفرضية في مصفوفة الاعتراض. | لا نعتمد رأي المنتج كدليل شراء؛ نحدد اختبارًا قد ينقض الفرضية. | [مصفوفة التقرير](../../playbooks/market-research.md) |
