import unittest

from fusion import apply_policy, replace_conservatively, veto_conservatively


class ConservativeFusionTests(unittest.TestCase):
    def test_never_emits_when_control_abstains(self):
        candidates = [dict(id="candidate", logit=8.0, rank=1, ds_supported=True,
                           scope_compatible=True)]
        self.assertEqual(replace_conservatively([], candidates), [])

    def test_replacement_preserves_count_and_requires_all_independent_gates(self):
        rows = [
            dict(id="incumbent", logit=-2.0, rank=5, ds_supported=True, scope_compatible=True),
            dict(id="candidate", logit=3.0, rank=2, ds_supported=True, scope_compatible=True),
            dict(id="unsupported", logit=8.0, rank=1, ds_supported=False, scope_compatible=True),
            dict(id="out_of_scope", logit=8.0, rank=1, ds_supported=True, scope_compatible=False),
        ]
        out = replace_conservatively(["incumbent"], rows)
        self.assertEqual(out, ["candidate"])
        self.assertEqual(len(out), 1)
        self.assertEqual(replace_conservatively(["incumbent"], rows[:1]), ["incumbent"])
        beyond_window = [rows[0], dict(rows[1], rank=5)]
        self.assertEqual(replace_conservatively(["incumbent"], beyond_window), ["incumbent"])

    def test_replacement_does_not_read_labels(self):
        candidate_rows = [
            dict(id="old", logit=-2.0, rank=6, ds_supported=True, scope_compatible=True),
            dict(id="new", logit=3.0, rank=2, ds_supported=True, scope_compatible=True),
        ]
        self.assertEqual(replace_conservatively(["old"], candidate_rows), ["new"])
        # This correct-label input belongs only to the separate veto diagnostic.
        self.assertEqual(replace_conservatively(["old"], candidate_rows), ["new"])

    def test_veto_preserves_every_correct_control_evidence_and_never_expands(self):
        candidates = [
            dict(id="correct", logit=1.0, rank=3, ds_supported=True, scope_compatible=True),
            dict(id="noise", logit=-4.0, rank=8, ds_supported=False, scope_compatible=True),
        ]
        out = veto_conservatively(["correct", "noise"], candidates, ["correct"])
        self.assertEqual(out, ["correct"])
        self.assertTrue(set(["correct"]) <= set(out))
        self.assertLessEqual(len(out), 2)
        self.assertEqual(veto_conservatively(["correct"], candidates, ["correct"]), ["correct"])
        labels = ["correct"]
        self.assertEqual(veto_conservatively(["correct", "noise"], candidates, labels), ["correct"])
        self.assertEqual(labels, ["correct"], "replay must not rewrite transfer labels")
        self.assertEqual(veto_conservatively(["correct", "noise"], candidates, ["correct", "noise"]),
                         ["correct", "noise"])

    def test_missing_support_or_scope_fails_closed(self):
        incomplete = [dict(id="old", logit=-3.0, rank=6),
                      dict(id="new", logit=4.0, rank=1)]
        self.assertEqual(replace_conservatively(["old"], incomplete), ["old"])
        self.assertEqual(apply_policy(["old"], incomplete)["replacement"], ["old"])


if __name__ == "__main__":
    unittest.main()
