# مصادر بذور Deep Expert GraphRAG

تغطي العينة 36 وثيقة أولية، بواقع 12 وثيقة لكل مجال. فُحصت المصادر في 10 ديسمبر 2026. يحتوي كل سجل في `seed.jsonl` على خلاصة مؤلّفة بالعربية والإنجليزية، ومقتطف إنجليزي قصير للإسناد، وشروط تطبيق، وحدود، واختبار قرار مقترح.

تدل التواريخ في معرّف النسخة على تاريخ المراجعة للوثائق المنشورة على صفحات قابلة للتحديث. توفّر RFCs معرّفات ثابتة، وetcd مرجع فرع إصدار. تترك العينة حقل الرخصة اختياريًا وتحفظ الخلاصة والإسناد الموجز.

## `graphics.rendering`

| الدليل | البند | النسخة |
|---|---|---|
| [gfx-clearcoat](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_clearcoat/README.md#clearcoat-brdf) | Clearcoat BRDF | glTF 2.0 KHR_materials_clearcoat (2026-12-10) |
| [gfx-transmission](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_transmission/README.md#limitations-of-alpha-as-coverage) | Limitations of Alpha as Coverage | glTF 2.0 KHR_materials_transmission (2026-12-10) |
| [gfx-volume](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_volume/README.md#attenuation) | Attenuation | glTF 2.0 KHR_materials_volume (2026-12-10) |
| [gfx-ior](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_ior/README.md#overview) | Overview | glTF 2.0 KHR_materials_ior (2026-12-10) |
| [gfx-specular](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_specular/README.md#extending-materials) | Extending Materials | glTF 2.0 KHR_materials_specular (2026-12-10) |
| [gfx-anisotropy](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_anisotropy/README.md#extending-materials) | Extending Materials | glTF 2.0 KHR_materials_anisotropy (2026-12-10) |
| [gfx-sheen](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_sheen/README.md#sheen) | Sheen | glTF 2.0 KHR_materials_sheen (2026-12-10) |
| [gfx-iridescence](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_iridescence/README.md#overview) | Overview | glTF 2.0 KHR_materials_iridescence (2026-12-10) |
| [gfx-dispersion](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_dispersion/README.md#overview) | Overview | glTF 2.0 KHR_materials_dispersion (2026-12-10) |
| [gfx-unlit](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_unlit/README.md#extending-materials) | Extending Materials | glTF 2.0 KHR_materials_unlit (2026-12-10) |
| [gfx-texture-transform](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_texture_transform/README.md#overview) | Overview | glTF 2.0 KHR_texture_transform (2026-12-10) |
| [gfx-emissive-strength](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_emissive_strength/README.md#physical-units) | Physical Units | glTF 2.0 KHR_materials_emissive_strength (2026-12-10) |

## `infra.reliability`

| الدليل | البند | النسخة |
|---|---|---|
| [sre-quic-pto](https://www.rfc-editor.org/rfc/rfc9002.html#section-6.2.1) | 6.2.1 Computing PTO | RFC 9002 (2021) |
| [sre-http-cache-current-age](https://www.rfc-editor.org/rfc/rfc9111.html#section-4.2.3) | 4.2.3 Calculating Age | RFC 9111 (2022) |
| [sre-http-retry-idempotency](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) | 9.2.2 Idempotent Methods | RFC 9110 (2022) |
| [sre-tls-early-data](https://www.rfc-editor.org/rfc/rfc8446.html#section-8) | 8 0-RTT and Anti-Replay | RFC 8446 (2018) |
| [sre-etcd-backup](https://etcd.io/docs/v3.5/op-guide/recovery/#restoring-from-snapshot) | Restoring from snapshot | etcd v3.5 docs |
| [sre-k8s-probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/#startup-probe) | Startup probe | Kubernetes docs snapshot 2026-12-10 |
| [sre-k8s-pdb](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/#pod-disruption-budgets) | Pod disruption budgets | Kubernetes docs snapshot 2026-12-10 |
| [sre-k8s-topology](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/#spread-constraint-definition) | Spread constraint definition | Kubernetes docs snapshot 2026-12-10 |
| [sre-sre-overload](https://sre.google/sre-book/handling-overload/#criticality) | Criticality | Google SRE book (2016) |
| [sre-sre-cascades](https://sre.google/sre-book/addressing-cascading-failures/#retries) | Retries | Google SRE book (2016) |
| [sre-cloudflare-control-plane](https://blog.cloudflare.com/post-mortem-on-cloudflare-control-plane-and-analytics-outage/) | What happened; Designing for Data Center Level Failure | Cloudflare postmortem 2023-11-04 |
| [sre-aws-timeouts](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | Retries and backoff; Jitter | AWS Builders Library snapshot 2026-12-10 |

## `design.accessibility`

| الدليل | البند | النسخة |
|---|---|---|
| [a11y-error-summary](https://design-system.service.gov.uk/components/error-summary/#how-it-works) | How it works | GOV.UK Design System (2026-12-10) |
| [a11y-dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) | Keyboard Interaction | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-accordion](https://www.w3.org/WAI/ARIA/apg/patterns/accordion/) | WAI-ARIA Roles, States, and Properties | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-combobox](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) | Keyboard Interaction | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-grid](https://www.w3.org/WAI/ARIA/apg/patterns/grid/) | About This Pattern | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-tabs](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/) | Keyboard Interaction | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-tooltip](https://www.w3.org/WAI/ARIA/apg/patterns/tooltip/) | Keyboard Interaction | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-carousel](https://www.w3.org/WAI/ARIA/apg/patterns/carousel/) | Keyboard Interaction | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-alertdialog](https://www.w3.org/WAI/ARIA/apg/patterns/alertdialog/) | WAI-ARIA Roles, States, and Properties | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-listbox](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/) | About This Pattern | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-button](https://www.w3.org/WAI/ARIA/apg/patterns/button/) | About This Pattern | WAI-ARIA APG pattern (2026-12-10) |
| [a11y-disclosure](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/) | WAI-ARIA Roles, States, and Properties | WAI-ARIA APG pattern (2026-12-10) |
