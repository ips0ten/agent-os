# Independent development-panel follow-up: Arabic and English retrieval

This exploratory panel was created after Wave 6D, before executing the new queries. It is **not** a statistically representative or blinded evaluation, nor a measure of an LLM's answer quality. It covers six owners outside Wave 6D's audio/video/Blender synonym-tuning domains.

## Protocol and reproduction

- Code and corpus: Agent OS PR #34 commit `a81a080563e1a64e346df1686ed3a3a3df54b444`, exact tree `21544d45da788f4543e5db0bef520b8aa1de0783`. This follow-up adds only documentation/measurement artifacts.
- `panel.tsv` was fixed before lookup, SHA-256 `0e538273af77cd56ab17110a8aa26b3515a27746d34af2b4f1c85106e4f1945e`. For each of 18 answerable queries (9 Arabic, 9 English), one exact upstream file suffix and one literal anchor were predeclared and verified in the source. Six negative controls are invented nonsense tokens; they are not realistic unanswerable user requests.
- Query both modes on the same pinned corpus and current quote mapping, fresh index per mode, `top_k=3`. Historical fallback is the **baseline=True** compatibility implementation, not a historical checkout. Current mode restricts owner and may retry predefined synonyms; the new queries do not use those exact aliases. We do not tune or alter the panel after checking results.
- File Recall@3 counts any result in the expected owner with the specified file suffix. Strict Quote Recall@3 additionally requires the specified anchor in the literal returned quote. MRR@3 uses strict ranks. Negative success requires zero results. Leakage counts result rows outside the declared owner.
- Results contain keys, offsets, ranks and quote hashes, not copied upstream excerpts.

From the Agent OS V2 directory:

```sh
python -B benchmarks/wave6d/heldout/run.py . > /tmp/agent-os-heldout.json
cmp /tmp/agent-os-heldout.json benchmarks/wave6d/heldout/results.json
```

Observed Linux x86_64 CPython 3.12.16 and 3.13.5 (two fresh 3.12 runs and a 3.13 run, byte-identical JSON). Results SHA-256 `d81e3463636a78b62f5f19ae2478f78621c269f69ebc4796d4d37ad019e087fc`.

## Results

| Metric | Historical fallback | Current scoped |
|---|---:|---:|
| Arabic expected-file Recall@3 | 0/9 | 0/9 |
| Arabic strict quote Recall@3 | 0/9 | 0/9 |
| English expected-file Recall@3 | 9/9 | 9/9 |
| English strict quote Recall@3 | 6/9 | 6/9 |
| English strict MRR@3 | 0.6111 | 0.6111 |
| Noise-token abstention | 6/6 | 6/6 |
| Out-of-owner results | 0 | 0 |

The modes tie on this panel. Some Arabic queries retrieved local Arabic skill documents or composition maps, not the predeclared upstream source. We did **not** judge whether those other excerpts answer the question. For three English queries, the expected document was retrieved without the exact anchor in the top-three quotes. Exact anchors are an intentionally narrow, reproducible evidence-selection criterion, not exhaustive relevance annotation. This does not imply zero Arabic answer quality. The earlier curated 30/30 Arabic development result does not generalize to these different natural-language queries and owners.

Next experimental question: can separately specified owner-specific bilingual glossary entries improve strict upstream evidence retrieval without introducing false matches? Freeze a new evaluation panel before any glossary tuning; include realistic near-miss questions and independently human-judged relevance. Do not tune against this panel and present it as independent later.

This AI-assisted exploratory evaluation is not peer reviewed, and no semantic model, production user data, cross-OS runtime or timing claim is involved.
