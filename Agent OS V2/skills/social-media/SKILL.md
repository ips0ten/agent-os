---
name: social-media
description: تكييف أصل محتوى معتمد لمنصة اجتماعية محددة، مع مسودة توزيع وتجربة نمو ومقياس نجاح خاص بالمنصة.
composition: upstream-first
---

# خطة نمو على منصة اجتماعية (`social-platform-growth-plan`)

المخرج الرئيسي `social-platform-growth-plan`. «كيّف هذا الدرس لـInstagram وYouTube» / “Adapt this approved clip for TikTok.” أصل الحملة من اختصاص [marketing-content](../marketing-content/SKILL.md)، والهوية البصرية من اختصاص [brand-and-visual-design](../brand-and-visual-design/SKILL.md)، وتجربة التحويل خارج المنصة من اختصاص [growth-cro-and-analytics](../growth-cro-and-analytics/SKILL.md).

## 1. تثبيت الأصل والحقوق وشروط الإتاحة

1. ثبّت الأصل وحقائقه وجمهوره وسوقه وحقوق الصورة والصوت والنص لكل وجهة. استوضح ما يؤثر على الخطة دون افتراض.
2. عند غياب حق (`مملوك` أو `مرخّص للوجهات المطلوبة`) أو شرط إتاحة مؤثّر، سلّم مسودة محجوبة مع الشرط المفقود؛ ويبقى `whatsapp-business` محجوبًا محليًا حتى إثبات موافقة المستلمين.
3. راجع ضوابط الخطافات والترجمة الصامتة (`80%` مشاهدة صامتة) وبنية الفيديو القصير في [مرجع Social](references/upstream/marketingskills/skills/social/SKILL.md) و[دليل PostHog الاجتماعي](references/upstream/posthog/contents/handbook/content/social-media.md).
4. احذف `broetry` (جملة قصيرة في كل سطر) وإغراء التفاعل (`Agree?` / `Thoughts?`) والشرطات الطويلة ورموز القوائم المبالغ فيها من المسودات.

## 2. القراءة الانتقائية للمنصات الـ14 وحدودها

1. اقرأ الأقسام المطلوبة فقط من المنصات الـ14 المعتمدة: [Instagram](references/platforms/instagram.md)، [TikTok](references/platforms/tiktok.md)، [YouTube](references/platforms/youtube.md)، [Facebook](references/platforms/facebook.md)، [X](references/platforms/x.md)، [LinkedIn](references/platforms/linkedin.md)، [قنوات WhatsApp](references/platforms/whatsapp/channels.md)، [WhatsApp Business](references/platforms/whatsapp/business.md)، [Threads](references/platforms/threads.md)، [Snapchat](references/platforms/snapchat.md)، [Pinterest](references/platforms/pinterest.md)، [Reddit](references/platforms/reddit.md)، [Bluesky](references/platforms/bluesky.md)، [Mastodon](references/platforms/mastodon.md).
2. ارفض الوجهة غير المغطاة (مثل `Telegram` أو `myspace`) بدل إسقاط قواعد منصة أخرى عليها. لكل وجهة مسودة مستقلة من الأصل نفسه؛ لا تمرّر قسم وجهة إلى أخرى.
3. في WhatsApp: `whatsapp-channels` للنشر لقائمة المتابعين، و`whatsapp-business` لرد نصي فردي بموافقة المستلم؛ لا يستبدل أحدهما بالآخر.
4. التزم بنقاط القص وحدود الوسوم في [حدود المنصات](references/upstream/marketingskills/skills/social/references/platform-limits.md)، وخصائص التوزيع في [استراتيجيات المنصات](references/upstream/marketingskills/skills/social/references/platforms.md) و[دليل LinkedIn](references/upstream/posthog/contents/handbook/content/linkedin.md) مع أولوية المواصفة الرسمية في `references/platforms/`.

## 3. التغليف والتجربة والمشغّل المحلي

1. سلّم لكل وجهة هدفاً وتغليفاً وتوزيعاً مقترحاً وبوابة مراجعة ومقياساً بنافذة `7` أيام. افصل القاعدة الموثقة عن فرضية الانتشار، واختبر عاملاً واحداً.
2. لا تفسّر غياب القياس على أنه صفر (`percent: null` يعني «غير متاح»)، ولا تعامل مقارنة المنصات على أنها تجربة سببية.
3. هذه الشريحة محلية فقط: لا شبكة، حساب، نشر، رسائل، شراء تفاعل أو أتمتته. لا تتوسع إلى إجراء حي حتى لو طلبت المسودة خياراته.
4. استخدم [عينة الأصل](references/asset.json) و[المشغّل المحلي](references/adapt.py) و[اختبار القبول](references/test_adapt.py). الوجهات الـ14 المتاحة في المشغّل: `instagram` و`tiktok` و`youtube` و`facebook` و`x` و`linkedin` و`whatsapp-channels` و`whatsapp-business` و`threads` و`snapchat` و`pinterest` و`reddit` و`bluesky` و`mastodon`.
5. المشغّل يكيّف بطاقة الأصل ولا يفحص ملف الوسائط، ويستقبل اختيارياً `--measurements` مع JSON مفصول حسب المنصة للسبعة أيام الأولى؛ من جذر V2:

