# TikTok · TT-1

## قواعد موثقة

- [TikTok: Media Transfer Guide](https://developers.tiktok.com/docs/en/content-posting-api-media-transfer-guide)، نسخة الصفحة `2026-11-26`: في Content Posting API يوصى بـ`MP4/H.264`؛ الفيديو `23–60 FPS` و`360–4096px` لكل بُعد. سقف `10min` لمرحلة `initialize Upload Video`، لا لكل حساب. [Query Creator Info](https://developers.tiktok.com/docs/en/content-posting-api-reference-query-creator-info)، `checked_at: 2026-12-12`، يعيد `max_video_post_duration_sec` وخيارات الخصوصية للحساب. لا تنطبق هذه الأرقام على الصور؛ `9:16` خيار للوصفة لا شرط API.
- [Direct Post](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post)، `checked_at: 2026-12-12`، يقصر العملاء غير المدققين على المشاهدة الخاصة. [Content Sharing Guidelines](https://developers.tiktok.com/docs/en/content-sharing-guidelines)، نسخة الصفحة `2026-11-30`، لا تقبل أداة Direct Post داخلية لحسابات الفريق، وتطلب موافقة واختيار خصوصية دون افتراض وإفصاحاً تجارياً؛ وتحظر على تطبيق التكامل إضافة علامات أو نص ترويجي إلى المادة نفسها.
- [معايير For You](https://www.tiktok.com/safety/en/policies-and-engagement/fyf-standards)، `valid_from: 2026-09-24`: وجود الفيديو لا يثبت أهليته لـFor You. راجع [سياسة الأصالة](https://www.tiktok.com/safety/en/policies-and-engagement/integrity-authenticity)، `checked_at: 2026-12-12`؛ لا تفاعل مزيف. [Display API Video Object](https://developers.tiktok.com/docs/en/tiktok-api-v2-video-object)، نسخة الصفحة `2026-11-26`: ‏`share_count / view_count` أحداث لكل مشاهدة، لا لكل مشاهد فريد؛ ليس مكافئاً لمعدل Instagram.

## فرضية نمو وطريقة اختبارها

ابدأ بخطأ مرئي وأظهر إصلاحه قبل شرح الفحوص. اختبر الخطاف المرئي وحده مع ثبات الوصف وCTA والنافذة؛ أهلية For You لا تكشف ترتيب العرض. إذا غاب عداد أو كان المقام صفراً فالمعدل غير متاح.

```json
{
  "recipe": "TT-1",
  "format": "فيديو عمودي 9:16 (اختيار تحريري)",
  "goal": "زيادة مشاركة إصلاح واضح مع الآخرين",
  "packaging": "ابدأ بإظهار الخطأ: {problem}؛ ثم أظهر الإصلاح والنتيجة: {result}.",
  "cta": "شارك الإصلاح مع شخص يواجه المشكلة نفسها.",
  "distribution": "مسودة فيديو لـTikTok؛ راجع أهلية For You دون افتراض ظهور. لا تختر Direct Post داخلياً.",
  "review": "تحقّق من حق الصوت والإفصاح وخيارات الحساب، ولا تفترض خصوصية عامة.",
  "experiment": "غيّر الخطاف المرئي وحده وثبّت الوصف والفعل المطلوب.",
  "metric": {"name": "share_count / view_count", "numerator": "share_count", "denominator": "view_count"}
}
```

## مراجعة وحدود الدليل

استخدم أصلاً نظيفاً بلا علامة غير مرخصة. لم تتحقق خيارات الأسواق والحسابات أو إتاحة صوت بعينه. [Get Post Status](https://developers.tiktok.com/docs/en/content-posting-api-reference-get-video-status)، `checked_at: 2026-12-12`: `SEND_TO_USER_INBOX` ينتظر المالك و`PUBLISH_COMPLETE` وحده لا يثبت الإتاحة العامة. من Postiz، النقل والفحص مرحلتان؛ المهلة المجهولة لا تبرر إعادة التسليم. الحالة هنا مسودة فقط.
