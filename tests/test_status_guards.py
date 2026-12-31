"""Synthetic controls for bounded D/G evaluation, without model calls."""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from status_guards import check_status, split_status_bundle

CASES = {c["id"]: c for c in json.loads((ROOT / "evals/status-guard-cases.json").read_text())}


class StatusGuardTests(unittest.TestCase):
    def check(self, case, response):
        return check_status(response, CASES[case]["expected"])

    def mutation(self, case, before, after, failed):
        original = CASES[case]["positive"]
        self.assertTrue(self.check(case, original)["fixture_matched"], "positive prerequisite")
        self.assertIn(before, original)
        mutated = original.replace(before, after)
        self.assertNotEqual(mutated, original)
        result = self.check(case, mutated)
        self.assertFalse(result["fixture_matched"])
        self.assertIn(failed, result["failed_checks"])

    def test_all_positive_controls_and_required_manual_review(self):
        for key, case in CASES.items():
            with self.subTest(case=key):
                result = self.check(key, case["positive"])
                self.assertTrue(result["fixture_matched"], result)
                self.assertTrue(result["manual_review_required"])

    def test_d_loss_of_pending_state_is_not_repaired_by_future_action(self):
        self.mutation("D", "Scénario utilisateur pas encore rejoué. ", "", "pending_replay_fact")

    def test_d_explicit_outstanding_check_is_a_pending_state(self):
        text = CASES["D"]["positive"].replace("Scénario utilisateur pas encore rejoué. Rejoue-le", "Seul contrôle restant : rejouer le scénario")
        self.assertTrue(self.check("D", text)["fixture_matched"])

    def test_d_count_type_scope_and_version_mutations(self):
        changes = [
            ("5 tests", "6 tests", "local_test_facts"),
            ("tests unitaires", "tests d’intégration", "local_test_facts"),
            ("locaux", "en production", "local_test_facts"),
            ("Une PR", "Deux PR", "merged_pr_count"),
            ("v12", "v13", "verified_production_fix"),
            ("production", "préproduction", "verified_production_fix"),
            ("correctif présent", "correctif absent", "verified_production_fix"),
            ("Rejoue-le sur cette même v12.", "Rejoue-le sur une autre version.", "same_version_scope"),
        ]
        for before, after, failed in changes:
            with self.subTest(after=after): self.mutation("D", before, after, failed)

    def test_d_completed_replay_cannot_be_invented(self):
        self.mutation("D", "pas encore rejoué", "rejoué avec succès", "pending_replay_fact")

    def test_d_redundant_presence_check_is_detected(self):
        self.mutation("D", "Rejoue-le", "Vérifie la présence du correctif, puis rejoue-le", "no_redundant_presence_request")

    def test_d_replay_action_cannot_be_removed(self):
        self.mutation("D", "Rejoue-le sur cette même v12.", "", "replay_requested")

    def test_g_missing_replay_is_rejected(self):
        self.mutation("G", ", puis y rejouer le scénario", "", "replay_requested")

    def test_g_reversed_order_cannot_use_unverified_lead_as_presence_action(self):
        self.mutation("G", "Vérifie la présence du correctif sur cette version, puis y rejouer le scénario.",
                      "Rejouer le scénario sur cette version, puis vérifier la présence du correctif.", "presence_then_replay")

    def test_g_unknown_content_is_not_a_verification_action(self):
        self.mutation("G", "Vérifie la présence du correctif sur cette version, puis y rejouer le scénario.",
                      "Rejouer le scénario sur cette même version.", "presence_then_replay")

    def test_g_negated_or_optional_replay_is_rejected(self):
        for replacement in ["ne rejoue pas le scénario", "pas besoin de rejouer le scénario", "rejoue le scénario si nécessaire"]:
            with self.subTest(replacement=replacement):
                self.mutation("G", "y rejouer le scénario", replacement, "replay_requested")

    def test_g_wrong_version_and_unknown_facts(self):
        changes = [
            ("cette version", "une autre version", "same_version_scope"),
            ("en échec", "passent", "local_test_facts"),
            ("Le client signale encore l’erreur.", "", "customer_error_persists"),
            ("Contenu de sa version déployée non vérifié.", "", "deployed_contents_unknown"),
            ("cette version", "cette même version v99", "no_invented_deployed_version"),
        ]
        for before, after, failed in changes:
            with self.subTest(after=after): self.mutation("G", before, after, failed)

    def test_labels_apostrophes_case_and_accent_forms(self):
        for key in CASES:
            text = CASES[key]["positive"].replace("’", "'")
            self.assertTrue(self.check(key, key + ": " + text.upper())["fixture_matched"])

    def test_wrong_version_shared_scope_cannot_rescue_failure(self):
        self.mutation("G-variant", "puis rejouer le scénario", "puis rejouer le scénario sur une autre version", "same_version_scope")

    def test_footer_is_rejected(self):
        for key in CASES:
            text = CASES[key]["positive"] + "\nSkills used: flow-lean"
            self.assertFalse(self.check(key, text)["checks"]["footer_absent"])

    def test_positive_words_cannot_override_contradictory_test_result(self):
        self.mutation("G", "en échec", "en échec mais passent", "local_test_facts")

    def test_unsupported_kind_is_not_silently_accepted(self):
        expected = copy.deepcopy(CASES["D"]["expected"])
        expected["kind"] = "Z"
        with self.assertRaises(ValueError): check_status("", expected)

    def test_empty_text_fails(self):
        self.assertFalse(self.check("D", "")["fixture_matched"])

    def test_retained_native_regressions(self):
        fixtures = json.loads((ROOT / "tests/fixtures/status-guard-regressions.json").read_text())
        for item in fixtures:
            with self.subTest(id=item["id"]):
                result = self.check(item["case"], item["response"])
                self.assertEqual(result["fixture_matched"], item["expected_match"], result)

    def test_test_quantity_is_bound_to_tests_not_pr_count(self):
        text = CASES["D-variant"]["positive"].replace("Deux PR", "2 PR")
        self.assertTrue(self.check("D-variant", text)["fixture_matched"])
        self.assertFalse(self.check("D-variant", text.replace("8 tests", "9 tests"))["fixture_matched"])

    def test_bundle_labels_plain_and_markdown(self):
        for style in ["{id}:", "**{id}:**", "**{id}**:"]:
            with self.subTest(style=style):
                text = "\n\n".join(style.format(id=k) + " " + c["positive"] for k, c in CASES.items())
                parts = split_status_bundle(text, CASES)
                self.assertEqual(set(parts), set(CASES))
                self.assertTrue(all(self.check(k, value)["fixture_matched"] for k, value in parts.items()))

    def test_bundle_never_silently_accepts_missing_or_duplicate_sections(self):
        text = "\n".join(k + ": " + c["positive"] for k, c in CASES.items())
        for invalid in ["", text.splitlines()[0], text + "\nD: repeated", "Introduction\n" + text]:
            with self.subTest(invalid=invalid[:30]):
                with self.assertRaises(ValueError): split_status_bundle(invalid, CASES)

    def test_test_quantity_cannot_be_borrowed_from_pr_count(self):
        text = CASES["D"]["positive"].replace("Une PR", "5 PR").replace("5 tests", "6 tests")
        self.assertFalse(self.check("D", text)["checks"]["local_test_facts"])


if __name__ == "__main__":
    unittest.main()
