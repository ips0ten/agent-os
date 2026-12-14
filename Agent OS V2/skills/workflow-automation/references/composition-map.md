# خريطة الوحدات المثبتة — `workflow-automation`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كأدوات تشغيلية. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [standard-webhooks/standard-webhooks](https://github.com/standard-webhooks/standard-webhooks/tree/d897a9ffdcbb694d8b7fcfbbe18aba43fe0dbddf)
`upstream/standard-webhooks/` — ملفان، MIT وفق `LICENSE`.
- `spec/standard-webhooks.md`: ترويسات `webhook-id` و`webhook-timestamp` و`webhook-signature`، التحقق الزمني (replay window)، وتدوير مفاتيح التوقيع.

## [cloudevents/spec](https://github.com/cloudevents/spec/tree/dc588a254d1dc27345091a655153312e0cbd1bb7)
`upstream/cloudevents/` — 3 ملفات، Apache-2.0 وفق `LICENSE`.
- `cloudevents/spec.md`: سمات السياق الإلزامية (`id`، `source`، `type`، `specversion`) وقواعد الحجم والتنسيق للأحداث الموزعة.
- `cloudevents/http-webhook.md`: ربط HTTP Webhook بما يشمل `WebHook-Request-Origin` و`WebHook-Allowed-Rate` والتحقق من الاشتراكات (`OPTIONS` abuse protection).

## قاعدة البحث الثنائية اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- توقيع webhook والتحقق من الأصالة ومنع الإعادة ← `webhook-signature` أو `webhook-timestamp` أو `replay`
- معرّف الحدث وتفاديه للتكرار ← `idempotency` أو `webhook-id` أو `CloudEvents`
- حماية اشتراك webhook وحدود المعدل ← `WebHook-Request-Origin` أو `abuse protection` أو `http-webhook`
- سمات عقد الحدث وإصداره ← `specversion` أو `datacontenttype` أو `source`
