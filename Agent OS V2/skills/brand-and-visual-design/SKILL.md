---
name: brand-and-visual-design
description: نظام هوية وأصول بصرية متسقة برموز DTCG وفحص التباين وشعار SVG نظيف دون واجهة تفاعلية.
composition: upstream-first
---

# نظام الهوية البصرية وأصول العلامة (`brand-and-visual-design`)

لضبط التكوين والقيم الضوئية عبر التتابع راجع [ورشة إخراج الفيلم](../video-production/references/film.md).

في الهوية الحركية عيّن ثابتًا شكليًا وآخر زمنيًا، مثل انحناء مميز وإيقاع انكشافه. قارن نسختين بلغتين أو مقاسين مع إخفاء الشعار؛ إن ضاعت القرابة فصحّح الثوابت قبل إضافة مؤثر. لنقل الهوية إلى مشهد مولّد أو متحرك راجع [ضبط ثبات المنتج والشعار](../../playbooks/creative-tools.md).

معرّف المخرج الرئيسي `brand-visual-system`. لا يملك بناء الواجهة التفاعلية ([frontend-design](../frontend-design/SKILL.md) / `interface-design`) ولا نص الحملة ([marketing-content](../marketing-content/SKILL.md) / `campaign-content-pack`) ولا تكييف السوشيال ميديا ([social-media](../social-media/SKILL.md) / `social-platform-growth-plan`) ولا المستندات المكتبية ([document-suite](../document-suite/SKILL.md) / `office-document`).

## 1. هرمية رموز التصميم (`W3C DTCG`) والتحويل المعماري

1. افصل `primitive` عن `semantic` في مصدر واحد بصيغة W3C DTCG (`$value`، `$type`، `$description`، ومراجع `{primitive.*}`)، وتجنّب خلط الصيغة القديمة (`value`/`type`) داخل الملف نفسه.
2. عرّف ملف `tokens.json` موحداً يشمل فئات اللون (`color`) والطباعة (`typography`) والمسافات (`dimension`) ونصف القطر (`radius`)، وصدّر متغيرات CSS المطابقة في `tokens.css` دون قيم سحرية غير موثقة.
3. نظّم خط التحويل من ملفات الرموز إلى متغيرات CSS والدمج العميق وحل المراجع المستعارة وفق [معمارية Style Dictionary](references/upstream/style-dictionary/docs/src/content/docs/info/architecture.md).

## 2. نظام الألوان وفحص التباين في الفاتح والداكن

1. ابنِ عائلات الألوان ودرجات السطوع (`0–100`) وفق [نظام ألوان USWDS](references/upstream/uswds-site/pages/design-tokens/color/overview.md) مع تطبيق قاعدة الفارق العددي (`magic number`: `50+` للنص العادي، `40+` للنص الكبير، `70+` لمستوى `AAA`).
2. اربط كل خلفية بلون نص مقابل (`on-*`) لوضعي الفاتح والداكن وهيكلة السطوح (`surface`، `surface-container-*`) وفق [دليل ألوان Material Web](references/upstream/material-web/docs/theming/color.md) مع إبقاء أسماء CSS محايدة العلامة.
3. تحقّق آلياً من تباين `>=4.5:1` للنص العادي و`>=3:1` للعناصر الكبيرة والأيقونات وحدود الحقول في الوضعين الفاتح والداكن، وارفض أي زوج يفشل الفحص مع إرفاق جدول التباين.

## 3. السلّم الطباعي ثنائي اللغة (AR/EN)

1. طبّع المقاسات البصرية (`rem` و`line-height` النسبي) وفق [دليل الطباعة في USWDS](references/upstream/uswds-site/pages/design-tokens/typesetting/overview.md)، وافصل سلاسل الخطوط (`type-based` و`role-based`) والبدائل وفق [عائلات الخطوط](references/upstream/uswds-site/pages/design-tokens/typesetting/font-family.md).
2. عرّف أدوار `brand` و`plain` والأوزان (`400`/`500`/`700`) ومقياس العناوين والنصوص وفق [دليل طباعة Material Web](references/upstream/material-web/docs/theming/typography.md).
3. وثّق عائلة خطوط عربية وإنجليزية بديلة تعمل أوفلاين (`Noto Sans Arabic`, `Tahoma`, `system-ui`) مع زيادة `line-height` العربي إلى `>=1.6` لمنع تداخل التشكيل والمدّات.

