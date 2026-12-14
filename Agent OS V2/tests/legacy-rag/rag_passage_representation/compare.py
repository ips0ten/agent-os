"""مقارنة تطوير محلية تعزل نص embedding المقاطع عن بقية الاسترجاع."""

import argparse
from contextlib import closing
import csv
from hashlib import file_digest
from importlib.metadata import version
import json
from pathlib import Path
from statistics import mean
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unicodedata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))

from expert_graph.db import TABLES, check_model_version, connect, init_db
from expert_graph.gate import assess
from expert_graph.ingest import SEED, _fts_fields, _json_records, publish
from expert_graph.model import Encoder, MODEL_VERSION
from expert_graph.retrieval import Retriever

SETS = ("rag_support_ablation", "rag_ranking_ablation")
ARMS = ("control", "passage_first")
SEARCH = {"mode": "deep", "top_k": 2, "max_context_tokens": 900}
BATCH_SIZE = 64
DIAGNOSTIC_K = 10


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verify_inputs():
    manifest = HERE / "inputs.sha256"
    for line in manifest.read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        path=HERE/'PLAN.md' if name=='benchmarks/rag_passage_representation/PLAN.md' else ROOT/name
        if digest(path) != expected:
            raise ValueError(f"تغيّرت بصمة المدخل المثبّت: {name}")
    return digest(manifest)


def passage_first(record):
    _, en, ar = _fts_fields(record)
    parts = [record["evidence"], record["entity"]]
    if target := record.get("target"):
        parts.append(target)
    return " ".join([*parts, en, ar, *record["aliases"]])


def _non_vector_snapshot(conn):
    return (
        conn.execute("SELECT rowid, * FROM evidence ORDER BY rowid").fetchall(),
        conn.execute("SELECT * FROM metadata ORDER BY key").fetchall(),
        tuple(conn.execute(f"SELECT rowid, title, en, ar FROM {fts} ORDER BY rowid").fetchall()
              for fts, _ in TABLES.values()),
    )


def _vector_rows(conn, table):
    return {(rowid, profile): vector for rowid, profile, vector in conn.execute(
        f"SELECT rowid, workspace_profile, embedding FROM {table}")}


def build_snapshots(control_db, candidate_db, records, encode_passages):
    """ابنِ التحكم عبر الإدخال الأصلي، وانسخه ثم استبدل المتجهات فقط."""
    if control_db == candidate_db or control_db.exists() or candidate_db.exists():
        raise ValueError("تتطلب المقارنة مسارين جديدين ومختلفين")
    by_id = {record["id"]: record for record in records}
    if not records or len(by_id) != len(records):
        raise ValueError("البذور فارغة أو تحوي معرّفات مكررة")
    with closing(connect(control_db)) as control, closing(connect(candidate_db)) as candidate:
        init_db(control)
        check_model_version(control, init=True)
        published = publish(control, records, "", encode_passages, batch_size=BATCH_SIZE)
        if published["inserted"] != len(records):
            raise ValueError("لم تُنشر جميع البذور في التحكم")
        control.backup(candidate)
        rows = control.execute(
            "SELECT rowid, workspace_profile, id, domain FROM evidence ORDER BY rowid").fetchall()
        updates = {vectors: {} for _, vectors in TABLES.values()}
        for start in range(0, len(rows), BATCH_SIZE):
            batch = rows[start:start + BATCH_SIZE]
            vectors = encode_passages([passage_first(by_id[identifier]) for _, _, identifier, _ in batch])
            if len(vectors) != len(batch) or any(len(vector) != 384 * 4 for vector in vectors):
                raise ValueError("حجم غير صالح لدفعة embeddings المرشح")
            for (rowid, profile, _, domain), vector in zip(batch, vectors, strict=True):
                updates[TABLES[domain][1]][rowid, profile] = vector

        candidate.execute("BEGIN IMMEDIATE")
        for table, expected in updates.items():
            candidate.executemany(f"UPDATE {table} SET embedding=? WHERE rowid=?",
                                  ((vector, rowid) for (rowid, _), vector in expected.items()))
        candidate.commit()
        if _non_vector_snapshot(control) != _non_vector_snapshot(candidate):
            raise RuntimeError("تغيّر دليل أو بيانات وصفية أو FTS بين اللقطتين")
        changed = 0
        for table, expected in updates.items():
            original = _vector_rows(control, table)
            if original.keys() != expected.keys() or _vector_rows(candidate, table) != expected:
                raise RuntimeError("اختل تطابق صفوف embeddings في اللقطتين")
            changed += sum(original[key] != vector for key, vector in expected.items())
    return {"records": len(rows), "changed_vectors": changed, "non_vector_rows_equal": True}


