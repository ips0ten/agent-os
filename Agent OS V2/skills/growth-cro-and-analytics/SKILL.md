---
name: growth-cro-and-analytics
description: خطة قياس قمع وتحويل وتجربة A/B بمقاييس الحماية وفحص SRM دون تعديل حساب حي.
---

# growth-cro-and-analytics

معرّف المخرج الرئيسي `cro-experiment-plan`. لا يملك نصوص الحملة (`campaign-content-pack`)، ولا توزيع السوشيال ميديا (`social-platform-growth-plan`)، ولا تنفيذ كود التتبع (`software-change`).

1. **تعريف القمع والأحداث:** اربط التجربة بـFeature Flag، وقِس التحويل عبر قمع متعدد الخطوات مع ثبات أسماء الأحداث والخصائص عبر اللغات (`event_name`، `locale`).
2. **فحص توازن العينة (`SRM`):** أدرج فحص Chi-square لتطابق نسب التوزيع كبوابة إلزامية؛ عند وجود عدم تطابق مثل 55/45 ارفض إعلان الفوز وأوقف القراءة.
3. **مقاييس الحماية (`Microsoft ExP`):** صنّف المقاييس إلى مقياس أساسي واحد (Primary OEC) ومقاييس حماية (الكمون، الأخطاء، الانسحاب) بقاعدة توقف مبكر.
4. **تقليل التباين وحساب `MDE`:** استخدم بيانات ما قبل التعرض (`CUPED`) عند توافرها وحدّد حجم العينة الدنيا قبل الإطلاق.
5. **التحقق:** شغّل [فاحص خطة التحويل](references/check_cro_plan.py) للتأكد من رفض إعلان الفوز عند فشل SRM أو غياب مقاييس الحماية.

## أمثلة عربية / English
- **AR:** «صمّم خطة قياس قمع الاشتراك وتجربة A/B لصفحة التسعير مع مقاييس الحماية وشرط SRM».
- **EN:** “Create a funnel analytics and A/B experiment plan for the pricing flow with guardrail metrics and SRM checks.”

## Merged Sources & Blind-Spots Added

| مصدر التدقيق | الوصفة المدمجة | الفجوة المغطاة | شاهد التحقق |
|---|---|---|---|
| [تدقيق مصادر الإنتاج 04](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-04.md#growth-cro-and-analytics) · GrowthBook `gbstats`، PostHog، Microsoft ExP، GA4 | فحص SRM الإلزامي، قمع متعدد الخطوات، ومقاييس الحماية STEDII | Matomo Core يفتقد Funnels وA/B في النسخة المجانية، و`DebugView` لا يثبت صحة الإسناد | [اختبارات خطة التحويل](references/test_cro_plan.py) |
