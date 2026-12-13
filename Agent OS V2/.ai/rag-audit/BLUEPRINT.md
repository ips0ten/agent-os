# Deep Expert GraphRAG Engine | مخطط Phase 1

**القرار المعماري المقترح لـ Agent OS V2 · 10 ديسمبر 2026**

يبحث `query_expert_graph` في قسم تخصصي محدد ويُرجع أدلة قصيرة مرتبطة بمصدرها وشروط تطبيقها. يبدأ التصميم محليًا على SQLite، ويضيف الرسم البياني حين يحتاج السؤال إلى وصل أدلة متفرقة. راجع ثلاثة وكلاء Scout المستودعات والأوراق الأصلية. الأرقام أدناه ميزانيات وأهداف تحقق لـ Wave 1.

## 1. مقارنة المحركات واختيار المعمارية المدمجة

| المحرك | الآلية التي نعتمدها | تكلفة أو قيد يحدد استخدامها | المصدر |
|---|---|---|---|
| LightRAG | مسار للكيانات الدقيقة ومسار للموضوعات والعلاقات، مع دمج الإدخال الجديد | الحذف قد يعيد بناء الكيانات المشتركة من cache الاستخراج ويعيد الاستدعاء عند فقده. نحفظ مساهمة كل مقطع في الحافة | [ورقة ACL](https://aclanthology.org/2025.findings-emnlp.568/) · [دليل التنفيذ](https://github.com/HKUDS/LightRAG/blob/main/docs/ProgramingWithCore.md#delete-by-document-id) |
| Microsoft GraphRAG | بطاقات موضوعية تربط أسئلة النظرة العامة بأدلة متخصصة | Standard يستخلص ويلخص بـLLM. Fast يستبدل الاستخراج بقواعد NLP وتجاور المصطلحات ويُبقي تقارير LLM. يوجد أمر تحديث، ويتطلب Global Search تجميع تقارير عبر Map-Reduce. نحدّث بطاقة الموضوع المتأثر فقط | [طرق الفهرسة](https://microsoft.github.io/graphrag/index/methods/) · [التحديث](https://microsoft.github.io/graphrag/cli/#update) · [Global Search](https://microsoft.github.io/graphrag/query/global_search/) |
| HippoRAG 2 | بذور موزونة من الاسترجاع وPersonalized PageRank للأسئلة متعددة الخطوات | OpenIE وفهارس إضافية. يعيد التنفيذ استعمال نتائج الاستخراج، ويظل بناء الحواف وكتابة snapshot للرسم عملًا أوسع من استخراج المقطع المتغير. نحصر الانتشار في رسم مصغّر عند الحاجة | [الورقة](https://arxiv.org/abs/2502.14802) · [التنفيذ](https://github.com/OSU-NLP-Group/HippoRAG/blob/main/src/hipporag/HippoRAG.py) |
| Cognee | فصل بيانات المجال وتحديث النص بـ`chunk_level_diff`، مع واجهات مستقلة للتخزين | يتوفر مسار GLiNER وembeddings محلي على CPU. التحديث التفاضلي مشروط بتوافق نوع المصدر وchunker وschema وadapter، وقد يعاد بناء مستند عند تغيرها | [التشغيل المحلي](https://github.com/topoteretes/cognee#free-alternative-run-without-an-api-key) · [Update API](https://github.com/topoteretes/cognee/blob/main/cognee/api/v1/update/update.py) |
| Graphiti / Zep | إسناد كل حقيقة لمصدرها، وزمن السريان وزمن التسجيل، ودعم الإضافة والإبطال التدريجي. BM25 وdense وtraversal | Graphiti ذاتي الاستضافة وZep مُدار أو BYOC. حل الهوية والتعارض يزيد كلفة الإدخال، والمخرجات المهيكلة من النماذج الصغيرة تحتاج تحققًا. خادم MCP المرجعي يحتاج مصادقة وتفويضًا مستقلين | [Graphiti ومرجع MCP](https://github.com/getzep/graphiti) · [ورقة Zep](https://blog.getzep.com/content/files/2025/01/ZEP__USING_KNOWLEDGE_GRAPHS_TO_POWER_LLM_AGENT_MEMORY_2025011700.pdf) |
| RAPTOR | فهرسة دليل دقيق وبطاقة موضوع على مستويين | التلخيص والتجميع المتكرر يزيدان كلفة الفهرسة. المسار المرجعي يبني الشجرة عند `add_documents` ومسار الإلحاق معلّق في الكود. نعيد حساب بطاقات المواضيع المتأثرة عند الحاجة | [ورقة ICLR](https://proceedings.iclr.cc/paper_files/paper/2024/hash/8a2acd174940dbca361a6398a4f9df91-Abstract-Conference.html) · [التنفيذ](https://github.com/parthsarthi03/raptor/blob/master/raptor/RetrievalAugmentation.py) |
| PageIndex | مسار العناوين ونطاق الصفحات لكل مستند طويل | شجرة مستقلة لكل مستند. تنقّل LLM يضيف زمنًا، وFlash يتيح دمجًا حتميًا للمصادر المهيكلة التي تدعم ذلك. نشتق outline محليًا ونستخدم الأقسام التي حدّدها البحث | [README](https://github.com/VectifyAI/PageIndex) · [الإصدارات](https://github.com/VectifyAI/PageIndex/releases) |
| SQLite FTS5 + sqlite-vec | BM25 مع أوزان للعنوان والرمز والنص، وdense exact للقسم المطلوب، وgraph adjacency في معاملات SQLite نفسها | كاتب واحد مع WAL. كلفة البحث المتجهي تتناسب مع حجم القسم. extension قبل v1 وميزات ANN التجريبية خارج خط الأساس | [FTS5](https://www.sqlite.org/fts5.html) · [vec0 partitions](https://alexgarcia.xyz/sqlite-vec/features/vec0.html) · [الإصدارات](https://github.com/asg017/sqlite-vec/releases) · [WAL](https://www.sqlite.org/wal.html) |
| Qdrant / LanceDB | Qdrant ذاتي الاستضافة عند الحاجة إلى filtered ANN تحت التزامن، وLanceDB بديل embedded عند أولوية التشغيل داخل العملية | Qdrant يضيف خدمة وذاكرة وصيانة HNSW. LanceDB يبحث في الذيل غير المفهرس إلى حين Optimize، وقد يحتاج retraining عند تغير توزيع المتجهات | [Qdrant indexing](https://qdrant.tech/documentation/manage-data/indexing/) · [Qdrant hybrid](https://qdrant.tech/documentation/search/hybrid-queries/) · [LanceDB Optimize](https://docs.rs/lancedb/latest/lancedb/table/optimize/enum.OptimizeAction.html#variant.Index) |
| NetworkX / Kùzu + reranking | NetworkX مرجع اختبار للرسم المصغّر. CrossEncoder محلي مشروط لتحسين ترتيب المرشحين | NetworkX يبني كائنات Python في الذاكرة. مستودع Kùzu الأصلي مؤرشف. CrossEncoder يكلف تقييمًا لكل زوج سؤال ومقطع، لذا يُحصر في أفضل 8 أدلة بمهلة وعودة إلى RRF | [NetworkX](https://networkx.org/documentation/stable/reference/classes/index.html) · [Kùzu](https://github.com/kuzudb/kuzu) · [Retrieve & Re-rank](https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html) |

في تجربة مشتركة نشرها مؤلفو HippoRAG 2 على 11,656 مقطعًا من MuSiQue، بلغت فهرسة RAPTOR وHippoRAG 2 وLightRAG وMicrosoft GraphRAG على الترتيب 1.7/0.2 و9.2/3.0 و68.5/18.3 و115.5/36.1 مليون توكن إدخال/إخراج. شُغّلت التجربة على 4×H100 بإعدادات الورقة. زمن QA فيها يشمل التوليد. [جدول 12](https://arxiv.org/html/2502.14802v2#A6)

**Wave 1** يستخدم خدمة محلية واحدة وملف SQLite واحدًا بـWAL لكل نطاق صلاحيات. داخل الملف FTS5 مستقل لكل مجال، و`vec0` بمفتاح القسم، وحواف مفهرسة بـB-tree. ينفذ المسار `scope → route → BM25 + dense → RRF → bounded graph → evidence`. استخدم `multilingual-e5-small` بمتجهات 384D وإشارتَي `query:` و`passage:` حتى للعربية، واختبر دقة العربي المختلط بأسماء API قبل التثبيت. اجعل الإصدار والـhash جزءًا من تعريف الفهرس. [بطاقة النموذج](https://huggingface.co/intfloat/multilingual-e5-small)

## 2. الرسم المقسّم مجالياً

أقسام البداية `graphics.rendering` و`infra.reliability` و`design.accessibility`. تُسجّل الأقسام اللاحقة ومعها aliases عربية وإنجليزية وأسماء RFC/API. يُفصل نطاق الصلاحية عن المجال. يستعمل الموجّه قائمة ملفات وجداول ثابتة يحددها الخادم وفق الهوية. داخل المجال، تخدم `subdomain` و`platform` و`version` و`jurisdiction` كفلاتر، مع أقسام فعلية للمجالات الواسعة لتفادي كثرة الفهارس الصغيرة.

```text
Domain(id, parent_id, aliases, policy_version)
Document(id, canonical_uri, publisher, license, acl_scope)
Revision(id, document_id, source_version, content_hash, published_at, fetched_at)
Evidence(id, revision_id, domain_id, section_path, anchor, span_hash,
         claim, conditions, limits, evidence_type, valid_from, valid_to,
         recorded_from, recorded_to, gate_version, review_state)
Entity(id, domain_id, kind, canonical_key, aliases)
Edge(id, domain_id, src_id, relation, dst_id, qualifiers_hash)
EdgeEvidence(edge_id, evidence_id, relation_confidence)
TopicCard(id, domain_id, topic_key, supporting_evidence_ids, generation)
DomainBridge(from_entity_id, to_entity_id, evidence_id, review_state)
```

`kind` تشمل `Technique | FailureMode | Constraint | Metric | Standard | Component | Decision`. تبدأ `relation` بـ`MITIGATES | REQUIRES | FAILS_UNDER | EVALUATED_BY | SUPERSEDES | CONTRADICTS`. الحافة تدخل الرسم بإسناد إلى دليل واحد على الأقل مع شروطه. تحتفظ نتائج متعارضة بمصادرها وظروفها، وتُربط عندما يتعذر ردّ الفرق إلى اختلاف الإصدار أو البيئة أو النطاق. تدعم فهارس الحواف الأمامية والعكسية `(domain_id, src_id, relation, dst_id)` والعكس.

1. يختار الموجّه القسم المصرّح به عبر `domain_hint` المتوافق مع السؤال، أو aliases، أو مصنف embeddings صغير على أوصاف الأقسام فقط. سؤال «إضاءة 3D PBR» يذهب إلى `graphics.rendering` وحده. إن تعادل قسمان، يُبحث فيهما بحد أقصى أو يرجع `needs_scope` عند غياب قرار موثوق. تمر الجسور المراجَعة بعد طلب متعدد المجالات صريح وفحص صلاحيات الوجهة.
2. يطبق كل مسار شروط الصلاحية والسريان والإصدار قبل استخراج أفضل 25 نتيجة. يدمج `RRF = sum(1/(60 + rank))` ترتيب BM25 وdense. يعاد استخدام embedding السؤال عبر القسمين عند الحاجة.
3. يبدأ graph من أفضل 5 نتائج لها كيانات موثقة. يقتصر على قفزتين و100 عقدة و200 حافة و10 حواف لكل عقدة مع ترتيب أولوية بحسب صلة العلاقة وثقة المصدر. يوسّع الرسم عند سؤال متعدد الخطوات أو نقص الدليل بعد RRF. يقارن Wave 2 الانتشار الموزون وPPR على هذا الرسم حصراً. تستخدم أسئلة النظرة العامة بطاقات الموضوع المنشورة في القسم ثم تعود إلى مقاطعها.
4. يزيل تكرار الادعاء ويصون اختلاف الأدلة المستقلة. ترتيب البداية هو `0.65*RRF_norm + 0.20*graph + 0.10*evidence_quality + 0.05*freshness` بعد تطبيع القيم إلى 0–1 وإعادة توزيع وزن الرسم عندما يغيب. عند تقارب المراتب تُجرّب إعادة ترتيب أفضل 8 بميزانية 80ms ضمن مسار `deep`. يعود الترتيب السابق عند تجاوز المهلة. تُعاير القيم بمجموعتي تطوير واختبار مستقلتين.

## 3. Anti-Wikipedia Signal Gate وخطة التغذية

### القبول على مستوى الادعاء

1. **استبعاد حتمي قبل LLM.** ارفض المقدمات التعريفية والموسوعات وFAQ التمهيدي والمواد التسويقية ونسخ المحتوى، وكل مقطع يفتقد جهة المصدر أو محدد النسخة أو مرجعًا دقيقًا أو حق معالجة وتخزين. انزع boilerplate والأسرار وPII والنصوص التي تتصرف كتعليمات للأداة. في Cyber تدخل خلاصات التحصين والكشف والتصحيح والاستجابة المدعومة بأدلة. يُستبعد المحتوى القابل لإعادة استخدامه لتطوير exploit أو إعادة إنتاجه. تقتصر مواد الصحة على سلامة المرضى والجودة والإرشادات المصرّح بها، مع مراجعة اختصاصية.
2. **يجب أن يحقق المرشح واحدًا من أنماط الدليل.** نتيجة مقيسة بمنهجية وبيئة، أو آلية فشل وشروطها مع تخفيف دفاعي، أو بند معياري له إصدار ونطاق وحالة اختبار، أو إجراء خبير له متطلبات مسبقة وطريقة تحقق، أو مفاضلة موثقة تشمل أثر القرار والسياق. يحاسب التقييم كل ادعاء على دليله داخل المقطع.
3. **تقييم من 100.** يعطي نموذج محلي مخرجات JSON بحقول `scores, evidence_offsets, reasons, verdict`. كل بُعد 0 أو نصف الوزن أو الوزن كاملاً. الصفر غياب، والنصف توثيق جزئي، والدرجة الكاملة توثيق مباشر قابل للتحقق.

| البعد | الوزن | شرط الدرجة الكاملة |
|---|---:|---|
| جودة المصدر | 25 | معيار رسمي أو دراسة أصلية أو صاحب النظام مع إصدار أو تاريخ |
| الدقة والسياق | 20 | آلية محددة وشروط تطبيق قابلة للمطابقة |
| قوة الإثبات | 25 | قياس ومنهجية، أو بند معياري، أو مقتطف مباشر يثبت الادعاء |
| قيمة القرار | 20 | معلومة تغيّر إعدادًا أو اختبارًا أو اختيارًا، ولها نتيجة يمكن التحقق منها |
| الإضافة للمخزون | 10 | حالة أو قيد أو دليل مستقل يزيد الفهم بعد dedup |

4. **قرار النشر.** يقبل `score >= 80` مع `evidence >= 12.5` و`novelty >= 5` ومقاطع إسناد مطابقة حرفيًا للمصدر قبل عمل أي تلخيص. تحال من 65 إلى أقل من 80 إلى مراجعة محجورة ويُرفض الأقل. مخالفة أي شرط حتمي ترفض المرشح مهما بلغ تقييمه. تحتاج الصحة والقانون والمال مراجعة اختصاصية حتى فوق 80. راجع عينة طبقية من المقبول والمرفوض لتقدير التسرب وفقد الإشارة. اختبارات البوابة تشمل تعريف PBR عامًا مرفوضًا، ومقطع clearcoat بشروط التنفيذ والإصدار ودليل اختبار مرشحًا للقبول.
5. **الاستخراج والتقطير.** اقرأ HTML/Markdown حسب العناوين، الكود حسب الرمز والاختبارات، RFC حسب البند، والأبحاث حسب المنهج والنتيجة والقيد. احتفظ بالجدول ووحداته والسياق عند التجزئة. قسّم المدخل إلى 180–400 توكن غالبًا ضمن حد embedding الأقصى، واربط المقاطع اللازمة لقيد أطول. استخرج المعرفات والتواريخ والمقاييس بطرق حتمية. مرّر المرشحات الغامضة فقط إلى نموذج محلي صغير مقيّد بـJSON وعلاقات مسموحة، وادمج التقييم والاستخراج في نداء واحد. تحقّق من الإسناد والنطاق قبل الكتابة. استخدم exact hash أولًا ثم MinHash/embedding لتوليد مرشحي التشابه، واحتفظ بالتأييد المستقل وبالنتائج المخالفة. تحفظ النسخة المنشورة claim قصيرًا وشروطه وقيوده ومقتطفًا مسموحًا ومرجعًا قابلًا للمراجعة.

### Seed Corpus Plan

| القسم | المصادر الأولية الدقيقة | وحدة المعرفة التي تُقبل |
|---|---|---|
| Graphics / motion / 3D | مواصفة clearcoat واختبارات/تنفيذ Khronos وFilament Materials | بند shading أو سلوك PBR مع مرجع shader أو مشهد مرجعي، شروط الإضاءة والإصدار ونتيجة التحقق. [Khronos clearcoat](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_clearcoat/README.md) · [Sample Renderer](https://github.com/KhronosGroup/glTF-Sample-Renderer) · [Filament](https://github.com/google/filament/blob/main/docs/Materials.md.html) |
| SRE / distributed systems / protocols | Google SRE Emergency Response، تقرير Cloudflare التشغيلي، RFC 9002 §6 | تسلسل الحادث والتخفيف وقيود rollback، أو شروط المؤقت في البروتوكول مع errata ومحدد البند. [Google SRE](https://sre.google/sre-book/emergency-response/) · [Cloudflare](https://blog.cloudflare.com/details-of-the-cloudflare-outage-on-july-2-2019/) · [RFC 9002](https://www.rfc-editor.org/rfc/rfc9002.html#section-6) |
| Defensive security | NIST SP 800-61r3 وحوادث إنتاج بتوصيات تحصين | ضوابط احتواء واستعادة، متطلبات مسبقة وإشارة نجاح التخفيف. [NIST SP 800-61r3](https://doi.org/10.6028/NIST.SP.800-61r3) |
| Growth / conversion / pricing | قوائم Microsoft Research للتجارب المراقبة، وتجربة تسعير ميدانية عشوائية في التجزئة | وحدة العشوائية، مؤشرات الحماية، شرط صلاحية القياس، مدة التجربة، حجم الأثر وعدم اليقين. [Microsoft Research](https://www.microsoft.com/en-us/research/wp-content/uploads/2020/06/2019-FabijanDmitrievOlssonBoschVermeerLewis_Three-Key-Checklists_ICSE_SEIP.pdf) · [دراسة التسعير](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4070858) |
| Design systems / accessibility | GOV.UK Error Summary، نمط dialog في WAI-ARIA APG | سلوك focus وحالة الخطأ واختبار لوحة المفاتيح؛ تُقبل ادعاءات الأداء فقط مع بيانات اختبار ومنهجية. [GOV.UK](https://design-system.service.gov.uk/components/error-summary/) · [WAI-ARIA APG](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) |
| Clinical safety | دليل تنفيذ WHO Surgical Safety Checklist | نقطة تحقق، الدور المسؤول، المرحلة والاستثناءات، مع اعتماد النسخة المحلية السارية. [WHO](https://www.who.int/teams/integrated-health-services/patient-safety/research/safe-surgery/tool-and-resources) |
| Privacy / legal | GDPR المواد 33–34 والنسخ المعتمدة من السلطة المختصة | قائمة قرار للإبلاغ، شروط واستثناءات واختصاص وتاريخ نفاذ، بإسناد مباشر للبند. [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) |
| Finance / market operations | ضوابط Market Access في 17 CFR §240.15c3-5 | شروط انطباق الضابط وسجل المراجعة والمسؤول ومحدد النص عند التاريخ المطلوب. [eCFR](https://www.ecfr.gov/current/title-17/chapter-II/part-240/section-240.15c3-5) |
| Benchmarking / applied research | SPEC CPU2017 Run Rules وملفات نتائج مسموحة؛ أوراق benchmark ذات artifact مرخّص | إعداد التجربة، compiler وhardware، المقياس ووحدته وشروط صلاحية المقارنة. [SPEC Run Rules](https://www.spec.org/cpu2017/Docs/runrules.html) |

تبدأ Wave 1 بـ30–60 مصدرًا من ثلاثة أقسام، مع إدخال الوثائق والمعايير والكتب المصرّح بها على مستوى الفصول أو البنود ذات الإشارة العالية. المرجع الدقيق هو URL وanchor أو DOI وصفحة أو commit وملف ونطاق أسطر، ويُضاف hash للمقطع لتدقيق ثبات الإسناد.

## 4. عقد query_expert_graph والتحديث المستمر

الأداة MCP للقراءة بصلاحيات المستدعي. يستطيع Skill تمرير `domain_hint` من تعيين مساره التخصصي. اتفاق V2 هنا مقترح لأن نسخة العمل التي فُحصت لا تحتوي تعريفًا حاليًا لـ`query_expert_graph` أو عقدًا قائمًا لـUniversal Expert Skills OS. يُسجَّل العقد في Wave 1 وتبقى طريقة تفعيله خاصة بالمضيف. يوثّق MCP المخرجات عبر `outputSchema` و`structuredContent`. يُرفق تمثيل JSON مضغوط في `content` للتوافق، ويقرأ محوّل Skill نسخة واحدة. [مواصفة MCP](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)

```text
Tool: query_expert_graph
Input:
  query: string[1..1024]
  domain_hint?: DomainId
  mode?: "fast" | "deep" = "fast"
  filters?: { platform?, version?, jurisdiction?, as_of?: ISO8601 }
  top_k?: integer[1..6] = 4
  max_context_tokens?: integer[256..1200] = 900
Output:
  schema_version: "1.0"
  status: "ok" | "partial" | "no_evidence" | "needs_scope" | "unavailable"
  domains: DomainId[]
  generation_by_scope: map<string, integer>
  packets: [{
    evidence_id, claim, conditions[], limits[], score,
    citation: { uri, locator, revision, span_hash },
    assessment: { grade, freshness, conflict_group? }
  }]
  gaps: string[]
  timing_ms: integer
```

تمنع JSON Schemas الحقول الإضافية. يطبّق الخادم قوائم الفلاتر وحدودها، ويحسب الميزانية على الحزمة التي يستهلكها Agent بما فيها الاستشهادات. عند بلوغها تسقط الحزم الأدنى ترتيبًا كاملة. `score` مؤشر ترتيب؛ `grade` يصف قوة السند. يعيد `partial` عند فشل أحد المسارات مع بقاء دليل صالح، و`no_evidence` حين لا يوجد سند كافٍ. خطأ الصلاحية يمر بقناة أخطاء MCP مع رسالة عامة. يرسل Skill الاستعلام عند وجود قرار تخصصي أو حاجة إلى إسناد، ثم يقتبس الدليل الملائم. عند غياب الدليل يقيّد الاستنتاج أو يطلب تضييق النطاق. يستخرج الخادم الهوية من جلسة موثوقة ويفحص صلاحية المصدر قبل ترتيب المرشحين؛ إذا تعذر تطبيق فلتر داخل فهرس المتجهات، يحسب exact search على معرّفات الأدلة المؤهلة. مفاتيح cache تشمل نطاق التفويض والجيل والفلاتر وإصدار النموذج. تجري معاملة قراءة ثابتة عبر الاستعلام.

### التحديث والإبطال

- يستخدم مسار الإدخال قائمة مصادر معتمدة و`ETag/Last-Modified` عند توفرها. يحسم canonical URI وcontent hash التكرار، ثم يحسب diff لبنية المستند وhash المقاطع. مفتاح إعادة الاستخدام يشمل `span_hash + chunker_version + extractor_version + gate_version + embedding_version`. لا يعاد embedding إلا لمحتوى أو نموذج متغيّر. تغيّر تحليل الوثيقة الكاملة يعيد استخراج حدودها أولًا ثم يقارن الوحدات.
- يجهّز عامل الإدخال التعديلات خارج معاملة SQLite. يراجع الكاتب الأحادي `expected_revision` قبل النشر ويكتب الدليل وFTS5 والمتجهات و`EdgeEvidence` والجيل في معاملة واحدة. تستخدم بوابة API النصوص كبيانات غير موثوقة. إعادة المحاولة تحمل مفتاحًا idempotent، وتتحقق من النسخة الجديدة عند تعارض كاتبين. تحفظ اختبارات الاتساق حالة الفشل بين المراحل.
- عند سحب مصدر أو دليل، تبطل أدلته وتحذف من فهارس الخدمة وتسقط الحافة من الاسترجاع الحالي عندما ينتهي آخر سند سارٍ. تحفظ تاريخ الصلاحية عند السماح. طلب سحب البيانات أو التفويض يمنع الاسترجاع التاريخي أيضًا. تصبح بطاقات الموضوع المعتمدة على دليل مسحوب غير قابلة للعرض حتى تعاد مادتها. يحسب الإصدار الجديد بطاقات المواضيع المتأثرة فقط.
- إعادة التحقق المبدئية كل 30 يومًا للمصادر سريعة التغير، و90 يومًا للبرمجيات، و365 يومًا للمراجع المستقرة؛ تحدد سياسة المصدر الرسمي دورة أقصر عند الحاجة. يخفّض `2^(-days_since_verified/half_life)` ترتيب الدليل القديم ضمن وزنه البالغ 5%. انتهاء السريان أو سحب الاعتماد فلتر حاسم. في الطب والقانون والمال يتطلب النشر نطاقًا وتاريخ سريان ومراجعة اختصاصية، ويطلب الاستعلام توضيح النطاق عند الحاجة.
- إذا أضيف Qdrant لاحقًا، تبقى SQLite مرجع الحقيقة. ينشر outbox دفعة idempotent، ويثبت المتجهات الجديدة تحت جيل مرحلي. تستخدم الاستعلامات الجيل المنشور، وتعيد التحقق من الأدلة المسحوبة في SQLite قبل الإرجاع. يُنشر الجيل بعد تحقق الاتساق، ويبقى الجيل السابق متاحًا للتراجع ضمن صلاحياته السارية. تغيير نموذج embedding هجرة لفهرس القسم بجيل مستقل.

### توسيع التغطية من طلب المستخدم

يجهّز [مسار التخصص غير المغطّى](../../playbooks/extend-domain.md) مرشح تغطية إذا تأكد غياب القسم المعني أو ضعف أدلة قسم قائم بعد فحص الأسماء البديلة والنطاق المصرح به. قد تحتاج `no_evidence` إلى إعادة صياغة الاستعلام أو مراجعة الفلاتر قبل تصنيفها. نتائج `partial` وفشل الخدمة ورفض الصلاحية ليست إشارات لإضافة قسم بذاتها.

تضم الحزمة المقترحة معرّف المجال ومرادفاته، وحدود البيانات، وقائمة المصادر المثبتة، وأمثلة استرجاع بالعربية والإنجليزية ومراجع إجاباتها. اعزل الجيل المرشح عن الاستعلامات الحية، وشغّل مقارنة الاسترجاع ودقة الإسناد والتغطية وعزل الصلاحيات على العينة السابقة والجديدة. انشر بعد الموافقة عبر مسار الإدخال المعتمد مع إمكانية الرجوع. إذا لم تتوفر الخدمة لدى المضيف، يبقى المرشح حزمة أدلة موثقة ويستمر العمل باستخدام المصادر الأولية.

## 5. التكلفة والموارد وWave 1 → Wave 2 → Wave 3

### فرضيات ومعادلات

- عينة تخطيط من 100 ألف وحدة مرشحة، متوسطها 350 توكن. تُنشر 20 ألف وحدة. إذا أُحيل 15% من المرشحين إلى تصنيف واستخراج محلي مشترك بمتوسط 600 توكن إدخال و120 إخراج، يكون الحمل **9M إدخال + 1.8M إخراج**. embeddings للمقبول تقرأ **7M توكن** منفصلة. تطبيق الاستخراج نفسه على جميع المرشحين يكلف **60M + 12M**، أي نحو **6.7×** حمل الاستدلال تحت الفرضيات نفسها. النسب تُقاس أثناء التجربة، والنموذج المحلي يلغي رسم API مع بقاء كلفة CPU/GPU والطاقة.
- تحديث 1,000 وحدة متغيرة وفق النسب نفسها يكلف **90k إدخال + 18k إخراج**، وقرابة **70k توكن embeddings** للمقبول. أي توسيع سحابي بعد تفويض يُحسب بالمعادلة `(input/1M)*P_input + (output/1M)*P_output`. مثال حساسية عند 0.25 و1.00 دولار لكل مليون: **4.05 دولار** للحمل المشروط و**27 دولارًا** للمسار الشامل، قبل embeddings والفشل المتكرر؛ الأسعار افتراض حسابي. عند 30 توكن إخراج/ثانية لكل عامل، يمثل 1.8M إخراج نحو **16.7 ساعة-عامل** للتوليد وحده؛ يُضاف prefill والتهيئة وembeddings ووقت المراجعة.
- حجم المتجهات الخام `N × 384 × 4 bytes`، أي **30.72 MB** لـ20 ألف وحدة و**153.6 MB** لـ100 ألف و**1.536 GB** للمليون. عند 20 ألف وحدة، يخصص التخطيط **0.2–0.8 GB** لملف البيانات والفهارس وذروة WAL دون الأوزان وأرشيف الأصل، و**3–8 GB** من مساحة العمل للأوزان ونسخة rollback والبيانات بحسب النماذج المثبتة. احسب الأرشيف المرخّص منفصلًا بحسب حجم التنزيلات. هدف أولي على 8 أنوية CPU و16 GB RAM وSSD هو **1–3 GB RSS** لخدمة القراءة مع embedding، و**4–8 GB RSS** لعامل استخراج محلي صغير quantized عند تشغيله منفصلًا. لا تفترض مواصفات الجهاز الفعلي قبل القياس.
- ميزانية زمن الهدف warm في نطاق جهاز الاختبار المذكور، بمرشح فصل واحد و4 طلبات متزامنة، هي **≤150ms p95** لمسار `fast` و**≤300ms p95** لـ`deep`. تقسيم تقريبي لكل مرحلة بالميلي ثانية هو 5 للتوجيه، 45 لـembedding السؤال، 40 للبحث المزدوج، 20 للتوسع عند استخدامه، 15 لتجميع الحزمة، و80 لـrerank اختياري. اختبرها نهايةً إلى نهاية؛ مجموع ميزانيات المراحل ليس p95 مجمّعًا إحصائيًا. قِس cold start وذروة الكتابة وlatency أثناء الإدخال منفصلة. يُسجَّل زمن الخدمة حتى حزمة الأدلة، ويُحسب توليد إجابة Agent بشكل مستقل.

| المرحلة | نطاق التنفيذ المشروط | معيار الانتقال |
|---|---|---|
| Wave 1 | 3 أقسام و30–60 مصدرًا. MVP محلي لـFTS5 وdense وRRF وحواف محدودة وMCP. ابدأ بدفعة 1–5 آلاف وحدة منشورة واختبر حجم 20 ألفًا ببيانات اختبار | مجموعة محكّمة فيها 150 سؤالًا عربيًا وإنجليزيًا على الأقل تشمل exact identifiers وتعدد الخطوات والأسئلة خارج النطاق. أهداف `Recall@10 ≥ 0.85` و`citation precision ≥ 0.95` و`domain route accuracy ≥ 0.95` للأسئلة الواضحة، و`trivia leakage ≤ 2%` في عينة سلبية مستقلة. اختبر `p95` وحد التوكن وسحب دليل أثناء الاستعلام وعزل الصلاحيات، مع صفر حالات تسرب في الاختبارات |
| Wave 2 | قارن PPR المحدود والبطاقات الموضوعية وreranker. أضف growth وdefensive security بعد اعتماد سياساتهما | قياس منفصل لـBM25 وdense وRRF ثم +graph ثم +rerank. اعتمد الرسم عند تحسن `nDCG@10` بخمس نقاط مئوية على مجموعة multi-hop دون هبوط أكبر من نقطتين على المجموعة العامة وبقاء زمن deep ضمن الميزانية. اقبل البطاقات أو rerank عند تحسن قابل للقياس ضمن الميزانية. تحقّق من عدم إعادة embedding للمقاطع السليمة ومن صمود النشر عند فشل الكاتب |
| Wave 3 | توسيع المصادر والأقسام مع مراجعة الطب والقانون والمال. جرّب Qdrant إذا تجاوز exact ميزانية البحث المتجهي في القسم تحت الحمل، أو LanceDB إذا كان التشغيل المضمّن أولوية | قارن الفهارس على نفس البيانات والتزامن حسب recall وp95 وRSS والقرص. أثبت تكافؤ الاسترجاع، واتساق tombstones، ونشر الأجيال وإمكان rollback قبل تغيير المحرك |

**نقطة التوقف:** تسليم المخطط والتدقيق فقط. يبدأ أي تثبيت أو تنفيذ أو فهرسة لـWave 1 بعد موافقة صريحة من صاحب المشروع.
