---
name: seo
description: تدقيق تقني ومحتوائي للظهور العضوي يربط robots وsitemap وcanonical وhreflang والروابط الداخلية وخريطة redirects بأدلة قابلة لإعادة الفحص.
---

# تدقيق الظهور العضوي

المخرج `organic-visibility-audit`: تقرير يثبت حالة الظهور العضوي من عينة URLs، ويفصل المشكلة التقنية أو المحتوىية عن سببها وأثرها وخطة إعادة الفحص.

## اختيار المهارة

- عربي: «دقّق بنية فهرسة موقعي العربي والإنجليزي والروابط الداخلية» / «افحص canonical وhreflang والصفحات اليتيمة».
- English: “Audit these Arabic and English URLs for indexing, canonical, hreflang, and orphan-page issues.”
- حالة قريبة: «اكتب منشور تسجيل بالعربية والإنجليزية» ← `marketing-content`. كتابة الرسالة والـCTA يملكها `marketing-content`، بينما اكتشاف بنية الفهرسة والروابط يملكه `seo`.

## المدخلات

1. حدّد السوق والبلدان واللغات والنطاق وعينة URLs وموعد قطع البيانات. اطلب لقطات `robots.txt` و`sitemap` وروابط داخلية وبيانات canonical وhreflang وredirects من صاحبها أو من نسخة محلية مصرح بها.
2. سجّل خط أساس الظهور والزيارات إن توفر مع مصدره وتاريخه. لا تستنتج ترتيباً أو زيارة من فحص بنية محلي، ولا تصف بيانات العينة بأنها بيانات سوقية.
3. افصل القراءة عن التغيير. لا تنفذ crawler خارجياً أو API أو install أو نشراً أو تعديل redirects في هذا المسار. أي طلب شبكة أو تعديل نطاق يحتاج تفويضاً مستقلاً وخطة رجوع.

## الإجراء والتحقق

1. ابنِ جرد URLs. لكل صفحة سجّل اللغة و`title` و`meta description` و`h1` و`canonical` و`hreflang` والظهور في Sitemap والروابط الصادرة والداخلة. ارسم Internal Link Graph قبل الحكم بصفحة يتيمة.
2. افحص `robots` وSitemap. لا تقبل وجود ملف وحده دليل فهرسة. تحقق من أن URL موجود في Sitemap وله مسار وصول داخلي، وأن أي منع للفهرسة مقصود.
3. افحص `canonical` و`hreflang`. يجب أن يكون بديل كل لغة متبادلاً مع الصفحة الأصلية، وأن يشير canonical إلى الوجهة النهائية لا إلى redirect source. افصل خطأ الاستجابة عن خطأ HTML.
4. افحص redirects. كل redirect source يجب أن يقود إلى صفحة نهائية موجودة، وأن تكون الخريطة قابلة للرجوع. لا تقترح قفزة إلى homepage أو صفحة محجوزة.
5. افحص المحتوى. سجّل غياب title أو وصف أو h1 كـcontent issue، ولا تستنتج أن إعادة كتابة النص وحدها ترفع الظهور.
6. رتّب النتائج. لكل finding اكتب URL والدليل والسبب والفرضية والأثر المتوقع والمالك والتعديل ثم أمر إعادة الفحص. افصل `blocked` و`not indexed` و`crawl error` و`canonical mismatch` و`orphan` و`content gap`.
7. سلّم التقرير: النطاق وخط الأساس، وجدول النتائج، وخريطة redirects، وInternal Link Graph، وقائمة التوصيات، وخطة إعادة الفحص. إذا لم تتوفر بيانات rankings فاذكر هذه الفجوة صراحة.

**العينة المحلية.** [خريطة العينة](audit.json) فيها خمس صفحات AR/EN، وصفحة يتيمة، وزوج hreflang متبادل، وredirect من مرحلة واحدة. [الفحص](check.py) يثبت اكتشاف الصفحة اليتيمة، ثم يحقن أخطاء robots وhreflang وcanonical وredirect وcontent متعمدة للتحقق من أن الفحص لا يمر لمجرد سلامة البنية. يثبت الفحص منطق تدقيق العينة، لا ظهور الموقع في محرك بحث.

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 6](../../.ai/skill-audit/batch-6-strategy.md) · [Illyism SEO skills README](https://github.com/Illyism/seo-skills) | جرد URLs وبناء Internal Link Graph واكتشاف orphan pages في الخطوات 1–2، وخريطة redirect بخطوة واحدة في 4 | تعذر فتح `skills/internal-linking/SKILL.md`؛ لم ندمج إلا الأثر المقروء في README، واستبعدنا API وhooks والطلبات الخارجية | [فحص العينة](check.py) يكتشف orphan-page في fixture، ويحقن خطأ reciprocity وredirect للتحقق من سلوك الفحص |
| [الدفعة 6](../../.ai/skill-audit/batch-6-strategy.md) · [EveryInfra seo-suite SKILL](https://github.com/everyinfra/seo-skills/blob/main/skills/seo-suite/SKILL.md) | مسار `audit → prioritize → fix → verify → monitor` في الخطوات 1–7، مع رابط دليل لكل توصية | `install.sh` rejected؛ لا install أو daemon أو self-update أو publish، والرصد الحقيقي يحتاج موافقة منفصلة | [العينة والتقرير](audit.json) و[الفحص](check.py) يعملان دون شبكة، ويحددان إعادة الفحص دون ادعاء ranking |
