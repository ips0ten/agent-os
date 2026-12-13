# YouTube · YT-1

## قواعد موثقة

- [YouTube Help: Three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en)، `checked_at: 2026-12-12`: الرفع المربع أو العمودي حتى `3min` يصنّف Shorts للقنوات القياسية من `2024-10-15`، ولقنوات الفنانين الرسمية أو المرتبطة بمالك محتوى موسيقي من `2025-12-08` بحسب الصفحة. لا تعمّم على الفيديو الطويل. تحجب المنصة Short أطول من دقيقة مع مطالبة Content ID نشطة. [Getting started](https://support.google.com/youtube/answer/10059070?hl=en)، `checked_at: 2026-12-12`، يسمّي Shorts Feed والبحث قناتين للاكتشاف، لا يضمن الظهور فيهما.
- [Video privacy](https://support.google.com/youtube/answer/157177?hl=en)، `checked_at: 2026-12-12`: `Unlisted` لكل من يحمل الرابط ويمكنه مشاركته، وليس `Private`. [سياسة تحقيق الدخل](https://support.google.com/youtube/answer/1311392?hl=en)، تحديث `2025-07-15`: قيود `reused content` منفصلة عن حقوق النشر، وليست إذن رفع أو ضمان توصية. ثبّت حق إعادة الاستخدام والصوت، والجمهور وإعداد الأطفال والإفصاح دون قيمة خصوصية افتراضية.
- [Content performance](https://support.google.com/youtube/answer/12220281?hl=en)، `checked_at: 2026-12-12`: خذ نسبة البقاء بعد الثواني الأولى من `How viewers engaged` في Studio. `Engaged views` يستبعد الحلقات، بينما `Views` يحسب البدء أو الإعادة دون حد أدنى منذ `2025-03-31` وفق [Getting started](https://support.google.com/youtube/answer/10059070?hl=en). لا تحسب قسمة العدادين بدلاً منها.

## فرضية نمو وطريقة اختبارها

عبّر عن السؤال الذي يجيب عنه الفيديو بعنوان بحثي، واعرض نتيجة الاختبار قبل خطواته. قارن العنوان وحده في حالات متجانسة؛ نتائج المقارنة التاريخية ليست سببية. لا تدّعِ توفر المقياس إذا لم يظهر في Studio.

```json
{
  "recipe": "YT-1",
  "format": "Short، إذا استوفى شروط التصنيف",
  "goal": "تحسين بقاء المشاهد بعد الثواني الأولى",
  "packaging": "عنوان سؤال: {question} افتح بالنتيجة أولاً: {result}، ثم اعرض الفحوص.",
  "cta": "طبّق الفحص وقارن نتيجتك قبل المتابعة.",
  "distribution": "مسودة لـShorts Feed والبحث دون ضمان ظهور؛ لا يحدّد المشغّل خصوصية أو إشعاراً.",
  "review": "راجع سماع نتيجة الاختبار، وحق الصوت وإعادة الاستخدام والجمهور وإعداد الأطفال.",
  "experiment": "غيّر العنوان وحده بين حالات متجانسة.",
  "metric": {"name": "How viewers engaged", "percent_field": "How viewers engaged"}
}
```

## مراجعة وحدود الدليل

لم تُتحقق إتاحة غلاف مخصص أو خيارات كل قناة أو سوق. من Postiz أخذنا فصل المعالجة عن تأكيد الإتاحة، لا إعدادات إشعار المشتركين. [Google: Resumable upload](https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol) و[videos.insert](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert)، تحديث `2026-12-03`: ‏`308` يعني استمرار الرفع ولا يثبت الإتاحة؛ حذف `status.privacyStatus` من طلب الرفع يعطي `public`. لا طلب رفع في هذه الشريحة، ولا إيصال نشر أو بدء جلسة ثانية عند أثر مجهول.
