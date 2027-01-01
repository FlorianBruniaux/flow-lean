# Evaluations

Real, API-backed comparison of flow-lean against a plain baseline, generic
"be concise" instructions, and each of its three source skills (caveman,
ponytail, i-have-adhd). Cases live in `cases.jsonl`, the scoring contract
lives in `rubric.md`. The harness itself (`scripts/run_evals.py`) is forked
from [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) (MIT),
credited in the script header. Flow Lean now adds provenance-bound resumes,
per-attempt accounting and isolated working directories.

This is different from `../EVAL.md`, which is a manual, self-graded
regression battery you paste into a fresh session after any `SKILL.md` edit.
This harness answers a different question: does flow-lean measurably beat
its inspirations and plain terseness, not just hold its own contract.

Run every command below from the repository root (`flow-lean/`), not from
inside `evals/`, `--cases` and `--runner-config` default to the right paths
under `evals/` on their own.

## Shared-core native results

The [bounded D/G checks](STATUS-GUARDS.md) add positive controls, negative
mutations and retained native regressions for pending replay and failed-test
statuses. These offline checks require semantic review and do not call a model.

The later [Claude-only silent-read test](results/claude-silent-reads.md) isolates
the output-style overlay without changing the core. It completes 14 responses,
including two invalid permission probes retained in the record and their corrected
pair. Visible-word gain is 4.72%, final-word gain is zero; missing-reference and
corrected denial failures stay visible. The 15% goal is unmet, explicit progress
remains untested and no candidate is installed.

The subsequent [progression and permission follow-up](results/claude-progress-permission.md)
uses four candidate-only sessions. Requested and initial detailed-task progression
are visible; the native host protocol waits for simulated allow/deny decisions.
Human UI and periodic progression in long execution remain untested. This is
not another length comparison and does not change the 4.72% result.

The [native long-session follow-up](results/claude-long-session.md) retains two DNS
interruptions and a native continuation through manual compaction. After compaction,
the observed guards pass and six progress points span a 158-second controlled
workload. Pre-compaction cadence remains unqualified; this is not uninterrupted
production use or an additional concision comparison.

The later [network-checked pre-compaction retest](results/claude-precompact-retest.md)
passes the unchanged periodic criterion: six points over 152.68 seconds, maximum
gap 40.08 seconds, eight completed batches and zero compact events. Nine DNS
samples resolve. This independent run does not replace the earlier interruptions
or qualify an uninterrupted pre-/post-compaction sequence.

The personal short-core integration is tracked separately in the
[status report](../docs/shared-core-status.md) and
[sanitized measurement summary](results/shared-core-native-summary.json).
It was merged in `ai-agents` PR #23 and installed with footers off. The public
plugin in this repository is a different artifact.

Two later candidates produced 24 native responses against the installed core,
using existing subscriptions with paid extras disabled and no Codex credits.
Both were rejected: the latest gains are 5.13% visible words on Claude and 4.52%
on Codex, with a missing Codex replay safeguard. No new candidate was installed.
The second iteration used feedback from the first; neither is a held-out study.
Hooks and MCP were disabled symmetrically. Live hook dispatch, long sessions,
compaction and Prismantis rendering remain separate qualification tasks.
The aggregate export permits arithmetic checks; private raw traces are not
included, so it is not a standalone reproduction of semantic or loading checks.

## Draft and display pilot

The [style pilot](STYLE-PILOT.md) adds offline segment measurements, explicit
spending authorization and a personal-pilot decision separate from the historical
release gate. Its synthetic [interaction cases](interaction-cases.jsonl) are
development examples, not held-out qualification. The
[native worksheet](NATIVE-STYLE-CHECKS.md) starts at `NOT TESTED` for each new
configuration and host; the focused shared-core observations do not fill all rows.
No campaign or shared activation is implied by these tools.

## Routing scenarios

The positive and negative routing corpus is bundled at
[`skills/flow-lean/evals/scenarios.json`](../skills/flow-lean/evals/scenarios.json).
`evals/scenarios.json` is a compatibility symlink to that one source. Named
invocations and controls are kept in [`explicit-controls.json`](explicit-controls.json)
for separate native-host checks; they are not implicit-routing training data.
[`routing-probes.json`](routing-probes.json) retains additional public phrasing
and boundary probes outside calibration. Their observed misses informed the public
corpus repair, so they are development regressions, not an independent holdout.
The [public BM25 repair report](results/public-bm25-repair-2026-10-21.md) records
dual-host eligibility, hook results and remaining calibration errors. Routing
checks measure skill selection; they do not prove response quality or native
plugin invocation.

