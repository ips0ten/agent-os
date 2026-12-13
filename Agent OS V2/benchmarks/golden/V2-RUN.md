# تشغيل Golden V2 pass³ وبوابة منع النتائج المصطنعة

## الغرض والحالة الراهنة

يوثّق هذا الملف أداة التشغيل القابلة للتكرار [`run_pass3.py`](run_pass3.py) واختباراتها [`test_run_pass3.py`](test_run_pass3.py) لحزمة المهام العشر [`v2_suite.json`](v2_suite.json) ومقيّم الثبات [`eval_pass3.py`](eval_pass3.py).

- **لم يُنَفَّذ القياس الحي بعد** (`live_verified: false`، `accepted: false`) عند غياب وسيلة محلية مأذونة غير مقيمة لتشغيل النموذج المستهدف نفسه أو مزوّد مستقل بلا أسرار وبلا إرسال بيانات وبلا تشغيل Ollama.
- تبقى ملفات الحزمة التاريخية ذات الـ 12 حالة مرشحة (`suite.json` و`negative_cases.json` و`manifest.json` و`README.md` و`verify.py`) وبصماتها دون أي تعديل.

## ما تمنعه البوابة الآلية (`validate_run_authenticity`)

ترفض البوابة أي ملف نتائج قبل تصدير حزمة التحكيم المعمّى أو حساب `pass^3` إذا وُجد أي مما يلي:

1. `execution_mode != "live"` أو `live_execution != true` أو وجود علامة اصطناعية (`mock` / `fake` / `stub` / `synthetic` / `dry_run` / `fixture`) في `runner_kind` أو `model_id`.
2. غياب تكافؤ الذراعين (`raw` مقابل `v2_system`) في `model_id` أو `model_sha256` أو `temperature` أو `max_tokens` أو `reasoning_effort` أو `timeout_seconds`.
3. نقص عدد التشغيلات عن `3` لكل ذراع لكل مهمة (المجموع المطلوب `60` تشغيلاً)، أو تكرار `run_id` أو `seed` بين المحاولات.
4. أي كود خروج غير صفري (`exit_code != 0`)، أو `elapsed_ms <= 0`، أو غياب عداد التوكن الدقيق (`token_counter_type != "exact"` أو تقدير التوكن).
5. مخرج فارغ، أو عدم تطابق `output_sha256`، أو حلقة تكرار متدهورة، أو تحميل مهارات في وضع `fast` (`v2-01`)، أو تحميل منصات غير مطلوبة في `v2-06`، أو تطابق مخرجات `raw` و`v2_system` في مهمة `deep`.
6. التقييم الذاتي أو غير المعمّى في مرحلة `score` (`evaluator_id` من نوع `self`/`orchestrator`/`auto_mock` أو `blinded_verified != true`).

## أوامر التشغيل والتحقق

من جذر `Agent OS V2`:

1. فحص الجاهزية المسبق دون تشغيل نموذج أو Ollama:

```sh
python3 -B benchmarks/golden/run_pass3.py preflight
```

2. اختبارات الأداة وبوابة منع النتائج المصطنعة والحزمة التاريخية:

```sh
python3 -B benchmarks/golden/verify.py --self-test
python3 -B -m unittest discover -s benchmarks/golden -v
```

3. التشغيل الحي عند توفر أوزان ووسيلة محلية مأذونة (دون خدمة مقيمة أو شبكة):

```sh
python3 -B benchmarks/golden/run_pass3.py run \
  --runner llama-cli \
  --weights /path/to/authorized-model.gguf \
  --out-dir /tmp/golden-v2-run
```

أو عبر أمر محلي يقرأ JSON من `stdin` ويعيد JSON فيه `output_text` و`prompt_tokens` و`completion_tokens` و`token_counter_type="exact"`:

```sh
python3 -B benchmarks/golden/run_pass3.py run \
  --runner command \
  --runner-cmd "/path/to/local-runner" \
  --model-id "<model-id>" \
  --out-dir /tmp/golden-v2-run
```

4. التحقق من البوابة ثم حساب `pass^3` بعد تسليم درجات التحكيم المعمّى (`blind_scores.json`):

```sh
python3 -B benchmarks/golden/run_pass3.py verify-gate --artifacts /tmp/golden-v2-run/artifacts.json
python3 -B benchmarks/golden/run_pass3.py score \
  --artifacts /tmp/golden-v2-run/artifacts.json \
  --unblinding-key /tmp/golden-v2-run/unblinding_key.json \
  --blind-scores /tmp/golden-v2-run/blind_scores.json
```
