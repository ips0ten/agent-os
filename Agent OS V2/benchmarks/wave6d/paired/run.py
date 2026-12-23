"""Paired-query diagnostic on previously tested intents, not a held-out score."""
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "scripts"))
from skill_knowledge import search

owners = tuple(json.loads((root / "config/routes.json").read_text()).values())
panel = HERE / "pairs.tsv"
with panel.open(encoding="utf-8", newline="") as stream:
    pairs = list(csv.reader(stream, delimiter="\t"))
results = {}
for mode, baseline in (("historical_fallback", True), ("current_scoped", False)):
    with tempfile.TemporaryDirectory() as cache:
        os.environ["XDG_CACHE_HOME"] = cache
        records = []
        for ident, owner, original, ar, en, suffix, anchor in pairs:
            record = dict(id=int(ident), owner=owner, original=original,
                          expected_suffix=suffix, anchor=anchor)
            for language, query in (("ar", ar), ("en", en)):
                result = search(root, owners, query, owner, 3, baseline=baseline)
                hits = result["evidence"]
                expected = [(i, h) for i, h in enumerate(hits, 1)
                            if h["domain"] == owner and h["key"].endswith("/" + suffix)]
                record[language] = dict(
                    query=query,
                    file_rank=next((i for i, _ in expected), 0),
                    quote_rank=next((i for i, h in expected
                                     if anchor.casefold() in h["quote"].casefold()), 0),
                    abstained=result["abstained"],
                    fallback=result["fallback"],
                    hits=[dict(key=h["key"], domain=h["domain"], offset=h["offset"],
                               quote_sha256=hashlib.sha256(h["quote"].encode()).hexdigest())
                          for h in hits],
                )
            records.append(record)
        results[mode] = records


def metrics(records, field):
    outcomes = {"both": 0, "ar_only": 0, "en_only": 0, "neither": 0}
    for row in records:
        ar, en = bool(row["ar"][field]), bool(row["en"][field])
        outcomes["both" if ar and en else "ar_only" if ar else "en_only" if en else "neither"] += 1
    return dict(n=len(records),
                ar=sum(bool(row["ar"][field]) for row in records),
                en=sum(bool(row["en"][field]) for row in records),
                paired=outcomes)


def summary(records):
    groups = {"all": records,
              "source_ar": [r for r in records if r["original"] == "ar"],
              "source_en": [r for r in records if r["original"] == "en"]}
    return {
        **{key: {field: metrics(rows, field) for field in ("file_rank", "quote_rank")}
           for key, rows in groups.items()},
        "outside_owner": sum(h["domain"] != r["owner"] for r in records
                             for language in ("ar", "en") for h in r[language]["hits"]),
    }

print(json.dumps(dict(panel_sha256=hashlib.sha256(panel.read_bytes()).hexdigest(),
                      metrics={mode: summary(rows) for mode, rows in results.items()},
                      records=results), ensure_ascii=False, indent=2))
