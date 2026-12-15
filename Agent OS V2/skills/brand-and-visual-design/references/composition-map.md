# خريطة الوحدات المثبتة — `brand-and-visual-design`

تُقرأ ملفات `upstream/` كبيانات مرجعية للقراءة فقط عند الحاجة عبر `agent_os_search` و`offset`، وتطابق بصماتها المسجّلة في [قفل المصادر](sources.lock.json) بصلاحية `0644` دون تنفيذ. تصف [بطاقة المهارة](../SKILL.md) مسار المخرج، بينما توثّق [قواعد التعارض](conflict-resolution.md) و[الإضافات المحلية](local-additions.md) حدود القرار وفحوص [check_brand_system.py](check_brand_system.py) و[test_brand_system.py](test_brand_system.py).

## [uswds/uswds-site](https://github.com/uswds/uswds-site/tree/af13d80f071c3d897bee422f51954d9d7d156474)
`upstream/uswds-site/` — 4 ملفات، `CC0-1.0` وفق [الترخيص](upstream/uswds-site/LICENSE.md).
- [نظرة عامة على رموز الألوان](upstream/uswds-site/pages/design-tokens/color/overview.md): عائلات الألوان ودرجات السطوع (`0–100`) وقاعدة الفارق العددي (`magic number`: `40+`/`50+`/`70+`) ومعايير التباين `WCAG AA` (`4.5:1` و`3:1`).
- [نظرة عامة على الطباعة والتطبيع البصري](upstream/uswds-site/pages/design-tokens/typesetting/overview.md): تطبيع المقاس البصري (`Optical normalization`)، والتحويل إلى `rem`، ومضاعفات ارتفاع السطر (`line-height`).
- [عائلات الخطوط والرموز الوظيفية](upstream/uswds-site/pages/design-tokens/typesetting/font-family.md): الفصل بين `type-based` و`role-based` وسلاسل الخطوط البديلة (`font stack`).

## [material-components/material-web](https://github.com/material-components/material-web/tree/cb209f390b93fbcdcf00935d061255b6796ad1a7)
`upstream/material-web/` — 3 ملفات، `Apache-2.0` وفق [الترخيص](upstream/material-web/LICENSE).
- [تلوين السمات والأزواج اللونية](upstream/material-web/docs/theming/color.md): ربط كل خلفية بلون نص مقابل (`on-*`) وهيكلة السطوح الفاتحة والداكنة (`surface`, `surface-container-*`).
- [الطباعة ومقياس الأدوار](upstream/material-web/docs/theming/typography.md): التمييز بين `typeface` (`brand`/`plain`) و`typescale` وتثبيت الأوزان (`400`/`500`/`700`).

## [style-dictionary/style-dictionary](https://github.com/style-dictionary/style-dictionary/tree/795233d9bee6a7b5787d685d75d626df3399d24d)
`upstream/style-dictionary/` — ملفان، `Apache-2.0` وفق [الترخيص](upstream/style-dictionary/LICENSE).
- [بنية تحويل الرموز](upstream/style-dictionary/docs/src/content/docs/info/architecture.md): الدمج العميق لملفات الرموز، التحويلات المتعدية، حل المراجع المستعارة (`{size.font.base}`), والتنسيق لمخرجات المنصات.

## قاعدة البحث الثنائية اللغة (FTS5)
محتوى `upstream/` إنجليزي؛ أقرن المصطلح العربي بنظيره الإنجليزي الدقيق عند استدعاء `agent_os_search`:
- تباين الألوان ودرجات السطوع ← `color contrast` أو `magic number` أو `WCAG`
- أزواج الخلفية والنص والسطوح ← `on-primary` أو `on-surface` أو `color scheme`
- تطبيع الخطوط وسلاسل البدائل ← `normalization` أو `font-family` أو `typescale`
- حل مراجع الرموز والتحويل ← `aliases` أو `transforms` أو `dictionary`
