---
name: ml-evaluation
description: تقرير تقييم نموذج على عينة محجوبة يقيس خط أساس وأداء الشرائح ويفحص تسرب الزمن والمجموعات والتحويلات المتعلمة.
composition: upstream-first
---

# تقييم النماذج خارج العينة وفحص التسرب

المخرج `model-evaluation-report`. «هل يتفوق النموذج على خط الأساس في الشهر التالي؟» / “Evaluate held-out accuracy by segment and audit leakage.” سلامة مفاتيح الجداول ونسب الحقول يملكها [data-engineering](../data-engineering/SKILL.md)، ومواصفة تطبيق الوكيل يملكها [ai-agent-engineering](../ai-agent-engineering/SKILL.md).

## 1. ضبط القطع الزمني ومنع تلوث البيانات

1. حدّد لحظة التنبؤ الدقيقة ووقت توافر كل ميزة وكل تسمية قبل اختيار التحويل أو تدريب النموذج.
2. احجب فترة الاختبار (`holdout`) كلياً عن مراحل اختيار الميزات وضبط المعاملات، والتزم بضوابط [إزالة التلوث](references/upstream/lm-eval-harness/docs/decontamination.md) و[تجنب الفخاخ الشائعة](references/upstream/lm-eval-harness/docs/footguns.md).
3. عند استهداف كيانات جديدة امنع تقاطع مجموعات التدريب والاختبار (`entity leakage`) مع فصل ضبط المعاملات (`tuning/dev`) عن التقييم النهائي (`blind eval`).
4. صمّم بنية التقييم وتنفيذها بصورة قابلة للإعادة وفق [تصميم التقييم المخصص](references/upstream/openai-evals/docs/build-eval.md) و[تشغيل التقييمات](references/upstream/openai-evals/docs/run-evals.md).

## 2. تجميد خط المعالجة (`Pipeline`) وفحص الثبات

1. سلّم `Pipeline` واحداً يتعلّم التحويل والنموذج من بيانات التدريب وحدها، ويطبّق الحالة المجمدة على الاختبار دون إعادة `fit`.
2. تحقّق من ثبات التحويل عبر تغيير قيم الاختبار تغييراً حاداً؛ يجب ألا تتبدل حالة أو عتبة التدريب بمقدار ذرة.
3. ارفض ميزات المستقبل وتسميات تدريب لم تكن متاحة فعلياً عند حد القطع، واستعن بـ[دليل المهام](references/upstream/lm-eval-harness/docs/task_guide.md) و[واجهة القياس](references/upstream/lm-eval-harness/docs/interface.md) لتثبيت المطالبات والنسخ.
4. لتقييمات الوكلاء والسلوك المركب راجع [مبادئ تقييم الوكلاء](references/upstream/pydantic-ai/docs/evals.md) و[بناء مقيمات مخصصة](references/upstream/openai-evals/docs/custom-eval.md) لقياس الثبات عبر التكرار.

## 3. المقارنة بخط الأساس وتحليل الشرائح

1. قارن بالقرار الأبسط القابل للاستخدام الفوري في اللحظة نفسها، على الصفوف نفسها وبالمقياس نفسه.
2. اعرض البسط والمقام (`n`) لكل شريحة (مثل `new` و`returning` أو عربي/إنجليزي) والمجموع الكلي، ولا تحجب تدهور شريحة حرجة خلف متوسط عام.
3. صرّح بحدود التعميم بوضوح؛ أربع أو ثماني حالات اختبار اصطناعية تتحقق من غياب التسرب ولا تُعد برهان تفوق تشغيلي في الإنتاج.
4. شغّل [مُقيّم العينة الزمني](references/check.py) للتحقق من التقسيم الزمني والكياني وتجميد العتبة والشرائح مقابل خط الأساس:

```sh
python3 -B skills/ml-evaluation/references/check.py
```

## 4. حدود الاستيراد والتسليم وبوابة القبول