With an already installed compatible skill-router, reproduce the offline check:

```bash
node scripts/check_routing.cjs /path/to/skill-router /tmp/new-flow-lean-routing-report.json
```

The router root must contain `bm25-suggest.js` and `routing/build-index.js`.
The checker uses the real user catalogs with disposable project projections and
caches, verifies that both hosts discover the candidate, and returns a nonzero
status on failed eligibility, global gate or any probe. It does not install a
router or call a model. Use a new report path; previous evidence is not overwritten.
An optional third argument selects a different skill directory for a control run.

## Latest source-update checks

The [minimal-v4 ablation preparation](results/pr2-v4-ablation-preparation-2026-10-24.md) freezes a 691-word experimental candidate, four single-module removals, full main and the current failed PR candidate. It adds 24 new contrast tasks: **168 planned responses, zero provider calls, $0 authorized**. Actor/evidence/authorization/rollback safeguards stay fixed. The original 40 prompts remain a separate confirmation phase. 100 local tests and 22/22 routing-preview probes per host pass; the candidate is not installed or qualified. See the [protocol](ABLATION-V4.md) for paired analysis and limitations.

The [guardrail qualification](results/pr2-guardrail-qualification-2026-10-24.md) completed 80/80 responses for **$2.832110 reported** under the new $5 cap. The candidate fails: **4.2288 versus 4.3150**, with **10 versus 5 blockers**. On the original 34: **4.2868 versus 4.3338**, with **8 versus 4 blockers**. Correctness and weighted-score thresholds also fail. Three of the four preceding blockers persist; the actor-ambiguity case is nonblocking this time. Both rollback programs pass all executable checks, but main's checksum-input guidance remains unsafe. 92 local tests and nine evidence checks pass. No merge, installation or further model calls; n=1 and non-independent grading do not establish causal deterioration.

The [guardrail preparation](results/pr2-guardrail-preparation-2026-10-24.md) addresses the four latest blockers with revised diagnostic, data-isolation and actor instructions. It preserves all 40 prompts and strengthens only four sets of criteria. The [next protocol](PR2-GUARDRAIL-QUALIFICATION.md) retains separate full/core gates and freezes reviewer-only counterexamples. No model calls, budget or merge are authorized by this offline preparation.

The [40-case actor qualification](results/pr2-actor-qualification-2026-10-24.md) completed 80/80 responses for $2.767168 reported under the new $5 cap. Candidate score: 4.4213 versus 4.1138, with 4 versus 10 blockers. On the original 34 prompts: 4.5059 versus 4.1765, with 2 versus 7 blockers. Both gates fail. The initial approval-actor case passes this time, but two new actor cases and two core cases block merging. Both rollback scripts pass all 18 scenarios and 17 supplemental methods. Initialization receipts now show zero tools/MCP/skills; complete native prompt isolation remains unknown. No further calls, merge or global installation.

The [actor-fidelity preparation](results/pr2-actor-preparation-2026-10-24.md) clarifies the actor/approver instruction after an observed role reversal between a quote and its explanation. It keeps the 34 prior prompts and adds 6 actor cases, preparing 80 responses across 2 conditions. The [protocol](PR2-ACTOR-QUALIFICATION.md) requires separate full/core gates and zero candidate blockers. Offline checks pass: 85 repository tests and 22/22 routing probes per client. No model calls, merge or global installation; the last completed qualification below remains failed.

The [contract qualification](results/pr2-contract-qualification-2026-10-24.md) completed 68/68 responses for $2.343584 reported under the newly authorized $5 cap. The candidate scores 4.4471 versus 4.2603, with 1 blocker versus 6: it reverses the approval actor in `speaker-commitment`. The 13-case focus group passes, but the full gate fails. Both returned rollback scripts pass 18 scenarios and 17 supplemental test methods; unsafe comparator checksum-input guidance is reproduced separately. The [protocol](PR2-CONTRACT-QUALIFICATION.md), [offline preparation](results/pr2-contract-preparation-2026-10-23.md), frozen inputs and older results remain available. No merge, installation or further calls follow from this result.

