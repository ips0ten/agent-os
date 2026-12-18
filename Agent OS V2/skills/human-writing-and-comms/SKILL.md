---
name: human-writing-and-comms
description: رسالة أو مذكرة تنفيذية ثنائية اللغة بأسلوب بشري مباشر خالٍ من نبرة الذكاء الاصطناعي والحشو.
composition: upstream-first
---

# الكتابة البشرية والمراسلات التنفيذية (`human-writing-and-comms`)

للتسليم السينمائي اختر [كتابة السيناريو](references/cinema-screenwriting.md).

لكتابة السيناريو اختبر ضرورة المشهد والنص الضمني في [ورشة إخراج الفيلم](../video-production/references/film.md).

معرّف المخرج الرئيسي `executive-comms-draft`. لا يملك العرض التجاري ([sales-proposals](../sales-proposals/SKILL.md) / `commercial-proposal`)، ولا حملة التسويق ([marketing-content](../marketing-content/SKILL.md) / `campaign-content-pack`)، ولا توطين الواجهات ([localization](../localization/SKILL.md) / `bilingual-localization-pack`)، ولا تنسيق الملفات المكتبية ([document-suite](../document-suite/SKILL.md) / `office-document`).

## 1. تقديم القرار والوضوح البنيوي (`Plain Language`)

1. ابدأ المذكرة بالقرار أو الطلب المباشر في السطر الأول (`above the fold`)، ورتّب البقية للمسح البصري السريع وفق [صوت العلامة البسيط](references/upstream/microsoft-style-guide/styleguide/brand-voice-above-all-simple-human.md) و[المحتوى القابل للمسح](references/upstream/microsoft-style-guide/styleguide/scannable-content/index.md).
2. اجعل الفاعل البشري أو المؤسسي صريحاً وبصيغة المبني للمعلوم، واختر أفعالاً دقيقة وجملًا موجزة وفق [الكلمات البسيطة والجمل الموجزة](references/upstream/microsoft-style-guide/styleguide/word-choice/use-simple-words-concise-sentences.md).
3. التزم بالنبرة العالمية الواضحة وضبط التنبيهات وتجنّب التعابير الإقليمية المبهمة وفق [دليل أسلوب GitHub Docs](references/upstream/github-docs/content/contributing/style-guide-and-content-model/style-guide.md).
4. احصر كل فقرة في `3–5` أسطر (حد أقصى `7`) مع فكرة واحدة واضحة لكل جملة وعناوين فرعية تقود إلى الإجراء التالي.
5. استبدل التراكيب المطوّلة والأفعال الضعيفة («من أجل»، «القيام بـ»، `in order to`، `make use of`) بفعل واحد دقيق ومباشر.

## 2. إزالة النبرة الآلية (`stop-slop` بالعربية والإنجليزية)

1. احذف عبارات الافتتاح الجاهزة والحشو والمصطلحات المستهلكة والظروف الفارغة («في ظل التحولات الرقمية المتسارعة...»، «ركيزة استراتيجية»، `delve`، `testament`، `tapestry`) وفق [قائمة العبارات المحظورة](references/upstream/stop-slop/references/phrases.md).
2. اكسر التناقض الثنائي المفتعل («لا يقتصر الأمر على X بل يتعداه إلى Y»، `It's not just X, it's Y`)، والـ`rule of three` المتماثلة، والوكالة الزائفة (`false agency`) وفق [التراكيب الممنوعة](references/upstream/stop-slop/references/structures.md).
3. احذف الجمل التقريرية الغامضة («الأسباب هيكلية»، `The implications are significant`) والتعليق الذاتي (`Here's what matters`، «سنتناول لاحقاً») واستبدلها بالسبب والنتيجة مباشرة.
4. نوّع إيقاع الجمل بمزج الجمل القصيرة المباشرة (`6–10` كلمات) مع الجمل التوضيحية (`14–20` كلمة) وتجنّب تكرار ثلاث جمل متتابعة بالطول نفسه.
5. قيّم المسودة ذاتياً على محاور `stop-slop` الخمسة (المباشرة، الإيقاع، الثقة، الأصالة، الكثافة) وأعد التنقيح حتى تتجاوز عتبة `35/50`.

## 3. حفظ الحقائق والأرقام ومقارنة التنقيح

1. حافظ على جميع التواريخ والأرقام والمدد والمسؤولين والقيود كما وردت في المصدر حرفياً دون اختلاق أو تحريف أو تخفيف مخلٍّ.
2. في المذكرات ثنائية اللغة (AR/EN)، وحّد التواريخ بصيغة ISO (`2026-12-20`) والأرقام اللاتينية في النسختين لمنع ارتباك `BiDi`.
3. عند نقل تحذيرات تشغيلية أو مخاطر فقدان بيانات، افصل التنبيهات الحرجة (`Warning`/`Caution`) بإيجاز دون تكديس تنبيهين متتاليين.
4. عند تنقيح نص مثقل بالحشو، أرفق موجز تغييرات أو جدول مطابقة يثبت إزالة العبارات الآلية وبقاء جميع الحقائق الثابتة سليمة.

