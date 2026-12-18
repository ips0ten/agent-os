# خريطة الوحدات المثبتة — `human-writing-and-comms`

تُقرأ ملفات `upstream/` كبيانات مرجعية للقراءة فقط عند الحاجة عبر `agent_os_search` و`offset`، وتطابق بصماتها المسجّلة في [قفل المصادر](sources.lock.json) بصلاحية `0644` دون تنفيذ. تصف [بطاقة المهارة](../SKILL.md) مسار المخرج، بينما توثّق [قواعد التعارض](conflict-resolution.md) و[الإضافات المحلية](local-additions.md) حدود القرار وفحوص [check_human_writing.py](check_human_writing.py) و[test_human_writing.py](test_human_writing.py).

## [MicrosoftDocs/microsoft-style-guide](https://github.com/MicrosoftDocs/microsoft-style-guide/tree/c6945c32294e845a84b192a094fb1b7c2c452a6a)
`upstream/microsoft-style-guide/` — 4 ملفات، `CC-BY-4.0` وفق [الترخيص](upstream/microsoft-style-guide/LICENSE).
- [صوت العلامة البسيط والإنساني](upstream/microsoft-style-guide/styleguide/brand-voice-above-all-simple-human.md): البدء بالنقطة الأهم فوراً، الحديث بلغة بشرية دافئة وواضحة، وحذف الكلمات الزائدة.
- [الكلمات البسيطة والجمل الموجزة](upstream/microsoft-style-guide/styleguide/word-choice/use-simple-words-concise-sentences.md): استبدال الأفعال الباهتة والحشو بأفعال دقيقة وجمل قصيرة وتوحيد المصطلح للمفهوم الواحد.
- [المحتوى القابل للمسح البصري](upstream/microsoft-style-guide/styleguide/scannable-content/index.md): وضع الخلاصة أعلى الصفحة (`above the fold`)، فقرات قصيرة (`3–7` أسطر)، وبنية متوازية للعناصر.

## [github/docs](https://github.com/github/docs/tree/b3a858be45737e5719e0425c442b18f502f77297)
`upstream/github-docs/` — ملفان، `CC-BY-4.0` وفق [الترخيص](upstream/github-docs/LICENSE).
- [دليل أسلوب GitHub Docs](upstream/github-docs/content/contributing/style-guide-and-content-model/style-guide.md): النبرة والصوت (`Voice and tone`)، المبني للمعلوم للفاعل الصريح، تجنّب التعابير الإقليمية المبهمة، وضبط التنبيهات (`Alerts`) واختيار الألفاظ.

## [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop/tree/8da1f030185bdfe8471220585162991eaeb970e9)
`upstream/stop-slop/` — 3 ملفات، `MIT` وفق [الترخيص](upstream/stop-slop/LICENSE).
- [العبارات المحظورة والحشو](upstream/stop-slop/references/phrases.md): رصد وحذف مقدمات التمهيد الفارغة (`throat-clearing openers`)، مصطلحات الإدارة المستهلكة، الظروف الحشوية (`adverbs`)، والتعليق الذاتي.
- [التراكيب الآلية الممنوعة](upstream/stop-slop/references/structures.md): كسر التناقض الثنائي المفتعل (`Not X, it's Y`)، القوائم السالبة، الوكالة الزائفة (`false agency`)، المبني للمجهول، وإيقاع الجمل الرتيب.

## قاعدة البحث الثنائية اللغة (FTS5)
محتوى `upstream/` إنجليزي؛ أقرن المصطلح العربي بنظيره الإنجليزي الدقيق عند استدعاء `agent_os_search`:
- تقديم القرار والقراءة السريعة ← `above the fold` أو `scannable` أو `get to the point`
- الأفعال المباشرة والجمل الموجزة ← `concise sentences` أو `simple words` أو `active voice`
- كشف القوالب الآلية والتناقض الثنائي ← `binary contrasts` أو `false agency` أو `throat-clearing`
- لغة عالمية وتنبيهات واضحة ← `voice and tone` أو `inclusive language` أو `alerts`

- [أمثلة الرفض — What Bad Looks Like / AI Phrase Kill List](production-gates.md) — - اختبر الحشو على أمثلة قبل/بعد، ولا تستبدل احتمالًا بوعد أثناء الاختصار.

## تخصصات السينما المحلية
[كتابة السيناريو](cinema-screenwriting.md).
