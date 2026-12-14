# تعارضات التنفيذ — `brand-and-visual-design`

تُعامل ملفات `references/upstream/` بوصفها مراجع تصميمية للقراءة فقط؛ لا تمنح إذناً لتثبيت حزم Node/Sass أو تشغيل أدوات خارجية مثل Inkscape أو Penpot أو تعديل ملفات Agent OS الأخرى.

## 1. حدود الملكية مع المهارات الشقيقة
- تملك هذه المهارة مخرج `brand-visual-system` (رموز DTCG، أزواج ألوان فاتح/داكن مفحوصة التباين، سلّم طباعي ثنائي اللغة، وأصول `Plain SVG` وقواعد استخدامها).
- بناء صفحات أو مكونات واجهة تفاعلية وحالاتها (`HTML/CSS/React`) يملكه [frontend-design](../../frontend-design/SKILL.md) (`interface-design`).
- كتابة نصوص الحملات الإعلانية يملكه [marketing-content](../../marketing-content/SKILL.md) (`campaign-content-pack`).
- تكييف القوالب والبطاقات لمنصات التواصل يملكه [social-media](../../social-media/SKILL.md) (`social-platform-growth-plan`).
- تنسيق التقارير والملفات المكتبية (`DOCX/PDF`) يملكه [document-suite](../../document-suite/SKILL.md) (`office-document`)، وتوطين النصوص والـBiDi تملكه [localization](../../localization/SKILL.md).
- نقل الأصول البصرية إلى مشاهد مولدة أو فيديو يمر عبر [ضبط ثبات المنتج والشعار](../../../playbooks/creative-tools.md).

## 2. فض التعارض بين المصادر المرجعية
1. **صيغة W3C DTCG مقابل صيغة Sass / Style Dictionary القديمة:** أمثلة `USWDS` تستخدم متغيرات Sass (`$theme-color-*`) وتوثيق `Style Dictionary` يشرح أحياناً `value`/`type` القديمين؛ **القرار:** تُعتمد صيغة W3C DTCG (`$value`، `$type`، `$description`، ومراجع `{primitive.*}`) مصدراً واحداً للحقيقة، ويُمنع خلط `value` و`$value` في ملف واحد.
2. **تسمية Material `--md-sys-*` مقابل استقلالية العلامة:** `material-web` يفرض البادئة `--md-sys-color-*` و`--md-ref-typeface-*`؛ **القرار:** نأخذ مبدأ «الدور الدلالي + الزوج المقابل `on-*`» مع أسماء CSS محايدة (`--color-primary`، `--color-on-primary`) ما لم يطلب المستخدم Material حرفياً.
3. **تطبيع الخطوط اللاتينية (`USWDS`) مقابل المقاييس العربية:** تطبيع USWDS محسوب لارتفاع `x-height` اللاتيني مقارنةً بـRoboto وSan Francisco، بينما الحروف العربية ذات مدّات علوية وسفلية أطول وتتأثر بالصغر البصري عند `16px`. **القرار:** حافظ على سلم مقاس موحد مع فصل عائلة الخط وزيادة `line-height` العربي إلى `>= 1.6` مقابل `1.45` للإنجليزية.
4. **مخرجات متداخلة (طلب هجين):** إذا طلب المستخدم «نظام هوية لـ"مرصد" مع صفحة هبوط React»، سلّم أولاً حزمة `brand-visual-system` (`tokens.json` و`tokens.css` وجدول التباين وشعار `Plain SVG`) ورفض توليد مكونات React داخل هذه المهارة مع إحالة الواجهة إلى `frontend-design`.

## 3. حدود الخطأ وحالات الحافة
- **خطأ الترويسة السريعة:** إدراج ألوان علامة واحدة فقط للوضع الفاتح دون مقابلات الوضع الداكن أو دون زوج `on-*` يُعد تسليماً ناقصاً.
- **حالة حافة SVG:** إذا تضمن الطلب توليد شعار متحرك أو تصدير مشهد ثلاثي الأبعاد، ثبّت الشعار `Plain SVG` أولاً ثم أحِل التنفيذ الحركي وفق دليل `creative-tools.md`.
- **أمر الفحص:** أي تعديل على ملفات الرموز أو الشعارات يُختبر عبر `python3 -B -m unittest discover -s skills/brand-and-visual-design/references -v`.
