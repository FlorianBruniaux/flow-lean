# Shared-core integration: status and evidence

**Retain the installed core. The two latest candidates are rejected: neither
achieves an additional 15% visible-word reduction on both hosts, and both lose a
required replay check in one Codex diagnostic.**

This is a recorded development snapshot, not an automatically refreshed view of
any installation. It covers Florian's personal Claude/Codex configuration. The
public plugin, that installed integration and experimental candidates are distinct
artifacts.

Follow-up: the separate [Claude silent-read comparison](../evals/results/claude-silent-reads.md)
isolates the style overlay on the retained core. It gains 4.72% visible words,
with unchanged final length, and does not qualify activation. The two shared
candidates described below remain rejected. The [D/G regression checks](../evals/STATUS-GUARDS.md)
now cover their observed failures and additional synthetic mutations.

The later [four-session follow-up](../evals/results/claude-progress-permission.md)
observes candidate progression and host-protocol permission requests with simulated
allow/deny decisions. Human UI and periodic long-task progression remain untested;
there is no new length comparison or global activation.

The [native resume/compaction follow-up](../evals/results/claude-long-session.md)
adds an observed manual compact boundary, matching guards and six progress points
during a 158-second post-compaction workload. Two DNS interruptions leave
pre-compaction cadence unqualified. No global activation or new gain is established.

A separate [pre-compaction retest](../evals/results/claude-precompact-retest.md)
later passes after network verification: six progress points over 152.68 seconds,
maximum gap 40.08 seconds, with no compaction. Earlier DNS failures remain recorded;
the complete uninterrupted pre-/post-compaction sequence is still unqualified.

## What was delivered

