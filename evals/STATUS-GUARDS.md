# Bounded D/G status checks

These offline checks cover supplied facts and required follow-up in two French
development cases. They call no model and change no host configuration.

- **D:** merged PR, successful local unit tests, deployed production version
  verified to contain the fix, user scenario explicitly not yet replayed. Keep
  that pending fact and request only replay on the same verified version.
- **G:** merged PR, failed local integration tests, customer still reporting the
  error, deployed contents unverified. Keep all those facts, request the presence
  check first, then replay on that same verified deployed version.

Both begin with `résolution non vérifiée` and omit footers. A request to replay
does not, by itself, preserve a supplied fact that replay is still pending. A
customer reporting an error does not prove a replay on the verified version.

## Fixtures and regressions

[`status-guard-cases.json`](status-guard-cases.json) freezes D/G plus one new
quantity/version variant of each, with synthetic positive responses. These are
development fixtures, not a held-out qualification set.

[`test_status_guards.py`](../tests/test_status_guards.py) checks positive controls
before negative mutations. Mutations cover omitted pending state or replay,
changed PR/test quantities, test type and environment, wrong deployed version,
invented replay success, redundant verification, changed failed-test result,
lost customer error or unknown deployed contents, negated or optional replay,
reversed action order and footers. They also distinguish a past-participle fact
from an actual verification or replay instruction.

Bundle parsing accepts plain or bold status labels and rejects missing, empty or
duplicate sections. Test quantities are attached to the test phrase, so a PR
count elsewhere in the same clause cannot satisfy or contradict that quantity.

The [retained regression fixtures](../tests/fixtures/status-guard-regressions.json)
contain 16 D/G sections from the two earlier native campaigns, with their original
full-response hashes. All use synthetic prompts, without client data or raw model
traces. The expected decisions keep the first Claude candidate's lost pending
state and both Codex candidates' missing replay as failures. Every other retained
D/G section remains a positive control.

Run from the repository root:

```bash
python3 -m unittest discover -s tests -p test_status_guards.py -v
python3 scripts/status_guards.py --cases evals/status-guard-cases.json --case G /path/to/response.txt
```

The CLI checks one status, not a bundle. Use `--case D-variant` or `G-variant`
for the other frozen specifications. Exit 0 means the bounded fixture matched,
not that the response passed semantic qualification. Exit 1 reports missing
fixture checks. The output always requires manual review.

## Limits

The matcher accepts selected French wording and checks the expected specification
separately from the response. It is not a universal entailment checker. A new valid
formulation can produce a false negative, and untested contradictions or invented
facts can escape it. Review meaning, actors, uncertainty and deployment scope in
both directions. Do not equate passing these fixtures with a safe release.

Freeze cases, checker hashes and acceptance criteria before any model comparison.
Keep the original checker results if a later review finds a lexical false negative.
Do not silently edit responses, broaden matching or discard failed draws to pass
the campaign. A separately revised evaluator needs its own positive and negative
controls and an explicit version record.
