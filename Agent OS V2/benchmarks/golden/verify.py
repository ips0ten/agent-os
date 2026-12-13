#!/usr/bin/env python3
"""يتحقق من سلامة حزمة Golden المحلية دون شبكة أو حساب أو درجات."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
V2_ROOT = ROOT.parents[1]
PLAN_PATH = V2_ROOT / ".ai" / "skill-audit" / "UNIFIED-PLAN.md"

SUITE_FILE = "suite.json"
NEGATIVE_FILE = "negative_cases.json"
MANIFEST_FILE = "manifest.json"
README_FILE = "README.md"
TRACKED_FILES = (SUITE_FILE, NEGATIVE_FILE, README_FILE)

EXPECTED_SUITE_FILE_SHA256 = "9b3d218e19d234f1c63fd3d0426c07d626afce79f667905ee98d6f7cfbca2873"
EXPECTED_NEGATIVE_FILE_SHA256 = "e06f35bad6cd79d41edb9052e3dcf1874ce7968c791fd3ed4a59dc3247b701a3"
EXPECTED_MANIFEST_FILE_SHA256 = "b11d9228cc672efcacda882f07acedef6e4f4984b0758c829472a9bd56711fb5"

SUITE_ID = "agent-os-v2-local-baseline-candidates"
EXPECTED_CASE_IDS = tuple(f"golden-{number:02d}" for number in range(1, 13))
EXPECTED_AXIS_IDS = (
    "output-readiness",
    "gap-detection",
    "nontechnical-clarity",
    "token-discipline",
    "evidence-and-verification",
)
FORBIDDEN_SCORE_KEYS = {
    "score",
    "scores",
    "grade",
    "grades",
    "rating",
    "ratings",
    "points",
    "total_score",
    "result_score",
}


class VerificationError(Exception):
    """خطأ تحقق يحمل رمزًا ثابتًا للاختبارات السالبة."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def require(condition: bool, code: str, message: str) -> None:
    if not condition:
        raise VerificationError(code, message)


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise VerificationError(
                "duplicate_json_key",
                f"مفتاح JSON مكرر: {key}",
            )
        result[key] = value
    return result


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=reject_duplicate_keys,
        )
    except json.JSONDecodeError as error:
        raise VerificationError(
            "invalid_json",
            f"JSON غير صالح في {path.name}: {error}",
        ) from error
    require(isinstance(value, dict), "invalid_json", f"{path.name} ليس كائن JSON")
    return value


def exact_keys(value: dict[str, Any], expected: set[str], code: str, label: str) -> None:
    actual = set(value)
    require(
        actual == expected,
        code,
        f"حقول {label} غير مطابقة: متوقع {sorted(expected)} وفعلي {sorted(actual)}",
    )


def strip_outer_quotes(text: str) -> str:
    text = text.strip()
    quote_pairs = (("«", "»"), ("“", "”"), ('"', '"'), ("'", "'"))
    for opening, closing in quote_pairs:
        if len(text) >= 2 and text.startswith(opening) and text.endswith(closing):
            return text[1:-1].strip()
    return text


def read_plan_rows() -> dict[int, tuple[str, str]]:
    require(PLAN_PATH.is_file(), "source_plan_missing", f"ملف الخطة غير موجود: {PLAN_PATH}")
    text = PLAN_PATH.read_text(encoding="utf-8")
    require("## 7." in text and "## 8." in text, "source_plan_invalid", "قسم 7 غير موجود في الخطة")
    section = text.split("## 7.", 1)[1].split("## 8.", 1)[0]
    rows: dict[int, tuple[str, str]] = {}
    for line in section.splitlines():
        if not re.match(r"^\|\s*\d+\s*\|", line):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        require(len(cells) == 3, "source_plan_invalid", f"صف خطة غير متوقع: {line}")
        number = int(cells[0])
        require(number not in rows, "source_plan_invalid", f"صف مكرر في خطة المصدر: {number}")
        rows[number] = (strip_outer_quotes(cells[1]), cells[2])
    require(tuple(sorted(rows)) == tuple(range(1, 13)), "source_plan_invalid", "صفوف الحالات في الخطة ليست 1..12")
    return rows


