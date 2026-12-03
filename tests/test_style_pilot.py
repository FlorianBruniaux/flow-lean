"""The style pilot must stay inert and keep unrelated and private state intact."""
import importlib.util
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "style_pilot", Path(__file__).resolve().parents[1] / "scripts/prepare_style_pilot.py")
pilot = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pilot)


class StylePilotTests(unittest.TestCase):
    def test_contract_changes_only_three_declared_spans(self):
        before = ("guard before\n" + pilot.MODE_BEFORE + "\nguard middle\n"
                  + pilot.DELIVERY_BEFORE + "\nguard end\n" + pilot.REMARKS_BEFORE)
        after = pilot.change_msg(before)
        self.assertIn("guard before", after)
        self.assertIn("guard middle", after)
        self.assertIn("guard end", after)
        self.assertNotIn("Appliquer `flow-lean concise`", after)
        self.assertIn("mode actif", after)
        self.assertIn("par destinataire", after)
        self.assertIn("sans préface", after)
        self.assertIn("footer", after)

    def test_contract_fails_closed_on_missing_or_duplicate_anchor(self):
        for before in ("", pilot.MODE_BEFORE * 2):
            with self.assertRaises(ValueError):
                pilot.change_msg(before)

    def test_scoped_prismantis_preserves_unrelated_values_and_never_exports_secrets(self):
        original = {"env": {"TOKEN": "secret-marker"}, "pluginConfigs": {
            "other": {"token": "secret-marker"},
            "prismantis@prismantis": {"options": {
                "toolStyle": "classic", "toolOutput": "quiet", "theme": "custom"}}}}
        variants = pilot.prismantis_candidates(original, {"diagramHints": {"default": True}})
        self.assertNotIn("secret-marker", json.dumps(variants))
        self.assertEqual(original["pluginConfigs"]["prismantis@prismantis"]["options"]["toolStyle"], "classic")
        self.assertEqual(variants["diagramHints-false"]["after"]["toolStyle"], "classic")
        self.assertEqual(variants["toolStyle-chat"]["after"]["toolOutput"], "quiet")
        self.assertEqual(variants["toolStyle-chat"]["after"]["theme"], "custom")
        self.assertNotIn("diagramHints", variants["toolStyle-chat"]["after"])
        self.assertEqual(len(variants["diagramHints-false"]["patch"]), 1)
        self.assertEqual(len(variants["toolStyle-chat"]["patch"]), 2)

    def test_rows_is_never_an_available_candidate(self):
        variants = pilot.prismantis_candidates({"pluginConfigs": {"prismantis@prismantis": {
            "options": {"toolStyle": "classic", "toolOutput": "quiet"}}}}, {})
        self.assertEqual(set(variants), {"diagramHints-false", "toolStyle-chat"})

    def test_secret_inside_options_is_rejected(self):
        with self.assertRaises(ValueError):
            pilot.prismantis_candidates({"pluginConfigs": {"prismantis@prismantis": {
                "options": {"accessToken": "secret-marker"}}}}, {})

    def test_write_path_must_be_inside_explicit_output_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            allowed = root / "allowed"
            allowed.mkdir()
            self.assertEqual(pilot.validate_output(allowed / "fresh", allowed), allowed / "fresh")
            for path in (root / "escape", allowed / ".." / "escape", allowed):
                with self.assertRaises(ValueError):
                    pilot.validate_output(path, allowed)

    def test_symlink_output_and_symlink_ancestor_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            (root / "allowed").mkdir()
            (root / "other").mkdir()
            (root / "allowed/link").symlink_to(root / "other", target_is_directory=True)
            for path in (root / "allowed/link", root / "allowed/link/new"):
                with self.assertRaises(ValueError):
                    pilot.validate_output(path, root / "allowed")

    def test_manifest_paths_and_links_cannot_escape(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "ok").write_text("hello")
            for path in ("../outside", "/etc/passwd", "ok/../../outside"):
                with self.assertRaises(ValueError):
                    pilot.manifest_path(root, path)
            (root / "bad").symlink_to("/etc/passwd")
            with self.assertRaises(ValueError):
                pilot.safe_snapshot(root)

    def test_internal_symlink_is_preserved_and_hashed_by_target_string(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "ok").write_text("hello")
            (root / "link").symlink_to("ok")
            snapshot = pilot.safe_snapshot(root)
            self.assertEqual(snapshot["link"], {"type": "symlink", "linkTarget": "ok"})
            self.assertEqual(snapshot["ok"]["sha256"], pilot.sha(root / "ok"))

    def test_canonical_catalog_patch_preserves_drifted_entries(self):
        catalog = {"counts": {"common": 2}, "skills": {"common": [
            {"name": "unrelated", "sourceHash": "pending"},
            {"name": "msg", "sourceHash": "old"}]}}
        changed = pilot.update_msg_catalog(json.dumps(catalog), "new")
        self.assertEqual(json.loads(changed)["skills"]["common"][0]["sourceHash"], "pending")
        self.assertEqual(json.loads(changed)["counts"], catalog["counts"])
        self.assertEqual(json.loads(changed)["skills"]["common"][1]["sourceHash"], "new")

    def test_approval_digest_binds_each_file_and_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "candidate").write_text("first")
            first = pilot.dossier_inventory(root)
            (root / "candidate").write_text("second")
            self.assertNotEqual(first, pilot.dossier_inventory(root))

    def test_digest_verifier_recomputes_exact_payload_and_detects_tampering(self):
        with tempfile.TemporaryDirectory() as temporary:
            allowed = Path(temporary).resolve()
            root = allowed / "candidate"
            root.mkdir()
            (root / "contract").write_text("frozen")
            payload = {"schemaVersion": 1, "status": "REVIEW_ONLY_NO_ACTIVATION", "scope": "GLOBAL", "files": pilot.dossier_inventory(root)}
            digest = hashlib.sha256(pilot.canonical(payload).encode()).hexdigest()
            review = {**payload, "review_digest": digest,
                      "approval_string": f"APPROVE STYLE-PILOT {digest} SCOPE=<msg|diagramHints-false|toolStyle-chat>"}
            pilot.save(root / "REVIEW.json", review)
            with patch.object(pilot, "OUTPUT_ROOT", allowed):
                self.assertEqual(pilot.verify_review(root), digest)
                (root / "contract").write_text("changed")
                with self.assertRaises(ValueError):
                    pilot.verify_review(root)

    def test_all_source_names_and_link_targets_are_preflighted_without_writes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            baseline, source, destination = root / "baseline", root / "source", root / "unwritten"
            baseline.mkdir()
            source.mkdir()
            names = ["shared-runtime.md", "claude-only.md", "claude-output-style.md", "codex-only.md", "anti-ai-reference.md"]
            mappings = {"anti-ai-reference.md": "reference/ANTI_AI.md", "claude-output-style.md": "claude/output-styles/flow-lean.md"}
            sources = {"skills": {}, "agents": {}}
            for name in names:
                file = baseline / mappings[name] if name in mappings else source / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("safe")
                sources[name] = pilot.sha(file)
            self.assertEqual(len(pilot.plan_source_copy({"sources": sources}, baseline, source, destination)), 5)
            self.assertFalse(destination.exists())
            for key in ["/absolute", "../escaped"]:
                with self.assertRaises(ValueError):
                    pilot.plan_source_copy({"sources": {**sources, key: {}}}, baseline, source, destination)
            for relative in ["/absolute", "../escaped"]:
                with self.assertRaises(ValueError):
                    pilot.plan_source_copy({"sources": {**sources, "skills": {relative: {"type": "file"}}}}, baseline, source, destination)
            (baseline / "skills").mkdir()
            (baseline / "skills/link").symlink_to(baseline / "skills")
            entry = {"type": "symlink", "linkTarget": str(baseline / "skills")}
            with self.assertRaises(ValueError):
                pilot.plan_source_copy({"sources": {**sources, "skills": {"link": entry}}}, baseline, source, destination)
            self.assertFalse(destination.exists())


if __name__ == "__main__":
    unittest.main()
