---
name: api-and-integration-testing
description: إثبات توافق عقود API وسلوك التكامل بين المستهلك والمزوّد وحالات الإخفاق والمهل والـ idempotency عبر اختبارات محلية معزولة دون بيانات حية.
composition: upstream-first
---

# اختبار عقود API والتكامل (`api-and-integration-testing`)

معرّف المخرج الرئيسي `api-integration-evidence`: حزمة إثبات توافق عقد `OpenAPI`/`Pact` وسلوك التكامل بين `Consumer` و`Provider` وحالات الإخفاق والمهل وإعادة المحاولة (`idempotency`) في بيئة محلية أو معزولة، دون استدعاء أنظمة إنتاجية أو استخدام أسرار حقيقية.
حدود الملكية: لا يملك تصميم عقد API وخطط الترحيل القابلة للعكس ([backend-and-database](../backend-and-database/SKILL.md) `api-migration-contract`)، ولا تنفيذ كود التطبيق وإصلاح المسارات ([software-delivery](../software-delivery/SKILL.md) `software-change`)، ولا اختبار واجهات الويب في المتصفح ([browser-testing](../browser-testing/SKILL.md) `browser-journey-evidence`)، ولا قياس الحمل `k6` ورصد `OpenTelemetry` ([performance-and-observability](../performance-and-observability/SKILL.md) `observability-perf-report`)، ولا قرار جاهزية الإصدار ([devsecops](../devsecops/SKILL.md) `release-readiness`)، ولا بطاقة اعتماد الأفعال المحمية ([security-guardrails](../security-guardrails/SKILL.md) `approval-card`).

## Gotchas

- **لا تخلط اختبار العقد بالاختبار الوظيفي:** اختبار العقد يثبت تطابق الطلب والاستجابة بين المستهلك والمزوّد لا منطق العمل الداخلي أو آثار قاعدة البيانات؛ راجع [العقود مقابل الاختبار الوظيفي](references/upstream/pact-docs/website/docs/consumer/contract_tests_not_functional_tests.md).
- **فخّ المطابقة الصارمة (`Over-specification`):** تثبيت القيم الحرفية للمعرّفات والطوابع الزمنية ونصوص الأخطاء التفصيلية يكسر العقد عند أي تعديل آمن؛ استخدم مطابقات النوع والتعابير النمطية وفق [المطابقة في Pact](references/upstream/pact-docs/website/docs/getting_started/matching.md).
- **تحقق المزوّد ضد خدمة حية أو بـ stub فوق التحقق:** يجب تشغيل تحقق المزوّد محلياً أو في CI على بيئة معزولة، وعزل الاعتماديات اللاحقة بعد مرحلة استخراج وتحقق جسم الطلب وفق [تحقق المزوّد](references/upstream/pact-docs/website/docs/provider.md).
- **النشر دون فحص المصفوفة (`can-i-deploy`):** نجاح اختبارات المستهلك وحدها لا يثبت التوافق مع نسخة المزوّد المنشورة في البيئة المستهدفة وفق [بوابة can-i-deploy](references/upstream/pact-docs/website/docs/pact_broker/can_i_deploy.md).
- **إغفال حالات الإخفاق والـ `idempotency`:** الاكتفاء بـ `200 OK` يهمل استجابات `4xx`/`5xx` والمهل وتكرار طلبات الإنشاء والدفع عند إعادة المحاولة.

## 1. المدخلات وتثبيت العقد والبيئة المعزولة

1. راجع فروع القرار في [فروع القرار](../../config/decision-forks.json) لتحديد نسخة العقد، بيئة الاختبار المعزولة (`isolated-mock` / `local-sandbox`)، الأثر الجانبي المراد منع تكراره، والسلوك المتوقع عند المهلة وإعادة الطلب.
2. طابق مسارات الاستدعاء، أنواع المحتوى، ومخططات الأخطاء مع [مواصفة OpenAPI 3.1.0](references/upstream/openapi-specification/versions/3.1.0.md)، واضبط أدوار `Consumer` و`Provider` و`Provider state` و`Pact file` وفق [مصطلحات Pact](references/upstream/pact-docs/website/docs/getting_started/terminology.md).
3. احظر أي رابط إنتاجي (`live_production_target: false`) وأي رموز تفويض أو بيانات عملاء حقيقية؛ استعمل بيانات اصطناعية معقّمة فقط.

## 2. مصفوفة التفاعلات وحالات الإخفاق وإعادة المحاولة

