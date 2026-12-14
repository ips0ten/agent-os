# خريطة الوحدات المثبتة — `performance-and-observability`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [open-telemetry/opentelemetry-specification](https://github.com/open-telemetry/opentelemetry-specification/tree/f4e8561cda3d325bf588c9fc19ea13ed3e113a2b)
`upstream/opentelemetry/` — 6 ملفات، Apache-2.0 وفق `LICENSE`.
- `specification/overview.md`: بنية الإشارات والمجمعين والمصدرين.
- `specification/context/api-propagators.md`: نشر السياق (`TextMapPropagator`) عبر حدود الخدمات.
- `specification/trace/api.md` و`metrics/api.md` و`logs/data-model.md`: عقود الـ spans والمقاييس ونموذج السجلات.

## [GoogleChrome/lighthouse-ci](https://github.com/GoogleChrome/lighthouse-ci/tree/3f79c4033764531f68480d4744897ef150ad8fde)
`upstream/lighthouse-ci/` — 4 ملفات، Apache-2.0 وفق `LICENSE`.
- `docs/configuration.md` و`architecture.md`: ضبط ميزانيات الأداء وتأكيدات `lighthouserc`.
- `docs/troubleshooting.md`: تشخيص اختلاف قياسات المختبر في بيئات CI.

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- نشر السياق وربط التتبع عبر الخدمات ← `propagator` أو `trace_id` أو `context`
- قياس الـ spans والمقاييس والسجلات ← `span` أو `histogram` أو `logs`
- ميزانية أداء الواجهة وبوابة الفشل ← `assertions` أو `budget` أو `lighthouserc`
- اختبار الحمل والكمون ← `p95` أو `latency` أو `sampling`
