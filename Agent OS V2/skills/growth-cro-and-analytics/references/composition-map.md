# خريطة الوحدات المثبتة — `growth-cro-and-analytics`

تُقرأ ملفات المصدر كبيانات هندسية لتصميم القياس وتجارب `A/B` وتشخيص صحتها، لا كصلاحية لتعديل حساب تحليلات حي أو مفاتيح ميزات (`Feature Flags`) إنتاجية دون تفويض. تطابق البايتات الأصل مع إسقاط صلاحية التنفيذ (`0644`).

## [PostHog/posthog](https://github.com/PostHog/posthog/tree/91bf421c3992a75773e7b2a5194978f76b57fa22)
`upstream/posthog-experiments/` — 7 ملفات، `MIT` (خارج `ee/`) وفق [LICENSE](upstream/posthog-experiments/LICENSE).
- [configuring-experiment-analytics/SKILL.md](upstream/posthog-experiments/products/experiments/skills/configuring-experiment-analytics/SKILL.md): معايير التعرض (`$feature_flag_called` / `$experiment_exposure` / custom)، معالجة تعدد المتغيرات، ومقاييس `funnel` و`mean` و`ratio` و`retention` و`quantile`.
- [configuring-experiment-rollout/SKILL.md](upstream/posthog-experiments/products/experiments/skills/configuring-experiment-rollout/SKILL.md): ضبط التوزيع المتساوي (`50/50`) مقابل نسبة الإطلاق العامة (`rollout_percentage`)، ومخاطر تعديل التوزيع أثناء التشغيل.
- [diagnosing-experiment-health/SKILL.md](upstream/posthog-experiments/products/experiments/skills/diagnosing-experiment-health/SKILL.md): مسار تشخيص صحة التجربة، التحقق المسبق من العمر والعينة المستهدفة، وفصل الأسباب الميكانيكية عن الإحصائية.
- [diagnosing-experiment-health/references/bias-and-skew.md](upstream/posthog-experiments/products/experiments/skills/diagnosing-experiment-health/references/bias-and-skew.md): تحيز استبعاد تعدد المتغيرات مع التقسيم غير المتكافئ، فحص `SRM` (`p < 0.001`)، وتجزؤ الهوية (`distinct_id`).
- [diagnosing-experiment-health/references/interpretation.md](upstream/posthog-experiments/products/experiments/skills/diagnosing-experiment-health/references/interpretation.md): فخاخ التلصص المبكر (`peeking`)، بوابات الصلاحية (`50` تعرض / `5` تحويلات)، اختبارات `Bayesian` مقابل `Frequentist`، `Sequential Testing`، و`CUPED`.
- [managing-experiment-lifecycle/SKILL.md](upstream/posthog-experiments/products/experiments/skills/managing-experiment-lifecycle/SKILL.md): دورة حياة التجربة (`draft` / `running` / `paused` / `exposure_frozen` / `stopped`) وآثار `freeze_exposure` و`ship_variant` و`reset`.

## المرفقات المحلية وقفل المصادر
- [conflict-resolution.md](conflict-resolution.md): قواعد فض التعارض بين نطاق المهارات، تعديل التجربة الجارية، وانحياز التوزيع غير المتساوي.
- [local-additions.md](local-additions.md): عتبات `SRM` وبوابات حجم العينة وصحة الإسناد ومقاييس الحماية وأمثلة حالات الحافة.
- [sources.lock.json](sources.lock.json): بصمات `SHA-256` والالتزام المثبت لجميع الملفات المستوردة.
- [check_cro_plan.py](check_cro_plan.py): فاحص بايثون محلي يتحقق من القمع، `primary_oec`، مقاييس الحماية، وبوابة `SRM`.
- [test_cro_plan.py](test_cro_plan.py): اختبارات `unittest` تتحقق من قبول الخطة السليمة ورفض إعلان الفوز عند فشل `SRM`.

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- عدم توازن العينة وانحياز التوزيع ← `sample ratio mismatch` أو `SRM` أو `bias_risk`
- معايير التعرض وتعدد المتغيرات ← `exposure_criteria` أو `multiple_variant_handling` أو `first_seen`
- مقاييس القمع والنسب والكمون ← `funnel` أو `ratio` أو `quantile`
- التلصص المبكر والاختبار التتابعي وتقليل التباين ← `peeking` أو `sequential_testing` أو `CUPED`
- دورة حياة التجربة وتجميد التعرض ← `freeze_exposure` أو `ship_variant` أو `rollout_percentage`
