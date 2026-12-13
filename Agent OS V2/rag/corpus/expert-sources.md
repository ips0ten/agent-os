# خريطة مصادر الخبرة للمهارات الـ46

بحث في صفحات عامة بتاريخ 2026-12-12 بحسب ساعة المضيف. كل صف موضع بحث داخل صفحة فُتحت، لا اقتباس معتمد. التطبيق المقترح صياغة محلية للاختبار، وليس وعدًا بنتيجة. [السجل الآلي](expert-sources.json) يحفظ بصمة الاستجابة وقت القراءة؛ قد تتغير الصفحات الديناميكية. عدد المراجع لا يقيس عمق التغطية.

## أولويات التغذية

1. ابدأ بما يقلّل أخطاء القرارات المشتركة: قياس أداء الوكلاء، التعامل مع فشل الطلب، تشخيص الأعطال، وتقييم التجارب. اختبر لكل وصفة سؤال تطبيق وسؤالًا مشابهاً لا تنطبق عليه.
2. للمال والعقود، فرّق بين نموذج حسابي وشرط قانوني. طابق معادلة التعادل بين OpenStax وSBA؛ لا تعمم بنود FAR على بلد العميل. تتطلب القواعد المحلية مرجعاً مختصاً.
3. للإنتاج، اربط كل وصفة بعينة قبل وبعد: حركة مفصل، خشونة مادة، إضاءة، تزامن، أو جهارة. لا تنقل مقاييس YouTube إلى منصة أخرى ولا قواعد Android إلى iOS.
4. قبل الفهرسة، ثبّت الإصدار والقسم والنص الحرفي وشروط التطبيق والاستثناءات وشاهد الفشل وطريقة التحقق. افصل الشرح العربي عن الاقتباس، وافحص التكرار والحقن والأسرار. لا تستخدم صفوف هذا السجل كأدلة جاهزة.
5. قبل التعميم، اختبر من كل مضيف على حدة اختيار المهارة، واسترجاع اقتباس مطابق، والامتناع عند غياب دليل، وإيقاف الخدمة. يبقى الفهرس المرحلي منفصلاً. لا يثبت هذا البحث أن أيّ مضيف يستخدمه.

## المراجع ومواضع التطبيق

