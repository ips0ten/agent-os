---
name: growth-cro-and-analytics
description: خطة قياس قمع وتحويل وتجربة A/B بمقاييس الحماية وفحص SRM دون تعديل حساب حي.
composition: upstream-first
---

# تخطيط تجارب النمو وقياس التحويل (`CRO & Analytics`)

معرّف المخرج الرئيسي `cro-experiment-plan`. لا يملك نصوص الحملة ([marketing-content](../marketing-content/SKILL.md) `campaign-content-pack`)، ولا توزيع السوشيال ([social-media](../social-media/SKILL.md) `social-platform-growth-plan`)، ولا حسم `PRD` ([product-strategy](../product-strategy/SKILL.md) `product-bet-prd`)، ولا تدقيق `SEO` ([seo](../seo/SKILL.md) `organic-visibility-audit`)، ولا مواصفة خط البيانات ([data-engineering](../data-engineering/SKILL.md))، ولا تنفيذ كود التتبع ([software-delivery](../software-delivery/SKILL.md) `software-change`).

## 1. تعريف القمع ومعايير التعرض والمقاييس

1. اربط التجربة بـ`Feature Flag` واحد يضبط المتغيرات (`control` / `test`)، وافصل أحداث التعرض (`$feature_flag_called` / `$experiment_exposure` أو حدث تعرض مخصص) عن أحداث الهدف وفق [ضبط تحليلات التجارب](references/upstream/posthog-experiments/products/experiments/skills/configuring-experiment-analytics/SKILL.md).
2. قِس التحويل عبر قمع متعدد الخطوات (خطوتان على الأقل) مع ثبات أسماء الأحداث والخصائص عبر اللغات (`event_name`، `locale`) وتفعيل تصفية حسابات الاختبار (`filterTestAccounts: true`).
3. افحص المخطط الفعلي للأحداث قبل اعتماد أي اسم حدث، وأعد استخدام المقاييس المشتركة (`saved_metrics`) متى تطابق التعريف بدل تكرارها.
4. اختر مقياساً أساسياً واحداً (`Primary OEC`) من الأنواع المعتمدة (`funnel`، `mean`، `ratio`، `retention`، `quantile`)، وأضف مقاييس حماية (`Microsoft ExP` / `STEDII`: الكمون `p95`، معدل الأخطاء، الانسحاب) بقاعدة توقف مبكر.
5. استخدم `quantile` (`p90`/`p99` مع `goal: "decrease"`) لمراقبة ذيل الكمون، ولا تفترض أن فلتر `is_set` في `ratio` يجمع قيماً رقمية دون `math: "sum"` و`math_property`.

## 2. ضبط الإطلاق وتوازن العينة (`SRM`) والحسم الإحصائي

1. اعتمد تقسيماً متساوياً (`50/50`) واضبط نسبة الدخول الإجمالية (`rollout_percentage`) عبر [ضبط إطلاق التجارب](references/upstream/posthog-experiments/products/experiments/skills/configuring-experiment-rollout/SKILL.md)؛ استوضح أي نسبة غامضة مثل «أطلق إلى 25%» قبل التنفيذ.
2. أدرج فحص `SRM` (`Chi-square`) كبوابة إلزامية؛ عند عدم تطابق العينة (`p < 0.001` أو انحراف مثل `55/45`) ارفض إعلان الفوز وأوقف القراءة وفق [تحليل التحيز والانحراف](references/upstream/posthog-experiments/products/experiments/skills/diagnosing-experiment-health/references/bias-and-skew.md).
3. راقب نطاق `0.001 <= p < 0.05` في السلسلة اليومية (`exposures.timeseries`) لرصد أي تسرب بطيء في أحد الأذرع، وامنع تعديل التقسيم أثناء التشغيل.
4. عالج تعدد المتغيرات (`$multiple`) بالاستبعاد (`exclude`) فقط مع تقسيم متساوٍ، أو بدّل إلى `first_seen` عند ارتفاع التعدد (`> 0.1%` و`>= 5` مستخدمين) على تقسيم غير متساوٍ أثناء التشغيل.
5. قلل التباين ببيانات ما قبل التعرض (`CUPED`) عند التوافر، وثبّت حجم العينة الدنيا و`MDE`، والتزم ببوابات الصلاحية (`>= 50` تعرضاً/ذراع و`>= 5` تحويلات) وفق [مصائد التفسير الإحصائي](references/upstream/posthog-experiments/products/experiments/skills/diagnosing-experiment-health/references/interpretation.md).
6. لتشخيص التجارب المتعثرة أو إدارة دورة الحياة (`freeze_exposure` / `reset` / `ship_variant`) راجع [تشخيص صحة التجربة](references/upstream/posthog-experiments/products/experiments/skills/diagnosing-experiment-health/SKILL.md) و[إدارة دورة حياة التجربة](references/upstream/posthog-experiments/products/experiments/skills/managing-experiment-lifecycle/SKILL.md).

