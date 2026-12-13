# LightRAG — تحقق المرحلة A

## دليل الإصدار والواجهة

- [PyPI: `lightrag-hku==1.5.8`](https://pypi.org/project/lightrag-hku/1.5.8/) و[وسم HKUDS `v1.5.8`](https://github.com/HKUDS/LightRAG/releases/tag/v1.5.8) يثبتان الإصدار المنشور (`Requires-Python: >=3.11`). بصمة SHA-256 للـwheel `lightrag_hku-1.5.8-py3-none-any.whl`: `26f48b681ec1e4fd1b9e1f220f528ebe841da0744422dfdd1351ca3f4a450b72`. لا يعلن `entry_points.txt` أمر `lightrag-cli`؛ يعلن `lightrag-server` وأوامر صيانة، وهي ليست CLI لهذا العقد. كذلك لم يجد `command -v lightrag-cli` أمراً على المضيف.
- [`LightRAG.aquery_data`](https://github.com/HKUDS/LightRAG/blob/v1.5.8/lightrag/lightrag.py#L6263) تعيد بيانات لا جواباً مولداً. `hybrid` يدمج مساري الرسم المحلي/العام؛ `mix` يضيف بحثاً متجهياً لمقاطع المستندات. حتى مع تجاوز توليد الجواب، يمكن أن [يستدعي الاسترجاع نموذجاً لاستخراج الكلمات المفتاحية](https://github.com/HKUDS/LightRAG/blob/v1.5.8/lightrag/operate.py#L5462). يحتاج الإدخال أيضاً إلى الاستخراج والتضمين.
- [شكل المقاطع والمراجع](https://github.com/HKUDS/LightRAG/blob/v1.5.8/lightrag/utils.py#L8284): `content` و`chunk_id` و`file_path` و`reference_id`. الأخير رقم محلي للاستجابة يردّ إلى `references[]`؛ لا يصلح كمعرّف دليل. المصدر الأصلي والمحدد والمراجعة وتقييم السند ليست بيانات متاحة تلقائياً في المحرك.
- [عزل `workspace` في التخزين المحلي](https://github.com/HKUDS/LightRAG/blob/v1.5.8/docs/ProgramingWithCore.md#data-isolation-between-lightrag-instances) ليس تفويض مستخدمين. يخزّن LightRAG ملفات JSON وGraphML ومتجهات NanoVectorDB في نطاق الملف. [`adelete_by_doc_id`](https://github.com/HKUDS/LightRAG/blob/v1.5.8/lightrag/lightrag.py#L8137) يحذف مشتقات الوثيقة أو يعيد بناء الأجزاء المشتركة من ذاكرة الاستخراج أو باستخراج جديد إذا لزم؛ لا يثبت محو النسخ الاحتياطية ولا استعادة لقطة.

## سطح المحول

`rag/lightrag_adapter/` يربط SDK المهيّأ مسبقاً بمساحة عمل ونطاق يحددهما المشغّل. يطابق `fast/deep` مع `hybrid/mix` ويتحقق من المدخل والمخرج وفق العقد القائم. يقبل حالياً مقطعاً حرفياً كاملاً مطابقاً لسجل مراجعة موثوق (`file_path` → `ReviewedExcerpt`) ومربوطاً بمرجع في استجابة LightRAG؛ يرفض المقطع المجهول ولا يستعمل حواف الرسم كاقتباس. المعرّف مشتق من URI والمحدد والمراجعة وبصمة المقطع؛ الدرجة `1/rank` رتبة لا احتمال صحة، و`ok` يعني وجود مقطع مطابق لسجل المراجعة لا كفاية جواب السؤال. يرفض النطاق المغاير والفلاتر غير الفارغة قبل الاسترجاع. يستطيع المشغّل تزويد SDK بكلمات مفتاحية موثوقة خارج طلب JSON. ميزانية SDK الداخلية منفصلة عن `max_context_tokens` للحزم: أظهر فحص مباشر أن تخصيص 900 توكن لـSDK قد يعيد الكيانات ويحذف كل المقاطع لأن سياق الرسم وقالب الجواب يستهلكان الميزانية ولو لم يُولَّد جواب. لا يولد المحول تعارضات. يحدد المشغّل الجيل؛ لا يوجد بروتوكول نشر أو صلاحيات أو تكامل MCP في هذه الدفعة. يستعمل SDK مسار حفظ الذاكرة المخبئية أيضاً في `aquery_data`؛ لا يُعامل كفتح ملفات للقراءة فقط.

## إعادة الاختبار

التجربة تستخدم جملة من كل بند: [§9.2.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.1) و[§9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) (جملة واحدة من كل فقرة أولى، مع وصل التفاف الأسطر). لا تعتمد على SQLite، أو Ollama، أو مفاتيح API. يلزم `llama-server` يدعم مقبس Unix، وأوزان Qwen3.5-2B المحلية و`multilingual-e5-small` الموجود تحت `.expert-graph/model` (يُستخدم التضمين فقط من النظام القديم)، وبيئة Python 3.13 مع SDK وإضافات الاختبار. الاسترجاع في اختبار الدخان يمنع أي استدعاء للنموذج غير استخراج الكلمات المفتاحية. الاستعادة هنا إعادة إدخال نفس المقتطف بعد الحذف، لا فتح نسخة احتياطية.

من جذر `Agent OS V2/` ومع wheel مطابق للبصمة أعلاه؛ ثبّت المكتبات في مجلد خاص مؤقت فقط، إن كان ذلك مصرحاً:

```bash
D=$(mktemp -d)
UV_NO_CONFIG=1 UV_NO_CACHE=1 UV_PYTHON_DOWNLOADS=never uv venv --python 3.13 "$D/venv"
UV_NO_CONFIG=1 UV_NO_CACHE=1 UV_PYTHON_DOWNLOADS=never uv pip install \
  --python "$D/venv/bin/python" /path/to/lightrag_hku-1.5.8-py3-none-any.whl \
  onnxruntime==1.32.0 tokenizers==0.23.3 jsonschema==4.26.0
```

وفّر جدول tokenizer العام لـ`tiktoken` في المجلد المؤقت قبل فصل الشبكة (ليس أوزان نموذج ولا يتضمن استعلاماً):

```bash
mkdir "$D/tokenizer"
U=https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken
K=fb374d419588a4632f3f557e76b4b70aebbca790
curl -fsSL "$U" -o "$D/tokenizer/$K"
printf '%s  %s\n' 446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d \
  "$D/tokenizer/$K" | sha256sum -c
```

شغّل مع عزل الشبكة ومقبس Unix مؤقت، باستخدام الأوزان الموجودة مسبقاً:

```bash
env -i PATH=/usr/bin:/bin HOME="$D" TIKTOKEN_CACHE_DIR="$D/tokenizer" \
  unshare -Urn "$D/venv/bin/python" -B benchmarks/lightrag/smoke.py \
  --llama-server "$HOME/.local/bin/llama-server" \
  --weights "$HOME/.local/share/aster/models/Qwen3.5-2B-Q4_K_M.gguf" \
  --embed-model .expert-graph/model
```

يفحص `smoke.py` المخرجات الخام من SDK والمخرجات وفق `query_expert_graph`، ويرفض الأدلة غير المراجعة والفلاتر غير المدعومة.

نتيجة التشغيل المحلي (`exit=0`، Python 3.13.18): أُدخل المقتطفان في مساحتين مؤقتتين. أعاد `hybrid` و`mix` المقطع `rfc9110-safe.txt-chunk-000` بالمعرّف نفسه أدناه. أعاد `adelete_by_doc_id` حالة `success`، وأصبح الوضعان `no_evidence` للمساحة الأولى دون تغيّر دليل الثانية. أعادت تغذية المقتطف المعرّفين نفسيهما. سجل الاختبار 3 استدعاءات لاستخراج الرسم و3 لاستخراج الكلمات، ولم يستدعِ نموذج الإجابة. بصمة Qwen المحلية: `17195509b66d5b3b2635d553c84bba91b4386de7b4d462f8c112dd0ef155954d`.

النجاح وظيفي فقط: سجّل المحرك أثناء الإدخال أطراف علاقة غير مفهومة من Qwen الصغير، رغم استرجاع النص الحرفي الصحيح في هذا الفهرس الضيق. لا تُعتمد جودة كياناته؛ لم يصدّر المحول شيئاً من الرسم كدليل. لم يُبدّل SQLite ولا العقد ولا مرجع الفهرس.

لفحص العقد بصورة مستقلة دون llama-server، استعمل إدخال رسم يدوي موثق بالاقتباس، وتضمين E5 الحقيقي، وكلمات مفتاحية مؤلفة صراحة. هذا ليس اختبار `ainsert` أو استخراج الرسم الآلي:

```bash
env -i PATH=/usr/bin:/bin HOME="$D" TIKTOKEN_CACHE_DIR="$D/tokenizer" \
  unshare -Urn "$D/venv/bin/python" -B benchmarks/lightrag/contract_probe.py \
  --embed-model .expert-graph/model
```

أعاد فحص العقد المعرّف `5bae39fa4420bb2665ec82f5c9d9133634839b2f2b89ed2b853028dc643fb5c9` في الوضعين، ولم يُرجع مقطعاً في مساحة العمل الثانية الفارغة. رفض الفلتر غير المدعوم والاقتباس المعدّل، ولم يستدع LLM.

 لا تقيس هذه العينة الاسترجاع على مجموعة محجوبة، أو الجاهزية الإنتاجية، أو أداء `p95`، أو عزل الصلاحيات تحت التزامن، أو تكافؤ CLI وMCP.
