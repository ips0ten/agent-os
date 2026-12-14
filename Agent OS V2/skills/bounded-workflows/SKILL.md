---
name: bounded-workflows
description: خطة تشغيل لمهمة متعددة المراحل أو المحاولات، بميزانية محدودة وشروط قبول وتوقف واستئناف.
composition: upstream-first
---

# التشغيل بحدود قابلة للقياس والحفظ للاستئناف

المخرج `bounded-run-plan`. مثل «شغّل دورة معالجة محلية حتى ينجح الفحص أو تنتهي المحاولات» و«Plan a resumable batch with a fixed retry budget». إذا كان المطلوب معالجًا متكررًا لكل webhook، فالمالك [workflow-automation](../workflow-automation/SKILL.md)، ولحفظ ذاكرة القرارات الدائمة في المشروع راجع [structured-memory](../structured-memory/SKILL.md).

## 1. الأهلية وميزانية التشغيل وحدود التبعية

1. تحقّق من أن المراحل آمنة ضمن التفويض وأن لها شاهد قبول مستقلًا، واستعن بـ[التحقق قبل الإنجاز](../verification-before-completion/SKILL.md) قبل اعتماد أي موجة.
2. اقتصر على محاولة واحدة فقط إن غاب معيار قابل للتقييم أو تعذّر استئناف الأثر بأمان، واطلب مراجعة بشرية محددة.
3. سجّل خط الأساس، والأثر المسموح، ومراحل التبعية (`depends_on`)، ومالكًا واحدًا لكل مسار كتابة (`write_paths`) دون أي تضارب بين موجات متزامنة.
4. ثبّت سقف المحاولات والوقت الكلي وحد عدم التقدم صراحة وفق مبادئ [تقييد الحلقة التكرارية](references/upstream/claude-plugins/plugins/ralph-loop/commands/ralph-loop.md) و[هندسة الحلقة](references/upstream/loop-engineering/SKILL.md).

## 2. فصل الخطوات الحتمية وحفظ نقاط الاستئناف

1. قبل كل محاولة دوّن فرضية واحدة قابلة للتكذيب وحجوزات الكتابة واحسب المحاولة في السجل قبل التشغيل؛ يظل السقف ثابتاً عبر الاستئناف.
2. طبق ضوابط [نظرة التنفيذ المرن](references/upstream/pydantic-ai/docs/durable_execution/overview.md) و[مقارنة مخازن الحالة](references/upstream/pydantic-ai/docs/durable_execution/backends.md) لفصل التنسيق الحتمي عن الأنشطة ذات الأثر الخارجي.
3. للأنشطة الموزعة وطويلة الأمد التزم بعزل الخطوات وفق [نمط Temporal للتنفيذ المرن](references/upstream/pydantic-ai/docs/durable_execution/temporal.md).
4. بعد المحاولة افحص الدليل المستقل، وسجّل الفرق والحالة وآخر نقطة آمنة (`checkpoint`)، ولا تفتح موجة تابعة قبل قبول سابقتها.

## 3. الإيقاف الفوري والتسوية عند الانقطاع

1. أوقف الحلقة فوراً عند تحقق القبول، أو بلوغ سقف المحاولات/الوقت، أو تكرار عدم التقدم، أو تبدّل النطاق أو الحاجة لتفويض وفق [بطاقة التشغيل وحالاتها](references/run-plan.md).
2. عند الانقطاع افحص الأثر الملتبس في سجل موثوق أولاً (`needs-reconciliation`) قبل السماح بأي إعادة، وتحقّق من تطابق لقطة الاستئناف مع المدخل والإصدار والصلاحية الحالية.
3. لتفعيل إلغاء منظم أو تعليق الحلقة راجع [آلية إيقاف الحلقة](references/upstream/claude-plugins/plugins/ralph-loop/commands/cancel-ralph.md).
4. عند تشغيل حلقات التطوير التكرارية عبر الطرفية طبّق [بروتوكول هندسة الحلقة](references/loop-engineering.md) وأداته المحلية:

```sh
python3 -B scripts/loop_guard.py example-01 status
```

## 4. بوابة القرار والأمثلة الثنائية

