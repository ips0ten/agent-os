"""One-shot replay evaluation; reads the legacy transfer record once after freeze."""
import hashlib
import json
from pathlib import Path

from fusion import apply_policy

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "rag_cross_encoder" / "results.json"
OUTPUT = HERE / "transfer-report.json"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def metrics(rows, arm):
    out = dict(n=len(rows), positive=0, negative=0, expected=0, correct=0, wrong=0,
               emitted=0, positive_emitted=0, positive_correct=0, complete=0,
               negative_accepted=0, abstained=0, packets=0)
    for row in rows:
        expected, emitted = set(row["expected"]), set(row[arm])
        correct = len(expected & emitted)
        out["positive"] += bool(expected)
        out["negative"] += not expected
        out["expected"] += len(expected)
        out["correct"] += correct
        out["wrong"] += len(emitted) - correct
        out["emitted"] += len(emitted)
        out["packets"] += len(emitted)
        out["positive_emitted"] += bool(expected and emitted)
        out["positive_correct"] += bool(expected and correct)
        out["complete"] += bool(expected and expected <= emitted)
        out["negative_accepted"] += bool(emitted and not expected)
        out["abstained"] += not emitted
    n = lambda x, y: x / y if y else None
    out["precision"] = n(out["correct"], out["emitted"])
    out["positive_coverage_any"] = n(out["positive_emitted"], out["positive"])
    out["positive_coverage_correct"] = n(out["positive_correct"], out["positive"])
    out["completeness"] = n(out["complete"], out["positive"])
    out["negative_acceptance"] = n(out["negative_accepted"], out["negative"])
    out["abstention_rate"] = n(out["abstained"], out["n"])
    return out


def make_candidates(row):
    raw = row.get("candidates") or {}
    ids, logits = raw.get("ids", []), raw.get("logits", [])
    ranks = {evidence_id: index + 1 for index, evidence_id in enumerate(row.get("rank10", []))}
    ds = row.get("independent_ds") or {}
    scope = row.get("scope_compatible") or {}
    items = []
    for evidence_id, logit in zip(ids, logits, strict=True):
        items.append({"id": evidence_id, "logit": logit, "rank": ranks.get(evidence_id),
                      "ds_supported": ds.get(evidence_id), "scope_compatible": scope.get(evidence_id)})
    return items


def main():
    if OUTPUT.exists():
        raise SystemExit(f"Refusing to overwrite {OUTPUT}")
    if not SOURCE.is_file():
        raise SystemExit(f"Missing transfer record: {SOURCE}")
    # One open/read only: parse and hash the same immutable byte buffer.
    raw_bytes = SOURCE.read_bytes()
    source_digest = hashlib.sha256(raw_bytes).hexdigest()
    record = json.loads(raw_bytes.decode("utf-8"))
    raw_rows = record["rows"]
    rows, missing_ds, missing_scope = [], 0, 0
    for row in raw_rows:
        candidates = make_candidates(row)
        missing_ds += sum(item["ds_supported"] is None for item in candidates)
        missing_scope += sum(item["scope_compatible"] is None for item in candidates)
        policy = apply_policy(row["control"], candidates, row["expected"])
        if policy["control"] != row["control"]:
            raise AssertionError("control mutated")
        if len(policy["replacement"]) > len(row["control"]):
            raise AssertionError("replacement packet count grew")
        if not row["control"] and policy["replacement"]:
            raise AssertionError("candidate emitted in control-abstaining query")
        if not (set(row["expected"]) & set(row["control"])) <= set(policy["veto"]):
            raise AssertionError("veto dropped known-correct control evidence")
        rows.append({**row, "fusion": policy["replacement"], "veto": policy["veto"]})
    groups = {"all": rows}
    groups.update({key: [row for row in rows if row.get("dataset") == key]
                   for key in sorted({row.get("dataset") for row in rows})})
    groups.update({lang: [row for row in rows if row.get("language") == lang] for lang in ("ar", "en")})
    groups["multi_evidence"] = [row for row in rows if len(row["expected"]) > 1]
    result = {
        "source_sha256": source_digest,
        "n": len(rows),
        "signals": {"candidate_count": sum(len(make_candidates(r)) for r in raw_rows),
                    "missing_independent_ds_values": missing_ds,
                    "missing_scope_compatibility_values": missing_scope},
        "metrics": {name: {arm: metrics(subset, arm) for arm in ("control", "cross_encoder", "fusion", "veto")}
                    for name, subset in groups.items()},
        "deltas_vs_control": {name: {arm: {key: metrics(subset, arm)[key] - metrics(subset, "control")[key]
                                                      if metrics(subset, arm)[key] is not None
                                                      and metrics(subset, "control")[key] is not None else None
                                                      for key in ("correct", "wrong", "emitted", "positive_emitted",
                                                                  "positive_correct", "complete", "negative_accepted", "abstained")}
                                         for arm in ("fusion", "veto")}
                               for name, subset in groups.items()},
        "rows": [{"id": r["id"], "dataset": r.get("dataset"), "language": r.get("language"),
                  "expected": r["expected"], "control": r["control"],
                  "cross_encoder": r.get("cross_encoder"), "fusion": r["fusion"], "veto": r["veto"]}
                 for r in rows],
        "decision": "negative: no explicit fusion improvement; retain control",
        "limitations": ["replay is not evidence of live latency or live packet equivalence",
                        "missing independent DS or scope signals fail closed",
                        "labels were used only to score and constrain veto, never to select replacements"]
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"report": str(OUTPUT), "source_sha256": source_digest, "n": len(rows),
                      "signals": result["signals"], "decision": result["decision"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
