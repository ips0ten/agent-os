# خريطة التركيب والبحث — `contract-review`

ابحث بالمصطلح العربي مقترناً بنظيره الإنجليزي الدقيق عبر `agent_os_search(query, skill="contract-review")` ثم افتح الموضع بـ `agent_os_read(key, offset)`. النصوص المستوردة شواهد هيكلية فقط وليست استشارة قانونية.

## خريطة المفاهيم ثنائية اللغة (AR ↔ EN)

- السرية والغرض المصرح به والاستثناءات ↔ `Confidential Information / Exceptions / Permitted Disclosures` ← [Mutual-NDA.md](upstream/bonterms-mutual-nda/Mutual-NDA.md)
- الملكية الفكرية وبيانات العميل ↔ `Intellectual Property / Customer Data / Background IP` ← [Cloud-Terms.md](upstream/bonterms-cloud-terms/Cloud-Terms.md)
- سقف المسؤولية والاستثناءات والتعويض ↔ `Limitations of Liability / Supercap / Indemnification` ← [Cloud-Terms.md](upstream/bonterms-cloud-terms/Cloud-Terms.md)
- الإنهاء والإيقاف وآثارهما ↔ `Term and Termination / Suspension / Survival` ← [Cloud-Terms.md](upstream/bonterms-cloud-terms/Cloud-Terms.md)
- حماية البيانات والمقاولون الفرعيون والإخطار ↔ `Data Protection Addendum / Subprocessors / Security Incident` ← [Data-Protection-Addendum.md](upstream/bonterms-dpa/Data-Protection-Addendum.md)
- تسليم المخرجات وفترة القبول ونقل الملكية وطلبات التغيير ↔ `Deliverables / Acceptance / Rights in Deliverables / Change Orders` ← [Professional-Services-Agreement V1.2.md](upstream/bonterms-psa/Professional-Services-Agreement%20V1.2.md)
- شروط الحساب المؤسسي والامتثال والاختصاص ↔ `Corporate Terms of Service / Governing Law / Account Terms` ← [github-corporate-terms-of-service.md](upstream/github-site-policy/Policies/github-terms/github-corporate-terms-of-service.md)

## أصول المهارة المحلية والمراجع (بلا يتامى)

- [غلاف المهارة الرئيسي](../SKILL.md) — عقد المخرج `contract-risk-memo` والحدود والعينة السلوكية.
- [فاحص المهارة المحلي](../check.py) — التحقق الآلي من البنود الخمسة والفجوتين وحدود الاختصاص.
- [سجل البصمات والأقفال](sources.lock.json) — SHA-256 و`commit` 40 خانة لكل مصدر مستورد.
- [الإضافات والحالات المحلية](local-additions.md) — حالات الحافة التعاقدية والفحص العربي/الإنجليزي.
- [قواعد فضّ التعارض](conflict-resolution.md) — أولوية القانون المحلي وحدود المهارات المجاورة.
- [ترخيص CC0 لسياسة GitHub](upstream/github-site-policy/LICENSE.md) — ترخيص مرجع `github-site-policy`.
