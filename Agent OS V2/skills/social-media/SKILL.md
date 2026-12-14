---
name: social-media
description: تكييف أصل محتوى معتمد لمنصة اجتماعية محددة، مع مسودة توزيع وتجربة نمو ومقياس نجاح خاص بالمنصة.
---

# خطة نمو على منصة اجتماعية

المخرج `social-platform-growth-plan`. «كيّف هذا الدرس لـInstagram وYouTube» / “Adapt this approved clip for TikTok.” أصل الحملة من اختصاص `marketing-content`، والهوية وتجربة التحويل خارج المنصة ليستا من اختصاص هذه المهارة.

1. ثبّت الأصل وحقائقه وجمهوره وسوقه وحقوق الصورة والصوت والنص لكل وجهة. استوضح ما يؤثر على الخطة. عند غياب حق أو شرط إتاحة مؤثّر، سلّم مسودة محجوبة مع الشرط المفقود.
2. اقرأ الأقسام المطلوبة فقط: [Instagram](references/platforms/instagram.md)، [TikTok](references/platforms/tiktok.md)، [YouTube](references/platforms/youtube.md)، [Facebook](references/platforms/facebook.md)، [X](references/platforms/x.md)، [LinkedIn](references/platforms/linkedin.md)، [قنوات WhatsApp](references/platforms/whatsapp/channels.md)، [WhatsApp Business](references/platforms/whatsapp/business.md)، [Threads](references/platforms/threads.md)، [Snapchat](references/platforms/snapchat.md)، [Pinterest](references/platforms/pinterest.md)، [Reddit](references/platforms/reddit.md)، [Bluesky](references/platforms/bluesky.md)، [Mastodon](references/platforms/mastodon.md). ارفض الوجهة غير المغطاة بدل إسقاط قواعد منصة أخرى عليها. لكل وجهة مسودة مستقلة من الأصل نفسه؛ لا تمرّر قسم وجهة إلى أخرى. في WhatsApp: `whatsapp-channels` للنشر لقائمة المتابعين، و`whatsapp-business` لرد نصي فردي بموافقة المستلم؛ لا يستبدل أحدهما بالآخر.
3. سلّم لكل وجهة هدفاً وتغليفاً وتوزيعاً مقترحاً وبوابة مراجعة ومقياساً بنافذة محددة. افصل القاعدة الموثقة عن فرضية الانتشار، واختبر عاملاً واحداً. لا تفسّر غياب القياس على أنه صفر أو مقارنة المنصات على أنها تجربة سببية.
4. هذه الشريحة محلية فقط: لا شبكة، حساب، نشر، رسائل، شراء تفاعل أو أتمتته. لا تتوسع إلى إجراء حي حتى لو طلبت المسودة خياراته.

[عينة الأصل](references/asset.json) و[المشغّل المحلي](references/adapt.py) و[اختبار القبول](references/test_adapt.py). من جذر V2:

```sh
python3 -B skills/social-media/references/adapt.py skills/social-media/references/asset.json instagram youtube facebook x linkedin whatsapp-channels whatsapp-business
python3 -B -m unittest discover -s skills/social-media/references -v
```

الوجهات الـ14 المتاحة في المشغّل: `instagram` و`tiktok` و`youtube` و`facebook` و`x` و`linkedin` و`whatsapp-channels` و`whatsapp-business` و`threads` و`snapchat` و`pinterest` و`reddit` و`bluesky` و`mastodon`.

المشغّل يكيّف بطاقة الأصل ولا يفحص ملف الوسائط. يستقبل اختيارياً `--measurements` مع JSON مفصول حسب المنصة للسبعة أيام الأولى؛ `percent: null` يعني «غير متاح».

## Merged Sources & Blind-Spots Added

- [تدقيق المصادر](../../.ai/skill-audit/SOCIAL-MEDIA-SOURCES.md): أخذنا من Mixpost Lite نسخةً صريحة لكل وجهة ونتيجةً مستقلة، دون وراثة الرجوع الصامت للأصل أو اعتبار Lite ناشراً للمنصات الثلاث. يغطي اختبار الأصل الواحد فرق الهدف والتغليف والمقياس وفتح الأقسام الفعلي.
- من Postiz أخذنا فصل التهيئة عن تأكيد الإتاحة في قوائم المراجعة، لا الكود أو صلاحياته أو أي تنفيذ للنشر. وثائق المنصات هي المرجع للمواصفات؛ لا إثبات للإتاحة حسب الحساب أو السوق، أو لاجتياز معاينة وسائط حقيقية، أو لأثر الوصفات على النمو.