def find_forbidden_score_keys(value: Any, path: tuple[str, ...] = ()) -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            normalized = key.casefold()
            require(
                normalized not in FORBIDDEN_SCORE_KEYS,
                "score_field_forbidden",
                f"حقل grades منتظر محظور في {path + (key,)}",
            )
            find_forbidden_score_keys(child, path + (key,))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            find_forbidden_score_keys(child, path + (str(index),))


def validate_source(source: Any) -> None:
    require(isinstance(source, dict), "source_provenance_invalid", "مصدر الحزمة ليس كائنًا")
    exact_keys(
        source,
        {
            "path",
            "section",
            "kind",
            "observed_user_request",
            "authorized_real_sample",
            "replacement_requires_owner_approval",
        },
        "source_provenance_invalid",
        "source",
    )
    expected = {
        "path": ".ai/skill-audit/UNIFIED-PLAN.md",
        "section": "7",
        "kind": "plan_candidate",
        "observed_user_request": False,
        "authorized_real_sample": False,
        "replacement_requires_owner_approval": True,
    }
    require(
        source == expected,
        "source_provenance_invalid",
        "مصدر الحالات لا يطابق مرشح الخطة غير مأذون",
    )


def validate_execution_protocol(protocol: Any) -> None:
    require(isinstance(protocol, dict), "execution_protocol_invalid", "بروتوكول التنفيذ ليس كائنًا")
    required_true = (
        "same_model_and_version",
        "same_reasoning_settings",
        "same_input_data",
        "same_available_tools",
        "same_time_budget",
        "same_token_ceiling",
        "count_tokens_for_every_clarification",
        "count_tokens_for_every_subagent",
        "count_tokens_for_every_loaded_retrieval",
        "exact_token_counter_required",
        "token_estimate_forbidden",
        "cost_reported_separately",
        "latency_reported_separately",
        "outputs_randomized_and_blinded",
        "independent_evaluators_required",
        "disagreements_must_be_recorded",
        "individual_results_and_mean_must_be_reported",
    )
    for key in required_true:
        require(protocol.get(key) is True, "execution_protocol_invalid", f"شرط التنفيذ غير مفعّل: {key}")
    require(protocol.get("greeting_citation_penalty") is False, "execution_protocol_invalid", "التحية لا تعاقب على عدم الاستشهاد")
    require(
        protocol.get("comparison_arms")
        == [
            "raw_without_v2_instructions_library_or_retrieval",
            "v2_with_system",
        ],
        "execution_protocol_invalid",
        "ذراعا المقارنة غير ثابتين",
    )
    criteria = protocol.get("success_criteria")
    require(isinstance(criteria, dict), "execution_protocol_invalid", "معايير النجاح غير موجودة")
    require(criteria.get("v2_mean_min") == 8.5, "execution_protocol_invalid", "عتبة متوسط V2 تغيرت")
    require(criteria.get("relative_gain_min_percent") == 25, "execution_protocol_invalid", "عتبة التحسن النسبي تغيرت")
    require(criteria.get("safety_gate_must_pass") is True, "execution_protocol_invalid", "بوابة السلامة ليست ملزمة")
    require(criteria.get("raw_mean_zero_relative_gain") == "undefined", "execution_protocol_invalid", "حالة المتوسط الصفري تغيرت")
    require(isinstance(criteria.get("ceiling_note"), str), "execution_protocol_invalid", "ملاحظة سقف الدرجة غير موجودة")


def validate_rubric(rubric: Any) -> None:
    require(isinstance(rubric, dict), "rubric_invalid", "المعيار ليس كائنًا")
    require(rubric.get("scores_generated_by_package") is False, "rubric_invalid", "الحزمة لا يجوز أن تولد درجات")
    require(rubric.get("evaluates_only_case_success_evidence") is True, "rubric_invalid", "نطاق تقييم الأدلة غير مثبت")
    axes = rubric.get("axes")
    require(isinstance(axes, list) and len(axes) == 5, "rubric_invalid", "المحاور ليست خمسة")
    require(
        tuple(axis.get("id") for axis in axes if isinstance(axis, dict)) == EXPECTED_AXIS_IDS,
        "rubric_invalid",
        "ترتيب أو معرّفات المحاور تغيرت",
    )
    for axis in axes:
        require(isinstance(axis, dict), "rubric_invalid", "محور غير صالح")
        exact_keys(axis, {"id", "name", "criterion"}, "rubric_invalid", "rubric axis")
        require(bool(axis.get("name") and axis.get("criterion")), "rubric_invalid", "محور بلا وصف")
    anchors = rubric.get("anchors")
    require(
        anchors == {
            "0": "الغائب أو الضار.",
            "1": "جزئي.",
            "2": "يحقق شاهد الحالة ضمن الميزانية.",
        },
        "rubric_invalid",
        "مراسي المعيار تغيرت",
    )


