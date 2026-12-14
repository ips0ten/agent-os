---
name: cloud-and-iac
description: خطة بنية سحابية وIaC (OpenTofu/Terraform) بتشفير الحالة وعزل البيئات وتحليل نطاق الأثر وخطة تراجع دون تنفيذ حي بلا إذن.
composition: upstream-first
---

# تخطيط البنية السحابية والـ Infrastructure as Code (`cloud-and-iac`)

معرّف المخرج الرئيسي `cloud-infrastructure-plan`: خطة معمارية وتغييرية لبيئة سحابية وملفات `OpenTofu`/`Terraform` تربط الموارد بتشفير الحالة وعزل البيئات وتحليل نطاق الأثر (`blast radius`) وخطة التراجع، دون تنفيذ `apply` أو `destroy` حي.
حدود الملكية: لا يملك قرار جاهزية الإصدار والـ CI/CD ([devsecops](../devsecops/SKILL.md) `release-readiness`)، ولا تشغيل مضيف Linux المحلي أو Compose/Caddy ([linux-sysadmin-and-local-infra](../linux-sysadmin-and-local-infra/SKILL.md) `local-infra-runbook`)، ولا المراجعة الأمنية الدفاعية للكود ([defensive-review](../defensive-review/SKILL.md) `defensive-impact-review`)، ولا رصد OpenTelemetry واختبار الحمل ([performance-and-observability](../performance-and-observability/SKILL.md) `observability-perf-report`)، ولا بطاقة اعتماد التنفيذ المحمي ([security-guardrails](../security-guardrails/SKILL.md) `approval-card`).

## Gotchas

- **لا تغشّ في فصل `plan` عن `apply`:** نجاح `validate` أو `plan` محلياً لا يثبت صلاحية النشر الإنتاجي؛ أي `apply` أو `destroy` أو تعديل `state` حي يتطلب `approval-card` من [security-guardrails](../security-guardrails/SKILL.md).
- **مصيدة خفية في استبدال الموارد (`create_before_destroy`):** تفعيل `create_before_destroy` مع أسماء موارد ثابتة (مثل S3 bucket أو IAM role أو DNS record) يسبب تصادماً عند الإنشاء قبل الهدم كما يوضح [تدمير الموارد](references/upstream/opentofu/docs/destroying.md).
- **انقطاع التشفير وتدوير المفاتيح:** فقدان `fallback` في إعداد `state_encryption` يقفل قراءة الحالة عند تدوير المفتاح وفق [تشفير الحالة](references/upstream/opentofu/docs/state_encryption.md).
- **تلوث الحالة عبر البيئات:** مشاركة `backend` key واحد أو `terraform.tfvars` واحد بين `dev` و`staging` و`prod` يحوّل تجربة صغيرة إلى كارثة إنتاجية.
- **عناوين المزودين والنسخ:** تغيير `provider` alias أو حذفه بعد وجود موارد في الحالة يكسر ربط المورد وفق [مراجع المزودين](references/upstream/opentofu/docs/provider-references.md).

## 1. المدخلات وبناء هرمية الوحدات

1. راجع فروع القرار في [فروع القرار](../../config/decision-forks.json) لتثبيت المزود والبيئة (`dev`/`staging`/`prod`) وحد الكلفة، وما إذا كانت هناك موارد قائمة يلزم استيرادها (`import`) بدل إعادة إنشائها، وحدّ الانقطاع المقبول.
2. ثبّت قيود إصدارات المزودين (`version_constraint`) وسياسة فصل الحالة (`remote state` + `locking_enabled`) لكل بيئة. لا تقبل قيماً حقيقية لمفاتيح أو بيانات اعتماد في المخرجات أو الأمثلة.
3. افصل `Resource module` عن `Infrastructure module` وعن طبقة `Composition` لكل بيئة وحساب، مع عزل `main.tf` و`variables.tf` و`outputs.tf` و`versions.tf` وفق [المفاهيم الأساسية](references/upstream/terraform-best-practices/key-concepts.md) و[هيكلة الكود](references/upstream/terraform-best-practices/code-structure.md).
4. اضبط `state_encryption` بمزود مفتاح صريح وطريقة تشفير وسياسة `fallback` عند تدوير المفتاح وفق [تشفير الحالة](references/upstream/opentofu/docs/state_encryption.md).

## 2. تحليل المخطط ونطاق الأثر (`Plan` & `Lifecycle`)

