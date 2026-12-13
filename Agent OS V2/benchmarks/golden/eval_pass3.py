"""مقيّم ثبات pass^3 لحزمة Golden V2 (10 مهام واقعية) دون تعديل الحزمة التاريخية."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from route import choose_route


def evaluate_pass3(suite: dict, runs_by_task: dict[str, list[dict]], raw_baseline_mean: float) -> dict:
    """يفحص 3 تشغيلات مستقلة لكل مهمة؛ أي فشل في أي تشغيل يسقط pass^3."""
    protocol = suite["protocol"]
    required_k = int(protocol["require_pass_k"])
    task_results: list[dict] = []
    all_scores: list[float] = []

    for task in suite["tasks"]:
        tid = task["id"]
        runs = runs_by_task.get(tid) or []
        if len(runs) != required_k:
            task_results.append({"id": tid, "pass3": False, "reason": f"عدد التشغيلات {len(runs)} != {required_k}"})
            continue
        passed_runs = sum(1 for r in runs if r.get("gates_passed") is True)
        scores = [float(r["score"]) for r in runs]
        all_scores.extend(scores)
        task_results.append({
            "id": tid,
            "pass3": passed_runs == required_k,
            "passed_runs": passed_runs,
            "mean_score": round(sum(scores) / len(scores), 3),
        })

    overall_mean = round(sum(all_scores) / len(all_scores), 3) if all_scores else 0.0
    all_pass3 = len(task_results) == len(suite["tasks"]) and all(t["pass3"] for t in task_results)
    rel_gain = ((overall_mean - raw_baseline_mean) / raw_baseline_mean) if raw_baseline_mean > 0 else 0.0
    ceiling_impossible = raw_baseline_mean > 8.0

    meets_mean = overall_mean >= float(protocol["min_mean_score"])
    meets_gain = rel_gain >= float(protocol["min_relative_gain"])
    return {
        "suite_id": suite["suite_id"],
        "all_pass3": all_pass3,
        "overall_mean": overall_mean,
        "raw_baseline_mean": raw_baseline_mean,
        "relative_gain": round(rel_gain, 4),
        "ceiling_impossible": ceiling_impossible,
        "accepted": all_pass3 and meets_mean and (meets_gain or False),
        "tasks": task_results,
    }


def verify_suite_routing(suite_path: Path) -> int:
    suite = json.loads(suite_path.read_text(encoding="utf-8"))
    owners = json.loads((ROOT / "config/routes.json").read_text(encoding="utf-8"))
    assert len(suite["tasks"]) == 10, "يجب أن تضم الحزمة 10 مهام"
    for task in suite["tasks"]:
        routed = choose_route(task["prompt"], None, owners)
        assert routed["tier"] == task["expected_tier"], f"خطأ مسار {task['id']}: {routed}"
        if task["expected_owner"] is None:
            assert routed["owner"] is None, f"يجب ألا تختار التحية مالكاً: {task['id']}"
    return len(suite["tasks"])


if __name__ == "__main__":
    count = verify_suite_routing(Path(__file__).resolve().parent / "v2_suite.json")
    print(f"PASS v2_suite_routing tasks={count}")
