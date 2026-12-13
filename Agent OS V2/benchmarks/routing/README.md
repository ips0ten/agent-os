# اختبار اختيار المالك من الطلب الطبيعي

للحصول على تنبؤات خارجية، مرّر `cases.jsonl` فقط: لكل سطر `case_id` محايد ونص `text`. لا ترسل `answers.json`؛ فهو مفتاح التصحيح ويحتوي نوع كل حالة ولغتها والمخرج والمالك والمسار المتوقع. في `near-miss` يشير `contrast_owner` إلى المالك الذي قد توحي به بعض الكلمات، **لا** إلى المالك الصحيح للمخرج المطلوب.

من جذر `Agent OS V2`:

```bash
python3 -B benchmarks/routing/evaluate.py --coverage
python3 -B benchmarks/routing/evaluate.py --self-test
python3 -B benchmarks/routing/evaluate.py --predictions /path/to/predictions.jsonl
```

يتحقق الأمر الأول من وجود طلب عربي وآخر إنجليزي لكل مالك ممثل في مجموعة الحالات، وحالة التباس تخصه تستلزم مالكاً آخر، وتحية صرفة وسؤال بسيط وطلب مسبوق بتحية. يختبر الثاني رفض بيانات محرّفة وحساب الأخطاء بتنبؤات اصطناعية. يقبل الثالث سطر JSON لكل معرّف، مثلاً (لبيان الصيغة لا الإجابة):

```json
{"case_id":"r-001","deliverable":"approval-card","owner":"security-guardrails","tier":"deep"}
```

- `deliverable` و`tier`: مقارنة مباشرة بمفتاح الإجابة.
- `owner_lookup`: مقارنة المالك **بسجل المخرج المتنبأ به**. المخرج `null` لا مالك له. إذا لم يُسجّل المخرج أصلاً، يُحسب خطأ مخرج ويظهر معرّف الحالة في `lookup_unavailable` بدلاً من افتراض مالك له.
- الرمز `0` يعني أن تقرير المقارنة صدر، لا أن التنبؤات كلها صحيحة. البيانات غير الصالحة تعيد `2`.

## Wave 2C وحفظ الجولة المثبتة

ملفات `cases.jsonl`, `answers.json`, `predictions-luna-run01.jsonl`, و`RUN-01.md` هي سجل الجولة التاريخية المثبتة؛ لا تعدّلها. حالات 2C ومفتاحها محفوظان في `cases-wave2c.jsonl` و`answers-wave2c.json`، بمفاتيح منفصلة كي تبقى إعادة إنتاج الجولة القديمة كما هي:

```bash
python3 -B benchmarks/routing/evaluate.py --coverage --cases benchmarks/routing/cases-wave2c.jsonl --answers benchmarks/routing/answers-wave2c.json
python3 -B benchmarks/routing/evaluate.py --self-test --cases benchmarks/routing/cases-wave2c.jsonl --answers benchmarks/routing/answers-wave2c.json
```

كل مالك جديد له مثال AR وEN وحالة near-miss؛ الحالات synthetic وتتحقق من اكتمال الحزمة ومطابقة مفتاحها. التشغيل محلي بلا شبكة، ولا يستدعي نموذجاً أو يقيس أداءه. أي تقييم نموذج حي يجب أن يكون تسليماً مستقلاً لتنبؤات لا تُكشف لها الإجابات، مع تقرير منفصل ولا يُستنتج من هذه الاختبارات.