## 4. التحقق المحلي وبوابة القبول

1. ابدأ من [خريطة التركيب](references/composition-map.md) للوصول إلى بنود الأسلوب والحشو عبر `agent_os_search` و`offset` عند الحاجة.
2. عند تعارض قواعد الاختصار مع دقة الحقائق أو السجل التنفيذي الرسمي أو تداخل المخرجات طبّق [قواعد التعارض](references/conflict-resolution.md).
3. راجع [الإضافات المحلية](references/local-additions.md) لرصد القوالب العربية الآلية وفخاخ الأرقام ثنائية الاتجاه، وتحقّق من بصمات المراجع في [قفل المصادر](references/sources.lock.json).
4. تُرفض مسودة `executive-comms-draft` إذا بدأت بتمهيد إنشائي يؤخر القرار، أو احتوت نمطاً من `BANNED_SLOP_PATTERNS`، أو أسقطت حقيقة أو رقماً مطلوباً، أو أخفت الفاعل خلف صيغة مجهول.
5. عند عدم كفاية مدخلات القرار أو وجود ادعاء يحتاج سنداً غير متوافر، ارجع إلى [شجرة القرار](../../config/decision-forks.json) وصنّف البند الناقص صراحةً كـ`UNVERIFIED`.
6. شغّل [فاحص خلو النص من الحشو](references/check_human_writing.py) و[اختباراته](references/test_human_writing.py) للتحقق من غياب العبارات المحظورة وبقاء الحقائق الثابتة:

```sh
python3 -B -m unittest discover -s skills/human-writing-and-comms/references -v
```

## 5. أمثلة عربية / English

- **AR:** «اكتب مذكرة تنفيذية لمدير التقنية تشرح تأجيل الإطلاق بأسلوب بشري واضح بلا حشو».
- **AR (إعادة صياغة نص آلي):** «نقّح هذه الفقرة المليئة بـ"لا يقتصر الأمر على" و"ركيزة استراتيجية" واحفظ تاريخ `2026-12-20` ومدة `15 دقيقة` والمسؤول حرفياً».
- **AR (خبر سلبي أو اعتذار):** «صغ رسالة عميل تعلن توقف الصيانة القسري لمدة `15 دقيقة` دون مقدمات إنشائية».
- **EN:** “Draft an executive memo explaining the launch delay in plain, human English without AI clichés.”
- **EN (De-slop rewrite):** “Rewrite this status update removing binary contrasts, adverbs, and false agency while keeping all dates and owners verbatim.”

## 6. حالات الحافة والرفض السريع

- **غياب سبب التأجيل في مدخل المستخدم:** لا تخترع تبريراً؛ اذكر القرار والأثر والخطوة التالية وسجّل السبب الناقص كـ`UNVERIFIED`.
- **تعارض الاختصار مع دقة الأرقام:** احتفظ بالوحدة والرقم وتاريخ ISO كما هي ولا تستبدلها بعبارات تقريبية مثل «قريباً» أو «توقف وجيز».
- **طلب يتضمن تسعيراً أو منشورات إطلاق أو توطين واجهة:** سلّم المذكرة التنفيذية وحدها وأحِل التسعير إلى `sales-proposals` والحملة إلى `marketing-content` وتوطين الشاشات إلى `localization`.
- **نبرة ودودة مفرطة في مذكرة مجلس إدارة عربية:** أبقِ التقديم المباشر والجمل القصيرة مع سجل عربي تنفيذي رصين خالٍ من العامية والبيروقراطية.

## أمثلة الرفض — What Bad Looks Like / AI Phrase Kill List
- اختبر الحشو على أمثلة قبل/بعد، ولا تستبدل احتمالًا بوعد أثناء الاختصار.
- طبّق [ أمثلة الرفض — What Bad Looks Like / AI Phrase Kill List ](references/production-gates.md) وسجّل الدليل والقيود قبل القبول.

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 03](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-03.md#human-writing-and-comms) · GOV.UK Style Guide، `stop-slop`، Vale، LanguageTool | تقديم القرار، فاعل صريح، وحذف التراكيب النمطية والـAI slop بالعربية والإنجليزية | أدوات التدقيق الإنجليزية وحدها لا تكشف القوالب الآلية العربية | [اختبارات الكتابة البشرية](references/test_human_writing.py) |
