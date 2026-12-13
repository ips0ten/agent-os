"""استخراج مخالفات الاستشهاد عبر مسار query_result الفعلي، دون تعديل الفهرس."""

import argparse
import json
from collections import Counter
from pathlib import Path

from .benchmark import DATA, query_result, read_jsonl, validate_questions
from .retrieval import Retriever


def diagnose(results, source_by_id):
    failures = []
    totals = Counter()
    for question, output, _ranked, _elapsed in results:
        expected = set(question["expected_ids"])
        for rank, packet in enumerate(output.get("packets", []), 1):
            evidence_id = packet["evidence_id"]
            source = source_by_id.get(evidence_id)
            citation = packet.get("citation", {})
            import hashlib
            provenance_match = bool(source and all(
                citation.get(key) == source[key] for key in ("uri", "locator", "revision")
            ) and citation.get("span_hash") == hashlib.sha256(
                source["evidence"].strip().encode()
            ).hexdigest())
            totals["packets"] += 1
            matched = provenance_match and evidence_id in expected
            totals["matching"] += matched
            if not matched:
                failures.append({
                    "question": question["query"],
                    "question_id": question["id"],
                    "language": question["language"],
                    "rank": rank,
                    "returned": evidence_id,
                    "expected": sorted(expected),
                    "provenance_match": provenance_match,
                })
    return failures, totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--workspace-profile")
    parser.add_argument("--seed", type=Path, default=DATA / "seed.jsonl")
    parser.add_argument("--questions", type=Path, default=DATA / "questions.jsonl")
    parser.add_argument("--output", type=Path, default=Path(".ai/rag-audit/CITATION-MISMATCHES.json"))
    args = parser.parse_args()
    seed, questions = read_jsonl(args.seed), read_jsonl(args.questions)
    sources = {record["id"]: record for record in seed}
    validate_questions(questions, sources)
    retriever = Retriever(args.db, args.model_dir, args.workspace_profile)
    try:
        results = [query_result(retriever, question) for question in questions]
    finally:
        retriever.close()
    failures, totals = diagnose(results, sources)
    independently_counted = sum(len(row[1].get("packets", [])) for row in results)
    if totals["packets"] != independently_counted:
        raise AssertionError("اختلاف في مجموع الحزم")
    report = {
        "method": "expert_graph.benchmark.query_result -> Retriever.search; read-only SQLite",
        "questions": len(questions),
        "packets": totals["packets"],
        "matching": totals["matching"],
        "mismatches": len(failures),
        "independent_packet_total": independently_counted,
        "mismatch_details": failures,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "mismatch_details"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
