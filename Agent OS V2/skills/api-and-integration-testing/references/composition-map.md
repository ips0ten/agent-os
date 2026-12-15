# خريطة الوحدات المثبتة والبحث الثنائي اللغة — `api-and-integration-testing`

تُقرأ ملفات `upstream/` كمرجع تقني لمواصفة `OpenAPI` واختبارات العقود `Pact` والتكامل المعزول، لا كإذن لاستدعاء أنظمة إنتاجية أو استخدام بيانات حقيقية. تطابق الملفات الأصل بترخيص `0644` دون ملفات `README`.

## [OAI/OpenAPI-Specification](https://github.com/OAI/OpenAPI-Specification/tree/4f86429f134f7e48b6351563549b4502fc69de52) (`Apache-2.0`)
- [مواصفة OpenAPI 3.1.0](upstream/openapi-specification/versions/3.1.0.md): البنية القياسية لوصف المسارات، المعاملات، أجسام الطلب والاستجابة، رموز الحالة، و`JSON Schema`.

## [pact-foundation/docs.pact.io](https://github.com/pact-foundation/docs.pact.io/tree/0345678ea3fd90cffefe0c31d115847e295c4c50) (`MIT`)
- [مصطلحات Pact الأساسية](upstream/pact-docs/website/docs/getting_started/terminology.md): تعريف `Service Consumer` و`Service Provider` و`Interaction` و`Provider state` و`Pact Matrix`.
- [كيف يعمل Pact](upstream/pact-docs/website/docs/getting_started/how_pact_works.md): دورة اختبار المستهلك (`mock service`)، تحقق المزوّد (`replay`)، واختبارات الرسائل (`Message Pact`).
- [قواعد المطابقة في Pact](upstream/pact-docs/website/docs/getting_started/matching.md): مطابقة التعابير النمطية والنوع (`type matching`) وتفادي التطابق الحرفي الهش.
- [اختبار العقد مقابل الاختبار الوظيفي](upstream/pact-docs/website/docs/consumer/contract_tests_not_functional_tests.md): حدود مسؤولية العقد (`how validation fails`) مقابل منطق العمل الداخلي.
- [تحقق المزوّد (`Provider Verification`)](upstream/pact-docs/website/docs/provider.md): التشغيل المحلي/CI، حدود الـ `stubbing` بعد استخراج جسم الطلب، ونشر النتائج.
- [بوابة التوافق `can-i-deploy`](upstream/pact-docs/website/docs/pact_broker/can_i_deploy.md): فحص مصفوفة التوافق وتسجيل النشر (`record-deployment`) قبل الإطلاق.
- [أتمتة Webhooks في Pact Broker](upstream/pact-docs/website/docs/pact_broker/webhooks.md): حدث `contract_requiring_verification_published` وإعادة تحقق فروع وإصدارات المزوّد.

## المرفقات المحلية والفحص الحتمي
- [قفل المصادر والبصمات](sources.lock.json): يثبت التزامات `SHA-40` وبصمات `SHA-256` لجميع الوثائق المستوردة.
- [الإضافات المحلية وحالات الحافة](local-additions.md): ضوابط العزل، `idempotency`، تغطية المهل والأخطاء، وحدود الـ `stubbing`.
- [قواعد فض التعارض](conflict-resolution.md): حدود الملكية بين المهارات المتجاورة وحسم التعارضات التقنية.
- [عينة الإثبات الاصطناعية](sample_evidence.json): مدخل محلي معقّم خالٍ من الأسرار والبيانات الحية لاختبار الفاحص.
- [فاحص إثبات التكامل](check_api_evidence.py): فاحص بايثون حتمي يتحقق من العزل، الأخطاء، `idempotency`، المطابقة، و`can-i-deploy`.
- [اختبارات القبول والرفض](test_api_evidence.py): اختبارات `unittest` تتحقق من قبول العينة السليمة ورفض الإثباتات المعيبة.

## أزواج البحث الثنائي اللغة (`FTS5`)
- اختبار العقد والمستهلك والمزوّد ← `Consumer testing` أو `Provider verification` أو `Interaction`
- قواعد المطابقة والنوع والتعابير النمطية ← `Type matching` أو `Regular expressions` أو `matching`
- حدود الاختبار الوظيفي والعقد ← `contract tests` أو `functional tests` أو `validation`
- بوابة النشر والمصفوفة ← `can-i-deploy` أو `Pact Matrix` أو `record-deployment`
- تشغيل المزوّد وعزل الاعتماديات ← `stub layers` أو `Provider` أو `Pact Broker`
- أتمتة تحديثات العقود ← `webhooks` أو `contract_requiring_verification_published`
- مواصفة المسارات والمخطط ← `OpenAPI Specification` أو `OpenAPI Document` أو `Media Types`