```sh
python3 -B skills/social-media/references/adapt.py skills/social-media/references/asset.json instagram youtube facebook x linkedin whatsapp-channels whatsapp-business
python3 -B -m unittest discover -s skills/social-media/references -v
```

## 4. حدود الاستيراد وبوابة القبول

- ابدأ من [خريطة التركيب](references/composition-map.md) لاسترجاع حدود المنصات والوسوم عبر `agent_os_search` و`offset`.
- عند تعارض الأتمتة أو الإرشادات العامة مع المواصفات الـ14 طبّق [فضّ التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لفحص بوابات الحقوق وعتبات القص والردود المراجعة.
- تحقّق من بصمات النسخ في [قفل المصادر](references/sources.lock.json).
- يُرفض التسليم إذا خُلطت قواعد منصتين، أو أُعيد تدوير مقياس غير متاح كصفر، أو عُدّت حالة المعالجة (`FINISHED` / `308`) نشراً فعلياً.
- لا تساوِ بين معدل الحفظ على Instagram ومعدل المشاركة على TikTok أو نسبة البقاء في YouTube؛ لكل منصة نافذة ومقياس مستقلان.
- افحص جودة التفاعل بطرح السبام والردود الذاتية الموثقة (`reviewed_replies`) مع إبقاء العدد الخام ظاهراً.

## 5. أمثلة عربية / English

- **AR:** «كيّف المادة المعتمدة لـInstagram Reels وYouTube Shorts وحدد مقياس كل منصة في نافذة 7 أيام دون نشر».
- **AR (WhatsApp):** «أعدّ مسودتين مستقلتين لـ`whatsapp-channels` و`whatsapp-business` مع الحفاظ على حجب الرد الفردي عند غياب الموافقة».
- **AR (جودة التفاعل):** «افصل الردود المراجعة عن السبام واحسب الحفظ لكل 1,000 ظهور مع إبقاء النقص `غير متاح`».
- **EN:** “Adapt the approved `A-01` asset for TikTok and LinkedIn separately, isolating each platform read and returning `null` when metrics are missing.”
- **EN (Negative gate):** “Block every platform draft when `rights.audio` is unverified and reject unsupported destinations before reading any platform spec.”
- **EN (WhatsApp split):** “Keep `whatsapp-business` blocked even with delivery metrics while allowing `whatsapp-channels` draft review.”

## 6. حالات الحافة والرفض السريع

- **وجهة غير مغطاة (مثل `Telegram` أو `myspace`):** يرفضها المشغّل برمز خروج `2` قبل قراءة أي ملف منصة.
- **حقوق صورة أو صوت أو نص غير مؤكدة:** تتحول كل المسودات إلى `مسودة محجوبة: حقوق الأصل غير مؤكدة` حتى تثبيت الحقوق.
- **صفر مقام أو حقل مفقود في القياس:** يُعاد `percent: null` («غير متاح») ولا يُقرب إلى صفر أو مقياس بديل.
- **مقاطع فيديو صامتة أو قص مربع:** ثبّت ترجمة الشاشة (`2` سطر، `3–5` كلمات) وافحص مقروئية غلاف `9:16` داخل قص `1:1`.
- **طلب جدولة أو ردود آلية أو `DMs`:** يُحجب التنفيذ الحي وتُسلّم المسودات للمراجعة البشرية فقط.

## Merged Sources & Blind-Spots Added

- [تدقيق المصادر](../../.ai/skill-audit/SOCIAL-MEDIA-SOURCES.md): أخذنا من Mixpost Lite نسخةً صريحة لكل وجهة ونتيجةً مستقلة، دون وراثة الرجوع الصامت للأصل أو اعتبار Lite ناشراً للمنصات الثلاث. يغطي اختبار الأصل الواحد فرق الهدف والتغليف والمقياس وفتح الأقسام الفعلي.
- من Postiz أخذنا فصل التهيئة عن تأكيد الإتاحة في قوائم المراجعة، لا الكود أو صلاحياته أو أي تنفيذ للنشر. وثائق المنصات هي المرجع للمواصفات؛ لا إثبات للإتاحة حسب الحساب أو السوق، أو لاجتياز معاينة وسائط حقيقية، أو لأثر الوصفات على النمو.
- من [PostHog Social Handbook](references/upstream/posthog/contents/handbook/content/social-media.md) و[marketingskills/social](references/upstream/marketingskills/skills/social/SKILL.md) أخذنا معايير الخطافات، الترجمة الصامتة، حدود القص، وفصل جودة الردود عن العدّ الخام دون أي أتمتة جدولة أو تفاعل.
