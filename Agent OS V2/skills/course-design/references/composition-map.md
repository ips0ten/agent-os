# خريطة الوحدات المثبتة — `course-design`

تُقرأ ملفات المصدر كبيانات مرجعية عند تصميم المنهج والتقويم، لا كقوالب إلزامية للمضيف. تطابق البايتات الأصل مع إسقاط صلاحية التنفيذ (`0644`).

## [carpentries/instructor-training](https://github.com/carpentries/instructor-training/tree/1ac50bfcd90abfad3dc98ff699b52eb5924d8abf)
`upstream/carpentries-instructor-training/` — 7 ملفات، `CC-BY-4.0` وفق [LICENSE.md](upstream/carpentries-instructor-training/LICENSE.md).
- [episodes/02-practice-learning.md](upstream/carpentries-instructor-training/episodes/02-practice-learning.md): النموذج التطبيقي لاكتساب المهارة (`novice` / `competent` / `expert`)، النماذج الذهنية، وخرائط المفاهيم.
- [episodes/05-memory.md](upstream/carpentries-instructor-training/episodes/05-memory.md): الذاكرة العاملة (`7±2` عناصر)، العبء المعرفي المرغوب مقابل غير المرغوب، التقطيع (`chunking`)، وتكييف الوصول.
- [episodes/06-feedback.md](upstream/carpentries-instructor-training/episodes/06-feedback.md): التغذية الراجعة التكوينية عبر بطاقات الدقيقة (`Minute Cards`) وتوقيت الاستطلاعات.
- [episodes/08-motivation.md](upstream/carpentries-instructor-training/episodes/08-motivation.md): الدافعية، المهام الواقعية (`Think, Pair, Share`)، وسد فجوة وعي الخبير (`expert awareness gap`).
- [episodes/09-eia.md](upstream/carpentries-instructor-training/episodes/09-eia.md): الإنصاف والشمول وإتاحة الوصول (`accessibility`) في المواد والأنشطة التدريبية.
- [episodes/18-preparation.md](upstream/carpentries-instructor-training/episodes/18-preparation.md): فحص الأهداف التعليمية بمستويات `Bloom's Taxonomy`، نقاط التحقق التكوينية كل 5 دقائق، وتقليم المحتوى دون كسر التبعيات.

## المرفقات المحلية وقفل المصادر
- [conflict-resolution.md](conflict-resolution.md): قواعد فض التعارض بين نطاق المهارة وقيود الوصول والخصوصية والمحكمات المحلية.
- [local-additions.md](local-additions.md): عتبات العبء المعرفي والتقييم قبل/بعد ومعيار التصحيح الثلاثي وأمثلة حالات الحافة.
- [sources.lock.json](sources.lock.json): بصمات `SHA-256` والالتزام المثبت لجميع الملفات المستوردة.
- [unit.html](unit.html): وحدة تحقق أوفلاين (`RTL` + `CSP`) بتمرين قبل/بعد ومقياس تصحيح ثلاثي (`0 / 1 / 2`).
- [check.mjs](check.mjs): اختبار متصفح Chromium محلي يتحقق من `390×800` ولوحة المفاتيح (`Tab`/`Enter`) واللمس (`≥ 24×24 CSS px`).

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- الأهداف التعليمية وتصنيف بلوم ← `learning objectives` أو `Bloom` أو `novice`
- التقييم التكويني والاختبار السريع ← `formative assessment` أو `Minute Cards` أو `Do You Understand`
- الذاكرة العاملة والعبء المعرفي ← `cognitive load` أو `working memory` أو `chunking`
- النماذج الذهنية وفجوة الخبير ← `mental model` أو `expert awareness` أو `concept map`
- إتاحة الوصول والشمولية ← `accessibility` أو `EIA` أو `closed captions`

- [المعلّم السقراطي — Socratic Tutor](production-gates.md) — - شخّص أولًا، حدّث خريطة 0–5 بشاهد، ثم سؤال واحد ومراجعة متباعدة.
