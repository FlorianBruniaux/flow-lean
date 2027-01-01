# Changelog

All notable changes to flow-lean are documented here.

## [Unreleased]

### Documentation

- Record the separate pre-compaction cadence retest after verified network
  readiness: six progress points, eight completed batches, zero compact events
  and sampled DNS health. Preserve earlier failures and uninterrupted-session limits.
- Record native resume and manual compaction with post-compaction safeguard and
  periodic-progress evidence. Retain the DNS interruptions, unqualified
  pre-compaction cadence and controlled-latency limitations; no activation.
- Record four candidate-only progression and permission sessions, including native
  request/wait/allow and request/wait/deny cycles with a synthetic controller.
  Keep human UI and long-session limits distinct from the observed protocol.
- Record the separate Claude silent-read experiment: 4.72% visible-word reduction,
  unchanged final length, no activation, and a disclosed corrected permission
  probe replacing the unstarted progress lane within the 14-response cap.
- Distinguish the public full skill from the separately merged and installed
  personal short-core integration in `ai-agents` PR #23. Record its footer-off
  default without changing the public skill's footer-on default.
- Document both rejected native candidate iterations against the installed core,
  their visible-word measurements, the missing Codex replay safeguard, and the
  remaining qualification work. Add sanitized totals, response hashes and limits;
  keep private traces and credentials out of the public record.
- Correct the README canaries: exact-output requests suppress the skills footer.
  Separate installation, observed loading, response quality and live-hook proof.

### Changed

- Require an explicit `--budget-usd` for evaluation runs. Keep shared attempt
  accounting and the existing public release gate, with stricter case and score
  validation.
- Sync Layer 1 with Ponytail 5.2.0: scope check before writing, codebase
  reuse as its own rung, finish every caller and test the change breaks,
  root-cause bug fixes in shared code, and an explicit never-cut list.
- Replace the branded `# ponytail:` code marker with a neutral
  `shortcut: <the limit>, <when to upgrade>` comment, as upstream did.
- Sync the list cap with i-have-adhd 0.4.1: it shapes presentation only and
  never drops relevant items or limits analysis. Add a debug-spiral rule that
  gathers available evidence first and asks the user only for missing
  information.
- Sync Layer 3 with Caveman 4.0.1: keep negations, no invented abbreviations,
  diff-first code in chat, no stylistic shortening of existing comments (an
  obsolete comment is updated or removed with its code), bounded status
  during tool runs, normal prose in persisted artifacts and in questions to
  the user.

### Added

- Bounded D/G status checks with four synthetic case specifications, 16 retained
  native regression sections and 23 test methods. Require review beyond the
  matcher and retain the original findings when fixing lexical false negatives.

- Offline response measurements for annotated drafts, assistant prose, code,
  quotations, schemas and ambiguous text. Empty and incomplete responses remain
  visible, and word counts do not claim factual fidelity or model savings.
- A separate personal-pilot decision bound to frozen cases, instructions,
  response files and human annotations, with complete paired evidence required.
- Eight synthetic French development cases, a native-host verification worksheet
  and an inert dual-host candidate builder with scoped diffs and review digests.

- An English README overview infographic with a public generation brief,
  source-linked fact inventory and image provenance. Keep the Mermaid
  response diagram and ASCII fallback as editable technical references.

- Five regression cases for the synced rules: obsolete versus unrelated
  comments, debug spiral with and without available evidence, codebase
  reuse, and caller scope (30 cases total).

### Fixed

- Pin the Python 3.9 CI job to Ubuntu 22.04 and let matrix jobs finish
  independently. Preserve exact Windows line endings in instruction-provenance
  assertions.

## [0.3.3] - 2026-09-27

### Changed

- Prefer a short paragraph or up to three short bullets for ordinary replies,
  while preserving requested information and explicitly requested detail.
- Use short prose by default; choose tables and diagrams when they clarify
  the content, and remove automatic duplicate recaps.
- Keep relevant safety conditions and authorization boundaries without
  expanding every sensitive topic into a long answer.
- Separate the assistant's voice from messages drafted for the user, without
  depending on a personal profile or another locally installed skill.
- Set an approximate 80-word target for ordinary replies, without claiming
  a measured compression gain or limiting requested detail.
- Preserve the scope of unknowns and required rollback steps, including prior
  absence, concurrent edits, and verification records outside removed items.
- Require writer coordination throughout executable rollback, stop for manual
  reconciliation when unavailable, and retain verification records afterward.
- Report completion facts once and avoid asking for authorization already given.
- Align the README, runtime diagram, manual battery, and scoring criteria
  with these rules. Historical comparison scores remain historical.

### Added

- Regression cases for evidence scope, rollback preservation, and completion
  reports that do not repeat an authorization request (25 cases total).
- Source-update evidence covering isolated Claude installation, both local
  BM25 projections, focused response checks, and incomplete or failing checks.
