# Style pilot: drafts, evidence and display

Status: offline implementation and inert candidates. No model-quality result or
native activation follows from this protocol. The existing release gate in
[rubric.md](rubric.md) remains unchanged.

The first hypothesis is narrow: keeping the current runtime while making `msg`
inherit the active mode and deliver autonomous drafts without duplicated
explanation reduces avoidable editing. A shorter general-purpose core is a
separate hypothesis. Prismantis display changes are another independent track.

## Evidence contract

Record model and effort, host version, instruction and resource hashes, source
revision, plugin options and collection limits. Distinguish `observed`,
`inferred` and `unknown`. A configuration file, a footer and a successful router
suggestion do not establish native loading or model adherence.

[interaction-cases.jsonl](interaction-cases.jsonl) is a synthetic **development**
corpus. It may be used for implementation and must not be described as a held-out
confirmation after it has influenced the candidate. Keep private historical
conversations under ignored `evals/local/`. Do not export them to a model judge.

For each confirmation case, freeze required facts, prohibited additions, the
number and kind of deliverables, and any exact payload. Cases with an incomplete
oracle stay diagnostic. Case validation checks structure, not truth.

## Offline response measurements

Use `scripts/response_metrics.py` on saved responses. Read its CLI help for text
and JSONL inputs and its annotation schema. It separates annotated drafts,
assistant prose, code, literal quotations, schemas and ambiguous text. The input
is preserved. A blockquote by itself does not identify a draft.

Annotate a draft explicitly before removing its outer quote wrapper for the
editorial check. Preserve genuine quotations and code inside the draft. Inspect
ambiguous or incomplete output manually. Word counts cannot certify fidelity,
French naturalness, copyability or semantic duplication. Do not change the
response format solely to simplify measurement.

For response JSONL, the existing harness exposes the same offline measurement:

```bash
python3 scripts/run_evals.py metrics /path/to/saved-responses.jsonl
```

Each JSONL object requires `response`. Existing fields such as `case_id`,
`condition` and `trial` are preserved as metadata. For an explicitly identified
draft, add source annotations with half-open Python Unicode character offsets,
not UTF-8 bytes or UTF-16 units. This synthetic example spans all 21 source
characters, including its quote marker and newline:

```json
{"case_id":"offline-example","trial":1,"condition":"candidate","response":"> Les tests passent.\n","annotations":[{"start":0,"end":21,"kind":"draft","unwrap_blockquote":true}]}
```

The draft's content view is `Les tests passent.` followed by the newline. Its
source text stays unchanged. `fidelity` and `cost` remain `NOT_MEASURED`.
Annotations are human attribution, not proof that the facts are true. For a
declared schema response use `output_schema: true`, and for known truncation use
`truncated: true`. Invalid offsets, overlapping annotations and malformed JSON
fail without a partial batch report.

Apply three separate measures:

| Measure | Unit | Interpretation |
| --- | --- | --- |
| Generated text | Response, assistant prose and each draft | Distinguish useful content from repeated explanation |
| Visible display | Rows at a fixed width, expanded/collapsed state | Evaluate Prismantis without claiming token savings |
| Completion effort | Usable first response, required edits and follow-up turns | Detect brevity that creates additional work |

Count failed, refused, truncated and missing responses as outcomes. Never record
missing text as a successful zero-word answer. Moving requested content into an
unsolicited file does not count as a concision improvement.

## First comparison

Prepare eight new confirmation tasks after freezing the draft candidate: four
draft tasks, including a batch, and four controls covering status/diagnostic,
explicit detail and conditional fidelity. Keep the eight development tasks
separate. Use three conditions on identical facts, model and effort:

1. A simple concision instruction with the common task constraints.
2. The current runtime reproduced from frozen files.
3. That runtime with only the candidate draft contract changed.

Two repetitions per task produce **48 planned responses**, before retries. This
is a screening experiment, not statistical proof of equivalence or superiority.
An injected-text experiment does not reproduce host instruction priority or
native skill loading. Do not include Prismantis in this text comparison.

The historical actor, factual-certainty, exact-command and concurrent-rollback
families need targeted confirmation too. If authorized, reserve four cases × two
conditions × two repetitions, another 16 planned responses. Include that reserve
in the shared budget before starting. Do not increase the allowance on failure.

`run_evals.py run` requires an explicit budget. Every attempt and condition using
the same output shares the recorded spending allowance. The provider-side limit
must be checked separately: a post-call accounting check cannot prevent every
last-call overrun. Unknown cost blocks continuation. This protocol authorizes
**zero dollars** and provides no command that silently starts a model campaign.

## Personal-pilot decision

`scripts/pilot_decision.py` freezes a two-condition contrast and checks separate
human pair annotations. Read `freeze --help` and `decide --help` for the precise
schema. Bind the judged evidence to the frozen manifest hash. A simple-instruction
contrast and a current-runtime contrast require separate decisions.

`freeze` requires the full case file, four `--draft-case` identifiers, both arm
labels, both instruction files and a new output path. `decide` requires the frozen
manifest, the human annotations and the actual response JSONL. The annotations
bind both file hashes. The tool rejects missing or duplicate pairs, empty or
declared incomplete responses and ambiguous JSON keys. A report binds the supplied
files. It does not authenticate a model call or the judge's declarations.

For a three-condition campaign, preserve the complete 48-response source and its
attempt ledger. Create a deterministic two-condition projection for each contrast
before `decide`, which expects exactly 32 responses. Do not select only favorable
cases or hide failed attempts when preparing that projection.

The versioned pilot rule is deliberately different from a release qualification:

- Require all eight cases and both trials, with no duplicate or unknown result.
- Any candidate error on a required fact, actor, condition, authorization or
  critical payload blocks adoption. No weighted average offsets that error.
- A case wins if at least one repetition favors the candidate and neither favors
  the reference. Require wins on at least three of the four draft tasks.
- No task may lose utility. Controls may tie. A draft contract is not expected to
  improve unrelated controls.
- Declare judge identity, masking and independence. An exploratory review must
  not be reported as independent evidence.

These are proposed product-selection thresholds fixed before generation, not
empirically calibrated effect sizes. If the simple instruction does as well,
prefer the lighter solution. Do not revise the rule to rescue a failed candidate.
The pilot report never substitutes for the existing `release_gate`.

## Native confirmation and distribution

Use [NATIVE-STYLE-CHECKS.md](NATIVE-STYLE-CHECKS.md). A candidate build can establish
packaging and routing. A separate native session must establish the behavior on
each host. Keep a general core change conditional on residual defects or a
quality-preserving reduction in instruction load. It needs its own fixed contrast.

Before shared activation, inventory preimages, build and test outside live paths,
present the exact scoped diff and approval digest, wait for the matching approval,
then recheck live preimages. Preserve concurrent edits. A rollback restores only
targets still matching expected postimages and verifies a fresh session.

Observe twenty consecutive eligible real tasks for a two-host personal pilot,
ten per host. Record first-response usability, style corrections, factual
corrections, turns and cost where available. Do not select only complaints or
manufacture tasks to finish the counter. A proposed maintenance criterion is at
least sixteen of twenty usable without style correction and no critical
regression. This uncontrolled follow-up describes adoption, not a causal gain.

Public distribution additionally needs the existing qualification, packaged
resource checks, versioned artifacts, both host install paths and redacted public
evidence. Personal preferences and private transcripts stay out of the package.
