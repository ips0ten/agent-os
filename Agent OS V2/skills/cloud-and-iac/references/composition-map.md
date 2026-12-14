# خريطة الوحدات المثبتة والبحث الثنائي اللغة — `cloud-and-iac`

تُقرأ ملفات `upstream/` كمرجع هندسي لتصميم خطط البنية السحابية و`OpenTofu`/`Terraform`، لا كصلاحية لتنفيذ `apply` أو `destroy` على بيئة سحابية حية. تطابق البايتات الأصل بترخيص `0644` دون ملفات `README`.

## [opentofu/opentofu](https://github.com/opentofu/opentofu/tree/7c24973048c7442378aa9b4853b3410cff977460) (`MPL-2.0`)
- [معمارية OpenTofu الأساسية](upstream/opentofu/docs/architecture.md): تدفق الطلب من CLI إلى Backends وConfiguration Loader وState Manager وGraph Builder وGraph Walk.
- [سلوكيات التخطيط](upstream/opentofu/docs/planning-behaviors.md): قواعد التخطيط الافتراضية والخاصة (`create_before_destroy`، `prevent_destroy`، `ignore_changes`، وسلوكيات المزود).
- [دورة حياة تغيير المورد](upstream/opentofu/docs/resource-instance-change-lifecycle.md): بروتوكول المزود (`ValidateResourceConfig`، `PlanResourceChange`، `ApplyResourceChange`، `UpgradeResourceState`، `ReadResource`).
- [تدمير الموارد والاستبدال](upstream/opentofu/docs/destroying.md): إنشاء، تحديث، حذف بسيط، استبدال، ومصائد `Create Before Destroy` وتعارض الأسماء الثابتة.
- [تشفير الحالة والخطة](upstream/opentofu/docs/state_encryption.md): تشفير الحالة من جهة العميل، مزودات المفاتيح (`composite`، `pbkdf2`، KMS)، وسياسة `fallback` عند التدوير.
- [مراجع المزودين والنسخ](upstream/opentofu/docs/provider-references.md): عنونة المزودين في اللغة والحالة (`Provider Type`، `Alias`، `Versions`) ومخاطر تغيير الاسم أو النسخة.

## [antonbabenko/terraform-best-practices](https://github.com/antonbabenko/terraform-best-practices/tree/ad36b0f3e40ebcee3a8cb706d1b5387540ce7f16) (`CC-BY-4.0`)
- [المفاهيم الأساسية](upstream/terraform-best-practices/key-concepts.md): الفصل بين `Resource` و`Resource module` و`Infrastructure module` و`Composition` و`Remote state`.
- [هيكلة الكود والبيئات](upstream/terraform-best-practices/code-structure.md): تنظيم الملفات القياسي (`main.tf`، `variables.tf`، `outputs.tf`، `versions.tf`، `terraform.tfvars`) وعزل التكوين عبر البيئات.

## المرفقات المحلية والفحص الحتمي
- [قفل المصادر والبصمات](sources.lock.json): يثبت التزامات `SHA-40` وبصمات `SHA-256` لجميع الوثائق المستوردة.
- [الإضافات المحلية وحالات الحافة](local-additions.md): ضوابط تشفير الحالة، تدوير المفاتيح، عزل البيئات، وتضارب دورة الحياة.
- [قواعد فض التعارض](conflict-resolution.md): ترتيب الأولوية بين المراجع المحلية، حدود المهارات، وبوابات الموافقة.
- [عينة الخطة الاصطناعية](sample_plan.json): مدخل محلي خالٍ من الأسرار والبيانات الحية لاختبار الفاحص.
- [فاحص خطة البنية](check_iac_plan.py): فاحص بايثون حتمي يتحقق من تشفير الحالة، قفل الحالة، عزل البيئات، IAM، والتراجع.
- [اختبارات القبول والرفض](test_iac_plan.py): اختبارات `unittest` تتحقق من قبول العينة السليمة ورفض الخطط المعيبة.

## أزواج البحث الثنائي اللغة (`FTS5`)
- تشفير الحالة وتدوير المفاتيح ← `state encryption` أو `key_provider` أو `fallback`
- استبدال الموارد وتدميرها ← `Create Before Destroy` أو `Resource Replacement` أو `destroying`
- سلوك التخطيط ودورة الحياة ← `PlanResourceChange` أو `UpgradeResourceState` أو `planning behaviors`
- مراجع المزودين والنسخ ← `Provider Alias` أو `Provider Versions` أو `provider references`
- هيكلة الوحدات وعزل البيئات ← `Infrastructure module` أو `Composition` أو `remote state`
- معمارية المخطط والـ Backend ← `Graph Builder` أو `State Manager` أو `Backends`
