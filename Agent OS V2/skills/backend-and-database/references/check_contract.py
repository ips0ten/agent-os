#!/usr/bin/env python3
"""Validate a local API contract + reversible migration plan fixture.

Rejects: internal storage fields leaking into the response model, a
migration phase without upgrade/downgrade/data_rollback, and dropping the
old field in any phase before the final removal gate.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
INTERNAL_FIELDS = {"internal_notes"}
PHASE_KEYS = {"name", "upgrade", "downgrade", "data_rollback"}


def check(document):
    if not isinstance(document, dict):
        raise ValueError("contract must be an object")
    api = document.get("api")
    if not isinstance(api, dict) or not isinstance(api.get("response_model"), dict):
        raise ValueError("api.response_model missing")
    leaked = INTERNAL_FIELDS & set(api["response_model"])
    if leaked:
        raise ValueError(f"internal fields leaked into response_model: {sorted(leaked)}")
    storage = api.get("storage_model")
    if not isinstance(storage, dict):
        raise ValueError("api.storage_model missing")
    bounds = document.get("data_bounds")
    if not isinstance(bounds, dict) or not bounds.get("grain") or not bounds.get("key"):
        raise ValueError("data_bounds.grain/key missing")
    migration = document.get("migration")
    if not isinstance(migration, dict) or not isinstance(migration.get("phases"), list) or not migration["phases"]:
        raise ValueError("migration.phases missing")
    rename = migration.get("rename", {})
    old_field = rename.get("from")
    final_phase = migration["phases"][-1]
    for index, phase in enumerate(migration["phases"]):
        if not isinstance(phase, dict) or set(phase) < PHASE_KEYS:
            raise ValueError(f"phase {index} missing keys: {sorted(PHASE_KEYS - set(phase))}")
        if not all(isinstance(phase[key], str) and phase[key] for key in PHASE_KEYS):
            raise ValueError(f"phase {phase.get('name', index)} has an empty step")
        is_final = phase is final_phase
        drops_old = old_field and old_field in phase.get("upgrade", "") and "DROP" in phase.get("upgrade", "")
        if drops_old and not is_final:
            raise ValueError(f"phase {phase['name']} drops the old field before the final removal gate")
    if not (old_field and "DROP" in final_phase.get("upgrade", "")):
        raise ValueError("final phase must be the removal gate for the renamed field")
    return document["contract_id"]


def main():
    path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "contract.json"
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        contract_id = check(document)
        print(f"PASS contract={contract_id} phases={len(document['migration']['phases'])}")
    except Exception as error:
        print(f"FAIL {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
