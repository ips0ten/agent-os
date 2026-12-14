---
name: scientific-research
description: بروتوكول مراجعة منهجية يسجل استعلام البحث وقواعد الفرز وأسباب الاستبعاد ويعيد إنتاج تدفق السجلات واستخراج النتائج.
composition: upstream-first
---

# مراجعة الأدلة العلمية وبروتوكول PRISMA القابل للإعادة

معرّف المخرج الرئيسي `systematic-review-protocol`. «راجِع دراسات أثر التباعد على تذكر الدروس» / “Build a reproducible systematic review of spaced practice.” للإحاطة البحثية السريعة خارج فرز السجلات المنهجي راجع [deep-research](../deep-research/SKILL.md)، ولتقارير الأسعار والمنافسين راجع [market-research](../market-research/SKILL.md).

## 1. تثبيت السؤال ومعايير الأهلية قبل القراءة

1. ثبّت سؤال البحث والمقارنة والنتيجة ووحدتها والفترة الزمنية ومعايير الأهلية الصريحة قبل قراءة أي نتائج.
2. سجّل قاعدة البحث وتاريخ الاستعلام ونص البحث والمرشحات ونسخة المدخلات وفق [سير المراجعة القابلة للتكرار](references/upstream/turing-way/book/website/reproducible-research/reviewing/reviewing-workflow.md) ومعايير [بيانات FAIR](references/upstream/turing-way/book/website/reproducible-research/rdm/rdm-fair.md).
3. لا توسّع النطاق أو تعدّل معايير القبول بصمت بعد رؤية الدراسات؛ أي تعديل لاحق يُسجّل كانحراف بروتوكول مبرر.
4. التزم بضوابط [حماية خصوصية البيانات البحثية](references/upstream/turing-way/book/website/project-design/data-security/sdpm/data-privacy-strategies.md) عند التعامل مع بيانات دراسات بشرية أو سجلات حساسة.

## 2. تتبع المعرفات والفرز الحتمي وأسباب الاستبعاد

1. احتفظ بمعرّف فريد لكل سجل (`record_id`) ومعرّف جامع للدراسة (`study_id`)، وأزل التكرار وفق قواعد [تنظيف البيانات البحثية](references/upstream/turing-way/book/website/reproducible-research/rdm/rdm-cleaning.md).
2. افرز العناوين ثم افحص النصوص الكاملة مع تسجيل سبب صريح لكل استبعاد، وفصل النص المتعذر الحصول عليه (`unavailable`) عن غير المؤهل منهجياً.
3. عند تعدد التقارير لدراسة واحدة، جمّعها تحت `study_id` واحد ولا تحسبها عينات مستقلة في النتائج.
4. طبّق مبدأ الشفافية في توثيق الاختلافات المنهجية وفق [المراجعة المفتوحة للأقران](references/upstream/turing-way/book/website/communication/peer-review/peer-review-open.md).

## 3. الاستخراج المنظم واختبار إعادة الإنتاج

1. استخرج لكل دراسة مدرجة: التصميم (`design`)، حجم العينة (`sample_n`)، المقياس، زمن القياس، النتيجة، والقيود.
2. اطلب مراجعة ثانية للخلافات وصرّح صراحةً إن لم تحدث؛ لا تجمع مقاييس غير متجانسة ولا تعامل عدّادات PRISMA كدرجات جودة.
3. في لقطة الفهرس المحلية المؤرخة `2025-01-31` ابحث عن «تذكر» واقبل التدريب المتباعد مع مجموعة مقارنة واختبار تذكر مؤجل مع فصل المقاييس الذاتية.
4. شغّل [فاحص البروتوكول المحلي](references/check.py) على [سجلات الدراسات](references/studies.csv) وطبّق مبادئ [اختبار التحليل العلمي](references/upstream/turing-way/book/website/reproducible-research/testing.md):

```sh
python3 -B skills/scientific-research/references/check.py
```

## 4. حدود الاستيراد والتسليم وبوابة القبول

