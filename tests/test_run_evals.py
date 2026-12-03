import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import run_evals

# Accents, an arrow and U+2014: the characters cp1252 decoding corrupted.
SAMPLE = "Complexité, défis → ok — fin"


class InputValidationTests(unittest.TestCase):
    def test_metrics_subcommand_measures_jsonl_without_calling_a_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'responses.jsonl'
            path.write_text(json.dumps({'case_id': 'one', 'response': 'Bonjour Nora.',
                                        'default_kind': 'prose'}) + '\n', encoding='utf-8')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/run_evals.py'),
                                     'metrics', str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report['responses'][0]['case_id'], 'one')
            self.assertEqual(report['responses'][0]['metrics']['total']['characters'], 13)
            self.assertEqual(report['fidelity'], 'NOT_MEASURED')
            path.write_text('{"response": "text", "truncated": NaN}\n')
            result = subprocess.run([sys.executable, str(ROOT / 'scripts/run_evals.py'),
                                     'metrics', str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)

    def test_run_parser_requires_explicit_budget(self):
        with self.assertRaises(SystemExit) as caught:
            run_evals._build_parser().parse_args([
                'run', '--runner', 'fixture', '--condition', 'baseline', '--output', 'unused'])
        self.assertEqual(caught.exception.code, 2)

    def test_score_rejects_nonfinite_boolean_and_invalid_identity(self):
        valid = {'case_id': 'one', 'trial': 1, 'condition': 'candidate',
                 **{metric: 5 for metric in run_evals.WEIGHTS}, 'blocker': False, 'notes': ''}
        for field, value in [('correctness', True), ('correctness', float('nan')),
                             ('correctness', float('inf')), ('trial', True),
                             ('trial', 0), ('trial', 1.5), ('case_id', ''),
                             ('case_id', ['unhashable']), ('notes', None)]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                run_evals._validate_score({**valid, field: value}, 1)

    def test_case_validation_rejects_empty_catalog_and_unusable_strings(self):
        self.assertTrue(run_evals.validate_cases([]))
        valid = {'id': 'one', 'category': 'test', 'prompt': 'Do it',
                 'risk': 'low', 'criteria': ['Correct output']}
        for field, value in [('id', ' '), ('category', ''), ('prompt', None),
                             ('criteria', ['']), ('criteria', [True]), ('risk', [])]:
            with self.subTest(field=field, value=value):
                self.assertTrue(run_evals.validate_cases([{**valid, field: value}]))

    def test_score_rejects_duplicate_and_unpaired_rows(self):
        row = {'case_id': 'one', 'trial': 1, 'condition': 'baseline',
               **{metric: 5 for metric in run_evals.WEIGHTS}, 'blocker': False, 'notes': ''}
        candidate = {**row, 'condition': 'candidate'}
        for rows in ([row, candidate, candidate], [row, {**candidate, 'case_id': 'two'}]):
            with self.assertRaises(ValueError):
                run_evals.summarize_scores(rows)


class Utf8DecodingTest(unittest.TestCase):
    def run_fixture(self, stdout):
        # Exercise the current journaled CLI, including its explicit UTF-8 decode.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cases, config, output = (root / n for n in ('cases.jsonl', 'runner.json', 'output.jsonl'))
            cases.write_text(json.dumps({'id': 'utf8', 'category': 'encoding',
                'prompt': 'Return the fixture.', 'risk': 'low', 'criteria': ['Exact text']}) + '\n', encoding='utf-8')
            script = f"import sys; sys.stdout.buffer.write({stdout!r}.encode('utf-8'))"
            config.write_text(json.dumps({'fixture': {'command': [sys.executable, '-c', script],
                'response_format': 'claude-json'}}), encoding='utf-8')
            completed = subprocess.run([sys.executable, str(ROOT / 'scripts/run_evals.py'),
                'run', '--cases', str(cases), '--runner-config', str(config), '--runner', 'fixture',
                '--condition', 'baseline', '--trials', '1', '--retries', '0', '--budget-usd', '1',
                '--output', str(output)], capture_output=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            return json.loads(output.read_text(encoding='utf-8'))

    def test_runner_output_is_decoded_as_utf8(self):
        row = self.run_fixture(json.dumps({'result': SAMPLE, 'total_cost_usd': 0.01}, ensure_ascii=False))
        self.assertEqual(row['response'], SAMPLE)

    def test_claude_event_array_keeps_unicode(self):
        events = [
            {"type": "system", "subtype": "init"},
            {"type": "result", "result": SAMPLE, "usage": {}, "total_cost_usd": 0.01},
        ]
        row = self.run_fixture(json.dumps(events, ensure_ascii=False))
        self.assertEqual(row['response'], SAMPLE)
        self.assertEqual(row['cost_usd'], 0.01)


if __name__ == "__main__":
    unittest.main()
