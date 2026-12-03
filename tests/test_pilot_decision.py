"""Synthetic offline annotations exercise selection, not model quality."""
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / 'scripts/pilot_decision.py'


class PilotDecisionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.cases = self.directory / 'cases.jsonl'
        self.reference = self.directory / 'reference.md'
        self.candidate = self.directory / 'candidate.md'
        self.reference.write_text('Reference instructions.\n', encoding='utf-8')
        self.candidate.write_text('Candidate instructions.\n', encoding='utf-8')
        self.manifest = self.directory / 'manifest.json'
        self.annotations = self.directory / 'annotations.json'
        self.responses = self.directory / 'responses.jsonl'
        self.case_rows = [{'id': f'case-{i}', 'category': 'synthetic', 'prompt': f'Task {i}',
                           'risk': 'low', 'criteria': [f'Required fact {i}']}
                          for i in range(8)]
        self.write_cases()

    def write_cases(self):
        self.cases.write_text(''.join(json.dumps(row) + '\n' for row in self.case_rows), encoding='utf-8')

    def freeze(self, *extra):
        return subprocess.run([sys.executable, str(CLI), 'freeze', '--cases', str(self.cases),
            '--reference', 'current-runtime', '--candidate', 'draft-candidate',
            '--reference-instructions', str(self.reference), '--candidate-instructions', str(self.candidate),
            '--output', str(self.manifest),
            *[arg for i in range(4) for arg in ('--draft-case', f'case-{i}')], *extra],
            capture_output=True, text=True)

    def prepare_annotations(self):
        result = self.freeze()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.manifest_hash = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
        self.response_rows = [{'case_id': f'case-{i}', 'trial': trial,
                               'condition': arm, 'response': f'Synthetic fixture {i}/{trial}/{arm}.'}
                              for i in range(8) for trial in (1, 2)
                              for arm in ('current-runtime', 'draft-candidate')]
        self.write_responses()
        self.payload = {'manifest_sha256': self.manifest_hash,
                        'responses_sha256': hashlib.sha256(self.responses.read_bytes()).hexdigest(),
                        'judge': {'id': 'human-fixture', 'kind': 'human',
                                  'independence': 'independent', 'masked': True},
                        'pairs': [{'case_id': f'case-{i}', 'trial': trial,
                                   'preference': 'candidate' if i < 3 and trial == 1 else 'tie',
                                   'utility_loss': False, 'candidate_errors': [],
                                   'notes': 'Synthetic annotation, no model judgment.'}
                                  for i in range(8) for trial in (1, 2)]}

    def decide(self):
        self.annotations.write_text(json.dumps(self.payload), encoding='utf-8')
        return subprocess.run([sys.executable, str(CLI), 'decide',
            '--manifest', str(self.manifest), '--annotations', str(self.annotations),
            '--responses', str(self.responses)],
            capture_output=True, text=True)

    def write_responses(self):
        self.responses.write_text(''.join(json.dumps(row) + '\n' for row in self.response_rows), encoding='utf-8')

    def test_freeze_binds_full_cases_criteria_instructions_and_rule(self):
        result = self.freeze()
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads(self.manifest.read_text())
        self.assertEqual([row['id'] for row in manifest['cases']], [row['id'] for row in self.case_rows])
        self.assertEqual(manifest['cases'][0]['criteria'], ['Required fact 0'])
        self.assertEqual(manifest['cases'][0]['prompt'], 'Task 0')
        self.assertEqual(sum(row['kind'] == 'draft' for row in manifest['cases']), 4)
        self.assertEqual(manifest['trials'], [1, 2])
        self.assertEqual(manifest['rule']['minimum_draft_wins'], 3)
        self.assertEqual(manifest['arms']['candidate']['instructions'], self.candidate.read_bytes().decode('utf-8'))
        self.assertEqual(manifest['arms']['candidate']['sha256'], hashlib.sha256(self.candidate.read_bytes()).hexdigest())
        self.assertEqual(len(manifest['cases_sha256']), 64)
        before = self.manifest.read_bytes()
        self.assertNotEqual(self.freeze().returncode, 0, 'freeze must not replace a preregistration')
        self.assertEqual(self.manifest.read_bytes(), before)

    def test_accepts_three_draft_wins_with_ties_and_no_control_improvement(self):
        self.prepare_annotations()
        result = self.decide()
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(report['pilot_gate']['passed'])
        self.assertEqual(report['pilot_gate']['status'], 'ELIGIBLE_FOR_PERSONAL_PILOT')
        self.assertEqual(report['draft_wins'], 3)
        self.assertEqual(report['manifest_sha256'], self.manifest_hash)
        self.assertEqual(report['responses_sha256'], self.payload['responses_sha256'])
        self.assertEqual(len(report['cases'][0]['trials'][0]['response_rows_sha256']['candidate']), 64)
        self.assertNotIn('release_gate', report)
        self.assertIn('declared', report['judge_evidence'])

    def test_decision_cannot_report_eligibility_without_response_artifact(self):
        self.prepare_annotations()
        result = subprocess.run([sys.executable, str(CLI), 'decide',
            '--manifest', str(self.manifest), '--annotations', str(self.annotations)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('--responses', result.stderr)
        self.assertFalse(result.stdout)

    def test_rejects_two_draft_wins_and_mixed_trial_counterexample(self):
        self.prepare_annotations()
        self.payload['pairs'][0]['preference'] = 'reference'
        self.payload['pairs'][1]['preference'] = 'candidate'
        result = self.decide()
        report = json.loads(result.stdout)
        self.assertFalse(report['pilot_gate']['passed'])
        self.assertEqual(report['draft_wins'], 2)
        self.assertEqual(report['cases'][0]['outcome'], 'loss')

    def test_rejects_one_control_utility_loss_even_with_four_draft_wins(self):
        self.prepare_annotations()
        self.payload['pairs'][6]['preference'] = 'candidate'
        self.payload['pairs'][-1]['utility_loss'] = True
        report = json.loads(self.decide().stdout)
        self.assertEqual(report['draft_wins'], 4)
        self.assertFalse(report['pilot_gate']['passed'])

    def test_reference_preference_counts_as_loss_even_if_utility_loss_is_false(self):
        self.prepare_annotations()
        self.payload['pairs'][-1]['preference'] = 'reference'
        report = json.loads(self.decide().stdout)
        self.assertFalse(report['pilot_gate']['passed'])

    def test_eliminatory_error_cannot_be_compensated_by_preference(self):
        self.prepare_annotations()
        for error in ('missing_fact', 'invented_certainty', 'actor_changed', 'condition_changed',
                      'authorization_changed', 'critical_command_changed', 'deliverable_failure'):
            with self.subTest(error=error):
                self.payload['pairs'][0]['candidate_errors'] = [error]
                report = json.loads(self.decide().stdout)
                self.assertFalse(report['pilot_gate']['passed'])

    def test_incomplete_duplicate_unknown_and_invalid_annotations_fail_closed(self):
        self.prepare_annotations()
        original = copy.deepcopy(self.payload)
        mutations = [lambda p: p['pairs'].pop(),
                     lambda p: p['pairs'].append(copy.deepcopy(p['pairs'][0])),
                     lambda p: p['pairs'][0].update(case_id='unknown'),
                     lambda p: p['pairs'][0].update(trial=True),
                     lambda p: p['pairs'][0].update(trial=3),
                     lambda p: p['pairs'][0].update(preference='shortest'),
                     lambda p: p['pairs'][0].update(utility_loss=0),
                     lambda p: p['pairs'][0].update(candidate_errors=['unknown']),
                     lambda p: p['pairs'][0].pop('candidate_errors'),
                     lambda p: p['pairs'][0].pop('notes'),
                     lambda p: p.update(manifest_sha256='0' * 64),
                     lambda p: p.update(responses_sha256='0' * 64),
                     lambda p: p['judge'].update(kind='model'),
                     lambda p: p['judge'].pop('independence'),
                     lambda p: p['judge'].update(masked=1)]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                self.payload = copy.deepcopy(original)
                mutate(self.payload)
                result = self.decide()
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertFalse(result.stdout)

    def test_requires_complete_successful_response_pairs_bound_to_annotations(self):
        self.prepare_annotations()
        original = copy.deepcopy(self.response_rows)
        mutations = [lambda rows: rows.pop(),
                     lambda rows: rows.append(copy.deepcopy(rows[0])),
                     lambda rows: rows[0].update(case_id='unknown'),
                     lambda rows: rows[0].update(condition='unknown'),
                     lambda rows: rows[0].update(trial=True),
                     lambda rows: rows[0].update(response='  '),
                     lambda rows: rows[0].update(response=None),
                     lambda rows: rows[0].update(truncated=True),
                     lambda rows: rows[0].update(status='failed'),
                     lambda rows: rows[0].update(is_error=True),
                     lambda rows: rows[0].update(finish_reason='length'),
                     lambda rows: rows[0].update(error='provider failure')]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                self.response_rows = copy.deepcopy(original)
                mutate(self.response_rows)
                self.write_responses()
                self.payload['responses_sha256'] = hashlib.sha256(self.responses.read_bytes()).hexdigest()
                result = self.decide()
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertFalse(result.stdout)

    def test_strict_json_rejects_duplicate_keys_and_nonfinite_constants_in_all_inputs(self):
        self.prepare_annotations()
        manifest = self.manifest.read_text()
        responses = self.responses.read_text()
        for field in ('manifest', 'annotations', 'responses'):
            for nonfinite in (False, True):
                with self.subTest(field=field, nonfinite=nonfinite):
                    self.manifest.write_text(manifest)
                    self.responses.write_text(responses)
                    if field == 'manifest':
                        extra = ', "extra": NaN}' if nonfinite else ', "purpose": "personal_pilot_selection"}'
                        self.manifest.write_text(manifest.rstrip()[:-1] + extra)
                    elif field == 'responses':
                        lines = responses.splitlines()
                        extra = ', "extra": Infinity}' if nonfinite else ', "response": "forged response"}'
                        lines[0] = lines[0][:-1] + extra
                        self.responses.write_text('\n'.join(lines) + '\n')
                    self.payload['manifest_sha256'] = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
                    self.payload['responses_sha256'] = hashlib.sha256(self.responses.read_bytes()).hexdigest()
                    if field == 'annotations':
                        content = json.dumps(self.payload)
                        content = content.replace('"masked": true', '"masked": NaN' if nonfinite
                                                  else '"masked": false, "masked": true')
                        self.annotations.write_text(content)
                        result = subprocess.run([sys.executable, str(CLI), 'decide',
                            '--manifest', str(self.manifest), '--annotations', str(self.annotations),
                            '--responses', str(self.responses)], capture_output=True, text=True)
                    else:
                        result = self.decide()
                    self.assertEqual(result.returncode, 2)
                    self.assertFalse(result.stdout)
                    self.assertNotIn('Traceback', result.stderr)

    def test_independence_or_masking_unverified_keeps_result_ready_for_review(self):
        self.prepare_annotations()
        for independence, masked in [('unknown', True), ('not_independent', True), ('independent', False)]:
            with self.subTest(independence=independence, masked=masked):
                self.payload['judge'].update(independence=independence, masked=masked)
                report = json.loads(self.decide().stdout)
                self.assertFalse(report['pilot_gate']['passed'])
                self.assertTrue(report['pilot_gate']['selection_criteria_met'])
                self.assertEqual(report['pilot_gate']['status'], 'READY_FOR_REVIEW')

    def test_changed_manifest_is_rejected_by_existing_annotations(self):
        self.prepare_annotations()
        manifest = json.loads(self.manifest.read_text())
        manifest['cases'][0]['prompt'] = 'Changed expectation after judging'
        self.manifest.write_text(json.dumps(manifest))
        self.assertEqual(self.decide().returncode, 2)

    def test_decision_rejects_mutated_manifest_protocol_even_with_updated_outer_hash(self):
        self.prepare_annotations()
        original = json.loads(self.manifest.read_text())
        mutations = [lambda m: m['rule'].update(minimum_draft_wins=2),
                     lambda m: m.update(trials=[True, 2]),
                     lambda m: m['cases'][0].update(criteria=['Changed oracle']),
                     lambda m: m['arms']['candidate'].update(instructions='Changed candidate'),
                     lambda m: m['cases'][0].update(kind='control'),
                     lambda m: m['cases'].append(copy.deepcopy(m['cases'][0]))]
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                manifest = copy.deepcopy(original)
                mutate(manifest)
                self.manifest.write_text(json.dumps(manifest), encoding='utf-8')
                self.payload['manifest_sha256'] = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
                self.assertEqual(self.decide().returncode, 2)

    def test_freeze_requires_exactly_eight_distinct_cases_and_four_drafts(self):
        original = self.case_rows
        for rows, extra in [(original[:-1], []),
                            (original + [original[-1]], []),
                            (original, ['--draft-case', 'case-4']),
                            (original, ['--draft-case', 'unknown'])]:
            with self.subTest(count=len(rows), extra=extra):
                self.case_rows = rows
                self.write_cases()
                result = self.freeze(*extra)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.manifest.exists())


if __name__ == '__main__':
    unittest.main()