- ابدأ من [خريطة المصادر](references/composition-map.md) لاستخراج ضوابط التنظيف والخصوصية عبر `agent_os_search` و`offset`.
- عند تعارض الحدود مع البحث العام أو النماذج التنبؤية طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) للتحقق من معادلات تدفق PRISMA وحظر العدّ المزدوج.
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).
- يُرفض البروتوكول إذا اختل توازن عدادات PRISMA (`screened -> full_text_assessed -> included`)، أو غاب سبب استبعاد محدد، أو تكرر عدّ الدراسة الواحدة.
- تأكد من أن إعادة تشغيل الفحص بترتيب صفوف مختلف تعيد الحصيلة نفسها وقائمة الاستخراج نفسها دون انحياز.
- افصل بين تقييم جودة الدراسة وخطر التحيز، وبين شفافية عدادات تدفق السجلات في PRISMA.

## 5. أمثلة عربية / English

- **AR:** «أعدّ بروتوكول مراجعة منهجية لأثر التعلم المتباعد مع فرز PRISMA وأسباب الاستبعاد وإعادة الاستخراج عبر `check.py`».
- **AR (تجميع تقارير):** «وحّد تقريرين لدراسة واحدة تحت `study_id` مشترك وافصل النصوص المتعذر جلبها عن المستبعدة منهجياً».
- **AR (تثبيت أهلية):** «سجّل الاستعلام والمرشحات بتاريخ ثابت قبل قراءة النتائج وفصّل الاختلافات بين المراجعين».
- **EN:** “Build a reproducible systematic-review-protocol with deduplicated study IDs, explicit exclusion reasons, and deterministic audit.”
- **EN (PRISMA check):** “Reproduce exact flow counts across shuffled rows while separating unavailable full texts from ineligible designs.”
- **EN (Heterogeneity):** “Extract design, sample size, outcome timing, and limitations separately without pooling mismatched metrics.”

## Merged Sources & Blind-Spots Added

| الأثر المدقق | الوصفة | الفجوة والقرار | الشاهد المحلي |
|---|---|---|---|
| [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) · [PRISMA](https://www.prisma-statement.org/) | تطبيق عدادات التحديد والفرز والأهلية والإدراج وربطها بمعرفات وأسباب. | المخطط وحده لا يعيد البحث؛ أرفقنا لقطة اصطناعية وقاعدة قابلة للتنفيذ مع حقول استخراج ثابتة. | [فرز عشرة سجلات وإعادة الاستخراج بترتيب مختلف](references/check.py) |
- لا يغني نجاح الفحص المحلي على السجلات العشرة عن المراجعة الثنائية المستقلة في الدراسات الحقيقية.
- **ثبات الترتيب (`Order Invariance`):** غيّر ترتيب السجلات في لقطة تجريبية وتأكد أن [الفاحص](references/check.py) يخرج نفس الدراسات الأربع المدرجة والعدادات نفسها.
- **فصل النصوص غير المتوفرة:** أدرج الدراسات التي تعذّر جلب نصها الكامل في بند مستقل لا داخل عداد عدم استيفاء التصميم.
- **حظر دمج المقاييس المتنافرة:** قدّم المقاييس الذاتية والموضوعية أو أزمنة القياس المختلفة في جداول منفصلة دون متوسط مجمّع.
- **حماية البيانات البحثية:** طبّق [استراتيجيات خصوصية البيانات](references/upstream/turing-way/book/website/project-design/data-security/sdpm/data-privacy-strategies.md) عند التعامل مع بيانات مشاركين بشر.
- **أرشفة الاستعلام الدقيق:** وثّق سلسلة البحث الحرفية والمرشحات وتاريخ السحب بصيغة `YYYY-MM-DD` لإعادة الإنتاج.
- **حفظ بيانات الاختبار:** راجع [معايير FAIR](references/upstream/turing-way/book/website/reproducible-research/rdm/rdm-fair.md) لتنظيم حقول الاستخراج وربطها بمعرفات فريدة.
