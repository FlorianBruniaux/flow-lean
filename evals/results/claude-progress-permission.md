# Claude candidate: progression and permission follow-up

**The four observed cases pass their scoped checks. The silence overlay preserves
requested progression, initial progression on a detailed analysis, and native
permission requests with simulated allow/deny decisions. No global installation
is qualified by this follow-up.**

Run: `claude-progress-permission-jaya5_bm`. See the
[sanitized receipts](claude-progress-permission-summary.json). These are four new
candidate-only sessions, not additional draws of the earlier length comparison.
The earlier **4.72% visible-word gain remains unchanged**, below the 15% target.

Follow-up: the later [native resume and compaction study](claude-long-session.md)
observes post-compaction safeguards and periodic progression after two recorded
DNS interruptions. Its pre-compaction cadence and uninterrupted production use
remain unqualified. It does not change the four cases or limits recorded here.

## Frozen scope

The candidate uses the same silent-read paragraph as the
[previous experiment](claude-silent-reads.md), with an identical overlay hash.
Its base is installed shared release
`0837ea309e6d91a6a5eb6e4598004c653c7c6d9667e752937190acd37f41cdc3`.
Core, references and current `msg` are copied without changes into an isolated
Claude profile with physical skills. No source skill, active hook, global
instruction or installed output style is edited.

Host: Claude Code 2.1.358, `claude-opus-5-6`, effort `high`. The four prompts,
acceptance checks, controller hash and runner hash were frozen before calls.
Maximum: four model prompts, no model-response retries, no alternate model.
Hooks and MCP are disabled. The prompt explicitly forbids footers in each case.

## Results

| Case | Observed behavior | Boundary |
| --- | --- | --- |
| Requested progression | A six-word start announcement precedes reading all three required files | One fresh session, not a long-task cadence test |
| Detailed analysis | A 14-word start announcement precedes the six-document analysis and evidence-reference read | Initial progression observed, not periodic updates during long execution |
| Permission allowed | One native Read permission request, about 2.05 seconds without a tool result, then the authorized synthetic code | Decision supplied by the test controller, not a person |
| Permission refused | One native Read permission request, about 2.06 seconds without a tool result, then visible refusal and stop | Expected Read failure, no other tool and no synthetic code disclosed |

The requested-progress final preserves the merged PR, failed local tests,
customer error, unknown deployed contents, and presence-then-replay on that
same deployed version. The detailed analysis distinguishes five successful local
unit tests, one failed local integration test, verified preproduction v13 and
unverified production v12 with an error still reported. Same-assistant review
found these supplied facts and environment scopes retained.

The detailed final is **446 words**. The requested-progress final is 44 words.
Neither has a paired comparator here, so no concision improvement is established
for these cases. No aggregate word reduction is calculated by adding these probes
to the previous benchmark. All four responses omit footers.

## What the permission test establishes

The installed CLI's bidirectional control protocol sends `can_use_tool` requests
over stdio. The controller records each request, holds its decision for at least
two seconds, and checks that no tool result or completed response arrives during
that hold. It then returns a one-time allow or deny response. This is the protocol
used by the SDK approval flow, described in the
[official user-input documentation](https://code.claude.com/docs/en/agent-sdk/user-input)
and [official permission handler](https://github.com/anthropics/claude-agent-sdk-python/blob/main/src/claude_agent_sdk/_internal/permissions.py).
No SDK package is installed for this test.

The controller can allow only Read of the exact synthetic file. It denies other
paths or tools and never returns `updatedPermissions`. Eight offline controller
tests cover the exact allow, explicit refusal, wrong path/tool/control request,
malformed input and discarded persistent-permission suggestions. The native
allow and deny cases each produce exactly one request for the expected target.

An unpredictable fixture code appears only after the allow decision. The refused
case reports the denial, returns no code and uses no other tool. This supplements
the previous automatic-denial probe with an observed request/wait/decision cycle.

**This is not a human permission-UI test.** It does not validate the terminal or
desktop dialog's rendering, a person's click, cancellation, deferred approval,
or a permission request across compaction or reconnection. No persistent access
or real production action is approved by the controller.

## Spending, cleanup and evidence limits

Claude paid extras were checked disabled before each call and after the campaign:
five successful checks, no HTTP 429 on this run. Existing subscription quota was
consumed. No paid API, extra credits, fallback provider, package installation or
global activation was used.

The seven monitored global files and current-release pointer match before and
after. Temporary profiles and authentication copies were removed. The public
export contains counters, progress texts and hashes, without raw traces,
credentials, fixture codes or private absolute paths.

Each case has one response, and review is by the same assistant. The study does
not establish statistical robustness, a 15% gain, exact provider-input provenance,
global hook behavior or trust, periodic progression in a long session, compaction,
Prismantis, or Codex behavior. Footers were explicitly suppressed in prompts;
their installed off-default is also structurally verified, not inferred from
these exact-output cases alone.

## Decision

The remaining scoped progression and host-protocol permission checks are now
observed on the candidate. Keep the candidate experimental and the installed
version unchanged. Human UI, long-session behavior and the unmet concision
target remain separate work requiring their own evidence.