- تُحجب الموجة تلقائياً عند وجود مسار كتابة مشترك دون مالك واحد، أو حالة `unknown` غير مسوّاة، أو استنفاد الميزانية دون إعادة تعيين.
- افصل بين التقدّم الجزئي (`progress`) وبين القبول الكامل (`pass` + مراجعة مستقلة)، ولا تحوّل تجربة واحدة ناجحة إلى قاعدة دون [skill-retro](../skill-retro/SKILL.md).
- تحقّق عند أي استئناف من ثبات `input_hash` ومرجع الإصدار والصلاحيات الحالية قبل إعادة استغلال اللقطة المحفوظة.
- بعد فشلين متتاليين بنفس المسار، أوقف المحاولة الثالثة وأعد فحص الفرضية المشتركة بدل تكرار نفس الأسلوب.
- أرفق في التسليم النهائي: معرّف التشغيل، السقف المعتمد والمستهلك، سبب التوقف الدقيق، ومسارات الأدلة المحفوظة.
- **AR:** «صمّم خطة تشغيل محدودة بـ 3 محاولات لترحيل دفعة مع إيقاف عند تصادم الملكية أو أثر مجهول».
- **AR (استئناف):** «استأنف موجة متوقفة من آخر checkpoint بعد التحقق من أثر المحاولة المنقطعة دون تصفير العداد».
- **EN:** “Design a bounded-run-plan with strict attempt/time budgets, conflict gates, and deterministic resume checkpoints.”
- **EN (No-progress stop):** “Halt the iterative loop via loop_guard.py after two stalled waves and surface remaining evidence.”
- **فحص الميزانية المستمر:** احسب المحاولات المحجوزة قبل التنفيذ حتى لو انقطع الأمر قبل اكتماله، ولا تعِد تعيين العداد عند الاستئناف.
- **حسم `needs-reconciliation`:** لا تطلق إعادة كتابة لمحاولة انقطعت على أثر خارجي قبل مطابقة حالة الوجهة في سجل موثوق.
- **فصل الموافقة عن الحلقة:** لا تُضف أوامر النشر الحي أو الإنفاق داخل حلقة إعادة محاولة آلية؛ أوقف الحلقة لبطاقة التفويض.
- **توثيق التوقف الكامل:** بيّن في التسليم آخر نقطة آمنة، الميزانية المستهلكة والمتبقية، والفروق المرجعية المفتوحة.
- **شاهد النفي في الاختبار:** جرّب انقطاع آخر محاولة وتصادم المسارات في [run-plan.md](references/run-plan.md) وتأكد من بقاء عدد الأوامر صفراً.

## 5. حدود الاستيراد والتسليم

- ابدأ من [خريطة المصادر](references/composition-map.md) لاستخراج ضوابط التنفيذ المرن عبر `agent_os_search` و`offset`.
- عند تعارض خطافات المضيف مع السجل المحلي طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لعتبات عدم التقدم وتصادم الملكية وفحص الانقطاع.
- اربط المراجع بإصداراتها في [قفل المصادر](references/sources.lock.json).

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [الدفعة 4](../../.ai/skill-audit/batch-4-workflows.md) · [مهارة loop-engineering](https://github.com/selmakcby/loop-engineering/blob/master/SKILL.md) · [تسجيل Ralph Stop](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/ralph-loop/hooks/hooks.json#L200) | [قرار المحاولة والسجل](references/run-plan.md#قرار-المحاولة) يجمع السقف ودليلًا مستقلًا لكل موجة. | استئناف يستبقي المحاولات المحجوزة وحد الوقت. آلية Stop hook مرتبطة بالمضيف. | [انقطاع مع آخر محاولة](references/run-plan.md#عينات-القبول) يتوقف عند السقف. |
| [الدفعة 4](../../.ai/skill-audit/batch-4-workflows.md) · [swarms](https://github.com/am-will/swarms) · [Continuous-Claude](https://github.com/parcadei/Continuous-Claude-v3) | [بطاقة تشغيل](references/run-plan.md#بطاقة-التشغيل) تربط مالك الملفات والتبعية ونقطة الاستئناف بالتسليم. | التصادم يمنع فتح الموجة حتى يُحل. يعمل سجل التسليم محليًا بكتابة مقصودة. | [تصادم المسارات وفشل التبعية](references/run-plan.md#عينات-القبول) يحجبان الموجة. |
