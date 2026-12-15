# قواعد فض التعارض — `api-and-integration-testing`

الملفات تحت `references/upstream/` مراجع تقنية لـ `OpenAPI 3.1.0` و`Pact` للقراءة فقط، ولا تمنح صلاحية تشغيل اختبارات على بيئات إنتاجية حية أو إرسال بيانات عملاء حقيقية.

## 1. حدود الملكية بين المهارات المتجاورة
1. تملك هذه المهارة `api-integration-evidence` (اختبارات العقود `Consumer`/`Provider`، محاكاة التفاعلات، التحقق من حالات الإخفاق والمهل و`idempotency`، وفحص مصفوفة التوافق).
2. تصميم عقد API وهيكلة الجداول والترحيلات القابلة للعكس يملكها [backend-and-database](../../backend-and-database/SKILL.md)، وتنفيذ تعديل الكود الفعلي يملكه [software-delivery](../../software-delivery/SKILL.md).
3. رحلات المتصفح E2E على واجهة الويب يملكها [browser-testing](../../browser-testing/SKILL.md)، بينما يملك [performance-and-observability](../../performance-and-observability/SKILL.md) اختبارات الحمل `k6` وقياسات `OpenTelemetry`.
4. قرار جاهزية النشر النهائي يملكه [devsecops](../../devsecops/SKILL.md)، وأي فعل محمي أو وصول لبيئة مقيدة يمر عبر [security-guardrails](../../security-guardrails/SKILL.md).

## 2. حسم التعارضات التقنية
- **تعارض سرعة الاختبار مع عزل المزوّد:** عند تعذر تشغيل قاعدة البيانات محلياً في تحقق المزوّد، يُعزل المورد اللاحق فقط بعد طبقة استخراج والتحقق من جسم الطلب (`stubbed_below_validation: true`) لمنع نجاح عقود فاسدة.
- **تعارض دقة الاختبار مع مرونة التطور:** إذا تعارض تطابق حرفي في مثال مستهلك مع تغيّر غير كاسر في المزوّد (مثل طول حقل نصي أو صيغة رسالة خطأ)، تتقدّم مطابقة النوع/التعبير النمطي وفق [المطابقة](upstream/pact-docs/website/docs/getting_started/matching.md).
- **تعارض انحراف OpenAPI عن Pact:** إذا اختلف مخطط `OpenAPI 3.1.0` عن تفاعلات المستهلك، يُسجّل الانحراف كعائق توافق وتُرفض بوابة `can-i-deploy` حتى يُحدّث العقد أو يُراجع المالك في [backend-and-database](../../backend-and-database/SKILL.md).
- **تعارض التكرار الشبكي مع سلامة العمليات المالية:** في طلبات الدفع والإنشاء غير الـ idempotent، تُمنع إعادة المحاولة التلقائية ما لم يُثبت وجود `idempotency_key` وسلامة إعادة الإرسال.
