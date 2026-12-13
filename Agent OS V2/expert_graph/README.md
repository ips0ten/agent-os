# Expert graph query CLI

The local CLI provides a read-only JSON interface to the same `Retriever.search` path used by the MCP `query_expert_graph` tool. It reads one JSON object from stdin and writes the v1.0 result as one JSON object to stdout.

```sh
python -m expert_graph.query_cli --db expert_graph/data/expert_graph.sqlite \
  --model-dir .expert-graph/model --workspace-profile default <<'JSON'
{"query":"How does temporal filtering work?","mode":"fast","top_k":4}
JSON
```

`--db` must point to an existing local index. `--model-dir` and `--workspace-profile` use the same local runtime settings as `expert_graph.server`; they are not query input fields. The CLI never indexes or writes to the database. Invalid JSON or contract input exits nonzero; diagnostics go to stderr and no result is written to stdout.

Run its tests from the project root with:

```sh
python -m unittest expert_graph.test_query_cli
```

## فحص دفعة قبل الفهرسة

استخدم `--check-only` مع مدخلات التغذية نفسها للتحقق من الحقول وقرار البوابة دون تحميل أوزان التضمين أو فتح SQLite أو إنشاء مجلدها:

```sh
.expert-graph/venv/bin/python -B -m expert_graph.ingest \
  --db /path/to/staging.sqlite --input reviewed.jsonl --evaluations judgments.json --check-only
```

يعرض التقرير عدد الوحدات التي اجتازت الفحص تحت `validated` وأسباب الرفض تحت `rejected`، مع `published: 0`. يعني الرمز `0` وجود وحدة صالحة واحدة على الأقل، لا صلاحية جميع الوحدات ولا إذناً بالنشر؛ إذا لم تجتز أي وحدة فالرمز `2`. مع `--raw-input`، توقف مهلة المقيم أو رد التقطير المخالف للعقد الدفعة بالرمز `1` قبل أي كتابة، ولو مرّت وحدات سابقة. لا يُجمع فحص الدفعة مع `--retract`.