1. ابنِ تفاعلات المستهلك المستقلة عبر خادم المحاكاة أو `Message Pact` وتحقق من replay المزوّد لكل `provider_state` وفق [كيف يعمل Pact](references/upstream/pact-docs/website/docs/getting_started/how_pact_works.md).
2. اختر قواعد المطابقة المناسبة (`type` للحقول المتغيرة، `regex` للصيغ الثابتة مثل التواريخ أو المعرفات) وتجنّب ربط العقد بقواعد التحقق الداخلية التفصيلية للمزوّد وفق [المطابقة](references/upstream/pact-docs/website/docs/getting_started/matching.md).
3. أدرج حالات إخفاق صريحة تغطي `4xx` (مثل `400`/`409`/`422`) و`5xx` أو المهلة (`timeout`)، وتحقّق من وجود `idempotency_key` وضمان عدم تكرار الأثر الجانبي عند إعادة محاولة طلبات `POST`/`PUT`/`PATCH`.
4. وثّق آلية أتمتة التحقق عبر حدث `contract_requiring_verification_published` في [Webhooks](references/upstream/pact-docs/website/docs/pact_broker/webhooks.md) وبوابة التوافق في [can-i-deploy](references/upstream/pact-docs/website/docs/pact_broker/can_i_deploy.md).

## 3. بوابة التحقق المحلي والقبول

1. راجع [خريطة التركيب](references/composition-map.md) للبحث الثنائي اللغة، وطبّق [الإضافات المحلية](references/local-additions.md) و[فضّ التعارض](references/conflict-resolution.md)، وتحقق من [بصمات المصادر](references/sources.lock.json).
2. شغّل الفاحص المحلي الحتمي على [عينة الإثبات الاصطناعية](references/sample_evidence.json) عبر [فاحص إثبات التكامل](references/check_api_evidence.py) و[اختباراته](references/test_api_evidence.py):

```sh
python3 -B skills/api-and-integration-testing/references/check_api_evidence.py
python3 -B -m unittest discover -s skills/api-and-integration-testing/references -v
```

3. **بوابة الرفض الحتمي:** يُرفض `api-integration-evidence` إذا استهدف بيئة إنتاج حية، أو احتوى أسراراً غير معقّمة، أو خلا من حالات إخفاق `4xx`/`5xx`/مهلة، أو سمح بإعادة محاولة عملية مبدّلة للحالة بلا `idempotency_key`، أو وضع stub قبل التحقق من جسم الطلب، أو أهمل `can-i-deploy`.
4. عند التسليم النهائي أرفق دليل التحقق عبر [verification-before-completion](../verification-before-completion/SKILL.md)، وأحِل أي طلب نشر أو فتح بوابة إنتاجية إلى [devsecops](../devsecops/SKILL.md) و[security-guardrails](../security-guardrails/SKILL.md).

## عزل الدليل والنتائج المضللة
- استخدم معرّف تشغيل مستقل كي لا ينجح عقد بسبب أثر بقي من تشغيل سابق.
- تحقّق من فرق غياب الحقل ووجوده بقيمة null ومن توافق العميل الأقدم مع حقل إضافي.
- ثبّت الوقت في اختبارات انتهاء الصلاحية وجرّب لحظة قبل الحد وعنده وبعده.
- افحص الأثر المرصود في مخزن الاختبار بعد المهلة لا عدد الاستجابات الناجحة فقط.
- أرسل حدثين مترابطين بترتيب معكوس إلى المزدوج المحلي، وتحقق من عدم رجوع الحالة للأقدم.
- أعد تشغيل الاختبار بعد تغيير نسخة المزوّد ولا تورث اعتماد الإصدار السابق.
- إذا تعذر تشغيل المزوّد فصنّف الدليل اختبار مستهلك فقط، لا نجاح تكامل شامل.

## 4. أمثلة عربية / English

- **AR:** «اختبر تكامل واجهة الدفع بين بوابة الطلبات ومزوّد الفوترة مع حالات الإخفاق والمهل وidempotency».
- **AR (تعديل عقد):** «أثبت توافق عقد `OpenAPI 3.1.0` وملفات Pact لخدمة الحجوزات قبل الترقية عبر `can-i-deploy`».
- **EN:** “Test this API contract between consumer and provider including timeout retries, idempotency, and 4xx/5xx cases.”
- **EN (Broker Gate):** “Produce isolated contract verification evidence and a `can-i-deploy` compatibility check.”
- **حالة قريبة:** «صمّم عقد الحجوزات وخطة ترحيل قاعدة البيانات القابلة للعكس» ← [backend-and-database](../backend-and-database/SKILL.md) (`api-migration-contract`).
- **حالة قريبة:** «اختبر رحلة الدفع في المتصفح من واجهة المستخدم» ← [browser-testing](../browser-testing/SKILL.md) (`browser-journey-evidence`).
- **حالة قريبة:** «اضبط عتبات الحمل في k6 وتتبع OpenTelemetry لنقطة الدفع» ← [performance-and-observability](../performance-and-observability/SKILL.md) (`observability-perf-report`).
