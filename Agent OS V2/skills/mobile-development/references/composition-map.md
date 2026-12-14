# خريطة الوحدات المثبتة — `mobile-development`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [flutter/website](https://github.com/flutter/website/tree/8fd3864ea6c84261c01bce44cac5deb8a2ebb70b)
`upstream/flutter/` — 5 ملفات، BSD-3-Clause وفق `LICENSE`.
- `sites/docs/src/content/app-architecture/design-patterns/offline-first.md`: القراءة المحلية أولاً والمزامنة عبر المستودع.
- `sites/docs/src/content/app-architecture/design-patterns/optimistic-state.md`: التحديث التفاؤلي ومسار التراجع عند الفشل.
- `sites/docs/src/content/deployment/android.md` و`ios.md`: إعداد حزم `AAB` وأرشيف `iOS` والاختبار الداخلي.

## [facebook/react-native-website](https://github.com/facebook/react-native-website/tree/5ae32641775d48d9752e3c44ae25ecb3d004a4cd)
`upstream/react-native/` — 5 ملفات، MIT وفق `LICENSE`.
- `docs/signed-apk-android.md` و`docs/publishing-to-app-store.md`: التوقيع ومتطلبات الإعداد للمتاجر.
- `docs/i18nmanager.md` و`docs/performance.md`: إدارة اتجاه `RTL` وإطارات العرض والأداء.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- العمل دون اتصال والمزامنة ← `offline-first` أو `sync` أو `optimistic`
- التغليف وبناء Android AAB وأرشيف iOS ← `android` أو `ios` أو `signing` أو `App Store`
- اتجاه الواجهة العربية RTL ← `i18nmanager` أو `RTL` أو `allowRTL`
- أداء التطبيق المحمول ← `performance` أو `FPS` أو `frame`
