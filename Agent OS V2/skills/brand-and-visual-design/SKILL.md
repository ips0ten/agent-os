---
name: brand-and-visual-design
description: نظام هوية وأصول بصرية متسقة برموز DTCG وفحص التباين وشعار SVG نظيف دون واجهة تفاعلية.
---

# brand-and-visual-design

في الهوية الحركية عيّن ثابتًا شكليًا وآخر زمنيًا، مثل انحناء مميز وإيقاع انكشافه. قارن نسختين بلغتين أو مقاسين مع إخفاء الشعار؛ إن ضاعت القرابة فصحّح الثوابت قبل إضافة مؤثر. لنقل الهوية إلى مشهد مولّد أو متحرك راجع [ضبط ثبات المنتج والشعار](../../playbooks/creative-tools.md).

معرّف المخرج الرئيسي `brand-visual-system`. لا يملك بناء الواجهة التفاعلية (`interface-design`) ولا نص الحملة (`campaign-content-pack`) ولا تكييف السوشيال ميديا (`social-platform-growth-plan`).

1. **هرمية الرموز (`W3C DTCG`):** افصل `Primitive Tokens` عن `Semantic Tokens` في مصدر واحد بصيغة `$value`/`$type`، وصدّر متغيرات CSS المطابقة.
2. **أزواج الألوان وفحص التباين:** اربط كل خلفية بلون نص مقابل (`on-*`) لوضعي الفاتح والداكن، وتحقق آلياً من تباين `≥4.5:1` للنص العادي و`≥3:1` للعناصر الكبيرة.
3. **السلّم الطباعي ثنائي اللغة:** وثّق عائلة خطوط عربية وإنجليزية بديلة مع مقاييس واضحة متوازنة.
4. **أصول SVG النظيفة:** سلّم شعارات `Plain SVG` بـ`viewBox` محدد دون وسوم محرّر (`inkscape:`/`sodipodi:`) مع قواعد المنطقة الآمنة والحد الأدنى للمقاس.
5. **التحقق:** شغّل [فاحص نظام الهوية](references/check_brand_system.py) للتأكد من صيغة DTCG ونسبة التباين ونظافة SVG.

## أمثلة عربية / English
- **AR:** «أنشئ نظام هوية بصرية وأصول شعار وtokens ألوان وطباعة لعلامة ثنائية اللغة».
- **EN:** “Create a brand visual system with DTCG tokens, contrast checks, and clean SVG logo variants.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 03](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-03.md#brand-and-visual-design) · Style Dictionary v4، Material 3، USWDS، Inkscape/Penpot | فصل Primitive/Semantic بصيغة DTCG، أزواج `on-*`، فحص تباين WCAG، وPlain SVG | ترجمة الرموز لا تضمن تباين الألوان أو خلو SVG من metadata المحررين | [اختبارات نظام الهوية](references/test_brand_system.py) |
