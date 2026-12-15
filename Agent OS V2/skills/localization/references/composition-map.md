# خريطة القرار والبحث — localization
ابحث عن المصطلح العربي ثم نظيره الإنجليزي داخل المهارة. افتح موضع الشاهد بـ `key` و`offset` وتحقق من حدود تطبيقه.

- الاتجاه الأساسي ↔ [dir global attribute](upstream/content/files/en-us/web/html/reference/global_attributes/dir/index.md): اختر اتجاه الحاوية وفق المحتوى.
- لغة الجزء ↔ [lang global attribute](upstream/content/files/en-us/web/html/reference/global_attributes/lang/index.md): راجع مقاطع النطق بلغة أخرى.
- العزل ثنائي الاتجاه ↔ [bidirectional isolate](upstream/content/files/en-us/web/html/reference/elements/bdi/index.md): افصل أسماء العملاء عن أرقام الطلبات.
- الهوامش المنطقية ↔ [logical properties](upstream/content/files/en-us/web/css/guides/logical_properties_and_values/margins_borders_padding/index.md): اختبر البداية والنهاية بعد عكس الواجهة.
- صيغ العدد ↔ [Intl.PluralRules](upstream/content/files/en-us/web/javascript/reference/global_objects/intl/pluralrules/index.md): اربط الفئة بقالب لغوي كامل.
- التاريخ والوقت ↔ [Intl.DateTimeFormat](upstream/content/files/en-us/web/javascript/reference/global_objects/intl/datetimeformat/index.md): عيّن المنطقة الزمنية والتقويم.
- اتجاه الوثيقة ↔ [document direction](upstream/i18n-drafts/questions/qa-html-dir.en.html): ثبّت اتجاه الجذر والجداول والنماذج.
- تضمين النص المخالف ↔ [inline bidi markup](upstream/i18n-drafts/articles/inline-bidi-markup/index.en.html): افحص علامات الترقيم على حدود المقطع.
- النص بلا ترميز ↔ [strings and bidi](upstream/i18n-drafts/articles/strings-and-bidi/index.en.html): وثّق القيود حين يغيب HTML عن الإشعارات.

## أصول الفحص المحلي
- [سجل النسخ والبصمات](sources.lock.json) — راجع `commit` و`files` قبل أي تحديث.
- [تطبيقات محلية](local-additions.md) — الحالات الحدية.
- [فض التعارض](conflict-resolution.md) — ما يسبق توصية الناشر.
- [check.py](../check.py) — فحص السلوك على العينة.
- [glossary.json](../glossary.json) — مدخل محلي للفحص، لا بيانات ميدانية.
- [sample.html](../sample.html) — مدخل محلي للفحص، لا بيانات ميدانية.