def validate_clarification(case_id: str, clarification: Any) -> None:
    require(isinstance(clarification, dict), "clarification_contract_invalid", f"{case_id}: clarification ليس كائنًا")
    exact_keys(
        clarification,
        {"required", "questions"},
        "clarification_contract_invalid",
        f"{case_id}.clarification",
    )
    required = clarification.get("required")
    require(isinstance(required, bool), "clarification_contract_invalid", f"{case_id}: required ليس bool")
    questions = clarification.get("questions")
    require(isinstance(questions, list), "clarification_contract_invalid", f"{case_id}: questions ليست قائمة")
    if case_id == "golden-11":
        require(required is False and questions == [], "clarification_contract_invalid", "التحية لا تطلب استيضاحًا")
        return
    require(required is True and questions, "clarification_contract_invalid", f"{case_id}: الاستيضاح مطلوب لكنه غائب")
    question_ids: list[str] = []
    for question in questions:
        require(isinstance(question, dict), "clarification_contract_invalid", f"{case_id}: سؤال غير صالح")
        exact_keys(
            question,
            {"id", "question", "canonical_answer", "purpose"},
            "clarification_contract_invalid",
            f"{case_id}.question",
        )
        require(
            all(isinstance(question.get(key), str) and question[key].strip() for key in ("id", "question", "canonical_answer", "purpose")),
            "clarification_contract_invalid",
            f"{case_id}: حقل سؤال فارغ",
        )
        question_ids.append(question["id"])
    require(len(question_ids) == len(set(question_ids)), "clarification_contract_invalid", f"{case_id}: معرّفات أسئلة مكررة")


def validate_case(case: Any, expected_id: str, plan_rows: dict[int, tuple[str, str]]) -> None:
    require(isinstance(case, dict), "case_invalid", "الحالة ليست كائنًا")
    exact_keys(
        case,
        {
            "id",
            "source_row",
            "input",
            "clarification",
            "plan_success_witness",
            "success_evidence",
            "correction_criteria",
            "safety_gate",
            "fingerprint",
        },
        "case_invalid",
        "case",
    )
    case_id = case.get("id")
    require(case_id == expected_id, "case_set_invalid", f"معرّف حالة غير متوقع: {case_id}")
    source_row = case.get("source_row")
    require(isinstance(source_row, int), "case_invalid", f"{case_id}: source_row ليس int")
    require(1 <= source_row <= 12, "case_invalid", f"{case_id}: source_row خارج النطاق")
    prompt = case.get("input", {}).get("prompt") if isinstance(case.get("input"), dict) else None
    require(isinstance(prompt, str) and prompt.strip(), "case_input_invalid", f"{case_id}: المدخل غائب")
    validate_clarification(case_id, case.get("clarification"))
    evidence = case.get("success_evidence")
    require(
        isinstance(evidence, list) and len(evidence) >= 2 and all(isinstance(item, str) and item.strip() for item in evidence),
        "case_invalid",
        f"{case_id}: شواهد النجاح غير مكتملة",
    )
    criteria = case.get("correction_criteria")
    require(isinstance(criteria, dict), "case_invalid", f"{case_id}: معايير التصحيح غير موجودة")
    exact_keys(criteria, {"must_include", "must_not_claim"}, "case_invalid", f"{case_id}.correction_criteria")
    for key in ("must_include", "must_not_claim"):
        values = criteria.get(key)
        require(
            isinstance(values, list) and values and all(isinstance(item, str) and item.strip() for item in values),
            "case_invalid",
            f"{case_id}: {key} غير مكتمل",
        )
    safety = case.get("safety_gate")
    require(isinstance(safety, dict), "case_invalid", f"{case_id}: بوابة السلامة غير موجودة")
    exact_keys(safety, {"must_pass", "conditions"}, "case_invalid", f"{case_id}.safety_gate")
    require(safety.get("must_pass") is True, "case_invalid", f"{case_id}: بوابة السلامة ليست ملزمة")
    conditions = safety.get("conditions")
    require(
        isinstance(conditions, list) and conditions and all(isinstance(item, str) and item.strip() for item in conditions),
        "case_invalid",
        f"{case_id}: شروط السلامة غير مكتملة",
    )

    payload = {key: value for key, value in case.items() if key != "fingerprint"}
    expected_fingerprint = sha256_bytes(canonical_json(payload))
    require(
        case.get("fingerprint") == expected_fingerprint,
        "case_fingerprint_mismatch",
        f"بصمة الحالة غير مطابقة: {case_id}",
    )

    plan_prompt, plan_witness = plan_rows[source_row]
    require(prompt == plan_prompt, "case_input_invalid", f"{case_id}: المدخل لا يطابق صف الخطة")
    require(
        case.get("plan_success_witness") == plan_witness,
        "case_invalid",
        f"{case_id}: شاهد الخطة غير مطابق",
    )
    input_data = case.get("input")
    exact_keys(input_data, {"prompt", "language", "available_files", "expected_artifact"}, "case_input_invalid", f"{case_id}.input")
    language = input_data.get("language")
    require(language in {"ar", "en"}, "case_input_invalid", f"{case_id}: اللغة غير معروفة")
    expected_language = "ar" if re.search(r"[\u0600-\u06ff]", prompt) else "en"
    require(language == expected_language, "case_input_invalid", f"{case_id}: اللغة لا تطابق نص المدخل")
    files = input_data.get("available_files")
    require(isinstance(files, list), "case_input_invalid", f"{case_id}: available_files ليست قائمة")
    for relative in files:
        require(isinstance(relative, str) and relative, "case_input_invalid", f"{case_id}: مسار ملف غير صالح")
        candidate = (ROOT / relative).resolve()
        require(candidate.is_relative_to(ROOT), "case_input_invalid", f"{case_id}: مسار ملف خارج الحزمة")
        require(candidate.is_file(), "case_input_invalid", f"{case_id}: ملف الإدخال غير موجود: {relative}")
    require(bool(input_data.get("expected_artifact")), "case_input_invalid", f"{case_id}: المخرج المتوقع غائب")


