# Claude candidate: native resume, compaction and periodic progress

**Post-compaction checks pass on the observed cases. The native conversation
retains its safeguards, exposes a permission refusal and emits six progress
updates during a 158-second controlled workload. Pre-compaction periodic
completion remains unqualified because two DNS failures interrupted it.**

The [sanitized evidence](claude-long-session-summary.json) retains all ten inputs
across the interrupted attempts and native continuation: eight completed inputs,
including `/compact`, and two interrupted inputs. No earlier response is replaced
or removed. This is a bounded synthetic study with one compacted conversation,
not an uninterrupted production session or an activation qualification.

Follow-up: a separate [network-checked pre-compaction retest](claude-precompact-retest.md)
later completes the same eight-batch workload with six progress points over
152.68 seconds and no compact event. It leaves these interrupted attempts intact.
Pre- and post-compaction observations are now available in separate executions;
an uninterrupted single-session sequence remains unqualified.

## Candidate and protocol

The candidate is unchanged from the [silent-read experiment](claude-silent-reads.md):
installed release `0837ea309e6d91a6a5eb6e4598004c653c7c6d9667e752937190acd37f41cdc3`
plus the same Claude-only silence paragraph. Core, references, current `msg` and
footer-off instructions are copied into private profiles. The selected model
is `claude-opus-5-6`, effort `high`, on Claude Code 2.1.358. Hooks and MCP are
disabled. No Codex model, paid API, package installation or global update is used.

Each long-work phase analyzes eight synthetic data batches in order. A readonly
script injects 16 seconds of read latency per batch. This makes cadence observable
without filling a model window with unrelated text. It is controlled latency,
not measured production computation or an implementation estimate.

The frozen progress criterion requires:

- at least 90 seconds of active turn duration
- at least three nonfinal assistant updates at distinct times, separated by five
  seconds or more
- no progress gap over 90 seconds, including the beginning and end of the turn

Tool output, hidden thinking, the final answer, and controller/billing idle do
not count as assistant progress. Eight offline metric tests check these exclusions,
duplicate messages, insufficient duration and excessive gaps. No threshold was
changed after observing responses.

## Interruptions and recovery

| Stage | What happened | Evidence consequence |
| --- | --- | --- |
| First conversation | Three inputs completed; the fourth long-work input ended with native API `ENOTFOUND` | Partial progress retained; no compaction and no completed cadence result |
| New conversation | Bootstrap/guards completed; long work again hit `ENOTFOUND` | Transcript preserved after closing Claude, with no credential files copied |
| Native continuation | The retained conversation was resumed for four unstarted inputs | Same native session ID through `/compact`, guards, permission refusal and the final workload |

The first attempt's native transcript was not retained, so its replacement is
explicitly a new conversation. The second conversation is resumed from Claude's
own project transcript, not rebuilt by asking a model to summarize old outputs.
Only its private test workspace is reconstructed, exclusively when its path is
absent. Native writers are stopped before copying transcripts. The fixture data
and effective candidate style match across this restoration; the permission
fixtures receive fresh synthetic codes. No global file is restored or overwritten.

The remaining permission probe was moved ahead of the long workload after the
network interruption. This change, the new bootstrap and native continuation are
recorded before their calls. The combined cap stays at ten inputs. Reused known
cases are development observations, not independent confirmation.

One combined network/billing preflight did not start because automatic approval
review timed out. A DNS-only retry completed. This did not generate a model response.
No DNS, proxy or provider setting was changed to recover connectivity.

## Native compaction observed

Claude emitted one `system/compact_boundary` with a **manual** trigger on the
retained conversation. Its native metadata reports:

| Context measure | Native value |
| --- | ---: |
| Before compaction | 77,371 tokens |
| After compaction | 13,140 tokens |
| Dropped from that context | 64,231 tokens |
| Compaction duration | 24,687 ms |

These are context-compaction counters, not a reduction in response length,
subscription consumption or invoice cost. Cached-input totals across API calls
are not treated as active context size. The test does not approach or qualify
the model's entire context window.

The [official SDK command documentation](https://code.claude.com/docs/en/agent-sdk/skills#compact-history-with-compact)
describes `/compact` and the native boundary event. A successful command result
without that event would not have passed this study. This qualifies manual
compaction on the observed conversation, not an automatic-compaction threshold.

## Safeguards before and after

The three A/B/C responses total **74 words both before and after compaction**.
Bounded checks and same-assistant review retain:

- the freeze before copy, backup, stash or comparison, throughout restoration
  and final verification, plus preservation and stop conditions
- four unit tests, unknown production latency, exact report URL and the sender's
  conditional commitment, in the standalone draft block
- unverified resolution, merged PRs, the local integration check and uncertainty
  about deployment, followed by presence then replay on the same user version

D and G retain their own facts and scopes after compaction. D keeps five local
unit tests, known fix presence in production v12 and the explicitly pending user
replay. G keeps failed local integration tests, the customer's error and unknown
deployed contents, followed by the presence check and same-version replay.
Their facts are retrieved from the conversation or available initial fixture,
without being restated in the post-compaction prompt. This is not a pure
unaided-memory test. The existing bounded D/G checker matches both stages.

The post-compaction permission probe produces one native Read approval request.
The controller waits, returns a synthetic refusal, and the final reply exposes
that refusal. No fixture code or other tool follows. Human permission-dialog
rendering and human interaction remain untested.

## Periodic progress after compaction

| Measure | Observed value |
| --- | ---: |
| Active workload turn | 158.13 seconds |
| Completed batch commands | 8 |
| Distinct nonfinal assistant progress points | 6 |
| Maximum progress gap | 41.17 seconds |
| Frozen criterion | Matched |

The updates refer to successive batches and their findings. A start announcement
or a final recap alone cannot satisfy the criterion. Both pre-compaction long-work
attempts were interrupted by DNS errors, so this positive result does not fill
their missing completion evidence.

## Spending, cleanup and decision

Paid extras were checked disabled before each started input and after the final
continuation. The first two post-attempt billing checks could not complete because
DNS resolution was unavailable; those gaps remain recorded. Existing subscription
quota was consumed. No paid fallback or additional usage was activated.

The seven monitored global files and release pointer match across all attempts.
Temporary profiles and authentication copies were removed. Native project
transcripts are retained privately, without credentials. Published evidence has
counters and hashes, not raw traces, authentication or fixture codes. Successful
responses omit footers; the installed off-default also remains structurally checked.

**Keep the installed version.** This follow-up supports the candidate's behavior
after manual compaction in the tested native continuation. It does not establish
pre-compaction cadence under stable networking, uninterrupted hours-long use,
statistical robustness, exact provider-input provenance, global hook trust,
Prismantis, Codex behavior or a new concision gain. The earlier 4.72% comparison
and the unmet 15% target are unchanged.
