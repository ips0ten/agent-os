"""Acceptance tests for the local contract checker; negative fixtures must fail."""

import copy
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from check_contract import check  # noqa: E402

SAMPLE = json.loads((HERE / "contract.json").read_text(encoding="utf-8"))


class ContractAcceptance(unittest.TestCase):
    def test_sample_contract_passes(self):
        self.assertEqual(check(copy.deepcopy(SAMPLE)), "booking-api-v2")

    def test_internal_field_leaking_into_response_model_fails(self):
        bad = copy.deepcopy(SAMPLE)
        bad["api"]["response_model"]["internal_notes"] = "str"
        with self.assertRaisesRegex(ValueError, "leaked"):
            check(bad)

    def test_phase_without_downgrade_fails(self):
        bad = copy.deepcopy(SAMPLE)
        del bad["migration"]["phases"][1]["downgrade"]
        with self.assertRaisesRegex(ValueError, "downgrade"):
            check(bad)

    def test_dropping_old_field_before_final_gate_fails(self):
        bad = copy.deepcopy(SAMPLE)
        bad["migration"]["phases"][1]["upgrade"] = "ALTER TABLE bookings DROP COLUMN name"
        with self.assertRaisesRegex(ValueError, "before the final removal gate"):
            check(bad)

    def test_missing_final_removal_gate_fails(self):
        bad = copy.deepcopy(SAMPLE)
        bad["migration"]["phases"][-1]["upgrade"] = "SELECT 1"
        with self.assertRaisesRegex(ValueError, "removal gate"):
            check(bad)


if __name__ == "__main__":
    unittest.main()
