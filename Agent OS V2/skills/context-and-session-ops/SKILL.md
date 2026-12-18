---
name: context-and-session-ops
description: حزمة سياق مضغوطة وقابلة للنقل بين الجلسات والوكلاء مع مؤشرات استرجاع وعزل الأسرار.
composition: upstream-first
---

# عمليات السياق وضغط حزمة تسليم الجلسة

معرّف المخرج الرئيسي `session-handoff-bundle`. يملك [structured-memory](../structured-memory/SKILL.md) سجل القرارات الدائم في `.ai/`، وتملك [bounded-workflows](../bounded-workflows/SKILL.md) عقد الحلقات التكرارية بميزانية، ولا تدير هذه المهارة قواعد بيانات الأنظمة.

## 1. فصل السياق وعزل المخرجات الضخمة

- سجّل اسم المالك وموضع الدليل. عند ظهور `fallback` دوّن `retry`، ولا تجمع درجات استعلامين. عند غياب الشاهد امتنع أو اطلب بحثًا عامًا صريحًا. راجع [عقد البحث والعزل والأصول](../../benchmarks/wave6d/README.md).

1. التزم بمبادئ [فصل السياق المحلي عن النموذج](references/upstream/openai-agents/docs/context.md): لا تمرّر الاعتماديات الحساسة أو الحالة الداخلية غير اللازمة إلى نص المحادثة.
2. طبّق إرشادات [هندسة السياق](references/upstream/addyosmani/skills/context-engineering/SKILL.md) لتفادي تشبّع النافذة وضبابية الاسترجاع عبر اختيار المقطع المناسب وقت الحاجة فقط.
3. **العزل ومؤشرات الاسترجاع (`Retrieval Pointers`):** عند تجاوز مخرجات الأدوات 5 KB، احفظ التفريغ الكامل في مسار مرجعي وأدرج في الحزمة الملخص مع المسار ونطاق السطور (`path#Lstart-Lend`).
4. احتفظ بقسم «ما لا يجب إعادة قراءته» لتوجيه الوكيل التالي بعيداً عن الملفات المغلقة والمحاولات المستنفدة.

## 2. الإسقاط الحتمي والضغط الآمن للمراسي

1. صفِّ حمولات JSON الكبيرة حتمياً عبر `jq -c` أو سكربت إسقاط لإبقاء الإخفاقات والمعرّفات فقط دون تلخيص حر قد يسقط أرقاماً.
2. طبّق قواعد [الضغط المحكوم](references/upstream/caveman/skills/caveman-compress/SKILL.md) و[الإيجاز التشغيلي](references/upstream/caveman/skills/caveman/SKILL.md) على السرد التشغيلي المتكرر فقط بين الوكلاء.
3. احفظ جميع المعرّفات الحرجة (`required_anchors`: أرقام الإصدارات، المسارات، الأوامر الحرفية، ورموز الخطأ) بنسبة تطابق 100% بعد الضغط.
4. احظر لمس أو تضمين `.env` وأي ملف أسرار أو بيانات شخصية خام، مع الاحتفاظ بنسخة أصلية خارج الشجرة عند ضغط مستندات مستقلة.

## 3. بنية حزمة التسليم وفصل اليقين

1. نظّم `session-handoff-bundle` بأقسام صريحة: الهدف، `confirmed` (الأعمال والأوامر المؤكدة حديثاً)، `unverified` (الافتراضات وما لم يُختبر)، ومؤشرات الاسترجاع.
2. عند تضخم السياق أو انتقال الملكية لوكيل آخر، فضّل تسليماً نظيفاً منظماً على إعادة ضغط تراكمية تفقد التفاصيل الدقيقة.
3. لا تطبّق الأسلوب البرقي المختصر على نصوص عربية حساسة للمعنى أو مواصفات قانونية أو إجابات المستخدم النهائي.

## 4. التحقق المحلي وبوابة قبول التسليم

1. شغّل [فاحص حزمة الجلسة](references/check_session_bundle.py) و[اختباراته](references/test_session_bundle.py) للتحقق من نسبة الضغط (≥ 60%) وبقاء المراسي ومنع `.env` وفصل `confirmed`/`unverified`:

```sh
python3 -B -m unittest discover -s skills/context-and-session-ops/references -v
python3 -B -m unittest scripts/test_session_archive.py -v
```

