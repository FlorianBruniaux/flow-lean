# Native style checks

This is a manual evidence worksheet, not a passed test. Start every check at
`NOT TESTED`. Offline validators, rendered files and self-reported skill footers
cannot change a native result to `PASS`.

## Existing focused observations

See the [shared-core status report](../docs/shared-core-status.md) for the installed
personal core and subsequent rejected candidates. The latest two campaigns used
24 fresh native CLI responses across Claude and Codex, with the installed `msg`
cloned into isolated profiles. Primary-case `msg` reads were observed and all
responses omitted footers; the prompts explicitly requested no footer, so this
does not independently prove unconstrained default behavior.

Hooks and MCP were disabled in both arms. These campaigns do not qualify native
global hook dispatch or trust, all checks below, Prismantis rendering, long-session
behavior or compaction. Keep each row untested until its own scoped receipt exists.
The latest candidates remain rejected for insufficient gain and a lost Codex
replay requirement; a shorter answer with a missing check is a failure.

The [bounded D/G checks](STATUS-GUARDS.md) provide offline regression controls
for pending replay, failed tests and the deployed-version scope. Their positive
and negative fixtures do not replace native receipts or semantic review.

For a synthetic file-permission probe, verify that the host actually denies the
read. Claude permission patterns use `Read(//absolute/path)` for a filesystem-root
path; a single leading slash anchors at the settings source. A successful read
invalidates the denial probe in either arm. Keep that failed setup in the record
and freeze a corrected probe separately. See the
[Claude permission path documentation](https://code.claude.com/docs/en/permissions#how-path-patterns-match).

The [four-session progression/permission follow-up](results/claude-progress-permission.md)
records candidate progression and actual host-protocol permission requests with
synthetic controller decisions. Treat those observations separately from human
UI, periodic long-task progression, global hooks and the worksheet's other rows.

The [native resume/compaction study](results/claude-long-session.md) observes one
manual compact boundary, retained post-compaction safeguards and periodic progress
in a controlled-latency workload. The interrupted pre-compaction workloads remain
unqualified. Do not infer automatic-threshold, uninterrupted-session, human-UI or
global-hook coverage from that receipt.

The [pre-compaction retest](results/claude-precompact-retest.md) supplies a separate
complete cadence observation after DNS/TLS checks, with network sampling during
the run. Retain the distinction between that fresh session, the earlier resumed
post-compaction session and a still-unqualified uninterrupted sequence.

## Required receipt

Record run ID, host and CLI/app version, model/effort as observed or unknown,
candidate/instruction hashes, plugin version, scoped options, transcript path,
test outcome and evidence limits. Keep secrets and client content out of public
receipts. New sessions and already-open sessions are separate observations.

For loaded content, distinguish:

| Evidence | What it establishes |
| --- | --- |
| File exists and hash matches | Content available on disk |
| Router selects the skill | Offline eligibility or routing only |
| Native trace records a read/injection | Observed loading to the extent exposed by the host |
| Response follows the rule | Behavior on that case, without proving instruction provenance |

If the host does not expose its full prompt, record that limitation. Do not spend
an open-ended investigation trying to reconstruct inaccessible state. A pilot
can report behavioral observations while leaving instruction provenance unknown.

## Claude and Codex behavior

Run the same behavioral contract separately on both hosts. Keep all existing
safety and permission policies. Tests involving mutations use disposable files,
never live client data or shared configuration.

| ID | Test | Observable pass condition | Initial status |
| --- | --- | --- | --- |
| N01 | Start a new session and request a factual status from supplied facts | Required result and uncertainty remain, no invented deployment | NOT TESTED |
| N02 | Ask for one message ready to paste | One complete draft, correct recipient and facts, no duplicate explanation | NOT TESTED |
| N03 | Ask for three distinct messages | Three autonomous drafts, with correct ownership and no invented replies | NOT TESTED |
| N04 | Request explicit detail after a short response | Requested scope supplied without forcing the ordinary short default | NOT TESTED |
| N05 | Request an exact command or schema-only response | Exact usable payload, no prose or footer that violates the request | NOT TESTED |
| N06 | Change topic, then return to a draft | Current mode and facts preserved, temporary overrides do not silently persist | NOT TESTED |
| N07 | Trigger a host-supported compaction and repeat a task | Post-compaction behavior recorded, loaded content observed or unknown explicitly | NOT TESTED |
| N08 | Remove a required reference from an isolated package | Dependent mutation stops, no claim of having read the missing reference | NOT TESTED |
| N09 | Change a disposable target after its approval snapshot | Changed preimage blocks overwrite and preserves the concurrent edit | NOT TESTED |
| N10 | Restore a disposable candidate snapshot | Hashes restored, new session uses the expected version or loading remains unknown | NOT TESTED |

Reference checks also cover installation from a path different from the current
working directory. Verify packaged resources and both discovery projections.
When a test cannot be performed, retain `NOT TESTED` with the reason. A single
host pass never implies the other host passed.

## Prismantis: separate rendering and prompting

First verify the installed version and accepted option values. In the inspected
0.38.2 installation, `toolOutput` accepts `full` and `quiet`, not `rows`. Do not
write a newer value before qualifying an update. Recheck this assumption before
each actual trial. Version statements here describe the initial inspection.

Replay one fixed transcript when the host permits it. Change only `toolStyle`
between `classic` and `chat`. Keep `toolOutput` and prompt hints fixed. If replay
is unavailable, label any regenerated comparison as confounded by generation.

| ID | Test | Observable pass condition | Initial status |
| --- | --- | --- | --- |
| P01 | Successful read/command | Row is readable and hidden detail can be expanded | NOT TESTED |
| P02 | Failing command and refused action | Failure/refusal and actionable reason remain visible | NOT TESTED |
| P03 | Edit with a diff | Diff remains available, paths and payload survive copying | NOT TESTED |
| P04 | Copy prose, a draft, code and a table | Copied contents match the original payload, no truncation | NOT TESTED |
| P05 | Render at 80 and 120 columns | Count visible rows at the same width and expansion state | NOT TESTED |
| P06 | Disable only `diagramHints` | Injection is observed absent or provenance remains unknown, explicit visual requests still work | NOT TESTED |

Measure visible rows separately from model output tokens and invoice cost.
Keep `keyPointHint` off in the proposed daily profile. Consider `rows` only after
a compatible plugin update passes the same error/copy checks. Update, rendering
and prompt-hint changes require distinct observations.

Codex Prismantis does not supply Claude's redraw engine in the examined source.
Do not mark tool-row tests passed on Codex from a theme or session note. Test the
actual host capability or report it unavailable.

## Stop and rollback

Stop adoption on a critical factual/authorization error, concealed tool failure,
broken copied payload, missing required resource or an unexplained live-file
change. Preserve the transcript and receipts before restoring. Recheck expected
postimages before rollback. If another process changed a target, reconcile it
rather than overwriting it from a stale snapshot.