## 3. التحقق المحلي وبوابة الإنتاج

1. شغّل [فاحص خطة التحويل](references/check_cro_plan.py) و[اختباراته](references/test_cro_plan.py) للتأكد من رفض إعلان الفوز عند فشل `SRM` أو غياب مقاييس الحماية:

```sh
python3 -B -m unittest discover -s skills/growth-cro-and-analytics/references -v
```

2. تحقّق من فشل الحالة السلبية (`detected_mismatch: true` مع `declare_winner: true`) قبل تسليم أي خطة.
3. أي نشر أو تعديل على حساب تحليلات أو `Feature Flag` حي يمر عبر [security-guardrails](../security-guardrails/SKILL.md) (`approval-card`).

## 4. حدود الاستيراد والتسليم وبوابة القبول

- ابدأ من [خريطة المصادر](references/composition-map.md) لاستخراج قواعد القياس والتشخيص عبر `agent_os_search` و`offset`.
- عند تعارض النطاق أو تعديل تجربة جارية طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لعتبات `SRM` (`0.001` / `0.05`) وبوابات `50` تعرضاً و`5` تحويلات ومصائد `peeking`.
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).
- يُرفض اعتماد `cro-experiment-plan` إذا خلا من `SRM`، أو لم يرفض الفوز عند `SRM`، أو افتقد مقاييس الحماية، أو خلط أكثر من `Primary OEC`.

## 5. أمثلة عربية / English

- **AR:** «صمّم خطة قياس قمع الاشتراك وتجربة A/B لصفحة التسعير مع مقاييس الحماية وشرط SRM».
- **AR (تشخيص انحراف):** «افحص سبب عدم توازن التوزيع 58/42 وارتفاع `$multiple` قبل اتخاذ قرار الشحن».
- **AR (تقليل التباين):** «اضبط `CUPED` وحجم العينة الدنيا للـ `MDE` مع قمع تحقق ثنائي اللغة (`ar`/`en`)».
- **EN:** “Create a funnel analytics and A/B experiment plan for the pricing flow with guardrail metrics and SRM checks.”
- **EN (Health & Lifecycle):** “Diagnose a live experiment with low conversions and decide between exposure freeze or reset.”
- **EN (Metric guard):** “Define a p95 latency quantile guardrail and shared saved metric without raw SQL drift.”
- **حالة قريبة:** «اكتب نصوص الحملة الإعلانية لصفحة التسعير» ← [marketing-content](../marketing-content/SKILL.md).
- **حالة قريبة:** «نفّذ تعديل كود التتبع في واجهة التسجيل» ← [software-delivery](../software-delivery/SKILL.md).
- **حالة قريبة:** «صمّم عقد خط البيانات وحساب الحجوزات اليومي» ← [data-engineering](../data-engineering/SKILL.md).

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 04](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-04.md#growth-cro-and-analytics) · GrowthBook `gbstats`، PostHog، Microsoft ExP، GA4 | فحص SRM الإلزامي، قمع متعدد الخطوات، ومقاييس الحماية STEDII | Matomo Core يفتقد Funnels وA/B في النسخة المجانية، و`DebugView` لا يثبت صحة الإسناد | [اختبارات خطة التحويل](references/test_cro_plan.py) |
- **بوابة `SRM` ومناطق الحذر:** افصل الرفض المؤكد (`p < 0.001`) عن نطاق المراقبة (`0.001–0.05`) في السلسلة اليومية.
- **عزل التعرض عن الحدث:** لا تعتمد على `SQL` خام يتجاهل `$multiple` وتصفية حسابات الاختبار.
- **منع الشحن المبكر:** تحقّق من بلوغ عتبة `50` تعرضاً لكل ذراع وحجم العينة المستهدف وتوازن مقاييس الحماية قبل قراءة الدلالة.
- **حذر التوقف التتابعي:** تذكّر أن وضع `Bayesian` لا يوفّر اختباراً تتابعياً خالياً من التلصص؛ استخدم `Frequentist` مع تفعيل `sequential_testing_enabled` عند القراءة المستمرة.
