# Screen Audit Capture Skill Specification

## Intent

`screen-audit-capture` makes app screenshots that a visual-audit ledger can rely on. It plans the case, device, orientation and appearance matrix, drives the capture channel, verifies each frame from its pixels, writes a provenance-complete capture manifest and registers it with the ledger CLI.

A capture is worth only what it provably shows. The skill exists so that a frame is never registered on the strength of a file on disk, a passing helper or a log line. Each frame must be looked at, named by its visible state and checked for size, orientation, appearance and duplication.

## Scope

In scope:

- Planning a capture session: cases, devices, orientations, appearances and layouts, with a disposition for every matrix row.
- Driving the channels named in the project profile: simulator, physical iPhone or iPad through an agent-device session (route A) or an XCUITest plan helper (route B), iPhone Mirroring (only when the owner approves it for the run), Mac windows (native or iPad or iPhone app on Mac), and public store stills.
- Verifying each image: pixel size, orientation, appearance, visible state, duplicates and blank frames.
- Writing the capture manifest and its coverage rows, then `register --dry-run`, `snapshot`, `register`, `validate` and `check --all` through the ledger CLI.
- Recording blockers with a class and a clearable-by value, and handing back the counts.

Out of scope:

- Scoring, rating, auditing or annotating captures. Those belong to `screen-audit-review`.
- Changing product code, test code, system settings or the gate's simulators, except through the two owner-authorised, recorded exceptions in the shared safety block (a named setting, restored at the end; temporary capture-only code, never committed and reverted).
- Designing or critiquing a screen, validating App Store screenshots for submission, or capturing a screen to clone an app's design.
- Writing scripts or helpers. The ledger CLI and the helpers named by the profile do the work; short read-only one-liners (window list, warning diff, attachment mapping) are given in the references.

## Users And Trigger Context

Primary users: agents and engineers who capture screens for a visual-audit ledger, usually Claude sessions that hold a device or Mac.

Triggers (should route here):

- "take light and dark iPad shots of the competitor apps"
- "fill the coverage gaps for the live board screen"
- "recapture the on-Mac frames on the real iPhone"
- "write a capture manifest and register it"
- "inventory the competitor app's screens for like-for-like coverage"

Non-triggers (should route elsewhere):

- "rate these 20 screenshots 1 to 10" (`screen-audit-review`)
- "run the DeepSeek audit batch" (`screen-audit-review`)
- "validate my App Store screenshots" (`axiom:screenshot-validator`)
- "screenshot every screen of this app so I can clone it" (`clone`)
- "review this design mockup" (`design:design-critique`)
- "fix this failing UI test" (`xctest-ui-testing`)

## Runtime Contract

### Invariants and where they live

SKILL.md and its references are the single home of every runtime rule; this spec names each invariant and its home, and restates none of them.

| Invariant | Home |
| --- | --- |
| Profile first: discovery order, required fields, stop-and-ask; no ledger path, bundle ID, device name or author ID the profile does not give | SKILL.md, "Before anything" step 1; `references/profile-template.md` |
| Native size; a disposition for every requested variant; appearance set explicitly and read from the pixels; on-Mac captures labelled non-native, iPad-on-Mac a fallback only; store stills tier D; only the right screen registers; each frame once, originals kept | SKILL.md, "Capture hard rules" 1 to 7 |
| Verify by looking, before naming the case; commit control and destination label in the frame for a commit case | SKILL.md, "Verify each frame"; `references/verify-from-pixels.md` |
| Dry run, snapshot, register, validate and check, counts reported; viewer built into a new, empty directory; with other writers, credit only this run's capture IDs | SKILL.md, "Workflow" steps 5 to 7 |
| Stops, blocker enums, the crash rule, two strikes for an inert control | SKILL.md, "Stop conditions"; `references/failure-patterns.md` |
| Authorisations quoted and scoped, hard stops never covered, relayed grants, nobody to ask | `references/safety-and-authorisation.md` |
| The capture agent looks at every frame it registers; an orchestrator may sample | `references/verify-from-pixels.md`, "Who looks at what" |

### Safety and authorisation