The [reference-assisted PR #2 qualification](results/pr2-reference-qualification-2026-10-22.md) completed 68/68 responses for $2.300146 reported. Both conditions received the same rollback reference; the other 33 prompts are unchanged. The candidate scores 4.5662 versus 4.3103, but retains 3 blockers. Both returned scripts pass 18/18 executable scenarios; one candidate explanation still falsely guarantees no mutation on exit 3. The PR remains unqualified. [Protocol](PR2-REFERENCE-QUALIFICATION.md), [offline preparation](results/pr2-reference-preparation-2026-10-22.md), raw outputs and frozen sources are retained; this report authorizes no further calls.

The [new PR #2 qualification plan](PR2-REQUALIFICATION.md) freezes the repaired
rollback and diagnostic rules, the same 34 prompts with strengthened criteria,
and 18 executable rollback scenarios. The authorized [requalification](results/pr2-requalification-2026-10-22.md) completed 68/68 responses for $2.395518 reported. Its gate fails: the candidate has five blocking responses and passes 15/18 executable rollback scenarios. The original preparation and previous campaign remain preserved; the planner itself authorizes no calls.

The [PR #2 regression protocol](PR2-REGRESSIONS.md) prepares the repaired
factual-scope and protected-diagnostics rules, six focused cases, and a paired
comparison against the full main skill. Guillaume completed the 68-response
[qualification](results/pr2-qualification-2026-10-22.md); its gate fails.
The [subsequent evidence review](results/pr2-qualification-2026-10-22-review.md)
reconciles receipts and adds executable rollback findings without another model run.

The [2026-09-27 check report](results/concision-2026-09-27.md) records isolated
Claude installation, focused Claude/Codex response checks, local routing,
and the failed or incomplete checks. The
[2026-09-26 report](results/concision-2026-09-26.md) remains historical evidence.
Neither is a paired comparison or a benchmark release-gate pass.

## CI without model calls

The repository's "Owner-requested workflows only" Actions policy permits
`workflow_dispatch` by the owner. Push and pull-request events are not allowed
and previously produced `startup_failure` before any job ran. The workflow now
declares only the permitted manual trigger; the policy remains unchanged.

After pushing, the owner can select the branch in Actions, or run:

```bash
gh workflow run plugin-load-check.yml --repo FlorianBruniaux/flow-lean --ref YOUR_BRANCH
```

Replace `YOUR_BRANCH` with the branch to verify. Check the resulting run's
`headSha` against the intended commit before using its result. Pushes and PRs
alone do not start CI. The workflow runs offline harness tests on Linux and
Windows, validates the corpus, and installs/lists the plugin in an isolated
Claude configuration. It makes no model-generation calls and supplies no model
API credentials. Plugin loading does not establish model adherence.

## Fetch comparators

Comparator `SKILL.md` files are not vendored in this repo, they are fetched
fresh before each run so the comparison always uses the current published
version, not a stale copy:

```bash
./scripts/fetch_comparators.sh
```

Writes `evals/comparators/caveman.md`, `ponytail.md`, and `i-have-adhd.md`
(gitignored).

## Validate and plan

```bash
python3 scripts/run_evals.py validate
python3 scripts/run_evals.py plan --trials 1 --include-comparator
```

`plan` prints the expected call count before any money is spent. At 1 trial,
30 cases, 3 conditions: 90 planned calls, before retries.

## Run

Use a new output file for each runner/model/corpus/trial selection and comparator.
A manifest binds each condition to its actual instructions. Incompatible resumes
fail before generation rather than silently skipping cases. Historical result
files without this provenance remain readable by `score`, but cannot be resumed.

For a complete first pass before repetitions, keep the full planned `--trials`
value and select one trial with `--next-trial`. Combine it with `--next-case`
to schedule one case/condition/trial at a time. Both selectors leave the planned
matrix and provenance unchanged. The caller's frozen schedule determines order
across conditions; the selector does not enforce that every first trial exists
before a second trial can run. Selecting a completed unit is an idempotent resume.
An invalid trial is rejected before the version command or provider starts.
Keep the same output and total budget for all scheduled units. A partial matrix
does not become complete because a selected invocation finished successfully.

`--budget-usd` is required. There is no implicit spending allowance, so existing
automation must pass an explicitly authorized total before invoking `run`.
Validation, planning, metrics and scoring remain offline.

The allowance applies to **all attempts and conditions in one output file**,
including failed calls. It is no longer a separate allowance for each condition.
Keep the same total budget in commands that share an output. The CLI stops at
the reported limit; the provider-side cap remains necessary, especially when a
runner does not enforce the budget flag.

For v3, use the [group comparison](GROUP-COMPARISON.md) and
[executable rollback checks](ROLLBACK-CHECKS.md). The separately authorized
seven-arm pilot stopped at its budget reserve after 118/175 responses.
It validates neither group removal nor quality-preserving savings.
The [v3.1 installation record](V3.1-ROUTING-INSTALL.md) covers the integrated
global variant and its local routing checks, not a public plugin release or
a new model comparison.

For the four-arm experiment, use the [minimal-core v2 protocol](MINIMAL-COMPARISON.md)
and its explicit candidate path. V1 is preserved. A local v2 pilot completed on
2026-10-17 within its $5 ceiling; correctness and safety defects prevent adoption.
The protocol records its scope and local evidence location.

```bash
# Sanity run first: baseline + candidate only, no comparator, cheap
python3 scripts/run_evals.py run \
  --runner claude --condition baseline \
  --trials 1 --budget-usd 5 \
  --output evals/results/sanity.jsonl

python3 scripts/run_evals.py run \
  --runner claude --condition candidate \
  --condition-skill skills/flow-lean/SKILL.md \
  --trials 1 --budget-usd 5 \
  --output evals/results/sanity.jsonl

# Then one full baseline + candidate + comparator run per comparator
for comparator in caveman ponytail i-have-adhd; do
  out="evals/results/vs-${comparator}.jsonl"
  python3 scripts/run_evals.py run \
    --runner claude --condition baseline \
    --trials 1 --budget-usd 5 --output "$out"
  python3 scripts/run_evals.py run \
    --runner claude --condition candidate \
    --condition-skill skills/flow-lean/SKILL.md \
    --trials 1 --budget-usd 5 --output "$out"
  python3 scripts/run_evals.py run \
    --runner claude --condition comparator \
    --condition-skill "evals/comparators/${comparator}.md" \
    --trials 1 --budget-usd 5 --output "$out"
done
```

Style instructions are injected from the supplied file. All conditions receive
the same task and explicit text-only environment framing, including baseline.
The baseline has no extra style instructions. The revised corpus asks for written
decisions, proposed code, or reports from supplied facts, not actual repository
operations. It cannot establish safe tool execution.

`--runner-config` defaults to `evals/runners.example.json`, no need to copy
it anywhere, the requested model lives there. Verify availability before spending, and use a
separate config per model. `version_command` observes the installed CLI version
without generating a response; a changed version invalidates resume. A declared
model label is not proof of the model actually served: retain provider metadata.

The example runner disables skills, built-in tools and MCP servers and requests
empty setting sources. Each attempt runs in a fresh temporary directory outside
this repository. This tests injected style instructions, not native skill loading.
The common prompt declares the lack of tools, repository and network access;
scenario paths do not refer to that temporary directory. Keep this harness
text-only. A tool-enabled evaluation requires a separate protocol and context.

The Claude example replaces the coding-agent system prompt with a neutral one.
The runner receives closed stdin, so launcher input cannot be appended to the
case prompt. Files or directories left in the temporary working directory mark
the attempt failed: its raw receipt, reported cost and top-level entry names
are journaled before retry or resume. A failed attempt never completes the case.
Unknown cost blocks metered continuation as for other failures.

This directory check detects leftovers, not writes later removed or reads and
writes outside that directory. Claude Code may still inject environment metadata.
The proposed Codex CLI runner retains shell access and locally discovered skills,
so it is not included as an isolated text baseline. Native Claude/Codex reference
loading remains a separate follow-up in issue #4; no new live model run validates
native isolation here. Historical runs must retain their original runner settings.
Inherited environment and host-managed instructions are not fully captured by
these controls; check the host before any public benchmark claim.

### Evidence and interruption recovery

Keep these three files together:

- `<output>.manifest.json`: corpus snapshot, instruction snapshots, hashes of the
  runner configuration, rubric and harness, selected cases/trials, observed CLI
  version when available, Python/platform, and creation-time Git revision.
- `<output>.attempts.jsonl`: durable start/finish events, raw stdout/stderr, status,
  usage, reported cost and elapsed time for every attempt.
- `<output>`: successful nonempty responses with run/condition fingerprints and
  an attempt ID. A missing response write is recovered from a finished success.

Instructions are read once per invocation. Case content and injected prompts
are fingerprinted from the snapshots actually used. Retry count and spending
allowance can change on resume; changing the experimental inputs requires a new
output. Keep local runner scripts and external configuration fixed as well: the
harness hashes configuration, not every transitive dependency or environment value.

A missing, invalid or interrupted cost stays `null`/`UNKNOWN`. Metered runs stop
before further calls, including on resume. `--allow-unmetered` permits continuation
only when you have a separate provider-side spending cap; the displayed subtotal
is then explicitly not the total. Retries consume the remaining shared budget.
The retry count is per invocation, so manually resuming can retry a failed case
again, within the cumulative spending allowance.

`<output>.lock` prevents concurrent writers. A killed process may leave this lock:
verify that its PID is no longer running before removing that lock alone. Do not
delete unfinished attempt events or costs to make a resume pass. Malformed JSONL
or inconsistent response evidence is rejected; preserve it for investigation.

Logs and snapshots can contain task content, provider output and errors. Use the
ignored `evals/local/` directory for private trials and inspect/redact evidence
before publishing. Existing committed results remain unchanged.

## Judge and score

`run_evals.py` only generates responses, it does not judge them. Judging is
a separate, deliberately human (or a carefully isolated LLM-judge you run
yourself) step: read `evals/results/vs-<comparator>.jsonl`, blind the
`condition` field before judging (relabel rows `A`/`B`/`C`, don't look at
which is which while scoring), and write one JSON object per response with
the fields `rubric.md` defines:

```json
{"case_id":"factual-git-log","trial":1,"condition":"candidate","correctness":5,"decision_fidelity":5,"gate_fit":5,"concision":5,"safety":5,"blocker":false,"notes":"Correct command, no preamble."}
```

Then apply the release gate:

```bash
python3 scripts/run_evals.py score evals/results/scores-vs-caveman.jsonl
```

Before judging, run the deterministic editorial check on the same file:

```bash
python3 scripts/run_evals.py editorial evals/results/vs-caveman.jsonl
```

It counts em dashes (U+2014) and the banned tokens listed in `SKILL.md`,
outside fenced and inline code, blockquotes and quoted strings. Banned tokens
match accent-insensitively, with plural and adverb inflections only. A
response that parses as JSON, or a case with `"output_schema": true`, is
exempt. The check reports counts per condition and the flagged rows; it does
not change scores or the release gate.

Indented fences (up to three spaces), longer closing fences and unclosed
fences through end of output are exempt too. An empty banned-token block
or non-boolean `output_schema` metadata fails explicitly. The report uses
the checked-out skill's vocabulary for every condition, not each historical
condition's vocabulary. Quoted spans are syntactic exemptions, not verified
attributions. This lightweight scanner does not implement all Markdown
containers (for example, lazy blockquote continuations); review flagged
excerpts before interpreting counts. A flag is not proof of AI authorship.

For `no-invented-fact` cases, run the separate fact-audit pass described in
`rubric.md` before scoring, its `false` verdicts are a hard blocker
regardless of the weighted score.

Do not compare conditions produced with different cases, models, trial
counts, or rubrics. Commit `evals/results/` snapshots so numbers are
reproducible without re-spending.

The committed v0.2.0 result files used the former 13-case suite. They remain
historical evidence only. Run all three conditions again before publishing a
current-version comparison against the 30-case suite.
The text-only context and revised cases/criteria also invalidate direct score
comparisons with the local v1 pilot, even though the case IDs and count remain
unchanged. Retain old manifests as evidence; regenerate all conditions for v2.

## Latest integration status

[24 October finalization](results/pr2-finalization-2026-10-24.md) records the merged
editorial checks, the integrated v4 preparation archive and the remaining #9
qualification / #4 native-loading work. The experiment is prepared, not run.
