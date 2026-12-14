# خريطة الوحدات المثبتة — `linux-sysadmin-and-local-infra`

تُقرأ ملفات المصدر كبيانات وفق الحاجة، لا كمهارات مضيف مستقلة. تطابق البايتات الأصل، مع إسقاط صلاحية التنفيذ.

## [compose-spec/compose-spec](https://github.com/compose-spec/compose-spec/tree/6b3a2a93e77c30ded1aa8264307e74d1208a6eae)
`upstream/compose-spec/` — ملفان، Apache-2.0 وفق `LICENSE`.
- `spec.md`: تعريف `healthcheck`، `depends_on` مع `service_healthy`، الشبكات، والأسرار.

## [containers/podman](https://github.com/containers/podman/tree/63cd428696b6456dc29c5d46e0f31acb33ebd301)
`upstream/podman/` — ملفان، Apache-2.0 وفق `LICENSE`.
- `docs/source/markdown/podman-systemd.unit.5.md`: تشغيل الحاويات دون root عبر Quadlet و`systemd --user`.

## [caddyserver/website](https://github.com/caddyserver/website/tree/fef9d0c271efaaac54f69be5e75a360701150ac0)
`upstream/caddy/` — 3 ملفات، وثائق Caddy الرسمية.
- `src/docs/markdown/caddyfile/directives/reverse_proxy.md` و`tls.md` و`header.md`: الوكيل العكسي وفحوصات الصحة النشطة وإدارة TLS.

## [ollama/ollama](https://github.com/ollama/ollama/tree/6c4c2f5299689ae20fda5a140368c459159185e8)
`upstream/ollama/` — ملفان، MIT وفق `LICENSE`.
- `docs/api.md`: نقاط النهاية المحلية (`/api/tags`، `/api/embed`، `/api/generate`).

## قاعدة البحث الثنائي اللغة (FTS5)

محتوى `upstream/` إنجليزي بالكامل؛ أقرن المصطلح العربي بنظيره الإنجليزي عند استدعاء `agent_os_search`:
- فحوصات الصحة وتبعيات الحاويات ← `healthcheck` أو `service_healthy` أو `depends_on`
- تشغيل الحاويات دون root عبر systemd ← `Quadlet` أو `Container` أو `systemd`
- الوكيل العكسي والشهادات ← `reverse_proxy` أو `health_uri` أو `tls`
- واجهة النماذج المحلية والتضمين ← `api/embed` أو `api/tags` أو `keep_alive`