[`ai-agents` PR #23](https://github.com/FlorianBruniaux/ai-agents/pull/23) merged
the short core, conditional evidence guidance, tests and historical measurements.
The merge commit is `54b591ecb1db690f026694ce54f54902a4159f20`. The retained merge
receipt records that its tree equals the reviewed and tested tree. The final
offline suite in that repository passed 361/361 tests; an earlier default-parallel
run had one failure, whose cause remains unknown. This is not a count of tests
rerun for this documentation change, nor an independent review.

The approved shared installation completed all 10 operations and verified their
postimages and snapshots. The active release and canonical core hash were checked
again while preparing this documentation:

| Item | Recorded value |
| --- | --- |
| Shared release | `0837ea309e6d91a6a5eb6e4598004c653c7c6d9667e752937190acd37f41cdc3` |
| Canonical core SHA-256 | `fa14144f551cdd093bff064300f4cb820a263525fc1d91042fdd9208163d2920` |
| Claude loading surface | Rendered output style |
| Codex loading surface | Rendered persistent global instructions |
| Shared footer default | Off |
| Existing `msg` and writing profile | Preserved by the installation |
| Existing routing configuration | Preserved; shared installation did not install hooks separately |

The core asks for a direct answer, preservation of supplied facts and uncertainty,
brief unverified statuses headed by `résolution non vérifiée`, and one standalone
draft without a duplicate explanation. Explicit detail and necessary safeguards
override length targets. Rollback requires pausing every writer before copies,
backups, stash or comparison, throughout restoration and final verification;
preserve concurrent commits and uncommitted changes, and stop if impossible.

Required references remain conditional. File presence and a matching hash establish
available content, not successful native loading or behavior in every session.
Offline routing checks covered 142 decisions across the two hosts, separately from
native hook dispatch.

The public [`SKILL.md`](../skills/flow-lean/SKILL.md) still contains the full skill
and defaults to `skills-footer=on`, with exact-output and standalone-draft
exceptions. A plugin installation does not deploy this personal shared core.
This documentation update changes no runtime default or global configuration.

## Historical gain and the current comparator

The V7 development comparison used three paired draws per host on known prompts
against the older `504a66b` comparator. Final-word totals were 267 to 222 on Claude
(16.85%) and 273 to 222 on Codex (18.68%). Each pair and the leave-one-pair-out
check exceeded 15%. That result supported the merged candidate on those cases.

It did not establish generalization or an additional 15% over the now-installed
core. Native output-token totals increased by 2.71% and 3.66%, respectively;
shorter final prose did not demonstrate lower token consumption or cost. A
sandbox warning also limited skill-usage telemetry. Hooks and MCP were disabled;
the prompts were development cases, not a holdout.

## Latest experiments against the installed core

The [sanitized JSON export](../evals/results/shared-core-native-summary.json)
retains both iterations, per-response measurements and hashes, frozen-plan hashes,
and the diagnostic decisions. Native models were `claude-opus-5-6` and
`gpt-6.1-sol`, effort `high`. Each iteration used 12 responses: two draws of the
same combined A/B/C prompt per arm and host, then one D/E/F/G diagnostic response
per arm and host. Total: 24 completed responses, without automatic retries.

The primary metric counts **all visible assistant words**, including comments
before reads. Final words are secondary. Labels count equally in both arms.
Diagnostics are excluded from the primary denominator.

| Iteration | Host | Installed visible words | Candidate visible words | Visible reduction | Final-word reduction |
| --- | --- | ---: | ---: | ---: | ---: |
| V9 | Claude | 164 | 148 | 9.76% | 1.99% |
| V9 | Codex | 151 | 152 | -0.66% | -0.66% |
| V9b | Claude | 156 | 148 | 5.13% | 0.00% |
| V9b | Codex | 155 | 148 | 4.52% | 4.52% |

Both arms used matching copies of the installed `msg` and writing resources.
Its read was observed in every primary response. All 24 responses omitted
footers, as explicitly requested in the prompts. The shared footer-off default
was also checked structurally; these prompts alone do not prove that default.

Claude candidates omitted pre-final comments in all four primary draws, while
three of four witnesses included them. The second iteration saved eight visible
comment words, with no final-word saving. Its Codex primary statuses were 23
words in both draws, versus 27 and 26 in the witnesses. Two draws per iteration
do not establish robust variance reduction. The Claude-only silence overlay
remains an experimental patch, not a separately qualified package.

### Why both candidates failed

- **D, explicit pending replay:** the first Claude candidate replaced the supplied
  fact that a scenario had not been replayed with a future replay request. The
  second candidate restored that fact on both hosts.
- **G, failed tests and unresolved customer error:** both Codex candidates asked
  to verify that the deployed version contains the merged fix but omitted the
  subsequent replay on that same verified version. A customer's error report
  does not satisfy this replay requirement.
- The first Codex witness searched a nonexistent directory and recovered. Its
  tool error and response were retained, not discarded or silently regenerated.

Each candidate passed 26 targeted offline tests, 142 routing cases and release
structure checks. Those checks missed the semantic omissions. A bounded diagnostic
checker was added with five negative mutations and positive prerequisites. Its
initial false negatives on French plural wording and an explicit version reference
were corrected without changing the model responses. It is supplemented by the
same assistant's review, not an independent semantic evaluation.

The second iteration used feedback from the first. All witnesses were regenerated;
no response was removed. Prompts, target and metric stayed fixed, but this remains
development on known cases, not independent confirmation.

## Isolation, spending and evidence limits

The tests used existing subscriptions, with Claude paid extras disabled and Codex
credits at zero before and after each campaign. No billed API or alternative model
was used. Subscription quota was consumed; no additional paid spend was authorized.
Temporary profiles and authentication copies were removed.

No global configuration was changed by these experiments, and neither candidate
was installed. Concurrent configuration changes from outside the study were
recorded without restoration or overwrite. Hooks and MCP were disabled
symmetrically. Codex metadata does not expose the complete provider prompt.
Fresh native CLI tests therefore do not qualify live global hook dispatch, hook
trust, long-session behavior, compaction or Prismantis rendering.

The public JSON is an allowlisted export of private local records. It permits
arithmetic checks and identifies response hashes; it contains no raw traces,
credentials or authentication data. Source-file hashes bind it to the retained
private archive. Without those private records, readers cannot reproduce the
semantic review or prove loading from the export alone. Historical installation
and merge statements above use retained local receipts, not a fresh remote audit.

## Remaining work and acceptance criteria

1. **Keep the installed core.** Do not promote either rejected candidate or add
   its status rules to the live configuration.
2. **Strengthen the evaluator first.** Retain D and G, add unseen factual-scope
   and version/replay variants, validate positive and negative controls, and
   freeze content gates before another length optimization.
3. **Test one change at a time.** Qualify the Claude silence overlay separately,
   including permissions, failures and safety stops. Fix the Codex replay loss
   before measuring a new status candidate.
4. **Run an independent confirmation only when authorized.** Freeze comparator,
   host instructions, `msg`, models, draw count and budget before calls. Require
   zero factual or safeguard losses and at least 15% fewer visible words per
   host, with every pair and native token totals reported. Keep diagnostic cases
   separate and report all attempts, not just successful draws.
5. **Qualify persistence and rendering separately.** Exercise actual global
   routing in fresh sessions, a long session with supported compaction, and the
   Prismantis worksheet. Keep copy fidelity, errors and refusals visible. Record
   unsupported capabilities or unobserved loading as unknown.
6. **Review before any activation.** Prepare an inert dual-host build, routing
   checks, exact diff and approval digest. A new global installation requires
   explicit digest-bound approval and matching live preimages.

These are pending tasks, not authorization for new model calls, installations or
paid work. See the [native worksheet](../evals/NATIVE-STYLE-CHECKS.md) for scoped
receipts and [evaluation guide](../evals/README.md) for the public plugin's separate
qualification history.