def load_cases(name, valid_ids):
    with (ROOT / "benchmarks" / name / "cases.tsv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    queries = {" ".join(unicodedata.normalize("NFKC", row["query"]).casefold().split()) for row in rows}
    if len(rows) != len(queries) or len(rows) != len({row["id"] for row in rows}) or "" in queries:
        raise ValueError(f"حالات فارغة أو مكررة في {name}")
    for row in rows:
        expected = [] if row["expected"] == "-" else row["expected"].split(",")
        if row["language"] not in ("ar", "en") or len(set(expected)) != len(expected) or not set(expected) <= valid_ids:
            raise ValueError(f"ملصق أو لغة غير صالحين في {name}/{row['id']}")
        row["expected"] = expected
    return rows, queries


def metrics(rows, arm):
    positive = covered = relevant = complete = accepted_negatives = correct = wrong = 0
    recall = []
    for row in rows:
        expected = set(row["expected"])
        result = row[arm]
        emitted = set(result["packets"])
        hits = expected & emitted
        correct += len(hits)
        wrong += len(emitted - expected)
        if expected:
            positive += 1
            covered += bool(emitted)
            relevant += bool(hits)
            complete += expected <= emitted
            recall.append(len(expected.intersection(result["ranked_at_10"][:DIAGNOSTIC_K])) / len(expected))
        else:
            accepted_negatives += bool(emitted)
    negative = len(rows) - positive
    return {
        "questions": len(rows), "positive": positive, "negative": negative,
        "correct_packets": correct, "wrong_packets": wrong, "emitted_packets": correct + wrong,
        "packet_precision": correct / (correct + wrong) if correct + wrong else None,
        "positive_covered": covered, "positive_coverage": covered / positive if positive else None,
        "positive_with_correct": relevant, "positive_complete": complete,
        "positive_completeness": complete / positive if positive else None,
        "negatives_accepted": accepted_negatives, "negatives_abstained": negative - accepted_negatives,
        "negative_acceptance": accepted_negatives / negative if negative else None,
        "recall_at_10": mean(recall) if recall else None,
    }


def compare_cases(cases, records, engines):
    rows = []
    for case in cases:
        row = {key: case[key] for key in ("id", "language", "expected")}
        args = {**SEARCH, "query": case["query"], "language": case["language"]}
        for arm in ARMS:
            engine = engines[arm]
            out, ranking = engine.search(args, diagnostic_k=DIAGNOSTIC_K)
            ids = [packet["evidence_id"] for packet in out["packets"]]
            if (len(ids) != len(set(ids)) or len(ids) > SEARCH["top_k"] or
                    len(ranking) != len(set(ranking)) or len(ranking) > DIAGNOSTIC_K or
                    not set(ranking) <= records.keys() or (out["status"] == "ok") != bool(ids)):
                raise RuntimeError(f"خرج غير صالح في {case['id']}/{arm}")
            if engine.encoder.token_count(json.dumps(out, ensure_ascii=False, separators=(",", ":"))) > SEARCH["max_context_tokens"]:
                raise RuntimeError(f"تجاوز ميزانية السياق في {case['id']}/{arm}")
            for packet in out["packets"]:
                source = records[packet["evidence_id"]]
                if (packet["citation"] != {key: source[key] for key in ("uri", "locator", "revision", "span_hash")} or
                        any(packet[key] != source[key][case["language"]] for key in ("claim", "conditions", "limits"))):
                    raise RuntimeError(f"حزمة لا تطابق مصدرها في {case['id']}/{arm}")
            route = {key: out[key] for key in ("domains", "generation_by_scope")}
            if arm == "control":
                row.update(route)
            elif any(row[key] != value for key, value in route.items()):
                raise RuntimeError(f"اختلف التوجيه أو جيل المخزون في {case['id']}")
            row[arm] = {"packets": ids, "ranked_at_10": ranking, "status": out["status"]}
        rows.append(row)
    slices = {
        "all": rows,
        **{lang: [row for row in rows if row["language"] == lang] for lang in ("ar", "en")},
        "single": [row for row in rows if len(row["expected"]) == 1],
        "multi": [row for row in rows if len(row["expected"]) > 1],
        "negative": [row for row in rows if not row["expected"]],
    }
    return {"metrics": {name: {arm: metrics(group, arm) for arm in ARMS} for name, group in slices.items()},
            "rows": rows}


def run():
    manifest_sha256 = verify_inputs()
    records = [assess(raw, editorial=True) for raw in _json_records(SEED)]
    by_id = {record["id"]: record for record in records}
    cases = {name: load_cases(name, by_id.keys()) for name in SETS}
    if cases[SETS[0]][1] & cases[SETS[1]][1]:
        raise ValueError("تداخل نصوص الأسئلة بين مجموعتي التطوير")
    model_dir = ROOT / ".expert-graph" / "model"
    with TemporaryDirectory(prefix="passage-pair-", dir=HERE) as tmp:
        dbs = {arm: Path(tmp) / f"{arm}.sqlite" for arm in ARMS}
        publish_encoder = Encoder(model_dir)
        snapshot = build_snapshots(*dbs.values(), records, publish_encoder.encode_passages)
        del publish_encoder
        engines = {arm: Retriever(db, model_dir) for arm, db in dbs.items()}
        try:
            reports = {name: compare_cases(rows, by_id, engines) for name, (rows, _) in cases.items()}
        finally:
            for engine in engines.values():
                engine.close()
    return {
        "manifest_sha256": manifest_sha256, "runner_sha256": digest(Path(__file__)),
        "environment": {"model_version": MODEL_VERSION, "python": sys.version.split()[0],
                        "sqlite": sqlite3.sqlite_version,
                        "libraries": {name: version(name) for name in ("numpy", "onnxruntime", "sqlite-vec", "tokenizers")}},
        "search": SEARCH, "snapshot": snapshot, "sets": reports,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(run(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
