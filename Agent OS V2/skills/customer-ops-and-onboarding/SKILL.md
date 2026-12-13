---
name: customer-ops-and-onboarding
description: خطة تهيئة عملاء ودعم وتقليل تسرب بمقاييس SLA ومسودات رسائل ثنائية اللغة دون إرسال حي.
---

# customer-ops-and-onboarding

معرّف المخرج الرئيسي `onboarding-retention-plan`. لا يملك الحملات الترويجية (`campaign-content-pack`)، ولا ربط الويب هوك برمجياً (`event-workflow`)، ولا يرسل رسائل حية دون `approval-card`.

1. **مراحل التهيئة (`Time-to-Value`):** حدّد مراحل التفعيل والوصول لأول قيمة، وإشارات خطر التسرب المبكرة.
2. **مصفوفة `SLA` والتصعيد (`Zammad`):** اربط أزمنة الاستجابة والتحديث والحل بساعات العمل الفعلية، وافصل قواعد التوجيه عن الإرسال التلقائي.
3. **مركز المساعدة ثنائي اللغة (`Docusaurus`):** ثبّت شجرة تنقل موحدة مع `direction: 'rtl'` للعربية وخصائص CSS منطقية.
4. **مسودات الرسائل وحماية `PII` (`GOV.UK`):** وسّم كل الرسائل بـ`DRAFT` للمراجعة البشرية، وجرّد تقارير الرضا والاحتفاظ من البيانات الشخصية.
5. **التحقق:** شغّل [فاحص خطة التهيئة والدعم](references/check_onboarding_plan.py) للتأكد من وسم `DRAFT` وساعات العمل وحماية PII.

## أمثلة عربية / English
- **AR:** «ضع خطة تهيئة ودعم للعملاء الجدد لتقليل التسرب في أول 14 يومًا مع مسودات رسائل ومقاييس SLA».
- **EN:** “Create a 14-day customer onboarding, support SLA, and churn-reduction plan with draft templates.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 04](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-04.md#customer-ops-and-onboarding) · Chatwoot، Zammad، Docusaurus، GOV.UK Service Manual | ربط SLA بساعات العمل، وسم المسودات `DRAFT`، هيكل مساعدة RTL، وتجريد PII | وحدة SLA في Chatwoot تتبع Enterprise، والإرسال التلقائي عبر Triggers يحتاج موافقة | [اختبارات خطة التهيئة](references/test_onboarding_plan.py) |
