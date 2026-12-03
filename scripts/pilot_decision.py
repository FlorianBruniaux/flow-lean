#!/usr/bin/env python3
"""Freeze and judge a personal pilot contrast offline, never a release gate.

Run ``freeze`` before generation or annotation. It snapshots all eight cases,
their criteria, both arms' full instructions, two trials and the selection rule.
It refuses to overwrite an existing manifest. Preserve its SHA256 externally
before judging: a local file and its hash do not prove chronological ordering.

``decide`` requires exactly 32 nonempty response rows (eight cases, two trials,
two frozen arm labels in ``condition``), with no declared failure or truncation.
It consumes annotations with ``manifest_sha256``, ``responses_sha256``, ``judge``
and ``pairs``. Judge fields are ``id``, ``kind="human"``, ``independence``
(independent/not_independent/unknown) and boolean ``masked``. Each of exactly
16 pairs has ``case_id``, integer ``trial`` (1 or 2), ``preference``
(candidate/tie/reference), boolean ``utility_loss``, ``candidate_errors``
(codes: missing_fact, invented_certainty, actor_changed, condition_changed,
authorization_changed, critical_command_changed, deliverable_failure) and
nonempty ``notes``. Human identity,
independence and masking are declarations, not authenticated observations.

A case wins with at least one candidate preference and no reference preference
in its two trials. Any reference preference or utility loss is a case loss.
Selection requires at least three of four draft wins, zero losses on all eight
cases, and no candidate eliminatory errors. Controls may tie. Missing,
duplicate, unknown or malformed pairs are invalid input. Insufficient masking
or independence leaves a quality-passing result READY_FOR_REVIEW. This is a
practical selection threshold, not statistical significance or release proof.
Valid reports exit 0 even when rejected. Invalid input exits 2. No model calls.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from eval_runtime import digest
from run_evals import validate_cases


RULE = {
    'case_win': 'at_least_one_candidate_preference_and_no_reference_preference',
    'case_loss': 'any_reference_preference_or_utility_loss',
    'minimum_draft_wins': 3,
    'maximum_case_losses': 0,
    'maximum_candidate_errors': 0,
    'eliminatory_errors': ['missing_fact', 'invented_certainty', 'actor_changed',
                           'condition_changed', 'authorization_changed',
                           'critical_command_changed', 'deliverable_failure'],
}


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _keys(value, required, label):
    if not isinstance(value, dict) or set(value) != set(required):
        raise ValueError(f'{label}: expected exactly {", ".join(sorted(required))}')


def _unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f'Non-finite JSON constant: {value}')


def _json(content):
    return json.loads(content, object_pairs_hook=_unique_object, parse_constant=_reject_constant)


def _jsonl(content, label):
    rows = []
    for number, line in enumerate(content.decode('utf-8').splitlines(), 1):
        if line.strip():
            row = _json(line)
            if not isinstance(row, dict):
                raise ValueError(f'{label}:{number}: expected a JSON object')
            rows.append(row)
    return rows


def _instruction_arm(label, path):
    content = path.read_bytes()
    instructions = content.decode('utf-8')
    if not _text(label) or not _text(instructions):
        raise ValueError('Arm labels and instructions must be nonempty')
    return {'label': label, 'instructions': instructions,
            'sha256': hashlib.sha256(content).hexdigest()}


def freeze_manifest(cases, drafts, reference, candidate, reference_path, candidate_path):
    """Return a fixed protocol, with case/oracle and arm content bound by hashes."""
    errors = validate_cases(cases)
    if errors:
        raise ValueError('\n'.join(errors))
    if len(cases) != 8:
        raise ValueError('Pilot requires exactly eight distinct cases')
    if len(drafts) != 4 or len(set(drafts)) != 4 or not set(drafts) <= {c['id'] for c in cases}:
        raise ValueError('Select exactly four distinct known --draft-case IDs')
    if reference == candidate:
        raise ValueError('Reference and candidate arm labels must differ')
    bound_cases = [{**case, 'kind': 'draft' if case['id'] in drafts else 'control'} for case in cases]
    return {'schema_version': 1, 'purpose': 'personal_pilot_selection',
            'cases': bound_cases, 'cases_sha256': digest(bound_cases), 'trials': [1, 2],
            'arms': {'reference': _instruction_arm(reference, reference_path),
                     'candidate': _instruction_arm(candidate, candidate_path)}, 'rule': RULE.copy()}


def validate_manifest(manifest):
    _keys(manifest, {'schema_version', 'purpose', 'cases', 'cases_sha256', 'trials', 'arms', 'rule'}, 'Manifest')
    if type(manifest['schema_version']) is not int or manifest['schema_version'] != 1:
        raise ValueError('Unsupported manifest schema')
    if manifest['purpose'] != 'personal_pilot_selection' or digest(manifest['rule']) != digest(RULE):
        raise ValueError('Manifest purpose or frozen decision rule changed')
    if digest(manifest['trials']) != digest([1, 2]):
        raise ValueError('Manifest must declare exactly trials 1 and 2')
    cases = manifest['cases']
    if not isinstance(cases, list) or any(not isinstance(case, dict) for case in cases):
        raise ValueError('Manifest cases must be objects')
    errors = validate_cases(cases)
    if errors or len(cases) != 8 or digest(cases) != manifest['cases_sha256']:
        raise ValueError('Manifest cases or their content hash are invalid')
    if (sum(case.get('kind') == 'draft' for case in cases) != 4
            or sum(case.get('kind') == 'control' for case in cases) != 4):
        raise ValueError('Manifest requires four drafts and four controls')
    _keys(manifest['arms'], {'reference', 'candidate'}, 'Manifest arms')
    for arm in manifest['arms'].values():
        _keys(arm, {'label', 'instructions', 'sha256'}, 'Manifest arm')
        if (not _text(arm['label']) or not _text(arm['instructions'])
                or hashlib.sha256(arm['instructions'].encode('utf-8')).hexdigest() != arm['sha256']):
            raise ValueError('Manifest arm instructions or their content hash are invalid')
    if manifest['arms']['reference']['label'] == manifest['arms']['candidate']['label']:
        raise ValueError('Manifest arm labels must differ')


def _response_index(manifest, responses):
    labels = [arm['label'] for arm in manifest['arms'].values()]
    expected = {(case['id'], trial, label) for case in manifest['cases']
                for trial in manifest['trials'] for label in labels}
    indexed = {}
    for row in responses:
        if (not isinstance(row, dict) or not _text(row.get('case_id'))
                or type(row.get('trial')) is not int or not _text(row.get('condition'))
                or not _text(row.get('response'))):
            raise ValueError('Response rows need case_id, integer trial, condition and nonempty response')
        key = (row['case_id'], row['trial'], row['condition'])
        if key not in expected or key in indexed:
            raise ValueError(f'Unknown or duplicate response row: {key}')
        for field in ('truncated', 'is_error'):
            if field in row and (type(row[field]) is not bool or row[field]):
                raise ValueError(f'{key}: {field} must be false')
        for field in ('status', 'generation_status'):
            if field in row and row[field] not in ('success', 'complete', 'completed'):
                raise ValueError(f'{key}: generation is not complete and successful')
        for field in ('finish_reason', 'stop_reason'):
            if field in row and row[field] not in (None, 'stop', 'end_turn', 'stop_sequence', 'completed'):
                raise ValueError(f'{key}: unverified or incomplete generation stop reason')
        if row.get('error') or ('success' in row and row['success'] is not True):
            raise ValueError(f'{key}: generation error')
        indexed[key] = row
    if set(indexed) != expected:
        raise ValueError('Missing responses: all eight cases need both trials from both frozen arms (32 rows)')
    return indexed


def decide(manifest, annotations, manifest_sha256, responses, responses_sha256):
    """Validate complete paired human annotations and return only pilot eligibility."""
    validate_manifest(manifest)
    _keys(annotations, {'manifest_sha256', 'responses_sha256', 'judge', 'pairs'}, 'Annotations')
    if annotations['manifest_sha256'] != manifest_sha256:
        raise ValueError('Annotation manifest_sha256 does not match the frozen manifest')
    if annotations['responses_sha256'] != responses_sha256:
        raise ValueError('Annotation responses_sha256 does not match the response file')
    response_index = _response_index(manifest, responses)
    judge = annotations['judge']
    _keys(judge, {'id', 'kind', 'independence', 'masked'}, 'Judge declaration')
    if not _text(judge['id']) or judge['kind'] != 'human':
        raise ValueError('A named human judge declaration is required')
    if judge['independence'] not in ('independent', 'not_independent', 'unknown') or type(judge['masked']) is not bool:
        raise ValueError('Declare judge independence and boolean masking explicitly')
    pairs = annotations['pairs']
    if not isinstance(pairs, list):
        raise ValueError('pairs must be a list')
    expected = {(case['id'], trial) for case in manifest['cases'] for trial in manifest['trials']}
    indexed = {}
    for pair in pairs:
        _keys(pair, {'case_id', 'trial', 'preference', 'utility_loss', 'candidate_errors', 'notes'}, 'Pair')
        if not _text(pair['case_id']) or type(pair['trial']) is not int:
            raise ValueError('Pair needs a case ID and integer trial')
        key = (pair['case_id'], pair['trial'])
        if key not in expected or key in indexed:
            raise ValueError(f'Unknown or duplicate pair: {key}')
        if pair['preference'] not in ('candidate', 'tie', 'reference') or type(pair['utility_loss']) is not bool:
            raise ValueError(f'{key}: preference and boolean utility_loss required')
        errors = pair['candidate_errors']
        if (not isinstance(errors, list) or any(error not in RULE['eliminatory_errors'] for error in errors)
                or len(set(errors)) != len(errors) or not _text(pair['notes'])):
            raise ValueError(f'{key}: declare valid candidate_errors and nonempty notes')
        indexed[key] = pair
    if set(indexed) != expected:
        raise ValueError('Missing pairs: all eight cases must have both trials')

    outcomes = []
    for case in manifest['cases']:
        judgments = [{**indexed[(case['id'], trial)], 'response_rows_sha256': {
            role: digest(response_index[(case['id'], trial, arm['label'])])
            for role, arm in manifest['arms'].items()}} for trial in manifest['trials']]
        loss = any(row['preference'] == 'reference' or row['utility_loss'] for row in judgments)
        errors = [error for row in judgments for error in row['candidate_errors']]
        win = not loss and not errors and any(row['preference'] == 'candidate' for row in judgments)
        outcomes.append({'case_id': case['id'], 'kind': case['kind'],
                         'outcome': 'loss' if loss or errors else 'win' if win else 'tie',
                         'candidate_errors': errors, 'trials': judgments})
    draft_wins = sum(row['kind'] == 'draft' and row['outcome'] == 'win' for row in outcomes)
    case_losses = sum(row['outcome'] == 'loss' for row in outcomes)
    reasons = []
    if draft_wins < RULE['minimum_draft_wins']:
        reasons.append('Fewer than three of four draft tasks won.')
    if case_losses:
        reasons.append('At least one task lost utility, preferred the reference, or had an eliminatory error.')
    quality_passed = not reasons
    reviewed = judge['independence'] == 'independent' and judge['masked']
    if quality_passed and not reviewed:
        reasons.append('Independent, masked human review is not declared complete.')
    status = ('REJECTED' if not quality_passed else
              'ELIGIBLE_FOR_PERSONAL_PILOT' if reviewed else 'READY_FOR_REVIEW')
    return {'purpose': 'personal_pilot_selection', 'manifest_sha256': manifest_sha256,
            'responses_sha256': responses_sha256,
            'comparison': {role: arm['label'] for role, arm in manifest['arms'].items()},
            'judge': judge, 'judge_evidence': 'Identity, human review, independence and masking are declared, not verified.',
            'evidence_limit': 'Practical selection only. No statistical significance or release validation. '
                              'Manifest chronology, model execution, undeclared truncation and annotation authenticity are not verified.',
            'draft_wins': draft_wins, 'case_losses': case_losses, 'cases': outcomes,
            'pilot_gate': {'passed': quality_passed and reviewed, 'status': status,
                           'selection_criteria_met': quality_passed, 'reasons': reasons}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    freeze = commands.add_parser('freeze', help='Snapshot protocol before generation and judging, refusing overwrite')
    freeze.add_argument('--cases', type=Path, required=True, help='JSONL: exactly eight cases, full prompts and criteria')
    freeze.add_argument('--draft-case', action='append', required=True, help='Repeat for exactly four known case IDs')
    freeze.add_argument('--reference', required=True, help='Reference arm label for this paired contrast')
    freeze.add_argument('--candidate', required=True, help='Candidate arm label for this paired contrast')
    freeze.add_argument('--reference-instructions', type=Path, required=True, help='Full reference arm instructions')
    freeze.add_argument('--candidate-instructions', type=Path, required=True, help='Full candidate arm instructions')
    freeze.add_argument('--output', type=Path, required=True, help='New manifest JSON, preserve its SHA256 before annotation')
    decision = commands.add_parser('decide', help='Validate 16 human-annotated pairs, report pilot eligibility only')
    decision.add_argument('--manifest', type=Path, required=True)
    decision.add_argument('--annotations', type=Path, required=True, help='JSON envelope documented in top-level --help')
    decision.add_argument('--responses', type=Path, required=True,
                          help='JSONL: exactly 32 complete paired responses, bound by annotations.responses_sha256')
    args = parser.parse_args(argv)
    try:
        if args.command == 'freeze':
            manifest = freeze_manifest(_jsonl(args.cases.read_bytes(), str(args.cases)), args.draft_case, args.reference, args.candidate,
                                       args.reference_instructions, args.candidate_instructions)
            content = (json.dumps(manifest, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode('utf-8')
            with args.output.open('xb') as stream:
                stream.write(content)
            print(json.dumps({'manifest': str(args.output), 'manifest_sha256': hashlib.sha256(content).hexdigest()}))
        else:
            content = args.manifest.read_bytes()
            response_content = args.responses.read_bytes()
            report = decide(_json(content), _json(args.annotations.read_bytes()),
                            hashlib.sha256(content).hexdigest(), _jsonl(response_content, str(args.responses)),
                            hashlib.sha256(response_content).hexdigest())
            print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, OSError, UnicodeError, RecursionError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