Appendix A of the screen-audit planning document is the canonical shared safety block. The copy in `references/safety-and-authorisation.md` of both skills must stay identical; a diff between the two copies is a failed gate (`common/scripts/check_shared_blocks.py`). Revision 7 changed the block in both skills (purchase and account prompts are always stops; a named system setting and temporary capture-only code are owner-authorised, recorded exceptions); Appendix A in the planning document needs the same change by its owner.

### Profile

The skill reads project specifics from a profile and never guesses them (discovery order: SKILL.md, "Before anything" step 1). The profile holds the ledger location, the tool's CLI and README paths, the cases file, the app registry, the channels, the expected pixel sizes, the ID patterns and the session caps. The skill body contains none of these values.

## Verification Gates

Run these after the skill files are written (the verification task T5 in the implementation plan):

1. Evaluator: `uv run -q --with pyyaml python .claude/skills/skill-evaluator-1.0.0/scripts/eval-skill.py screen-audit-capture` (and the same for `screen-audit-review`). Target: all checks pass with no warnings.
2. Size: each `SKILL.md` body (after frontmatter) at most 200 lines and under 16,000 characters; each reference at most 300 lines (`wc -l`).
3. Links: every relative Markdown link in the skill folder resolves to an existing file, and every `references/*.md` is linked from `SKILL.md`.
4. Isolation: a case-insensitive search of both skill folders for project names, home-directory paths, hidden build-output paths, sport names and non-placeholder bundle IDs returns nothing (the exact pattern list is in the T5 brief of the plan), and the Appendix A section of the two `references/safety-and-authorisation.md` files is identical (`diff`).
5. Repository hygiene: `git status --short` shows only the two skill folders and the README index lines as changes made by this work. No Python is added; if a `.py` file exists, `ruff check` and `ruff format --check` must pass.
6. Triggers: a fresh subagent given only the frontmatter descriptions and the neighbouring skill descriptions routes each prompt in the trigger lists above as stated.
7. Behavioral evals: the cases in `evals/evals.json` are run with a subagent holding the skill, graded against their assertions. Results, model and date go in `EVAL.md`; cases not run are listed as owed.

## Reference Architecture

- `SKILL.md`: lean runtime router (at most 200 body lines, under 16,000 characters). Purpose, pre-flight steps, safety summary, hard rules, a pointer to the channel choice, workflow, verification, manifest essentials, stop conditions, hand-back, and a reference router.
- `SPEC.md`: this specification.
- `EVAL.md`: evaluator score, behavioral eval results and owed cases.
- `evals/evals.json`: twenty behavioral cases, IDs 0 to 19 (matrix planning, mid-run permission, file-exists trap, iPad-on-Mac labels, store art, negative trigger, profile none-fields, repeat register, resume, partial-register resume, magick missing, Mirroring not approved, authorization scope, permission parity, clipped commit control, two-strike inert control, relayed grant, subagent with nobody to ask, concurrent writers, viewer publishing).
- `references/safety-and-authorisation.md`: Appendix A in full, the `authorizations` record and how to match it, and the decision table for prompts, settings, temporary code and web links.
- `references/channels.md`: per-channel preconditions, steps, capture commands and limits (simulator, physical device with the run and export recipe, Mirroring, Mac launch, sizing and capture, the desktop-driver capability table, public stills), and under Choosing the channel capability table, evidence tiers and preference order.
- `references/session-setup.md`: plan columns (provider), live-case rows and the accessibility pass, per-batch pre-flight (availability, quiet, appearance, permission parity, fixture state), appearance control and the session-log template.
- `references/manifest-and-naming.md`: manifest shape, field table, filename and capture-ID patterns, vocabulary and coverage-row rules.
- `references/verify-from-pixels.md`: the per-image checklist with commands, expected-pixel lookup and duplicate checks.
- `references/failure-patterns.md`: symptom, cause, fix and record table for stalls, duplicates, alerts, rotation, appearance and registration rejects.
- `references/profile-template.md`: the profile schema with one line per field and the fields capture needs.
- `references/inventory.md`: inventory mode and like-for-like coverage (read-only crawl, triage into cases, adding a case), and recapturing a frame an earlier channel took badly.
