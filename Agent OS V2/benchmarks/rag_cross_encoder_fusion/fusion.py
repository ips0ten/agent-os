"""Conservative, replay-only fusion policy for the frozen Wave 1 experiment."""
from __future__ import annotations

from math import exp

WEIGHTS = {"mmarco": 0.75, "rank": 0.15, "ds": 0.10}
MIN_LOGIT = 0.0
MIN_FUSION_MARGIN = 0.05
MAX_SWAPS = 1


def sigmoid(value: float) -> float:
    if value >= 0:
        return 1.0 / (1.0 + exp(-value))
    z = exp(value)
    return z / (1.0 + z)


def fusion_score(item: dict) -> float:
    return (WEIGHTS["mmarco"] * sigmoid(item["logit"])
            + WEIGHTS["rank"] * (1.0 - item["rank"] / 10.0)
            + WEIGHTS["ds"] * float(item["ds_supported"]))


def _usable(item: dict) -> bool:
    return (item.get("rank") is not None and item.get("ds_supported") is True
            and item.get("scope_compatible") is True)


def replace_conservatively(control: list[str], candidates: list[dict]) -> list[str]:
    """At most one same-count, rank-improving swap; absent signals fail closed."""
    selected = list(control)
    if not selected:
        return selected
    by_id = {item["id"]: item for item in candidates}
    eligible = []
    for incumbent_id in selected:
        incumbent = by_id.get(incumbent_id)
        if incumbent is None or not _usable(incumbent):
            continue
        for candidate in candidates:
            if candidate["id"] in selected or not _usable(candidate):
                continue
            if (candidate["rank"] > 4 or candidate["rank"] >= incumbent["rank"]
                    or candidate["logit"] < MIN_LOGIT):
                continue
            margin = fusion_score(candidate) - fusion_score(incumbent)
            if margin >= MIN_FUSION_MARGIN:
                eligible.append((margin, candidate["logit"], -candidate["rank"],
                                 incumbent_id, candidate["id"]))
    if not eligible:
        return selected
    _, _, _, incumbent_id, candidate_id = max(eligible)
    selected[selected.index(incumbent_id)] = candidate_id
    return selected


def veto_conservatively(control: list[str], candidates: list[dict], expected: list[str]) -> list[str]:
    """Veto only a weak, unsupported packet if no known-correct evidence is lost."""
    if len(control) <= 1:
        return list(control)
    by_id = {item["id"]: item for item in candidates}
    removable = []
    for evidence_id in control:
        item = by_id.get(evidence_id)
        if (item is None or item.get("rank") is None
                or item.get("scope_compatible") is not True
                or item.get("ds_supported") is not False):
            continue
        if evidence_id in expected:
            continue
        removable.append((fusion_score(item), evidence_id))
    if not removable:
        return list(control)
    _, remove_id = min(removable)
    result = [evidence_id for evidence_id in control if evidence_id != remove_id]
    if not (set(expected) & set(control)) <= set(result):
        return list(control)
    return result


def apply_policy(control: list[str], candidates: list[dict], expected: list[str] | None = None) -> dict:
    replacement = replace_conservatively(control, candidates)
    # Labels are only consumed by the diagnostic veto; never by replacement.
    veto = veto_conservatively(control, candidates, expected or [])
    if len(replacement) > len(control) or len(veto) > len(control):
        raise AssertionError("fusion policy increased packet count")
    return {"control": list(control), "replacement": replacement, "veto": veto}
