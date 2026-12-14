# خريطة التركيب والبحث — `sales-proposals`

ابحث بالمصطلح العربي مقترناً بنظيره الإنجليزي الدقيق عبر `agent_os_search(query, skill="sales-proposals")` ثم افتح الموضع بـ `agent_os_read(key, offset)`. المراجع المستوردة بيانات هيكلية وليست عرضاً مرسلاً أو عقداً ملزماً.

## خريطة المفاهيم ثنائية اللغة (AR ↔ EN)

- صياغة نطاق العمل والنتائج والمشتريات المعيارية ↔ `Statement of Objectives / Modular Contracting / Time and Materials` ← [buying-development-services.md](upstream/18f-guides/content/derisking-government-tech/home/buying-development-services.md)
- خطة ضمان الجودة ومعايير القبول القابلة للقياس ↔ `Quality Assurance Surveillance Plan / QASP / Acceptable Quality Level` ← [qasp.md](upstream/18f-guides/content/derisking/qasp.md) · [quality-indicators.md](upstream/18f-guides/content/derisking-government-tech/resources/quality-indicators.md)
- متابعة التسليم وإدارة التغيير وتعاون العميل ↔ `Vendor Management / Kickoff / Responding to Change / Deliverable Evaluation` ← [vendor-management.md](upstream/18f-guides/content/derisking-government-tech/home/vendor-management.md)
- تقييم العروض والخيارات والتكلفة مقابل القيمة ↔ `Evaluate Bids / Technical Approach / Staffing / Price` ← [evaluate-bids.md](upstream/18f-guides/content/derisking-government-tech/resources/evaluate-bids.md)
- بنود SOW وفترة القبول وتبعيات العميل وطلبات التغيير ↔ `Deliverables / Acceptance / Customer Dependencies / Change Orders` ← [Professional-Services-Agreement V1.2.md](upstream/bonterms-psa/Professional-Services-Agreement%20V1.2.md)
- فحص نقطة التعادل والهامش الداخلي للخيارات ↔ `Contribution Margin / Breakeven / Operating Leverage` ← [cvp-breakeven/SKILL.md](upstream/financeskills/skills/cvp-breakeven/SKILL.md)
- اقتصاديات الوحدة وهامش كل خيار تسعير ↔ `Unit Economics / Variable Cost / Margin Bridge` ← [unit-economics.md](upstream/financeskills/skills/product-profitability/references/unit-economics.md)

## أصول المهارة المحلية والمراجع (بلا يتامى)

- [غلاف المهارة الرئيسي](../SKILL.md) — عقد المخرج `commercial-proposal` والوصفة والحدود.
- [فاحص العرض المحلي](../check.py) — التحقق من ثلاث مراحل، مجموع الدفعات، شاهد القبول، وبوابة التغيير.
- [سجل البصمات والأقفال](sources.lock.json) — SHA-256 و`commit` 40 خانة لكل مصدر مستورد.
- [الإضافات والحالات المحلية](local-additions.md) — ضوابط الخيارات الثلاثة، جدول الدفعات، تبعيات العميل، والرفض السريع.
- [قواعد فضّ التعارض](conflict-resolution.md) — الفصل بين المسودة التجارية والنموذج المالي والفحص التعاقدي.
- [ترخيص CC0 لأدلة 18F](upstream/18f-guides/LICENSE.md) — رخصة الملك العام لمجموعة `18F/guides`.
- [ترخيص MIT لمكتبة financeskills](upstream/financeskills/LICENSE) — رخصة الاستيراد لمجموعة `GAJETOso/financeskills`.
