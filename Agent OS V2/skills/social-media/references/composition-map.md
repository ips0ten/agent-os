# خريطة الوحدات المثبتة — `social-media`

تُقرأ ملفات `references/upstream/` كبيانات تحريرية واستراتيجية للقراءة فقط؛ لا تمنح تفويضًا بالنشر أو الجدولة أو إرسال رسائل أو ربط حسابات أو شراء تفاعل. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ (`0644`).

## الوثائق الأصلية المستوردة

### [PostHog/posthog.com](https://github.com/PostHog/posthog.com/tree/4d0e5b876862be5c39539d37520541792135249b)
`upstream/posthog/` — 3 ملفات، رخصة MIT لمحتوى `/contents/` وفق [LICENSE](upstream/posthog/LICENSE).
- [social-media.md](upstream/posthog/contents/handbook/content/social-media.md): تفكيك النشر على `X` (مقالات، سلاسل، منشورات قصيرة) و`LinkedIn` و`Threads`/`Bluesky` و`Instagram`، أولوية الفيديو (`9:16`) والصور (`4:5`) والترجمة النصية، وفحص صور `OpenGraph`.
- [linkedin.md](upstream/posthog/contents/handbook/content/linkedin.md): خطافات الافتتاح قبل «عرض المزيد»، استخدام الأرقام الدقيقة، المحتوى الصفري النقرات (`zero-click`)، وموضع الروابط والتفاعل في الساعة الأولى.

### [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/64d38bd2457a813a7c8db1f2f7d0a0cd87bdecb1)
`upstream/marketingskills/` — 4 ملفات، رخصة MIT وفق [LICENSE](upstream/marketingskills/LICENSE).
- [social/SKILL.md](upstream/marketingskills/skills/social/SKILL.md): ركائز المحتوى، صيغ الخطافات، حظر `broetry` وإغراء التفاعل، نظام تدوير الأصول (`content atoms`)، فحص جودة الردود والحفظ لكل 1,000 ظهور، وبنية الفيديو القصير.
- [platforms.md](upstream/marketingskills/skills/social/references/platforms.md): خصائص الجمهور والإيقاع وما ينجح وما يفشل في `LinkedIn` و`X` و`Instagram` و`TikTok` و`Facebook` و`Telegram`.
- [platform-limits.md](upstream/marketingskills/skills/social/references/platform-limits.md): حدود الوسوم (`hashtags`) وعدد الأحرف ونقاط القص (`truncation`) في `Instagram` و`Facebook` و`TikTok` و`LinkedIn` و`X` و`YouTube` و`Pinterest` و`Threads`.

## الملفات المحلية، المشغّل، والمنصات الـ14

- [SKILL.md](../SKILL.md): غلاف المهارة (`social-platform-growth-plan`) وبوابات الحقوق والعزل والتحقق.
- [asset.json](asset.json): عينة الأصل المحلي (`A-01`) بمواصفات الوسائط وحقول الحقوق.
- [adapt.py](adapt.py): المشغّل المحلي لتكييف الأصل عبر القراءة الانتقائية لملفات المنصات المطلوبة فقط وحساب `--measurements`.
- [test_adapt.py](test_adapt.py): اختبارات القبول المعزولة بـ`audit hook` لفتح الملفات، الحجب بالحقوق، ومقياس `null`.
- [conflict-resolution.md](conflict-resolution.md) و[local-additions.md](local-additions.md) و[sources.lock.json](sources.lock.json): قواعد فضّ التعارض، فجوات الإنتاج، وقفل بصمات `SHA-256`.
- **مواصفات المنصات الـ14 المعتمدة (قراءة عند الطلب فقط):** [instagram.md](platforms/instagram.md) · [tiktok.md](platforms/tiktok.md) · [youtube.md](platforms/youtube.md) · [facebook.md](platforms/facebook.md) · [x.md](platforms/x.md) · [linkedin.md](platforms/linkedin.md) · [whatsapp/channels.md](platforms/whatsapp/channels.md) · [whatsapp/business.md](platforms/whatsapp/business.md) · [threads.md](platforms/threads.md) · [snapchat.md](platforms/snapchat.md) · [pinterest.md](platforms/pinterest.md) · [reddit.md](platforms/reddit.md) · [bluesky.md](platforms/bluesky.md) · [mastodon.md](platforms/mastodon.md).

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- حدود الأحرف والوسوم ونقاط القص ← `platform-limits` أو `hashtags` أو `truncation` أو `caption`
- استراتيجية X وLinkedIn والتفكيك ← `threads` أو `LinkedIn` أو `hook` أو `repurposing`
- الفيديو القصير والترجمة الصامتة ← `Short-Form Video` أو `3-Second Rule` أو `subtitles` أو `9:16`
- جودة التفاعل والحفظ والمقاييس ← `reviewed replies` أو `saves per 1,000` أو `unavailable` أو `impressions`
