# فضّ التعارض وحدود التشغيل — `social-media`

المراجع تحت `references/upstream/` بيانات تحريرية واستراتيجية للقراءة فقط؛ لا تمنح صلاحية فتح حسابات أو جدولة أو نشر عبر `Typefully` أو `Buffer` أو `MCP` أو `Make` أو `Slack` أو إرسال رسائل جماعية أو شراء تفاعل.

## 1. تعارض المواصفات الرسمية مع الإرشادات العامة
- **أولوية المواصفة الموثقة في `references/platforms/`:** تتفوق الوصفات الموثقة الـ14 (مثل [instagram.md](platforms/instagram.md)، [tiktok.md](platforms/tiktok.md)، [youtube.md](platforms/youtube.md)، [whatsapp/channels.md](platforms/whatsapp/channels.md)، [whatsapp/business.md](platforms/whatsapp/business.md)) على أي قاعدة عامة في [platforms.md](upstream/marketingskills/skills/social/references/platforms.md) أو [platform-limits.md](upstream/marketingskills/skills/social/references/platform-limits.md) أو [social-media.md](upstream/posthog/contents/handbook/content/social-media.md).
- **أولوية عزل القراءة (`adapt.py`):** يفتح [adapt.py](adapt.py) ملف المنصة المطلوبة فقط (مختبَر بـ`audit hook` في [test_adapt.py](test_adapt.py)). لا يجوز قراءة جميع ملفات المنصات دفعة واحدة أو تمرير قسم منصة إلى منصة أخرى أو قبول منصة `Telegram` غير المغطاة في `PLATFORMS`.

## 2. تعارض النشر الآلي والقياسات
- **تجاهل أتمتة الجدولة والردود:** تذكر المصادر المستوردة روتين تعليقات يومي وإرسال `DMs` وجدولة عبر `MCP`/API وتنشيط الموظفين. **القرار المحلي:** تقتصر هذه المهارة على مسودات محلية للمراجعة (`مسودة للمراجعة` أو `مسودة محجوبة`) دون أي فعل شبكي أو أتمتة ردود أو رسائل.
- **حالات واجهة المنصة مقابل النشر الفعلي:** إشارة `FINISHED` في Instagram أو `308 Resume Incomplete` في YouTube أو `SEND_TO_USER_INBOX` في TikTok لا تعني «منشوراً عاماً»؛ تظل الحالات الوسيطة أو المجهولة غير منشورة ولا تُعيد استدعاء النشر.
- **قياس المنصات المنفصل:** لا تحسب `Engaged views / Views` في YouTube بدل `How viewers engaged`، ولا تخلط `saved / reach` مع `share_count / view_count`؛ غياب الحقل أو صفر المقام يعطي `null` («غير متاح») لا `0`.

## 3. تعارض حدود الملكية مع المهارات الأخرى
- تملك هذه المهارة `social-platform-growth-plan` (تكييف أصل معتمد لمنصة محددة ومقياسها الخاص).
- كتابة أصل الحملة من الصفر وتطوير رسائلها ثنائية اللغة يملكه [marketing-content](../../marketing-content/SKILL.md).
- تصميم الهوية البصرية وأصول الشعار ونظام الألوان يملكه [brand-and-visual-design](../../brand-and-visual-design/SKILL.md).
- تحليلات القمع خارج المنصة وتجارب التطبيق يملكها [growth-cro-and-analytics](../../growth-cro-and-analytics/SKILL.md).

| موضع التعارض | المصدر الأعلى أولوية | القرار التنفيذي |
|---|---|---|
| الجدولة الآلية أو `DMs` | قواعد Agent OS المحلية | مسودات محلية للمراجعة بلا شبكة أو إرسال |
| حدود `Telegram` أو توصيات عامة | `references/platforms/*.md` و`adapt.py` | قبول الـ14 منصة المسجلة فقط ورفض الباقي |
| قياس مفقود أو مقام صفري | [adapt.py](adapt.py) | إرجاع `null` («غير متاح») دون تقريب لصفر |