| المهارات | المصدر وعبارة البحث داخل الصفحة | تطبيق مقترح |
|---|---|---|
| `performance-and-observability`، `devsecops` | [sre.google](https://sre.google/workbook/alerting-on-slos/) · `burn rate` | اربط التنبيه باستهلاك ميزانية الخطأ عبر نافذتين واختبر انقطاعاً قصيراً وآخر مستمراً. |
| `systematic-debugging`، `software-delivery` | [sre.google](https://sre.google/sre-book/effective-troubleshooting/) · `hypotheses` | رتّب فرضيات العطل واختر اختباراً يميّز بين سببين قبل الإصلاح. |
| `backend-and-database` | [www.postgresql.org](https://www.postgresql.org/docs/current/using-explain.html) · `actual time` | قارن الصفوف المقدّرة والفعلية عند أول عقدة ينحرف فيها التقدير. لا تشغّل ANALYZE على كتابة حية. |
| `workflow-automation`، `bounded-workflows` | [aws.amazon.com](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · `Same client request ID, different intent` | اختبر ضياع الرد بعد نجاح العملية وإعادة استخدام معرّف الطلب مع نية مختلفة. |
| `mobile-development` | [developer.android.com](https://developer.android.com/topic/architecture/data-layer/offline-first) · `conflict` | حدّد مصدر القراءة المحلي وسياسة حل التعارض بعد عودة الاتصال. |
| `browser-testing`، `verification-before-completion` | [playwright.dev](https://playwright.dev/docs/best-practices) · `web first` | استبدل الانتظار الثابت بتحقق يعيد المحاولة على نتيجة يراها المستخدم. |
| `frontend-design` | [www.w3.org](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) · `focus moves` | اختبر حصر التركيز في الحوار وإعادته بعد الإغلاق بلوحة المفاتيح. |
| `localization` | [www.w3.org](https://www.w3.org/International/articles/inline-bidi-markup/) · `isolate` | اختبر عزل مُعرّف لاتيني داخل سطر عربي مع الأرقام وعلامات الترقيم. |
| `linux-sysadmin-and-local-infra` | [docs.docker.com](https://docs.docker.com/compose/how-tos/startup-order/) · `service_healthy` | افصل تشغيل الحاوية عن جاهزية الخدمة واختبر تأخر قاعدة البيانات. |
| `security-guardrails`، `defensive-review`، `ai-agent-engineering` | [cheatsheetseries.owasp.org](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) · `least privilege` | افصل تعليمات الوكيل عن النص المسترجع وقيّد صلاحية الأدوات قبل أي أثر خارجي. |
| `ai-agent-engineering`، `skill-retro`، `verification-before-completion` | [www.anthropic.com](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) · `pass^k` | ميّز بين نجاح محاولة واحدة والثبات عبر المحاولات، وافحص الحالة النهائية لا كلام الوكيل. |
| `context-and-session-ops`، `structured-memory` | [www.anthropic.com](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) · `note-taking` | قارن ضغط السياق بحفظ ملاحظات خارجية واختبر استعادة قرار مع مرجعه بعد التسليم. |
| `skill-radar`، `skill-retro` | [agentskills.io](https://agentskills.io/specification) · `progressive disclosure` | راجع حدود التحميل التدريجي وفصل المراجع عن الوصف قبل قبول مهارة خارجية. |
| `spec-and-critique`، `product-strategy` | [basecamp.com](https://basecamp.com/shapeup/1.2-chapter-03) · `appetite` | ابدأ بميزانية وقت ثابتة واختبر أصغر نطاق يحل المشكلة. |
| `project-operations` | [basecamp.com](https://basecamp.com/shapeup/3.4-chapter-13) · `hill` | فرّق بين عمل لم يُحسم مساره وعمل بقي تنفيذه فقط عند مراجعة التأخر. |
| `web-3d`، `blender-production` | [google.github.io](https://google.github.io/filament/Filament.md.html) · `roughness` | اختبر أثر خشونة السطح على توزيع اللمعة مع تثبيت الضوء والتعريض. |
| `character-pipeline` | [github.khronos.org](https://github.khronos.org/glTF-Tutorials/gltfTutorial/gltfTutorial_020_Skins.html) · `inverse bind` | تحقق من مصفوفات الربط وأوزان المفاصل عند تشوه الشخصية بعد التصدير. |
| `blender-production` | [docs.blender.org](https://docs.blender.org/manual/en/4.5/render/color_management.html) · `view transform` | افصل تحويل العرض عن بيانات الخامة وراجع لقطة مرجعية بعد التصدير. |
| `audio-post`، `video-production` | [ffmpeg.org](https://ffmpeg.org/ffmpeg-filters.html) · `linear normalization` | قِس الجهارة والذروة قبل المعالجة وبعدها وتحقق من شروط التطبيع الخطي. |
| `video-production` | [ffmpeg.org](https://ffmpeg.org/ffmpeg-filters.html) · `start at timestamp 0` | راجع الطوابع الزمنية للصوت والصورة عند القص وراقب الانزياح. |
| `game-development` | [gafferongames.com](https://gafferongames.com/post/fix_your_timestep/) · `spiral of death` | اختبر ثبات المحاكاة عند انخفاض معدل العرض وضع حداً لخطوات التعويض. |
| `brand-and-visual-design` | [designsystem.digital.gov](https://designsystem.digital.gov/design-tokens/color/overview/) · `grade` | ابنِ سلّم ألوان واختبر أزواج النص والخلفية قبل اعتماد الهوية. |
| `marketing-content`، `human-writing-and-comms` | [guidance.publishing.service.gov.uk](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-titles/) · `Titles must be unique` | استعمل لغة الجمهور واجعل العنوان مميزاً بين نتائج البحث المتشابهة. |
| `seo` | [developers.google.com](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes) · `redirect chains` | ارسم خريطة انتقال الروابط واختبر التحويل المباشر ومراقبة الفهرسة. |
| `social-media`، `marketing-content` | [support.google.com](https://support.google.com/youtube/answer/9314415?hl=en) · `spikes` | فسّر قفزات الاحتفاظ باحتمال إعادة المشاهدة أو الغموض قبل تكرار أسلوب المقطع. |
| `growth-cro-and-analytics` | [www.microsoft.com](https://www.microsoft.com/en-us/research/articles/diagnosing-sample-ratio-mismatch-in-a-b-testing/) · `sample ratio mismatch` | افحص انحراف توزيع العينة قبل تفسير أي ارتفاع في التحويل. |
| `customer-ops-and-onboarding` | [www.gov.uk](https://www.gov.uk/service-manual/measuring-success/measuring-completion-rate) · `transactions` | حدّد بداية الرحلة ونهايتها وحالات الانسحاب قبل حساب معدل الإكمال. |
| `market-research` | [www.sba.gov](https://www.sba.gov/counseling/plan-your-business/#market-research) · `Market saturation` | قارن تشبّع السوق وأسعار البدائل قبل تقدير فرص دخول السوق. |
| `finance-operations`، `sales-proposals` | [openstax.org](https://openstax.org/books/principles-managerial-accounting/pages/3-2-calculate-a-break-even-point-in-units-and-dollars) · `variable cost` | احسب نقطة التعادل واختبر تغيّر حجم التسليم عند زيادة التكلفة المتغيرة. |
| `contract-review`، `sales-proposals` | [www.acquisition.gov](https://www.acquisition.gov/far/37.602) · `measurable` | حوّل وصف الجهد إلى نتيجة قابلة للقياس. مرجع للمشتريات الفدرالية الأمريكية لا رأي قانوني محلي. |
| `course-design` | [teaching.cornell.edu](https://teaching.cornell.edu/teaching-resources/preparing-teach/designing-your-course) · `assessment` | اربط كل هدف بمهمة تقييم ثم اختر النشاط التدريبي المناسب. |
| `scientific-research`، `deep-research` | [www.cochrane.org](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04) · `independently` | وثّق استراتيجية البحث وأسباب الاستبعاد والمراجعة المستقلة للاختيار. |
| `data-engineering` | [docs.getdbt.com](https://docs.getdbt.com/docs/build/incremental-models) · `unique_key` | اختبر إعادة تحميل فترة معدّلة دون تكرار الصفوف أو فقد التحديثات. |
| `ml-evaluation` | [scikit-learn.org](https://scikit-learn.org/stable/common_pitfalls.html) · `leakage` | افصل التدريب عن الاختبار قبل تعلم التحويلات واختبر التسرب عبر خط المعالجة. |
| `document-suite` | [xlsxwriter.readthedocs.io](https://xlsxwriter.readthedocs.io/working_with_formulas.html) · `recalculate` | ميّز نص المعادلة عن القيمة المخزنة واختبر عارضاً لا يعيد الحساب. |
| `finance-operations`، `sales-proposals` | [www.sba.gov](https://www.sba.gov/counseling/plan-your-business/#market-research) · `Fixed Costs ÷ (Price` | تحقق من وحدة الزمن وافصل التكاليف الثابتة عن المتغيرة قبل حساب نقطة التعادل. |