## 4. أصول SVG النظيفة وقواعد الاستخدام

1. سلّم شعارات `Plain SVG` بـ`viewBox` محدد دون وسوم محرّر (`inkscape:`/`sodipodi:`) أو عناصر `<metadata>` غير لازمة.
2. وفّر نسختين على الأقل: قفل أفقي كامل (`horizontal lockup`) وأيقونة مربعة مبسطة (`square mark`) تعمل بوضوح عند `16px–24px`.
3. ثبّت قواعد المنطقة الآمنة (`clear space >= 0.25x` من ارتفاع الشعار) والحد الأدنى للمقاس (`>=120px` للشعار الأفقي و`>=16px` للأيقونة)، وحظر إخراج مكونات HTML/React تفاعلية.

## 5. التحقق المحلي وبوابة القبول

1. ابدأ من [خريطة التركيب](references/composition-map.md) لاسترجاع بنود الألوان والطباعة عبر `agent_os_search` و`offset` عند الحاجة.
2. عند تداخل الطلب مع واجهات تفاعلية أو تعارض صيغ الرموز طبّق [قواعد التعارض](references/conflict-resolution.md).
3. راجع [الإضافات المحلية](references/local-additions.md) لرصد أخطاء وضع الظلام والخطوط العربية وعتبات التباين، وتحقّق من بصمات المراجع في [قفل المصادر](references/sources.lock.json).
4. يُرفض مخرج `brand-visual-system` إذا خلط `primitive` و`semantic`، أو تضمّن زوجاً يقل تباينه عن `4.5:1` للنص، أو احتوى SVG على `inkscape:`/`sodipodi:` أو افتقد `viewBox`.
5. شغّل [فاحص نظام الهوية](references/check_brand_system.py) و[اختباراته](references/test_brand_system.py) لإثبات صحة DTCG والتباين ونظافة SVG:

```sh
python3 -B -m unittest discover -s skills/brand-and-visual-design/references -v
```

## 6. أمثلة عربية / English

- **AR:** «أنشئ نظام هوية بصرية وأصول شعار وtokens ألوان وطباعة لعلامة ثنائية اللغة».
- **AR (تعديل ألوان ووضع داكن):** «راجع تباين أزواج `on-*` للعلامة في الوضعين الفاتح والداكن وأخرج `tokens.json` و`tokens.css` النظيفين».
- **AR (فحص شعار SVG):** «نظّف شعار العلامة إلى `Plain SVG` بـ`viewBox` محدد واستخرج نسخة أيقونة مربعة مع قواعد المنطقة الآمنة».
- **EN:** “Create a brand visual system with DTCG tokens, contrast checks, and clean SVG logo variants.”
- **EN (SVG & typography):** “Deliver bilingual Arabic/English type scales and sanitized Plain SVG lockups with clear-space rules.”

## 7. حالات الحافة والرفض السريع

- **مكون تفاعلي داخل الطلب:** سلّم الرموز والشعار فقط وأحِل الصفحة أو المكوّن التفاعلي إلى `frontend-design`.
- **تضارب تباين لون العلامة الأساسي:** احتفظ باللون الزاهي للعناصر الزخرفية أو النص الكبير واستخدم درجة أغمق مفحوصة للنصوص والأزرار.
- **غياب الخط العربي المخصص على جهاز العميل:** وفّر بديل نظام موثق (`Noto Sans Arabic`, `Tahoma`, `system-ui`) بمقياس متوازن.
- **شعار مركّب يتلاشى عند المقاس الصغير:** قدّم أيقونة مختزلة دون نصوص داخل `viewBox` مربع يقرأ بوضوح عند `16px`.

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 03](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-03.md#brand-and-visual-design) · Style Dictionary v4، Material 3، USWDS، Inkscape/Penpot | فصل Primitive/Semantic بصيغة DTCG، أزواج `on-*`، فحص تباين WCAG، وPlain SVG | ترجمة الرموز لا تضمن تباين الألوان أو خلو SVG من metadata المحررين | [اختبارات نظام الهوية](references/test_brand_system.py) |
