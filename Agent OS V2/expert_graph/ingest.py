"""Batch-only ingestion and withdrawal for the local evidence store."""

import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3
import sys

from .db import TABLES, check_model_version, connect, init_db
from .gate import GateRejected, ID_PATTERN, assess, input_sha256

SEED = Path(__file__).parent / "data" / "seed.jsonl"
MAX_LINE = 16 * 1024
MAX_BATCH = 100_000
PROFILE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}", re.ASCII)


def _json_records(path):
    with path.open("rb") as stream:
        for number in range(1, MAX_BATCH + 2):
            line = stream.readline(MAX_LINE + 1)
            if not line:
                return
            if number > MAX_BATCH:
                raise ValueError("batch_limit")
            if len(line) > MAX_LINE:
                raise ValueError(f"line_limit:{number}")
            if not line.strip():
                continue
            try:
                yield json.loads(line, object_pairs_hook=_unique_json_keys)
            except (ValueError, UnicodeError, RecursionError):
                raise ValueError(f"invalid_jsonl:{number}") from None


def _evaluate_record(evaluations, raw):
    if evaluations is None:
        return None
    key = input_sha256(raw)
    return lambda _: evaluations.get(key)


def _unique_json_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key")
        result[key] = value
    return result


def _load_evaluations(path):
    if path is None:
        return None
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("evaluation_file_limit")
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_json_keys)
    except (ValueError, RecursionError):
        raise ValueError("invalid_evaluation_file") from None
    if not isinstance(data, dict) or any(not re.fullmatch(r"[0-9a-f]{64}", k) for k in data):
        raise ValueError("invalid_evaluation_file")
    return data


def _fts_fields(record):
    title = " ".join([record["entity"], record.get("target", ""), *record["aliases"]])
    return (title, " ".join([record["claim"]["en"], *record["conditions"]["en"], *record["limits"]["en"]]),
            " ".join([record["claim"]["ar"], *record["conditions"]["ar"], *record["limits"]["ar"]]))


def _passage(record):
    return " ".join(_fts_fields(record))


def _generation(conn):
    row = conn.execute("SELECT value FROM metadata WHERE key = 'generation'").fetchone()
    return int(row[0]) if row else 0


def _advance(conn, generation):
    conn.execute(
        "INSERT INTO metadata(key, value) VALUES ('generation', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (str(generation + 1),)
    )


def _digest(record):
    return input_sha256({key: value for key, value in record.items() if key != "id"})


def _duplicate(conn, workspace, record):
    return conn.execute(
        "SELECT 1 FROM evidence WHERE workspace_profile = ? AND domain = ? "
        "AND digest = ? AND id <> ? LIMIT 1",
        (workspace, record["domain"], _digest(record), record["id"]),
    ).fetchone() is not None


def _existing(conn, workspace, identifier):
    return conn.execute(
        "SELECT rowid, domain, digest, payload FROM evidence WHERE workspace_profile = ? AND id = ?",
        (workspace, identifier),
    ).fetchone()


def _remove_ids(conn, rowid, domain):
    fts, vectors = TABLES[domain]
    conn.execute(f"DELETE FROM {fts} WHERE rowid = ?", (rowid,))
    conn.execute(f"DELETE FROM {vectors} WHERE rowid = ?", (rowid,))


def _apply(conn, workspace, record, previous, vector):
    payload = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    fields = (record["domain"], payload, _digest(record), record["entity"],
              record.get("relation"), record.get("target"))
    if previous:
        rowid, old_domain = previous[:2]
        conn.execute(
            "UPDATE evidence SET domain=?,payload=?,digest=?,entity=?,relation=?,target=? WHERE rowid=?",
            (*fields, rowid),
        )
        if vector is not None:
            _remove_ids(conn, rowid, old_domain)
    else:
        rowid = conn.execute(
            "INSERT INTO evidence(workspace_profile,id,domain,payload,digest,entity,relation,target) "
            "VALUES(?,?,?,?,?,?,?,?)",
            (workspace, record["id"], *fields),
        ).lastrowid
    if vector is not None:
        fts, vectors = TABLES[record["domain"]]
        conn.execute(f"INSERT INTO {fts}(rowid,title,en,ar) VALUES(?,?,?,?)",
                     (rowid, *_fts_fields(record)))
        conn.execute(f"INSERT INTO {vectors}(rowid,workspace_profile,embedding) VALUES(?,?,?)",
                     (rowid, workspace, vector))


def _prepare(conn, records, workspace):
    changes = []
    state = Counter()
    seen = set()
    for record in records:
        digest = _digest(record)
        previous = _existing(conn, workspace, record["id"])
        if previous and previous[2] == digest:
            state["unchanged"] += 1
            seen.add(digest)
        elif digest in seen or _duplicate(conn, workspace, record):
            state["duplicate"] += 1
        else:
            seen.add(digest)
            needs_vector = (
                previous is None or record["domain"] != previous[1] or
                _passage(record) != _passage(json.loads(previous[3]))
            )
            changes.append((record, previous, needs_vector))
    return changes, state


