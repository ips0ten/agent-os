# Instagram · IG-1

## قواعد موثقة

- [Meta: IG User Media](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media)، `checked_at: 2026-12-12`، أمثلة Graph API `v27.0`: نشر Reel عبر هذه الواجهة يقبل `MOV` أو `MP4`، ‏`23–60 FPS`، مدة `3s–15min` وعرضاً حتى `1920px`؛ `9:16` توصية. افحص الغلاف عمودياً ثم في قص الموجز `1:1`. هذه ليست حدود التطبيق أو الصور أو Carousel. `share_to_feed` قرار مستقل ولا يضمن الظهور في Reels.
- [Meta: Content Publishing](https://developers.facebook.com/documentation/instagram-platform/content-publishing)، `checked_at: 2026-12-12`: النطاق حسابات احترافية وصلاحيات تختلف بمسار الدخول. `FINISHED` يعني جاهزاً للنشر، لا منشوراً. [إعلان Trial Reels](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers-first-see-what-perfoms-best/)، ديسمبر 2024: يعرض لغير المتابعين أولاً، وليس خيار خصوصية. إن لم تثبت إتاحته للحساب فاقترح Reel عادياً؛ لا تفترض مشاركة تلقائية مع المتابعين.
- [Meta: Media Insights](https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media/insights) و[قيود Insights](https://developers.facebook.com/documentation/instagram-platform/insights)، `checked_at: 2026-12-12`: `reach` مستخدمون فريدون و`saved` مرات حفظ؛ استخدم بيانات الـReel نفسه. `saved / reach` معدل تشغيلي لا نسبة أشخاص حفظوا. غياب البيانات أو صفر المقام يعني «غير متاح».

## فرضية نمو وطريقة اختبارها

اجعل الأصل مرجعاً قصيراً للحفظ: غلاف يذكر عدد الفحوص، ومتن يبيّنها، وCTA للحفظ. قارن خطافي غلاف على Reels متجانسة، مع ثبات الشكل وCTA والنافذة. لا دليل أن الحفظ يرفع ترتيب التوصية.

```json
{
  "recipe": "IG-1",
  "format": "Reel",
  "goal": "زيادة حفظ الفحوص للرجوع إليها لاحقاً",
  "packaging": "غلاف: {count} فحوص — {topic}؛ ثم اعرض الفحوص بالترتيب.",
  "cta": "احفظ الفحوص للرجوع إليها عند الحاجة.",
  "distribution": "Reels؛ قرار الموجز مستقل. اقترح Trial فقط بعد التحقق من إتاحته.",
  "review": "راجع مقروئية الغلاف في قص 9:16 و1:1 وحقوق الصوت. الجاهزية لا تثبت النشر.",
  "experiment": "غيّر خطاف الغلاف وحده بين Reels متجانسة.",
  "metric": {"name": "saved / reach", "numerator": "saved", "denominator": "reach"}
}
```

## مراجعة وحدود الدليل

تحقّق يدوياً من قص الغلاف، والحقوق التجارية للصوت، والجمهور والإفصاح؛ لا تفترض إتاحة Trial حسب الحساب أو السوق. من Postiz، توثيق حالة الأثر مستقل عن التهيئة: `FINISHED` ليس إيصالاً، والأثر المجهول ليس سبب إعادة تسليم، ورابط الملف الشخصي ليس إثبات المقطع. الحالة هنا مسودة فقط؛ لا يوجد مرسل.
