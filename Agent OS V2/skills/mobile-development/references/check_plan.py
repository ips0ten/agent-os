#!/usr/bin/env python3
"""Validate a local mobile release-plan fixture.

Rejects: features without an offline policy or with a silent-overwrite
conflict policy, store upload flags, artifacts marked as uploaded, and
device-matrix rows missing RTL/LTR checks.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
REQUIRED_FEATURE_KEYS = {"name", "offline_policy", "conflict_policy"}
REQUIRED_DEVICE_KEYS = {"platform", "os", "build", "device", "rtl_ar", "ltr_en", "background_return"}
SILENT_CONFLICT = {"server_wins_silently", "local_wins_silently", "overwrite"}


def check(document):
    if not isinstance(document, dict):
        raise ValueError("plan must be an object")
    features = document.get("features")
    if not isinstance(features, list) or not features:
        raise ValueError("features missing")
    for feature in features:
        if set(feature) < REQUIRED_FEATURE_KEYS:
            raise ValueError(f"feature missing keys: {sorted(REQUIRED_FEATURE_KEYS - set(feature))}")
        if not feature["offline_policy"].strip():
            raise ValueError(f"feature {feature['name']} has an empty offline_policy")
        if feature["conflict_policy"] in SILENT_CONFLICT or "silently" in feature["conflict_policy"]:
            raise ValueError(f"feature {feature['name']} allows silent overwrite on conflict")
    matrix = document.get("device_matrix")
    if not isinstance(matrix, list) or not matrix:
        raise ValueError("device_matrix missing")
    for row in matrix:
        if set(row) < REQUIRED_DEVICE_KEYS:
            raise ValueError(f"device row missing keys: {sorted(REQUIRED_DEVICE_KEYS - set(row))}")
        if row["rtl_ar"] != "pass" or row["ltr_en"] != "pass":
            raise ValueError(f"device {row['device']} lacks a passing RTL/LTR check")
    if document.get("store_upload") is not False:
        raise ValueError("store_upload must be false in a local plan")
    artifacts = document.get("artifacts")
    if not isinstance(artifacts, dict) or not artifacts:
        raise ValueError("artifacts missing")
    for name, artifact in artifacts.items():
        if artifact.get("uploaded"):
            raise ValueError(f"artifact {name} is marked as uploaded; local plans never upload")
    return document["plan_id"]


def main():
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "release_plan.json"
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        plan_id = check(document)
        print(f"PASS plan={plan_id} features={len(document['features'])} devices={len(document['device_matrix'])}")
    except Exception as error:
        print(f"FAIL {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
