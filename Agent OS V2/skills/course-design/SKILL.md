---
name: course-design
description: يصمم منهجاً تدريبياً يبدأ بمخرجات تعلم قابلة للملاحظة ويربط الأنشطة بالتقييم ومعايير الأداء وإتاحة الوصول.
composition: upstream-first
---

# تصميم التعليم والمنهج التطبيقي

المخرج `training-curriculum`: منهج يربط كل هدف بأداء قابل للملاحظة ونشاط تدريبي وشاهد تقييم فردي. تنظيم الفريق والجدول والمخاطر يخص [project-operations](../project-operations/SKILL.md)، وتوطين النصوص ثنائية الاتجاه يخص [localization](../localization/SKILL.md)، وتصميم واجهات المنصات التفاعلية يخص [frontend-design](../frontend-design/SKILL.md).

## 1. الأهداف القابلة للملاحظة وتفكيك العبء المعرفي

1. حدّد مستوى المتعلم (`novice` / `competent` / `expert`)، الزمن المتاح، الأدوات، واحتياجات الوصول قبل البناء وفق [نموذج اكتساب المهارة](references/upstream/carpentries-instructor-training/episodes/02-practice-learning.md). إذا غيّر الغموض المنهج فاستوضح الأداء المطلوب والسياق ومعيار القبول قبل التصميم.
2. صُغ كل هدف بفعل قابل للملاحظة من مستويات `Bloom's Taxonomy` وشروط أداء ومعيار نجاح وفق [فحص الأهداف التعليمية](references/upstream/carpentries-instructor-training/episodes/18-preparation.md)، وتجنب الأفعال المبهمة («يفهم»، «يعرف»، «يستوعب»).
3. قيّد العناصر الجديدة في الجلسة بحد الذاكرة العاملة (`5–7` عناصر) مع التقطيع (`chunking`) والتطبيق المتدرج وفق [دليل الذاكرة والعبء المعرفي](references/upstream/carpentries-instructor-training/episodes/05-memory.md).
4. استخدم خرائط المفاهيم (`concept maps`) والنماذج الذهنية المبسطة للمبتدئين لتثبيت الروابط قبل الانتقال إلى تركيب المهام العليا.
5. عالج فجوة وعي الخبير (`expert awareness gap`) بمهام واقعية (`Think, Pair, Share`) وفق [بناء الدافعية](references/upstream/carpentries-instructor-training/episodes/08-motivation.md)، وافصل الشرح النظري عن الممارسة التطبيقية.

## 2. التقييم التكويني ومواءمة القياس والـ Rubric

1. ضع نقطة تقييم تكويني (`MCQ`، سؤال تشخيصي، بطاقة دقيقة `Minute Cards`) كل `5` دقائق مثالياً وبحد أقصى كل `10–15` دقيقة وفق [التغذية الراجعة التكوينية](references/upstream/carpentries-instructor-training/episodes/06-feedback.md).
2. لا تعتمد على سؤال «هل فهمتم؟»؛ تحيز الصمت وتأثير `Dunning-Kruger` يخفيان الفجوات حتى لدى المتحمسين.
3. صمّم لكل هدف مهمة قبل التدريب وأخرى مكافئة بعده بأرقام أو سياق جديد حتى لا يفسد التذكر الحفظي صحة القياس.
4. أنشئ `rubric` بثلاثة مستويات تصف أدلة الأداء: `0` غير محقق، `1` جزئي، `2` مستقل. اربط كل نشاط بهدف، واحذف الأنشطة التي لا تخدم أداءً مطلوباً.
5. عند تقليم المنهج لضيق الوقت، احفظ مواعيد الاستراحات وافحص تبعيات الملفات والخطوات بين الوحدات قبل حذف أي تمرين وفق [التخطيط والقطع](references/upstream/carpentries-instructor-training/episodes/18-preparation.md).
6. افصل مؤشر الحضور وإكمال القراءة عن نتيجة التقييم؛ يتحقق الإتقان الفردي عند بلوغ درجة `2` في كل هدف لا بمتوسط المجموعة.

## 3. إتاحة الوصول والعمل دون اتصال وحدود AI

1. طبّق معايير الإنصاف والشمول والوصول وفق [دليل الشمولية والوصول](references/upstream/carpentries-instructor-training/episodes/09-eia.md) و`WCAG 2.2 AA`: أهداف لمس `>= 24×24 CSS px`، وضوح التركيز (`focus-visible`)، وترتيب تنقل سليم بلوحة المفاتيح.
2. قدّم نسخة تعمل دون اتصال (`CSP: default-src 'none'`) كما في [درس التحقق من الادعاء](references/unit.html)، مع بديل ورقي عند تعذر الجهاز أو الشبكة.
3. حدّد أين تجوز مساعدة `AI` (مناقشة المثال المحلول فقط) وأين تُمنع (المهمة البعدية المستقلة)، مع إلزام الإفصاح ومنع إدخال أسماء المتدربين أو أي `PII`.
4. شغّل [فاحص الوصول الأوفلاين](references/check.mjs) من جذر الحزمة (`Agent OS V2`) وتأكد من تمرير `RTL offline, 390×800, Tab/Enter, touch → rubric`:

