# خريطة التركيب والبحث — `finance-operations`

ابحث بالمصطلح العربي مقترناً بنظيره الإنجليزي الدقيق عبر `agent_os_search(query, skill="finance-operations")` ثم افتح الموضع بـ `agent_os_read(key, offset)`. النصوص المستوردة مراجع تحليلية لا تُنفَّذ تلقائياً على سجلات حية.

## خريطة المفاهيم ثنائية اللغة (AR ↔ EN)

- الميزانية والتوقع بالمحركات ↔ `Budget Forecasting / Driver-Based Modeling / Rolling Forecast` ← [budget-forecast/SKILL.md](upstream/financeskills/skills/budget-forecast/SKILL.md) · [forecasting-best-practices.md](upstream/financeskills/skills/budget-forecast/references/forecasting-best-practices.md)
- تحليل السيناريوهات الثلاثة والحساسية ↔ `Scenario Analysis / Base Bull Bear / Sensitivity` ← [scenario-analysis.md](upstream/financeskills/skills/budget-forecast/references/scenario-analysis.md)
- نقطة التعادل وهامش المساهمة والتكاليف المتدرجة ↔ `Breakeven / Contribution Margin / Step Cost / Operating Leverage` ← [cvp-breakeven/SKILL.md](upstream/financeskills/skills/cvp-breakeven/SKILL.md) · [cvp-patterns.md](upstream/financeskills/skills/cvp-breakeven/references/cvp-patterns.md)
- التسوية البنكية وضوابط المطابقة وتقادم الفروق ↔ `Bank Reconciliation / Reconciling Items / Aging Controls` ← [automated-reconciliation/SKILL.md](upstream/financeskills/skills/automated-reconciliation/SKILL.md) · [rec-controls.md](upstream/financeskills/skills/automated-reconciliation/references/rec-controls.md)
- التدفق النقدي بالطريقة غير المباشرة والاستحقاق والمؤجلات ↔ `Cash Flow Statement / Indirect Method / Accruals and Deferrals / Cut-Off` ← [cash-flow-method.md](upstream/financeskills/skills/statement-preparation/references/cash-flow-method.md) · [accruals-deferrals.md](upstream/financeskills/skills/statement-preparation/references/accruals-deferrals.md)
- اقتصاديات الوحدة وهامش المنتج ↔ `Unit Economics / Variable Cost / Margin Bridge` ← [unit-economics.md](upstream/financeskills/skills/product-profitability/references/unit-economics.md)
- رأس المال العامل وأيام التحصيل والخصم ↔ `Working Capital / Countback DSO / Aging Migration` ← [wc-metrics.md](upstream/financeskills/skills/working-capital-analysis/references/wc-metrics.md)
- تحليل انحرافات التكلفة والسعر والحجم ↔ `Variance Analysis / Price Variance / Usage Variance` ← [variance-math.md](upstream/financeskills/skills/variance-analysis/references/variance-math.md)
- ميزنة المشاريع التقنية والتكلفة المعيارية ↔ `Budgeting Tech / Modular Contracting / Total Cost` ← [3-budgeting-tech.md](upstream/18f-guides/content/derisking/state-field-guide/3-budgeting-tech.md)

## أصول المهارة المحلية والمراجع (بلا يتامى)

- [غلاف المهارة الرئيسي](../SKILL.md) — عقد المخرج `financial-operations-model` والخطوات والحدود.
- [فاحص النموذج الاصطناعي](check_model.py) — اختبار 12 شهراً × 3 سيناريوهات ونقطة التعادل والتسوية.
- [سجل البصمات والأقفال](sources.lock.json) — SHA-256 و`commit` 40 خانة لكل مصدر مستورد.
- [الإضافات والحالات المحلية](local-additions.md) — عتبات الحساسية والسيولة والتسوية وضوابط العينة.
- [قواعد فضّ التعارض](conflict-resolution.md) — حدود المعايير المحاسبية والبيانات الحية والمهارات المجاورة.
- [ترخيص MIT لمكتبة financeskills](upstream/financeskills/LICENSE) — رخصة الاستيراد والتوزيع لمجموعة `GAJETOso/financeskills`.
- [ترخيص CC0 لأدلة 18F](upstream/18f-guides/LICENSE.md) — رخصة الملك العام لمجموعة `18F/guides`.
