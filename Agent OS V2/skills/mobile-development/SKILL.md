---
name: mobile-development
description: خطة تسليم تطبيق محمول بـ offline-first ومزامنة idempotent ومصفوفة أجهزة وأثر حزمة لكل متجر دون رفع.
---

# خطة تسليم تطبيق محمول

المخرج `mobile-release-plan`. «خطّط لتسليم تطبيق زيارات يعمل دون اتصال واختبر المزامنة على الهواتف» / “Plan an offline-first field app release with device checks and store artifacts.” التصميم البصري والتفاعلي يملكه `interface-design`، ورحلة الويب في المتصفح يم бигать `browser-journey-evidence`، وتنفيذ الفرق البرمجي يملكه `software-change`، وقرار النشر يملكه `release-readiness`. لا تملك هذه المهارة رفع الحزمة إلى أي متجر.

1. لكل ميزة ثبّت سياسة `offline-first`: القراءة من التخزين المحلي أولًا، وتسجيل التغييرات كعمليات معرّفة (`operation_id`) في طابور، ومزامنة تزايدية عند الاتصال. المعرّف الثابت يتيح إعادة المحاولة دون تكرار الأثر.
2. عند التعارض: إذا كان لدى الخادم نسخة أحدث من أساس التعديل المحلي، اعرض تعارضًا يحتفظ بالنسختين ويحسمه المستخدم؛ لا كتابة صامتة فوق أي منهما.
3. مصفوفة الأجهزة: لكل جهاز: النظام والإصدار والبناء والجهاز ونتيجة `RTL` عربي و`LTR` إنجليزي وإذن الإشعارات عند استخدامه والعودة من الخلفية. شغّل المصفوفة أولًا على محاكيات ثم على جهاز فعلي لكل منصة.
4. المخرجات: `AAB` لنظام Android وأرشيف iOS وخطة اختبار داخلي وبصمة الحزمة؛ لا رفع، ولا إرسال إلى متجر، ولا تغيير إعدادات توقيع.
5. هذه الشريحة تخطيط محلي فقط. استخدم [العينة](references/release_plan.json) و[الفاحص](references/check_plan.py) و[اختبارات القبول](references/test_check_plan.py):

```sh
python3 -B skills/mobile-development/references/check_plan.py skills/mobile-development/references/release_plan.json
python3 -B -m unittest discover -s skills/mobile-development/references -v
```

## Merged Sources & Blind-Spots Added

- [تدقيق المصادر](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-01.md#mobile-development): من وثائق Flutter اعتمدنا هندسة `offline-first` مع مستودع كنقطة تنسيق واحدة واختبار حزمة على الجهاز منفصلًا عن اختبار المكوّن؛ من Now in Android اعتمدنا العرض من التخزين المحلي وتسجيل التغييرات التزايدية واختبار الحذف والمزامنة على حدة، ورفضنا نقل آلية `WorkManager` إلى iOS. الفاحص المحلي يرفض تعارضًا يُكتب فوقه بصمت ويقبل فقط حفظ النسختين، ويرفض أي خطوة رفع إلى متجر.