```sh
node skills/course-design/references/check.mjs
```

## 4. حدود الاستيراد والتسليم وبوابة القبول

- ابدأ من [خريطة المصادر](references/composition-map.md) لاستخراج قواعد `Carpentries` عبر `agent_os_search` و`offset`.
- عند تعارض أدوات التقييم السحابية أو نطاق المهارات طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لعتبات الذاكرة العاملة، التقييم كل 5 دقائق، ومعيار `0 / 1 / 2`.
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).
- سلّم: جدول الهدف والنشاط والتقييم ومعياره، دليل مدرب، مادة متعلم، ونتيجة التشغيل؛ ولا تدّعِ تحسن التعلم دون تقييم فعلي.
- يُرفض المنهج إذا اعتمد على أفعال غير قابلة للملاحظة أو سؤال «هل فهمتم؟»، أو غابت نسخته الأوفلاين، أو خلط التقييم الفردي بمتوسط المجموعة.

## 5. أمثلة عربية / English

- **AR:** «صمّم ورشة ساعتين يتعلم فيها المبتدئ فرز بطاقة الدعم ويثبت ذلك بتمرين».
- **AR (تقييم مكافئ):** «أعدّ اختبار قبل وبعد مكافئاً مع `rubric` ثلاثي المستويات ومنع إدخال بيانات المتدربين في AI».
- **AR (تكييف أوفلاين):** «جهّز وحدة تدريبية عربية تعمل دون اتصال وتجتاز فحص لوحة المفاتيح واللمس».
- **EN:** “Design a beginner workshop with observable outcomes and a three-level rubric.”
- **EN (Offline & WCAG):** “Deliver an offline-ready RTL training unit passing `check.mjs` keyboard and 24x24 touch checks.”
- **EN (Bloom & Formative):** “Align each novice objective to a Bloom action verb, 5-minute formative checkpoint, and equivalent post-test.”
- **حالة قريبة:** «وزّع مسؤوليات إطلاق الورشة على الفريق» ← [project-operations](../project-operations/SKILL.md).
- **حالة قريبة:** «اضبط مصطلحات الواجهة العربية والإنجليزية وBiDi» ← [localization](../localization/SKILL.md).
- **حالة قريبة:** «صمّم لوحة تحكم ويب تفاعلية لتجربة منتج» ← [frontend-design](../frontend-design/SKILL.md).

## المعلّم السقراطي — Socratic Tutor
- شخّص أولًا، حدّث خريطة 0–5 بشاهد، ثم سؤال واحد ومراجعة متباعدة.
- طبّق [ المعلّم السقراطي — Socratic Tutor ](references/production-gates.md) وسجّل الدليل والقيود قبل القبول.

## Merged Sources & Blind-Spots Added

استخلصت الوصفة من Cornell لتصميم المقرر ومواءمة التقييم، ومن W3C WCAG 2.2 لضبط الوصول، ومن The Carpentries لتأهيل المدربين، كما وُثّق في [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md). يطبّق [درس التحقق من الادعاء](references/unit.html) التصميم العكسي ويضيف بديل قراءة دون اتصال. شاهد الوصول: `node skills/course-design/references/check.mjs` من جذر الحزمة؛ يشغّل العينة على Chrome ويختبر فتح المحتوى بلوحة المفاتيح واللمس، لا يقيس اكتساب المتعلم.
- **ثبات البيئة الأوفلاين:** تأكد من عمل المسار دون اتصال ومن توفر بديل ورقي عند تعذر بيئة المتدرب أو انقطاع الشبكة.
- **فحص التبعيات عند التقليم:** عند اختصار جلسة، راجع [إدارة الوقت والقطع](references/upstream/carpentries-instructor-training/episodes/18-preparation.md) حتى لا تسقط خطوة لازمة لتمرين لاحق.
- **ضمان الشمولية والوصول:** تحقّق من التباين النصي والبدائل المسموعة/المكتوبة وفق [دليل الشمولية](references/upstream/carpentries-instructor-training/episodes/09-eia.md) واختبر السلوك التفاعلي عبر [browser-testing](../browser-testing/SKILL.md) عند وجود تطبيق ويب مركب.
- **الإحالة لبوابة الحماية:** أي نشر فعلي لبيانات متدربين أو درجاتهم على منصة تعلم يمر أولاً عبر [security-guardrails](../security-guardrails/SKILL.md) (`approval-card`).