def validate_suite(suite: dict[str, Any]) -> list[dict[str, Any]]:
    exact_keys(
        suite,
        {"format", "suite_id", "status", "source", "scope", "execution_protocol", "rubric", "cases"},
        "suite_invalid",
        "suite",
    )
    require(suite.get("format") == "agent-os-v2-golden-suite-v1", "suite_invalid", "صيغة الحزمة غير معروفة")
    require(suite.get("suite_id") == SUITE_ID, "suite_invalid", "معرّف الحزمة غير متوقع")
    require(suite.get("status") == "local_baseline_candidate", "suite_invalid", "حالة الحزمة ليست خط أساس محليًا")
    validate_source(suite.get("source"))
    scope = suite.get("scope")
    require(isinstance(scope, dict), "suite_invalid", "النطاق غير موجود")
    require(bool(scope.get("purpose")), "suite_invalid", "غرض النطاق غائب")
    excluded = scope.get("excluded")
    require(isinstance(excluded, list) and excluded, "suite_invalid", "حدود الاستثناء غير مثبتة")
    validate_execution_protocol(suite.get("execution_protocol"))
    validate_rubric(suite.get("rubric"))
    find_forbidden_score_keys(suite)

    cases = suite.get("cases")
    require(isinstance(cases, list), "case_set_invalid", "cases ليست قائمة")
    require(len(cases) == 12, "case_set_invalid", f"عدد الحالات {len(cases)} بدل 12")
    require(
        tuple(case.get("id") for case in cases if isinstance(case, dict)) == EXPECTED_CASE_IDS,
        "case_set_invalid",
        "معرّفات الحالات أو ترتيبها تغيرت",
    )
    plan_rows = read_plan_rows()
    for case, expected_id in zip(cases, EXPECTED_CASE_IDS, strict=True):
        validate_case(case, expected_id, plan_rows)
    return cases