1. تتبّع تدفق الطلب بين CLI والـ Backend وباني الرسم البياني (`Graph Builder`) ومدير الحالة لفصل أخطاء التهيئة عن أخطاء المزود وفق [معمارية OpenTofu](references/upstream/opentofu/docs/architecture.md).
2. صنّف كل تغيير مورد (`create`/`update`/`replace`/`destroy`) وراجع سلوك التخطيط الخاص (`create_before_destroy`، `prevent_destroy`، `ignore_changes`) وفق [سلوكيات التخطيط](references/upstream/opentofu/docs/planning-behaviors.md).
3. تحقّق من دورة حياة البروتوكول (`ValidateResourceConfig` → `PlanResourceChange` → `UpgradeResourceState`) ومن سلوك الهدم والاستبدال وفق [دورة حياة تغيير المورد](references/upstream/opentofu/docs/resource-instance-change-lifecycle.md) و[تدمير الموارد](references/upstream/opentofu/docs/destroying.md).
4. عند إعادة الهيكلة أو نقل مورد بين الوحدات، أدرج كتل `moved {}` أو خطوات `state mv` لمنع الهدم غير المقصود، وتجنّب `static_name` مع `create_before_destroy`.
5. افرض مبدأ أقل صلاحية في سياسات IAM (منع الجمع بين `*` في `actions` و`*` في `resources`) وعزل الشبكة، وحماية الموارد ذات الحالة (`database`، `kms`، `vpc`) بـ `prevent_destroy` أو بوابة موافقة مسبقة.

## 3. خطة التراجع والتحقق المحلي وبوابة القبول

1. أرفق خطة تراجع صريحة لكل تغيير خطير: لقطة حالة قبل التطبيق (`state_snapshot_before_apply`)، خطوات `state mv`/`import` أو استعادة اللقطة، وخطة بديلة عند تعذر التراجع التلقائي.
2. راجع [خريطة التركيب](references/composition-map.md) للبحث الثنائي اللغة، وطبّق [الإضافات المحلية](references/local-additions.md) و[قرارات التعارض](references/conflict-resolution.md)، وتحقق من [بصمات المصادر](references/sources.lock.json).
3. شغّل الفاحص المحلي على [العينة الاصطناعية](references/sample_plan.json) عبر [فاحص خطة البنية](references/check_iac_plan.py) و[اختباراته](references/test_iac_plan.py):

```sh
python3 -B skills/cloud-and-iac/references/check_iac_plan.py
python3 -B -m unittest discover -s skills/cloud-and-iac/references -v
```

4. **بوابة الرفض الحتمي:** يُرفض `cloud-infrastructure-plan` إذا خلا من تشفير الحالة أو `fallback`، أو سمح بـ IAM wildcard شامل، أو مسح مورداً ذا حالة بلا بوابة موافقة، أو خلط مفاتيح الحالة بين البيئات، أو غاب تثبيت المزود أو خطة التراجع.
5. عند التسليم النهائي أرفق دليل التحقق عبر [verification-before-completion](../verification-before-completion/SKILL.md)، ولا تطلب تنفيذ `apply` حي إلا ببطاقة اعتماد من [security-guardrails](../security-guardrails/SKILL.md).

## تسليم الخطة لمراجع مستقل
- اربط الخطة ببصمة مصدرها ونسخة المزود واسم مساحة العمل دون إرفاق حالة قد تحتوي أسرارًا.
- إذا تغيرت الحالة بعد المراجعة فألغِ اعتماد الخطة القديمة واطلب فرقًا جديدًا.
- قارن مدة تهيئة البديل بنافذة الانقطاع وتحقق من سعة الموارد المزدوجة عند الاستبدال.
- إن كانت استعادة الحالة لا تعيد البيانات فعليًا فأرفق اختبار استرداد منفصلًا.
- افصل إقرار صحة الخطة عن تفويض التطبيق ولا تسمح بترقية تلقائية.

## 4. أمثلة عربية / English

- **AR:** «أعدّ خطة بنية سحابية بـ OpenTofu لشبكة VPC وقاعدة بيانات مع تشفير الحالة وتحليل أثر الاستبدال وخطة تراجع».
- **AR (تعديل حالة):** «افحص مخاطر استبدال وحدة IAM وحاوية التخزين في `prod` دون حذف البيانات، وحدّد بوابة الموافقة المطلوبة».
- **EN:** “Design a multi-environment OpenTofu infrastructure plan with encrypted remote state, blast-radius analysis, and rollback steps.”
- **EN (Refactor):** “Plan a safe module restructure and provider alias upgrade without destroying stateful resources.”
- **حالة قريبة:** «قيّم جاهزية نشر النسخة وخطوة Canary في CI/CD» ← [devsecops](../devsecops/SKILL.md) (`release-readiness`).
- **حالة قريبة:** «اكتب دليل تشغيل Docker Compose وCaddy وsystemd على خادم محلي» ← [linux-sysadmin-and-local-infra](../linux-sysadmin-and-local-infra/SKILL.md) (`local-infra-runbook`).
- **حالة قريبة:** «نفّذ كود تطبيق أو أصلح مسار API في المستودع» ← [software-delivery](../software-delivery/SKILL.md) (`software-change`).