- Sequence-diagram guidance for runtime exchanges, including proposed-flow
  labels and a portable ASCII fallback.
- Five regression cases for short status, simple choices, requested detail,
  speaker fidelity, and no automatic recap.
- A bundled natural-language routing corpus shared with the root evaluation
  path through a compatibility symlink. Keep named invocation checks separate
  from implicit routing checks.

## [0.3.2] - 2026-09-07

### Changed

- Made the README runtime diagram Mermaid-first, with the portable ASCII
  version available through a collapsed fallback.
- Repositioned flow-lean as model-agnostic output control for LLM agents while
  keeping Claude Code and Codex as the documented native installation paths.
- Added guidance for other hosts and stated the portability boundary:
  instructions are portable, but discovery, persistence, commands, and routing
  depend on the host.
- Updated distributed descriptions and repository topics to remove the former
  Claude-only framing.

## [0.3.1] - 2026-09-07

### Added

- Native Codex marketplace installation and structural plus behavioral
  verification steps for Claude Code and Codex, including an automatic-routing
  canary.
- Scoped design-reference credits for writing-for-agents, unslop, and Liza.
- Always-on global instruction example, with installation and runtime proof
  kept separate.

### Changed

- Replaced the historical three-input diagram with a runtime diagram covering
  task classification, the risk gate, density selection, preserved proof, and
  optional recap, handles, and skills footer.
- Separated core source skills from later design references and clarified that
  v0.3.1 changes documentation and distribution metadata only.
- Kept the legacy Codex symlink installation as a compatibility fallback.

## [0.3.0] - 2026-09-07

### Added

- Adaptive recap selection with `recap=auto|on|off`; the recap becomes the
  primary answer shape instead of repeating a prose answer.
- Stable handles (`F1`, `D1`, `R1`, and related prefixes) for multi-item
  decisions that need precise follow-up.
- Optional `Skills used: ...` footer with session-level `on`, `off`, and
  `status` controls.
- Review-depth boundary inspired by Liza's adversarial-pairing protocol:
  compression changes the reported output, not verification depth; independent
  review is recommended only when it could change the decision and is never
  started without user request or approval.
- Codex installation instructions and BM25 routing scenarios alongside the
  existing Claude Code plugin distribution.
- Four regression cases for recap selection, footer control, review depth, and
  false claims of independent review.

### Changed

- Default level is now named `concise`; `full` remains a compatibility alias.
- `detailed` replaces `lite` as the primary name; `lite` remains an alias.
- Action-first and density rules now preserve required context, evidence, and
  decision-changing risk while removing optional history and duplicate recaps.
- Historical benchmark scores are explicitly scoped to the v0.2.0 13-case
  suite. The current suite has 17 cases and requires a fresh run before new
  comparison claims.
- The evaluation rubric now checks recap/footer controls, preserved verification
  depth, and truthful reviewer provenance.

### Fixed

- Removed an unsupported README claim about an Anthropic 100-word experiment.
- Corrected the README's SSR/SSG blog example and scoped compression figures to
  the historical v0.2.0 runs.
- Clarified that a same-agent self-check is not an independent or adversarial
  review.

## [0.2.0] - 2026-07-28

### Added

- Real, API-backed eval harness (`evals/`), forked from
  [i-have-adhd](https://github.com/ayghri/i-have-adhd)'s own eval script.
  Blind A/B/C judges flow-lean against a plain baseline and against caveman,
  ponytail, and i-have-adhd on 13 shared cases. Run it with
  `evals/README.md`, raw responses and judged scores are in
  `evals/results/`, including the runs that failed, not just the ones that
  looked good.
- `SKILL.md`: a rule to point to existing depth (a file, an earlier message,
  existing docs) in one line instead of re-deriving or compressing it into
  the response. One idea kept out of a wider ecosystem scan of similar
  skills, the rest didn't fit flow-lean's scope.
- README: real, verified weighted scores from the eval harness, replacing
  the abstract pointer to the manual battery only.

### Fixed

- `SKILL.md` auto-suspend now also covers *offering* to run a destructive or
  irreversible action, not just running one. The eval caught candidate
  offering to execute a live Supabase migration on a guessed target where
  the plain baseline correctly declined and asked first.
- `SKILL.md` honesty rule: an unverifiable external detail (a library's
  exact type signature, an argument) must be hedged or skipped, never
  compressed into a confident-looking guess. The first fix attempt (forcing
  byte-exact precision on type signatures) made the failure worse on
  re-test, it pushed the model toward a more specific, more wrong answer.
  Reverted and replaced with an explicit hedge-under-uncertainty rule.

## [0.1.0] - 2026-07-27

### Added

- Initial public release: `SKILL.md`, plugin manifest, README, `EVAL.md`
  (manual regression battery), MIT license.