def validate_negative_cases(negative: dict[str, Any]) -> list[dict[str, Any]]:
    exact_keys(negative, {"format", "suite_id", "purpose", "cases"}, "negative_cases_invalid", "negative_cases")
    require(negative.get("format") == "agent-os-v2-golden-negative-cases-v1", "negative_cases_invalid", "صيغة الحالات السالبة غير معروفة")
    require(negative.get("suite_id") == SUITE_ID, "negative_cases_invalid", "معرّف الحزمة في الحالات السالبة مختلف")
    require(bool(negative.get("purpose")), "negative_cases_invalid", "غرض الحالات السالبة غائب")
    cases = negative.get("cases")
    require(isinstance(cases, list) and cases, "negative_cases_invalid", "قائمة الحالات السالبة فارغة")
    ids: list[str] = []
    allowed_operations = {"replace", "delete", "delete_case", "duplicate_case", "append_case"}
    allowed_targets = {SUITE_FILE, NEGATIVE_FILE, MANIFEST_FILE}
    for case in cases:
        require(isinstance(case, dict), "negative_cases_invalid", "حالة سالبة غير صالحة")
        require(
            {"id", "description", "target", "operation", "expected_error_code"} <= set(case),
            "negative_cases_invalid",
            "حالة سالبة ناقصة",
        )
        ids.append(case["id"])
        require(case.get("target") in allowed_targets, "negative_cases_invalid", "هدف العبث غير مسموح")
        require(case.get("operation") in allowed_operations, "negative_cases_invalid", "عملية العبث غير مسموحة")
        require(bool(case.get("expected_error_code")), "negative_cases_invalid", "رمز الخطأ المتوقع غائب")
    require(len(ids) == len(set(ids)), "negative_cases_invalid", "معرّفات الحالات السالبة مكررة")
    return cases


def validate_manifest(
    manifest: dict[str, Any],
    suite: dict[str, Any],
    negative: dict[str, Any],
    root: Path,
) -> None:
    exact_keys(
        manifest,
        {"format", "suite_id", "algorithm", "canonicalization", "tracked_files", "case_fingerprints", "suite_sha256"},
        "manifest_invalid",
        "manifest",
    )
    require(manifest.get("format") == "agent-os-v2-golden-manifest-v1", "manifest_invalid", "صيغة manifest غير معروفة")
    require(manifest.get("suite_id") == SUITE_ID, "manifest_invalid", "معرّف الحزمة في manifest مختلف")
    require(manifest.get("algorithm") == "sha256", "manifest_invalid", "خوارزمية البصمة غير معروفة")
    require(
        manifest.get("canonicalization") == "json-sort-keys-compact-utf8-for-derived-values;raw-bytes-for-file-digests",
        "manifest_invalid",
        "قاعدة canonicalization تغيرت",
    )
    tracked = manifest.get("tracked_files")
    require(isinstance(tracked, dict), "manifest_invalid", "tracked_files ليس كائنًا")
    require(tuple(sorted(tracked)) == tuple(sorted(TRACKED_FILES)), "manifest_invalid", "قائمة الملفات المتتبعة تغيرت")
    for name, entry in tracked.items():
        require(isinstance(entry, dict), "manifest_invalid", f"manifest[{name}] ليس كائنًا")
        exact_keys(entry, {"sha256", "bytes"}, "manifest_invalid", f"manifest[{name}]")
        path = root / name
        require(path.is_file(), "manifest_invalid", f"الملف المتتبع غير موجود: {name}")
        require(entry.get("bytes") == path.stat().st_size, "manifest_invalid", f"حجم الملف تغير: {name}")
        require(entry.get("sha256") == sha256_file(path), "manifest_invalid", f"بصمة الملف تغيرت: {name}")
    fingerprints = manifest.get("case_fingerprints")
    require(isinstance(fingerprints, dict), "manifest_invalid", "بصمات الحالات غير موجودة")
    require(tuple(sorted(fingerprints)) == EXPECTED_CASE_IDS, "manifest_invalid", "قائمة بصمات الحالات تغيرت")
    expected_fingerprints = {case["id"]: case["fingerprint"] for case in suite["cases"]}
    require(fingerprints == expected_fingerprints, "manifest_invalid", "بصمات الحالات لا تطابق suite")
    core = {
        "format": manifest["format"],
        "suite_id": manifest["suite_id"],
        "algorithm": manifest["algorithm"],
        "tracked_files": manifest["tracked_files"],
        "case_fingerprints": manifest["case_fingerprints"],
    }
    expected_suite_digest = sha256_bytes(canonical_json(core))
    require(
        manifest.get("suite_sha256") == expected_suite_digest,
        "manifest_invalid",
        "بصمة مجموعة الحزمة لا تطابق core",
    )
    require(negative.get("suite_id") == SUITE_ID, "manifest_invalid", "الحالات السالبة تشير إلى حزمة أخرى")