2. أرفق في التسليم: حجم النص الأصلي والمضغوط، قائمة `required_anchors` المتحققة، ومسارات `retrieval_pointers`.
3. يُحجب تسليم الحزمة إذا فُقد معرّف إصدار أو مسار ملف أو قيمة رقمية، أو إذا تسرب ملف أسرار أو حُقنت نصوص خام > 5 KB.
4. تأكد من إدراج قسم «ما لا يجب إعادة قراءته» لمنع الوكيل التالي من تكرار مسارات فاشلة أو مغلقة.

## 5. اللقطة غير الفاقدة، تمهيد `superpowers`، تشعب `/tree`، وتكامل المضيف

1. قبل أي ضغط نافذة، التقط `Lossless Pre-Compaction Snapshot` عبر `snapshot --consent` في [session_archive.py](../../scripts/session_archive.py) لحفظ مسار الفرع و`SHA-256` و`Pinned Core` دون حذف الأصل.
2. بعد الضغط، ولّد `post-compaction bootstrap` عبر `bootstrap` على نمط `superpowers` لإعادة التوجيه الأساسي (`agent_os_context` و`AGENTS.md` و`ROUTING.md`) وحقن `Pinned Core` حرفياً مع أوامر الاستعادة.
3. أدر التفرعات داخل الجلسة عبر `/tree` (`fork` و`tree` و`path`) مع الفصل الصارم بين المشاريع والفروع، وارجع لتفاصيل التشغيل في [دليل اللقطات والتمهيد والتشعب](references/compaction-bootstrap-and-tree.md).
4. **تكامل المضيف بصدق:** خادم [agent_os_mcp.py](../../scripts/agent_os_mcp.py) للقراءة فقط ولا يفعّل hooks ضغط تلقائية في المضيف (`live_verified: false` وفق [تفعيل المضيف](../../adapters/ACTIVATION.md))؛ لا تغيّر إعدادات المضيف ولا تجمع سياقاً دون `--consent`، وتحقق بـ [اختبارات الأرشيف](../../scripts/test_session_archive.py).

## 6. حدود الاستيراد والتسليم

- ابدأ من [خريطة المصادر](references/composition-map.md) ثم استخرج المقطع المطلوب عبر `agent_os_search` و`offset`.
- عند تعارض أسلوب الاختصار مع دقة اللغة أو ملكية `.ai/` طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لعتبات الحجم (`5 KB`) ونسبة الضغط (`<= 0.40`).
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).

## 7. أمثلة عربية / English

- **AR:** «اضغط سياق هذه الجلسة الطويلة بنسبة 60% وأعدّ حزمة تسليم للوكيل التالي مع مؤشرات استرجاع للسجلات».
- **AR (تصفية JSON):** «استخلص الإخفاقات ومعرّفات الطلبات من سجل اختبار ضخم باستخدام `jq -c` مع عزل الملف الكامل».
- **EN:** “Compact this long session into a portable handoff bundle preserving anchors, retrieval pointers, and zero .env exposure.”
- **EN (Clean slate):** “Split confirmed command results from UNVERIFIED assumptions and list closed files under do-not-reread.”
- **تطبيق الاختصار المنضبط:** لا تختصر تعليمات العقود أو الشروط الأمنية أو إجابات المستخدم بأسلوب `caveman` المخصص للسياق الداخلي.
- **الإسقاط الحتمي للبيانات:** استخدم مرشحات `jq -c` لاستخلاص الأخطاء والمعرّفات من JSON الطويل بدل التلخيص التخميني.
- **إغلاق الثغرات السرية:** تحقّق من خلو النص المضغوط ومؤشرات الاسترجاع من `.env` وأي مفاتيح اعتماد أو روابط مصادقة.
- **قابلية استئناف الوكيل:** تأكد أن الوكيل التالي يجد الهدف، المؤكّد، غير المتحقق منه، وروابط الاستعادة خلال قراءة أولى واحدة.

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 03](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-03.md#context-and-session-ops) · Context Mode، Caveman، `jq`، Anthropic Context Engineering | عزل السجلات بمؤشرات استرجاع، إسقاط JSON حتمي، فحص سلامة المعرفات، وفصل `UNVERIFIED` | التلخيص الحر يسقط القيود الحادة أو يبتلع ملفات أسرار مثل `.env` | [اختبارات حزمة الجلسة](references/test_session_bundle.py) |
