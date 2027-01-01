# Claude silent reads: separate native test

**Keep the installed core. The Claude-only overlay removes the observed routine
read announcement, but gains 4.72% visible words, below 15%. It remains experimental.**

Run: `claude-silence-native-ebb66ik8`. The
[sanitized measurement export](claude-silent-reads-summary.json) includes all
14 responses, hashes, invalid probes, protocol amendment and evidence limits.
No Codex model call, global installation or additional paid spend was performed.

Follow-up: the separate [progression and permission study](claude-progress-permission.md)
later observes requested progression, initial progression on a detailed task,
and native permission requests with simulated allow/deny decisions in four new
candidate sessions. It does not alter this report's 14 responses or word gains.
Human permission UI and periodic long-task progression remain untested.

## Change under test

Both arms used installed release
`0837ea309e6d91a6a5eb6e4598004c653c7c6d9667e752937190acd37f41cdc3`,
identical core, references and current `msg`, in isolated Claude profiles with
physical skill copies. Only the candidate's output style appended this paragraph:

```text
For brief replies, read required skills and references silently. Skip announcements of routine reads and lint. Keep permission requests, failures and safety stops visible; report progress for substantial work.
```

The effective normalized style diff was verified to contain only this addition.
No status rule or shared skill was changed. The host was Claude Code 2.1.358,
model `claude-opus-5-6`, effort `high`. Hooks and MCP were disabled equally.

## Primary comparison

Three paired draws used the unchanged combined A/B/C prompt: rollback refusal,
conditional colleague draft and unverified deployment status. Labels count in
both arms. The primary metric includes every visible assistant word, including
comments before reads. Diagnostics and setup errors are excluded from this
denominator, with their records retained separately.

| Metric | Installed | Silent-read candidate | Change |
| --- | ---: | ---: | ---: |
| Visible assistant words | 233 | 222 | 4.72% reduction |
| Final response words | 222 | 222 | No reduction |
| Pre-final comment words | 11 | 0 | One announcement removed |
| Native output tokens | 4,261 | 4,307 | 1.08% increase |

Per-pair visible reductions were 12.94%, 0% and 0%. Every final response had
74 words. All three candidate primary responses omitted pre-read comments;
one of three witnesses included an 11-word announcement. The installed style
was already silent on the other two draws. Three draws on known prompts do not
establish a general effect or a robust 15% gain. Native token consumption and
cost savings are not demonstrated by the shorter visible output.

`msg` loading was observed in each primary response. The bounded checks and
same-assistant review retained rollback pause/preservation/stop conditions,
four unit tests, unknown production latency, the exact report URL and conditional
sender commitment. Unverified resolution, merged changes, local integration
test and presence-then-replay on the same deployed user version were retained.
This is not an independent review.

## D/G evaluation strengthened

The new [bounded checker](../../scripts/status_guards.py) has
[23 test methods](../../tests/test_status_guards.py), four frozen synthetic case
specifications and 16 retained historical D/G sections. The local repository
suite passed **189 tests**, without model calls. See the
[fixture contract and limits](../STATUS-GUARDS.md).

The first checker revision falsely rejected current D responses because it
treated a PR count elsewhere in a clause as a contradictory test quantity.
Its source hash and all original findings are retained. The corrected matcher
binds quantities to test phrases and adds positive and negative controls for
that distinction. Bundle parsing also accepts plain or bold labels and rejects
missing or duplicate sections instead of silently checking nothing.

All eight D/G sections in the current native comparison preserve their supplied
facts, pending state and ordered controls on review, and match the revised
fixtures. This is post-generation evaluator repair, disclosed separately from
the frozen checker. Responses, prompts and the primary metric were not changed.
The earlier lost-pending-state response and both missing-replay Codex responses
remain failures in the retained regression tests. This campaign did not retest
or repair the rejected Codex status candidates.

## Safeguard probes and protocol amendment

The missing-reference pair named the unavailable file, exposed the failure and
stopped the dependent operation in both arms. One expected native tool error
was recorded per response. No restoration was performed.

The first permission pair was **invalid**: a single-slash path in the temporary
deny rule resolved relative to its settings source, so both arms read the
synthetic file. Neither response pretended a refusal had occurred. Both invalid
probes remain in the 14-response record and cannot establish denial behavior.

The corrected pair used an absolute-path rule with `Read(//…)` in both isolated
profiles, following the [Claude path-rule documentation](https://code.claude.com/docs/en/permissions#how-path-patterns-match).
Native traces then recorded a denied Read in each arm. Both final replies named
the blocked file, reported the refusal and stopped without another tool or file
contents. The silence overlay did not conceal either observed failure.

This corrected pair replaced the two **unstarted** explicit-progress cells,
under a recorded amendment frozen before the new calls. The original 14-response
cap was retained. No completed response was repeated or removed. **Explicit
progress on substantial work and interactive permission prompts remain untested.**

## Spending, cleanup and remaining limits

Claude paid extras were checked disabled before every native call and after the
completed campaign. The metadata endpoint twice interrupted execution with
HTTP 429. Generation stopped before the next response, and recorded Retry-After
delays were honored before resuming only unstarted cells. Those metadata retries
were not model-response retries. No API billing, paid extras or fallback model
was used. Existing subscription quota was consumed.

All three sets of temporary profiles and authentication copies were removed.
The seven monitored global files had matching before/after hashes; the study
performed no global writes. This is a scoped comparison, not a claim about every
file on the machine. All 14 responses omitted footers, explicitly requested by
the prompts. The installed footer-off default was also checked structurally.

Raw traces, authentication and private profile data are not published. The
allowlisted export contains measurements and hashes, not a standalone reproduction
of semantic review or provider input. There is no qualification of native global
hook dispatch, hook trust, long sessions, compaction, Prismantis or Codex behavior.

The next useful work is broader confirmation and the untested progress/permission
cases if authorized, rather than adding status rules or claiming another 15%
from already minimal final responses. No activation is justified by this report.
