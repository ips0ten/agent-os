# خريطة القرار والبحث — seo
ابحث عن المصطلح العربي ثم نظيره الإنجليزي داخل المهارة. افتح موضع الشاهد بـ `key` و`offset` وتحقق من حدود تطبيقه.

- الرابط الأساسي ↔ [canonical links](upstream/developer.chrome.com/site/en/docs/lighthouse/seo/canonical/index.md): افحص عنوان الوجهة لا عدد الوسوم فقط.
- بدائل اللغة ↔ [hreflang](upstream/developer.chrome.com/site/en/docs/lighthouse/seo/hreflang/index.md): اختبر مرجع العودة إلى النسخة الأصلية.
- حظر الفهرسة ↔ [blocked from indexing](upstream/developer.chrome.com/site/en/docs/lighthouse/seo/is-crawlable/index.md): حدد التعليمة التي قرأها الزاحف.
- توجيهات الاستجابة ↔ [X-Robots-Tag](upstream/content/files/en-us/web/http/reference/headers/x-robots-tag/index.md): افحص استجابة PDF بلا الاعتماد على HTML.
- وسم الروبوت ↔ [robots meta tag](upstream/content/files/en-us/web/html/reference/elements/meta/name/robots/index.md): قارن تعليمة الصفحة بترويسة HTTP.
- إعادة التوجيه ↔ [HTTP redirections](upstream/content/files/en-us/web/http/guides/redirections/index.md): تتبع التحويل الدائم والمؤقت حتى النهاية.
- علاقات الروابط ↔ [rel](upstream/content/files/en-us/web/html/reference/attributes/rel/index.md): فرّق بين alternate وcanonical.
- ترويسة الربط ↔ [Link header](upstream/content/files/en-us/web/http/reference/headers/link/index.md): افحص روابط الاستجابة حين تغيب عن المصدر.

## أصول الفحص المحلي
- [سجل النسخ والبصمات](sources.lock.json) — راجع `commit` و`files` قبل أي تحديث.
- [تطبيقات محلية](local-additions.md) — الحالات الحدية.
- [فض التعارض](conflict-resolution.md) — ما يسبق توصية الناشر.
- [audit.json](../audit.json) — مدخل محلي للفحص، لا بيانات ميدانية.
- [check.py](../check.py) — فحص السلوك على العينة.
