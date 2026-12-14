---
name: mobile-development
description: خطة تسليم تطبيق محمول بـ offline-first ومزامنة idempotent ومصفوفة أجهزة وأثر حزمة لكل متجر دون رفع.
composition: upstream-first
---

# خطة تسليم تطبيق محمول

المخرج `mobile-release-plan`. «خطّط لتسليم تطبيق زيارات يعمل دون اتصال واختبر المزامنة على الهواتف» / “Plan an offline-first field app release with device checks and store artifacts.” التصميم البصري والتفاعلي يملكه [frontend-design](../frontend-design/SKILL.md)، ورحلة الويب في المتصفح يملكها [browser-testing](../browser-testing/SKILL.md)، وتنفيذ الفرق البرمجي يملكه [software-delivery](../software-delivery/SKILL.md)، وقرار النشر يملكه [devsecops](../devsecops/SKILL.md). لا تملك هذه المهارة رفع الحزمة إلى أي متجر.

## 1. هندسة العمل دون اتصال وحل التعارض

1. لكل ميزة ثبّت سياسة `offline-first` وفق [هندسة Offline-first](references/upstream/flutter/sites/docs/src/content/app-architecture/design-patterns/offline-first.md): القراءة من التخزين المحلي أولاً، وتسجيل التغييرات كعمليات معرّفة (`operation_id`) في طابور محلي.
2. عند تحديث الواجهة قبل تأكيد الخادم التزم بضوابط [الحالة التفاؤلية](references/upstream/flutter/sites/docs/src/content/app-architecture/design-patterns/optimistic-state.md) مع مسار تراجع واضح عند فشل الطلب.
3. المعرّف الثابت (`operation_id`) يتيح إعادة المحاولة دون تكرار الأثر عند انقطاع الشبكة المتكرر.
4. **سياسة التعارض الصارمة:** إذا كان لدى الخادم نسخة أحدث من أساس التعديل المحلي، اعرض تعارضاً يحتفظ بالنسختين ويحسمه المستخدم؛ ممنوع الكتابة الصامتة فوق أي منهما.

## 2. مصفوفة الأجهزة والـ RTL والأداء

1. وثّق لكل جهاز في المصفوفة: النظام، الإصدار، البناء، الجهاز، ونتيجة `RTL` عربي و`LTR` إنجليزي، وإذن الإشعارات والعودة من الخلفية.
2. راجع ضبط اتجاه التطبيق وإعادة التخطيط في [إدارة RTL في React Native](references/upstream/react-native/docs/i18nmanager.md) وموازنة الأداء في [أداء التطبيق المحمول](references/upstream/react-native/docs/performance.md).
3. شغّل المصفوفة أولاً على المحاكيات ثم على جهاز فعلي لكل منصة (`Android` و`iOS`) قبل اعتماد التغليف.
4. لا تنقل آلية خلفية خاصة بـ`Android` (مثل `WorkManager`) افتراضياً إلى `iOS` دون معالجة قيود نظام التشغيل في الخلفية.

## 3. أثر الحزم والتغليف والتحقق المحلي

1. حدّد مخرجات التغليف دون رفع: `AAB` وفق [دليل نشر Android](references/upstream/flutter/sites/docs/src/content/deployment/android.md) و[توقيع APK/AAB](references/upstream/react-native/docs/signed-apk-android.md).
2. لنظام `iOS` حدّد خطوات الأرشيف وفق [دليل نشر iOS](references/upstream/flutter/sites/docs/src/content/deployment/ios.md) و[نشر App Store](references/upstream/react-native/docs/publishing-to-app-store.md).
3. سلّم خطة اختبار داخلي وبصمة الحزمة دون رفع أو إرسال لأي متجر ودون تعديل مفاتيح التوقيع.
4. هذه الشريحة تخطيط محلي فقط. استخدم [العينة](references/release_plan.json) و[الفاحص](references/check_plan.py) و[اختبارات القبول](references/test_check_plan.py):

```sh
python3 -B skills/mobile-development/references/check_plan.py skills/mobile-development/references/release_plan.json
python3 -B -m unittest discover -s skills/mobile-development/references -v
```

## 4. بوابات القبول والأمثلة الثنائية

- تحقّق أن انقطاع الشبكة أو إغلاق التطبيق من الخلفية أثناء المزامنة لا يفقد الصفوف المعلقة في الطابور المحلي ولا ينشئ سجلين لنفس `operation_id`.
- تحقّق من عكس محاذاة العناصر والأيقونات الدلالية والأرقام عند التبديل بين `RTL` العربي و`LTR` الإنجليزي دون قص أو تداخل نصي.
- افصل نتائج التشغيل على المحاكي عن نتائج الجهاز الفعلي لكل منصة، واذكر ما بقي دون اختبار جهاز حقيقي صراحة.
- تحقّق من سلوك انتهاء صلاحية الجلسة وتحديث التوكن أثناء وجود عمليات في طابور الانتظار دون فقدان مسودة المستخدم.
- راجع استهلاك الذاكرة والبطارية وأحجام القوائم الطويلة مع أصول متوسطة وكبيرة على أجهزة متدنية المواصفات.
- التزم بعدم رفع الحزمة أو تغيير مفاتيح التوقيع آلياً؛ يقتصر التسليم على الخطة ومخرجات التحقق المحلية وبصمة البناء.
- **AR:** «أعدّ خطة تسليم لتطبيق ميداني يعمل دون اتصال مع معالجة تعارض المزامنة وفحص RTL وبناء AAB/IPA محلياً دون رفع».
- **AR (تعارض البيانات):** «صمّم آلية مزامنة تحفظ نسختي العميل والخادم عند التعديل المتزامن مع فحص `check_plan.py`».
- **EN:** “Plan an offline-first mobile release with operation_id idempotency, conflict preservation, and device matrix.”
- **EN (Store artifacts):** “Prepare Android AAB signing checks and iOS archive checklists without uploading binaries to stores.”

## 5. حدود الاستيراد والتسليم

- ابدأ من [خريطة المصادر](references/composition-map.md) واسترجع القسم المطلوب عبر `agent_os_search`.
- اقرأ الصفحات التالية عبر `offset` قبل اعتماد إعداد نشر منصة أو إدارة حالة تفاؤلية.
- عند تعارض الأذونات أو طلب نشر حي طبّق [قرار التعارض](references/conflict-resolution.md).
- راجع [الإضافات المحلية](references/local-additions.md) لفجوات الطابور المحلي والبطارية والأذونات.
- اربط كل إسناد بمسار الملف والتزامه في [قفل المصادر](references/sources.lock.json).

## Merged Sources & Blind-Spots Added

| تقرير وأثر مصدر | الوصفة المدمجة وموقعها | الفجوة والقرار | شاهد التحقق |
|---|---|---|---|
| [تدقيق المصادر 01](../../.ai/skill-audit/PRODUCTION-SKILL-SOURCES-01.md#mobile-development) · Flutter Docs، React Native Docs، Now in Android | هندسة `offline-first` بطابور `operation_id`، حفظ النسختين عند التعارض، وفحص `RTL` وأثر الحزمة | عدم نقل آليات خلفية Android إلى iOS ورفض الكتابة الصامتة فوق التعارض أو الرفع التلقائي للمتاجر | [اختبارات الخطة](references/test_check_plan.py) و[العينة](references/release_plan.json) |
