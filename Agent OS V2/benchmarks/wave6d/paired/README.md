# Paired Arabic–English retrieval diagnostic

The previous exploratory panel compared different Arabic and English intents.
This follow-up reduces that confound by translating **all 18** of those intents
in the other direction (nine originally Arabic, nine originally English).
It is not a newly independent evaluation panel or a causal language experiment:
translations were AI-assisted, not independently assessed for equivalence,
and anchors favour specific upstream documents rather than all useful answers.

## Protocol

- Pinned Agent OS PR #34 commit `f3f2c99f83a97ac2ea736f62eab9a914f9fe4585`,
  tree `ca89f0cb9d5b2b41fdbb9fa00bab35ab1c45fdb8`. No retrieval code,
  source corpus or index strategy changed here.
- Original query, owner, exact upstream file suffix and strict quote anchor
  remain unchanged from `../heldout/panel.tsv`. The opposite-language versions
  were written and frozen before querying them. `pairs.tsv` SHA-256:
  `cdf125fec7664b7d2df174a000e8437e8a0cacc150347370308142a61563f7ce`.
- Request three results for each query. File success requires the expected
  owner and upstream file suffix; strict quote success additionally requires
  the predeclared anchor in the literal quote. Both success measures are
  binary per intent/language, not chunk counts.
- Run both modes against the same pinned corpus: `baseline=True` is historical
  compatibility behaviour, not an old checkout. Fresh index per mode per run.
  The 36 original-language records (18 per mode) exactly matched the prior
  result's ranks, keys, offsets, quote hashes, abstention and fallback.
- No new negative control or model-response evaluation is included. The previous
  noise-control result is separate; it cannot establish realistic answerability.

## Results (identical in both modes)

| Intents | Metric | Arabic | English | Both | Arabic only | English only | Neither |
|---|---|---:|---:|---:|---:|---:|---:|
| All 18 | Expected file | 2/18 | 15/18 | 2 | 0 | 13 | 3 |
| All 18 | Strict quote | 1/18 | 10/18 | 1 | 0 | 9 | 8 |
| 9 originally Arabic | Expected file | 0/9 | 6/9 | 0 | 0 | 6 | 3 |
| 9 originally Arabic | Strict quote | 0/9 | 4/9 | 0 | 0 | 4 | 5 |
| 9 originally English | Expected file | 2/9 | 9/9 | 2 | 0 | 7 | 0 |
| 9 originally English | Strict quote | 1/9 | 6/9 | 1 | 0 | 5 | 3 |

The observed paired differences are 13/18 (72.2 percentage points) for file
success and 9/18 (50.0 percentage points) for strict quote success. These are
descriptive differences on this convenience panel; no population inference or
p-value is claimed. Both retrieval modes returned identical keys, offsets,
quote hashes, ranks, fallback and abstention for all 36 queries, with zero
out-of-owner rows.

In particular, six of nine original Arabic misses retrieved the expected file
with the English counterpart. This is stronger evidence of an upstream-source
retrieval gap than the unpaired comparison. It does not prove the cause is
language itself, or that other Arabic excerpts were not relevant. Three Arabic
original intents missed the specified file even in English, so translation is
not a universal fix. Native-speaker relevance judgments and a newly frozen
intent/near-miss set should precede any bilingual glossary or retrieval change.

## Reproduce

From Agent OS V2:

```sh
python -B benchmarks/wave6d/paired/run.py . > /tmp/paired.json
cmp /tmp/paired.json benchmarks/wave6d/paired/results.json
```

Linux x86_64, CPython 3.12.16 (two fresh runs) and 3.13.5 (one fresh run)
produced byte-identical JSON. Results SHA-256:
`031fcea805423f541e444546e916cd2ef6674dd607ad0215532f5887d3e0cc02`.
Only query text, document keys, offsets, ranks and excerpt hashes are recorded,
not copied upstream quotes. No live model, human relevance scoring, peer
review, cross-OS run or production-language quality claim.