def publish(conn, records, workspace, encode_passages, *, batch_size=64):
    """Run embedding outside the write lock and compare generations at commit."""
    vector_cache = {}
    for _ in range(3):
        conn.execute("BEGIN")
        try:
            generation = _generation(conn)
            changes, counts = _prepare(conn, records, workspace)
        finally:
            conn.rollback()
        pending = list(dict.fromkeys(
            _passage(record) for record, _, needed in changes
            if needed and _passage(record) not in vector_cache
        ))
        for start in range(0, len(pending), batch_size):
            batch = pending[start:start + batch_size]
            vectors = encode_passages(batch)
            if len(vectors) != len(batch) or any(len(vector) != 384 * 4 for vector in vectors):
                raise ValueError("invalid_embedding_batch")
            vector_cache.update(zip(batch, vectors, strict=True))
        conn.execute("BEGIN IMMEDIATE")
        try:
            if _generation(conn) != generation:
                conn.rollback()
                continue
            for record, previous, needs_vector in changes:
                vector = vector_cache[_passage(record)] if needs_vector else None
                _apply(conn, workspace, record, previous, vector)
                counts["updated" if previous else "inserted"] += 1
            if changes:
                _advance(conn, generation)
            conn.commit()
            counts["generation"] = generation + bool(changes)
            return counts
        except BaseException:
            conn.rollback()
            raise
    raise RuntimeError("concurrent_batch_retry")


def withdraw(conn, workspace, identifiers):
    conn.execute("BEGIN IMMEDIATE")
    try:
        generation = _generation(conn)
        removed = 0
        for identifier in dict.fromkeys(identifiers):
            previous = _existing(conn, workspace, identifier)
            if previous:
                rowid, domain = previous[:2]
                _remove_ids(conn, rowid, domain)
                conn.execute("DELETE FROM evidence WHERE rowid = ?", (rowid,))
                removed += 1
        if removed:
            _advance(conn, generation)
        conn.commit()
        return {"withdrawn": removed, "generation": generation + bool(removed)}
    except BaseException:
        conn.rollback()
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description="تغذية وفهرسة الأدلة على دفعات محلية")
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--input", type=Path, help="ملف JSONL خارجي")
    parser.add_argument("--raw-input", type=Path, help="مقاطع أولية JSONL للتقطير المحلي")
    parser.add_argument("--local-llm-port", type=int, help="منفذ نموذج محلي على 127.0.0.1")
    parser.add_argument("--evaluations", type=Path, help="تقييمات محلية مفهرسة بهاش الإدخال")
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--workspace-profile", default="")
    parser.add_argument("--check-only", action="store_true", help="تحقق من المدخلات دون فتح الفهرس أو إنشاء متجهات")
    parser.add_argument("--retract", action="append", default=[], metavar="EVIDENCE_ID")
    args = parser.parse_args(argv)
    if args.workspace_profile and not PROFILE.fullmatch(args.workspace_profile):
        parser.error("صيغة workspace_profile غير صالحة")
    if args.retract and (args.input or args.evaluations or args.raw_input or args.local_llm_port or args.check_only or
                         not all(ID_PATTERN.fullmatch(item) for item in args.retract)):
        parser.error("استخدم معرّفات أدلة صالحة في عملية سحب مستقلة")
    if args.evaluations and not args.input:
        parser.error("يتطلب التقييم المحلي ملف إدخال خارجي")
    if args.raw_input and (args.input or args.evaluations or not 1 <= (args.local_llm_port or 0) <= 65535):
        parser.error("يحتاج --raw-input إلى منفذ محلي في --local-llm-port دون ملف إدخال أو تقييم إضافي")
    if args.local_llm_port is not None and not args.raw_input:
        parser.error("يستخدم --local-llm-port مع --raw-input فقط")
    try:
        if args.retract:
            if not args.db.is_file():
                raise ValueError("database_missing")
            with closing(connect(args.db)) as conn:
                print(json.dumps(withdraw(conn, args.workspace_profile, args.retract), sort_keys=True))
            return 0
        evaluations = _load_evaluations(args.evaluations)
        records = {}
        rejected = Counter()
        source = args.raw_input or args.input or SEED
        distill = None
        if args.raw_input:
            from .local_llm import LocalDistiller
            distill = LocalDistiller(args.local_llm_port)
        for raw in _json_records(source):
            try:
                record = (distill(raw) if distill else
                          assess(raw, editorial=args.input is None,
                                 evaluator=_evaluate_record(evaluations, raw)))
            except GateRejected as exc:
                reason = str(exc)
                if distill is not None and reason in {"local_evaluator_unavailable", "invalid_local_distillation"}:
                    print(json.dumps({"error": "raw_ingest_incomplete", "reason": reason,
                                      "validated_before_error": len(records), "published": 0,
                                      "rejected": rejected}, sort_keys=True), file=sys.stderr)
                    return 1
                rejected[reason] += 1
                continue
            if record["id"] in records and records[record["id"]] != record:
                raise ValueError("conflicting_batch_ids")
            records[record["id"]] = record
        if args.check_only:
            print(json.dumps({"mode": "check_only", "validated": len(records),
                              "published": 0, "rejected": rejected}, sort_keys=True))
            return 0 if records else 2
        if not records:
            print(json.dumps({"published": 0, "rejected": rejected}, sort_keys=True))
            return 2

        encoder = None

        def encode(batch):
            nonlocal encoder
            if encoder is None:
                from .model import Encoder

                encoder = Encoder(args.model_dir)
            return encoder.encode_passages(batch)

        args.db.parent.mkdir(parents=True, exist_ok=True)
        with closing(connect(args.db)) as conn:
            init_db(conn)
            check_model_version(conn, init=True)
            result = publish(conn, list(records.values()), args.workspace_profile, encode)
        print(json.dumps({**result, "rejected": rejected}, sort_keys=True))
        return 0
    except (OSError, sqlite3.Error, RuntimeError, ValueError) as exc:
        safe_errors = {"batch_limit", "database_missing", "invalid_evaluation_file",
                       "evaluation_file_limit", "conflicting_batch_ids", "invalid_embedding_batch",
                       "concurrent_batch_retry"}
        reason = str(exc)
        if reason not in safe_errors and not re.fullmatch(r"(?:line_limit|invalid_jsonl):\d+", reason):
            reason = type(exc).__name__
        print(json.dumps({"error": reason}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
