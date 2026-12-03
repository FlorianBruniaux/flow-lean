"""Offline response fixtures: attribution is explicit, source text stays exact."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import response_metrics as metrics

TOKENS = ["robust", "crucial", "enjeux"]


class ResponseMetricsTests(unittest.TestCase):
    def measure(self, text, **kwargs):
        return metrics.measure_response(text, tokens=TOKENS, **kwargs)

    def test_unicode_words_keep_french_apostrophes_and_combining_accents(self):
        result = self.measure("L'été l’été e\u0301cole déjà 42 porte-monnaie 👋")
        self.assertEqual(result["total"]["words"], 7)
        self.assertEqual(result["text"], "L'été l’été e\u0301cole déjà 42 porte-monnaie 👋")
        self.assertEqual(result["by_kind"]["prose"]["words"], 7)

    def test_quoted_draft_unwraps_only_one_level_and_keeps_inner_quote(self):
        text = "> Bonjour, robuste — résultat.\n> > Le client dit crucial — littéral.\n> Fin.\n"
        result = self.measure(text, annotations=[{"start": 0, "end": len(text),
                                                   "kind": "draft", "unwrap_blockquote": True}])
        self.assertEqual(result["drafts"][0]["content"],
                         "Bonjour, robuste — résultat.\n> Le client dit crucial — littéral.\nFin.\n")
        self.assertEqual(result["drafts"][0]["editorial"]["banned"], ["robuste"])
        self.assertEqual(result["drafts"][0]["editorial"]["em_dashes"], 1)
        self.assertEqual(result["drafts"][0]["text"], text)
        self.assertEqual(result["by_kind"]["quotation"]["words"], 0)
        self.assertGreater(result["by_kind"]["unknown"]["words"], 0)

    def test_true_quotation_and_literals_require_explicit_attribution(self):
        text = 'robust —\n"crucial —"'
        result = self.measure(text, annotations=[
            {"start": 0, "end": 8, "kind": "quotation"},
            {"start": 9, "end": len(text), "kind": "literal"}])
        self.assertEqual(result["by_kind"]["quotation"]["words"], 1)
        self.assertEqual(result["by_kind"]["literal"]["words"], 1)
        self.assertEqual(result["editorial"]["banned"], [])
        self.assertEqual(result["editorial"]["em_dashes"], 0)

    def test_batch_drafts_keep_assistant_wrapper_separate(self):
        text = "Deux messages :\nBonjour Alice.\nBonjour Bob."
        a = text.index("Bonjour Alice")
        b = text.index("Bonjour Bob")
        result = self.measure(text, annotations=[
            {"start": a, "end": b - 1, "kind": "draft"},
            {"start": b, "end": len(text), "kind": "draft"}])
        self.assertEqual(len(result["drafts"]), 2)
        self.assertEqual(result["by_kind"]["prose"]["words"], 2)
        self.assertEqual(result["by_kind"]["draft"]["words"], 4)

    def test_markdown_code_payload_is_exact_including_unicode_and_crlf(self):
        text = "Commande\r\n```sh\r\nprintf 'robust — é'\r\n````\r\nPuis `crucial` ici."
        result = self.measure(text)
        code = [s for s in result["segments"] if s["kind"] == "code"]
        self.assertEqual([s["text"] for s in code],
                         ["```sh\r\nprintf 'robust — é'\r\n````\r\n", "`crucial`"])
        self.assertEqual(result["editorial"]["banned"], [])
        self.assertEqual("".join(s["text"] for s in result["segments"]), text)

    def test_code_inside_wrapped_draft_remains_exempt(self):
        text = "> Message robuste.\n> ```sh\n> echo 'crucial —'\n> ```\n"
        result = self.measure(text, annotations=[{"start": 0, "end": len(text),
                                                   "kind": "draft", "unwrap_blockquote": True}])
        self.assertGreater(result["by_kind"]["code"]["words"], 0)
        self.assertEqual(result["drafts"][0]["editorial"]["banned"], ["robuste"])
        self.assertEqual(result["drafts"][0]["editorial"]["em_dashes"], 0)
        self.assertEqual("".join(s["text"] for s in result["segments"]), text)

    def test_json_is_only_schema_when_explicitly_declared(self):
        text = '{"message": "robust —"}'
        inferred = self.measure(text)
        self.assertEqual(inferred["by_kind"]["schema"]["words"], 0)
        result = self.measure(text, output_schema=True)
        self.assertEqual(result["by_kind"]["schema"], result["total"])
        self.assertEqual(result["editorial"]["exempt"], "output-schema")
        with self.assertRaisesRegex(ValueError, "schema"):
            self.measure("{broken", output_schema=True)

    def test_raw_blockquote_and_quoted_string_stay_ambiguous(self):
        result = self.measure('Voici :\n> Bonjour robuste.\nEt "crucial" ici.')
        self.assertEqual(result["drafts"], [])
        self.assertEqual(result["by_kind"]["quotation"]["words"], 0)
        self.assertEqual(result["by_kind"]["unknown"]["words"], 3)
        self.assertIn("ambiguous-quotation", {i["code"] for i in result["issues"]})
        unknown = self.measure("alpha beta", annotations=[], default_kind="unknown")
        self.assertEqual(unknown["by_kind"]["unknown"]["words"], 2)

    def test_unclosed_and_malformed_fences_are_unknown_incomplete(self):
        for text, code in (("Avant\n```sh\necho robust", "unclosed-fence"),
                           ("Avant\n```bad`language\nrobust", "malformed-fence"),
                           ("Avant\n~~~~sh\nx\n~~~", "unclosed-fence")):
            with self.subTest(text=text):
                result = self.measure(text)
                self.assertEqual(result["status"], "incomplete")
                self.assertIn(code, {i["code"] for i in result["issues"]})
                self.assertGreater(result["by_kind"]["unknown"]["words"], 0)
                self.assertEqual("".join(s["text"] for s in result["segments"]), text)

    def test_explicit_truncation_does_not_forge_completeness_or_fidelity(self):
        result = self.measure("Réponse interrompue", truncated=True)
        self.assertEqual(result["status"], "incomplete")
        self.assertIn("truncated", {i["code"] for i in result["issues"]})
        self.assertEqual(result["fidelity"], "NOT_MEASURED")
        self.assertEqual(result["cost"], "NOT_MEASURED")

    def test_empty_responses_are_incomplete_in_records_and_cli(self):
        for text in ("", " \t\r\n"):
            with self.subTest(text=text):
                result = metrics.measure_records([{"response": text}], tokens=TOKENS)["responses"][0]["metrics"]
                self.assertEqual(result["status"], "incomplete")
                self.assertIn("empty-response", {i["code"] for i in result["issues"]})
                self.assertEqual(result["fidelity"], "NOT_MEASURED")
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "responses.jsonl"
            source.write_text('{"response": ""}\n', encoding="utf-8")
            run = subprocess.run([sys.executable, str(ROOT / "scripts/response_metrics.py"), str(source), "--jsonl"],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(json.loads(run.stdout)["responses"][0]["metrics"]["status"], "incomplete")

    def test_annotation_boundary_validation_rejects_bad_attribution(self):
        invalid = [
            [{"start": 0, "end": 3, "kind": "draft"}, {"start": 2, "end": 4, "kind": "code"}],
            [{"start": -1, "end": 3, "kind": "draft"}],
            [{"start": 0, "end": 99, "kind": "draft"}],
            [{"start": 2, "end": 2, "kind": "draft"}],
            [{"start": True, "end": 3, "kind": "draft"}],
            [{"start": 0, "end": 3, "kind": "guessed"}],
            [{"start": 0, "end": 3, "kind": "draft", "text": "old"}],
            [{"start": 0, "end": 3, "kind": "prose", "unwrap_blockquote": True}],
            [{"start": 0, "end": 3, "kind": "draft", "typo": True}],
        ]
        for annotations in invalid:
            with self.subTest(annotations=annotations), self.assertRaises(ValueError):
                self.measure("abcdef", annotations=annotations)
        for kwargs in ({"output_schema": "false"}, {"truncated": 1}, {"default_kind": "code"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.measure("abc", **kwargs)
        with self.assertRaisesRegex(ValueError, "blockquote"):
            self.measure("> yes\nno", annotations=[{"start": 0, "end": 8, "kind": "draft",
                                                       "unwrap_blockquote": True}])

    def test_jsonl_cli_validates_batch_and_never_rewrites_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "responses.jsonl"
            data = ''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in [
                {"case_id": "a", "trial": 1, "condition": "base", "response": "Bonjour Alice."},
                {"case_id": "b", "trial": 1, "condition": "base", "response": "Interrompu", "truncated": True}])
            source.write_text(data, encoding="utf-8")
            command = [sys.executable, str(ROOT / "scripts/response_metrics.py"), str(source), "--jsonl"]
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(completed.stdout)
            self.assertEqual([r["case_id"] for r in report["responses"]], ["a", "b"])
            self.assertEqual(report["responses"][1]["metrics"]["status"], "incomplete")
            self.assertEqual(source.read_text(encoding="utf-8"), data)
            for bad in ('[]\n', '{"response": 12}\n', '{"response": "x", "output_schema": "false"}\n',
                        '{"response": "x"}\n{truncated\n', '{"response":"x","response":"y"}\n'):
                source.write_text(bad, encoding="utf-8")
                run = subprocess.run(command, capture_output=True, text=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(run.stdout, "")
                self.assertEqual(source.read_text(encoding="utf-8"), bad)

    def test_plain_file_cli_keeps_crlf_and_uses_sidecar_annotations(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "response.md"
            source.write_bytes(b"> robust\r\n")
            annotations = Path(tmp) / "annotations.json"
            annotations.write_text(json.dumps([{"start": 0, "end": 10, "kind": "draft",
                                                "unwrap_blockquote": True}]))
            run = subprocess.run([sys.executable, str(ROOT / "scripts/response_metrics.py"), str(source),
                                  "--annotations", str(annotations)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            result = json.loads(run.stdout)
            self.assertEqual(result["text"], "> robust\r\n")
            self.assertEqual(result["drafts"][0]["editorial"]["banned"], ["robust"])
            self.assertEqual(source.read_bytes(), b"> robust\r\n")


if __name__ == "__main__":
    unittest.main()