- ابدأ من [خريطة المصادر](references/composition-map.md) لاستخراج بنود التلوث والفخاخ عبر `agent_os_search` و`offset`.
- عند خلط عينات التطوير ببيانات القبول أو حدود الصلاحيات طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لرصد تسرب `fit` ومفارقة سمبسون ووهم العينات الصغيرة.
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).
- يُرفض تقرير التقييم إذا تقاطعت كيانات التدريب والاختبار، أو أُعيد تدريب التحويل على مجموعة الاختبار، أو حُجبت الشرائح الأضعف.
- أرفق مقارنة واضحة مع خط الأساس الأبسط بالوحدة نفسها والبسط والمقام الكاملين لكل شريحة.
- إذا تضمنت المهمة قياس استرجاع ثنائي اللغة، اعرض دقة العربية والإنجليزية منفصلتين مع نسبة التغطية والتسرب.

## 5. أمثلة عربية / English

- **AR:** «قيّم أداء النموذج على الشهر المحجوب حسب الشرائح مع فحص تسرب الكيانات والزمن ومقارنة خط الأساس عبر `check.py`».
- **AR (تقييم ثنائي):** «قِس دقة الإجابة والامتناع في الشريحة العربية مقارنة بالإنجليزية على عينة عمياء مفصولة زمنياً».
- **AR (اختبار تسرب):** «أثبت أن تغيير قيم مجموعة الاختبار لا يبدّل عتبة التحويل المستخلصة من التدريب».
- **EN:** “Produce a model-evaluation-report checking temporal/entity leakage, frozen pipeline state, segment slices, and baseline parity.”
- **EN (Holdout guard):** “Verify zero entity overlap and strict prediction cutoff separation across all evaluation slices.”
- **EN (Eval stability):** “Compare deterministic prompt evaluation against simple baseline metrics reporting exact numerator/denominator.”

## Merged Sources & Blind-Spots Added

| الأثر المدقق | الوصفة | الفجوة والقرار | الشاهد المحلي |
|---|---|---|---|
| [الدفعة 8](../../.ai/skill-audit/batch-8-universal-discovery.md) · [scikit-learn 1.1](https://scikit-learn.org/1.1/common_pitfalls.html) | تعلم التعويض والتصنيف داخل Pipeline بعد فصل المستقبل؛ تنبؤ بلا fit جديد. | لا يكفي فصل الصفوف عشوائيًا: نتحقق من الزمن والكيان ونقارن بأغلبية التدريب في شريحتين. | [تقييم اصطناعي واختبارات تسرب](references/check.py) بمكتبة Python القياسية، وليس تشغيلًا لحزمة scikit-learn. |
- يتأكد التحقق كذلك من عدم احتساب نجاح عينة اصطناعية صغيرة برهاناً على تعميم واسع في الإنتاج.
- **فحص ميزات المستقبل:** استبعد أي عمود يُشتق بعد لحظة التنبؤ أو يعتمد على تسمية لم تُرصد عند حد القطع.
- **استقرار المحاولات المتكررة:** قِس تباين التقييم عند تكرار التشغيل لنماذج اللغة مع حفظ البذرة وإصدار المطالبة.
- **عزل مقاييس الامتناع:** عند تقييم الاسترجاع، اعرض دقة الإجابة ونسبة الامتناع ونسبة التسرب منفصلةً لا مختزلة.
- **مراجعة الشرائح الحرجة:** افحص الشريحة الأقل تمثيلاً وشريحة اللغة العربية وحدها قبل قبول التفوق العام.
- **التحقق من الانحراف (`Footguns`):** راجع [فخاخ التقييم](references/upstream/lm-eval-harness/docs/footguns.md) و[منع التلوث](references/upstream/lm-eval-harness/docs/decontamination.md) عند مقارنة إصدارين.
- **أمر التشغيل السريع:** نفّذ `python3 -B skills/ml-evaluation/references/check.py` بعد كل تعديل على منطق التقسيم.
