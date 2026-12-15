---
name: seo
description: تدقيق تقني ومحتوائي للظهور العضوي يربط robots وsitemap وcanonical وhreflang والروابط الداخلية وخريطة redirects بأدلة قابلة لإعادة الفحص.
composition: upstream-first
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

## فرز خلل الفهرسة
- ثبّت عنوان الطلب والاستجابة النهائية ونوع الزاحف وتاريخ الالتقاط قبل المقارنة.
- ابدأ بالاتصال والحالة ثم قابلية الزحف ثم قابلية الفهرسة، وأخيرًا اختيار العنوان الأساسي.
- لا تفسّر منع الزحف على أنه إزالة من الفهرس؛ قد يُعرف العنوان من روابط خارجية.
- إذا حُجب الجلب فلا تدّعِ أن الزاحف شاهد `noindex` في الصفحة.
- افحص الترويسات لكل استجابة؛ قد تضيف شبكة التوزيع توجيهًا لا يظهر في القالب.
- ميّز النص الخام عن DOM المعروض عند اختلاف روابط التنقل بعد تشغيل JavaScript.
- خزّن نسخة من الدليل قبل اقتراح تغيير القالب، واحذف معلمات الجلسة من التقرير.

## بوابة ترحيل ثنائي اللغة
- ابنِ صفًا لكل عنوان قديم مع الوجهة المقصودة وسبب التكافؤ الدلالي.
- افصل تحويل النطاق عن تحويل المسار لتحديد مصدر القفزة الزائدة.
- تحقّق من ثبات اللغة عند الجلب دون ملفات تعريف ارتباط أو تفضيل لغة.
- لا توحّد ترجمتين كاملتين تحت رابط أساسي بلغة واحدة لمجرد تطابق معرّف المنتج.
- اختبر الروابط الذاتية والمتبادلة في مجموعة اللغات وأدرج صفحات الغياب الحقيقي.
- عند وجود `x-default` افحص وجهة من لم يطابق لغة، ولا تخلطها مع أصل المجموعة.
- صنّف الصفحات المحذوفة بلا بديل مستقلًا عن الصفحات المنقولة.
- افحص اتساق الروابط الداخلية وخريطة الموقع مع الوجهة، لا نجاح التحويل وحده.

## قبول الإصلاح
- أعِد فحص مثال موجب وآخر سليم من القالب ذاته بعد كل تغيير مقترح.
- إذا اختفى الخطأ من الصفحة وبقي في ترويسة الاستجابة، أبقِ النتيجة مفتوحة.
- قارن أعداد الحالات على نفس قائمة العناوين؛ تغيّر العينة ليس تحسنًا.
- أرفق مخرجات `python3 -B skills/seo/check.py` باعتبارها اختبارًا محليًا لا تقرير زحف.
- لا تغلق أثر الفهرسة الفعلي قبل دليل مؤرخ من المشرف أو بيانات محرك البحث.

## مسارات الشاهد
- [الرابط الأساسي](references/upstream/developer.chrome.com/site/en/docs/lighthouse/seo/canonical/index.md): افحص عنوان الوجهة لا عدد الوسوم فقط.
- [بدائل اللغة](references/upstream/developer.chrome.com/site/en/docs/lighthouse/seo/hreflang/index.md): اختبر مرجع العودة إلى النسخة الأصلية.
- [حظر الفهرسة](references/upstream/developer.chrome.com/site/en/docs/lighthouse/seo/is-crawlable/index.md): حدد التعليمة التي قرأها الزاحف.
- [توجيهات الاستجابة](references/upstream/content/files/en-us/web/http/reference/headers/x-robots-tag/index.md): افحص استجابة PDF بلا الاعتماد على HTML.
- [وسم الروبوت](references/upstream/content/files/en-us/web/html/reference/elements/meta/name/robots/index.md): قارن تعليمة الصفحة بترويسة HTTP.
- [إعادة التوجيه](references/upstream/content/files/en-us/web/http/guides/redirections/index.md): تتبع التحويل الدائم والمؤقت حتى النهاية.
- [علاقات الروابط](references/upstream/content/files/en-us/web/html/reference/attributes/rel/index.md): فرّق بين alternate وcanonical.
- [ترويسة الربط](references/upstream/content/files/en-us/web/http/reference/headers/link/index.md): افحص روابط الاستجابة حين تغيب عن المصدر.

راجع [خريطة المصطلحات](references/composition-map.md) و[بصمات المصدر](references/sources.lock.json) لتحديد نسخة النص.
طبّق [الحالات العملية](references/local-additions.md) وفق [قرارات التعارض](references/conflict-resolution.md).

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 6](../../.ai/skill-audit/batch-6-strategy.md) · [Illyism SEO skills README](https://github.com/Illyism/seo-skills) | جرد URLs وبناء Internal Link Graph واكتشاف orphan pages في الخطوات 1–2، وخريطة redirect بخطوة واحدة في 4 | تعذر فتح `skills/internal-linking/SKILL.md`؛ لم ندمج إلا الأثر المقروء في README، واستبعدنا API وhooks والطلبات الخارجية | [فحص العينة](check.py) يكتشف orphan-page في fixture، ويحقن خطأ reciprocity وredirect للتحقق من سلوك الفحص |
| [الدفعة 6](../../.ai/skill-audit/batch-6-strategy.md) · [EveryInfra seo-suite SKILL](https://github.com/everyinfra/seo-skills/blob/main/skills/seo-suite/SKILL.md) | مسار `audit → prioritize → fix → verify → monitor` في الخطوات 1–7، مع رابط دليل لكل توصية | `install.sh` rejected؛ لا install أو daemon أو self-update أو publish، والرصد الحقيقي يحتاج موافقة منفصلة | [العينة والتقرير](audit.json) و[الفحص](check.py) يعملان دون شبكة، ويحددان إعادة الفحص دون ادعاء ranking |