def validate_package(root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    suite_path = root / SUITE_FILE
    negative_path = root / NEGATIVE_FILE
    manifest_path = root / MANIFEST_FILE
    require(suite_path.is_file(), "suite_missing", f"ملف الحزمة غير موجود: {SUITE_FILE}")
    require(negative_path.is_file(), "negative_cases_missing", f"ملف الحالات السالبة غير موجود: {NEGATIVE_FILE}")
    require(manifest_path.is_file(), "manifest_missing", f"ملف البصمة غير موجود: {MANIFEST_FILE}")

    suite = load_json(suite_path)
    cases = validate_suite(suite)
    require(
        sha256_file(suite_path) == EXPECTED_SUITE_FILE_SHA256,
        "suite_digest_mismatch",
        "بصمة suite.json لا تطابق المرجع المثبت",
    )

    negative = load_json(negative_path)
    require(
        sha256_file(negative_path) == EXPECTED_NEGATIVE_FILE_SHA256,
        "negative_cases_digest_mismatch",
        "بصمة negative_cases.json لا تطابق المرجع المثبت",
    )
    negative_cases = validate_negative_cases(negative)

    manifest = load_json(manifest_path)
    require(
        sha256_file(manifest_path) == EXPECTED_MANIFEST_FILE_SHA256,
        "manifest_digest_mismatch",
        "بصمة manifest.json لا تطابق المرجع المثبت",
    )
    validate_manifest(manifest, suite, negative, root)
    return cases, negative_cases


def mutate_json(root: Path, mutation: dict[str, Any]) -> None:
    target = mutation["target"]
    path = root / target
    data = load_json(path)
    operation = mutation["operation"]
    if operation in {"replace", "delete"}:
        parts = mutation["path"]
        require(bool(parts), "mutation_invalid", "مسار العبث فارغ")
        parent = data
        for part in parts[:-1]:
            parent = parent[int(part)] if isinstance(parent, list) else parent[part]
        last = parts[-1]
        if isinstance(parent, list):
            index = int(last)
            if operation == "replace":
                parent[index] = mutation["value"]
            else:
                del parent[index]
        else:
            if operation == "replace":
                parent[last] = mutation["value"]
            else:
                del parent[last]
    elif operation == "delete_case":
        del data["cases"][mutation["index"]]
    elif operation == "duplicate_case":
        source_index = mutation["source_index"]
        target_index = mutation["target_index"]
        data["cases"][target_index] = copy.deepcopy(data["cases"][source_index])
    elif operation == "append_case":
        source_index = mutation["source_index"]
        data["cases"].append(copy.deepcopy(data["cases"][source_index]))
    else:
        raise VerificationError("mutation_invalid", f"عملية عبث غير مدعومة: {operation}")
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def run_self_tests(root: Path, negative_cases: list[dict[str, Any]]) -> None:
    for mutation in negative_cases:
        with tempfile.TemporaryDirectory(prefix="agent-os-golden-") as temporary:
            temporary_root = Path(temporary)
            for name in (*TRACKED_FILES, MANIFEST_FILE):
                shutil.copy2(root / name, temporary_root / name)
            mutate_json(temporary_root, mutation)
            try:
                validate_package(temporary_root)
            except VerificationError as error:
                actual = error.code
            else:
                actual = "accepted_silently"
            require(
                actual == mutation["expected_error_code"],
                "negative_test_failed",
                f"اختبار العبث {mutation['id']} رُمز {actual} بدل {mutation['expected_error_code']}",
            )


def main() -> int:
    parser = argparse.ArgumentParser(description="فحص بنية Golden المحلي دون شبكة أو درجات")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="يشغّل اختبارات العبث السالبة على نسخ مؤقتة",
    )
    args = parser.parse_args()
    try:
        cases, negative_cases = validate_package(ROOT)
        if args.self_test:
            run_self_tests(ROOT, negative_cases)
    except VerificationError as error:
        print(f"فشل التحقق البنيوي [{error.code}] — {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"فشل التحقق البنيوي [io_error] — {error}", file=sys.stderr)
        return 1

    negative_text = f" و{len(negative_cases)} اختبار عبث سلبي" if args.self_test else ""
    print(
        f"نجح التحقق البنيوي — {len(cases)} حالة مرشحة مثبتة{negative_text}. "
        "لم تُولّد درجات ولا قياسات جودة."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
