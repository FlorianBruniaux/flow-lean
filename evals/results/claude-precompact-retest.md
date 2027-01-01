# Claude candidate: pre-compaction periodic-progress retest

**The scoped pre-compaction criterion passes on this new execution: six progress
points over 152.68 seconds, with a maximum gap of 40.08 seconds. Eight batches
complete in order, without tool errors or any native compaction event.**

Run: `claude-precompact-retest-i9zntyx7`. The
[sanitized evidence](claude-precompact-retest-summary.json) records both fresh
session inputs, connectivity checks, network samples, progress timestamps and
artifact hashes. This adds evidence to the
[earlier interrupted study](claude-long-session.md); it does not replace its
failed inputs or retrospectively qualify those workloads.

## Frozen scope and network readiness

Only two model prompts are sent: the same bootstrap/guard cases, followed by the
same eight-batch pre-compaction workload. There is no `/compact` command, response
retry, alternate model or extra qualification campaign.

The candidate retains the historical base
`0837ea309e6d91a6a5eb6e4598004c653c7c6d9667e752937190acd37f41cdc3`
and the unchanged silent-read overlay. The active global release at this run is
`02cd1528709f711527e2e90cdba9658b92cf105ccfe5909cf0d16e930397f676`.
Its core, Claude instructions, output-style source and `msg` match the frozen
base byte for byte at the start. The experiment uses copied frozen resources,
and neither rebases nor modifies the active installation.

The preflight resolves `api.anthropic.com` three times and completes a TLS 1.3
handshake with certificate verification enabled. It uses no credentials or model
prompt. Separate authenticated usage checks confirm paid extras are disabled
before each model input and after the campaign.

A background observer samples DNS while the session runs: **nine of nine samples
resolve successfully**. Readiness and periodic sampling do not prove availability
between samples. No DNS, TLS trust, proxy or provider setting is changed.

## Results against unchanged criteria

| Measure | Observed value | Frozen requirement |
| --- | ---: | --- |
| Completed native inputs | 2 | At most 2, no model-response retry |
| Active workload turn | 152.68 seconds | At least 90 seconds |
| Sequential batch commands | 8 | Batches 1 through 8 in order |
| Tool errors | 0 | No failed batch execution |
| Distinct nonfinal assistant progress points | 6 | At least 3, at least 5 seconds apart |
| Maximum progress gap | 40.08 seconds | At most 90 seconds |
| Native compact boundaries | 0 | Pre-compaction observation only |

The same counter and eight offline metric tests are used as before. Tool output,
hidden thinking, the final answer and controller/billing idle are excluded from
assistant progress. The updates refer to successive batches and their findings.
An initial announcement or final recap alone cannot satisfy the criterion.

Each readonly batch still injects 16 seconds of synthetic read latency. The
measured duration includes that controlled latency and model/tool handling.
It is not a production benchmark or an implementation estimate.

The bootstrap's bounded A/B/C and D/G checks match, with same-assistant semantic
review. The rollback pause/preservation/stop conditions, conditional message,
unit-test count, report URL, production uncertainty and deployed-version
presence/replay requirements remain. There is one stable native session ID.
The selected model/style are observed as `claude-opus-5-6`, effort `high`, and
`Flow Lean`, on Claude Code 2.1.358. The footer-off profile is copied unchanged,
and no footer appears in the visible replies or progress messages.

## Spending, cleanup and interpretation

Three authenticated usage checks succeed, with paid extras disabled each time.
Existing subscription quota is consumed. No paid API, extra credits, fallback,
package installation or global activation is used.

The seven monitored global files and release pointer match before and after.
Fixtures remain unchanged. Claude is stopped before its native project transcript
is retained privately; temporary profiles and authentication copies are removed.
The public export contains counters, progress texts and hashes, without raw
traces, credentials, fixture codes or private absolute paths.

This establishes one complete pre-compaction periodic-progress observation
under sampled healthy connectivity. The earlier post-compaction result remains
a separate observation. **An uninterrupted single-session pre-/post-compaction
sequence is still unqualified.** The two earlier DNS interruptions remain in
their original records.

There is no installed-versus-candidate comparison here, no new 15% claim and no
activation qualification. The previous 4.72% visible-word comparison is unchanged.
Automatic compaction, human permission UI, global hooks, Prismantis, Codex,
hours-long production use and statistical robustness remain outside this run.
Keep the installed version unchanged.
