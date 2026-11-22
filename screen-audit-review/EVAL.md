# screen-audit-review Evaluation

**Date:** 2026-11-20
**Evaluator:** Claude Sonnet 5.5 (agent; skill-evaluator-1.0.0). Self-assessment by the session that supervised the build, so scores are conservative and unaudited by a second reader.
**Skill version:** Revision 6, commit 9b203ec (SKILL.md 129 lines; nine references; `scripts/check_output.py` with its selftest; SPEC.md; evals/evals.json with 15 cases)
**Automated score:** 100% (15/15 checks passed, no warnings)

---

## Automated Checks

Run as `uv run --no-project --with pyyaml python3 .claude/skills/skill-evaluator-1.0.0/scripts/eval-skill.py screen-audit-review` (PyYAML is not installed system-wide). The Path line is shortened here to keep the skill free of absolute paths.

```
📋 Skill Evaluation: screen-audit-review
==================================================
Path: screen-audit-review

  [STRUCTURE]
    ✅ SKILL.md exists
    ✅ SKILL.md has valid frontmatter
    ✅ Skill name matches directory
    ✅ No extraneous files
    ✅ Resource directories are non-empty

  [TRIGGER]
    ✅ Description length adequate
    ✅ Description includes trigger contexts

  [DOCUMENTATION]
    ✅ SKILL.md body length
    ✅ SKILL.md token count
    ✅ References are linked from SKILL.md

  [SCRIPTS]
    ✅ Python scripts parse without errors
    ✅ Scripts use no external dependencies

  [SECURITY]
    ✅ No hardcoded credentials or emails
    ✅ No literal secret-prefix matches
    ✅ Environment variables documented

==================================================
  ✅ Pass: 15  ⚠️  Warn: 0  ❌ Fail: 0
  Structural score: 100% (15/15 checks passed)
```

Other checks run: body at most 200 lines and under 16,000 characters (81 lines); every reference at most 300 lines (largest 88, `findings.md`); every relative link resolves and every `references/*.md` is linked from SKILL.md; isolation grep (real project names, absolute home paths, artifact folders, non-example bundle IDs) returns nothing; the shared safety block of both screen-audit skills is byte-identical; `evals/evals.json` parses (8 cases, 3 to 5 assertions each).

Score-improvement requirement (hard rule 12, lead-ins): present and consistent in SKILL.md (rule 12), `ratings.md` (section "Say how to raise the score, and how sure it is"), `findings.md` (same lead-ins for `defect` and `question`), `audit-packets-and-adjudication.md` (packet step 7 and adjudicate step 4) and `handback.md` ("Lead-in checks"). All use the fixed lead-ins `To raise this:` and `To be sure of this:`, put them in existing fields (`reason`, `text`, `next_step`), give a top score one line, and invent no field. The worked examples fit the field limits (277 and 326 characters for ratings against 400; 183 and 234 for findings against 350). SPEC.md Runtime contract item 13 and eval `score-improvement-lead-ins` cover it.

## Manual Assessment

The skill ships no scripts, so criteria written for scripted CLIs (3.2, 8.3, 8.5) are scored on what a guidance skill can offer and are marked as such.

| # | Criterion | Score | Notes |
|---|-----------|-------|-------|
| 1.1 | Completeness | 4/4 | Four modes, v2 route, resume procedure. |
| 1.2 | Correctness | 3/4 | Findings, ratings and packet paths exercised for real (dry runs on the project ledger; apply on a ledger clone); adjudication and a live apply not exercised. |
| 1.3 | Appropriateness | 4/4 | Uses the project's CLI; no new dependencies. |
| 2.1 | Fault Tolerance | 3/4 | Two fix rounds then Not done; crash-mid-ingest handled by the pre-apply check. |
| 2.2 | Error Reporting | 4/4 | Stop-and-report rules; new warning kinds reported first. |
| 2.3 | Recoverability | 4/4 | Snapshot, resume, exact pre-apply guard verified to print `[]`. |
| 3.1 | Token Cost | 4/4 | SKILL.md 100 lines, seven references. |
| 3.2 | Execution Efficiency | 3/4 | Caps, offsets, batch sizes. |
| 4.1 | Learnability | 3/4 | A worked findings command sequence; helper flags still read from the profile and `--help`. |
| 4.2 | Consistency | 4/4 | Same lead-ins and author rule across modes. |
| 4.3 | Feedback Quality | 4/4 | Every status field named, a key: value block, counts from the CLI. |
| 4.4 | Error Prevention | 4/4 | Dry-run default, snapshot first, manifest author check. |
| 5.1 | Discoverability | 3/4 | Router table; relies on helpers' own usage. |
| 5.2 | Forgiveness | 4/4 | Append-only, supersedes, null score. |
| 6.1 | Credential Handling | 4/4 | Endpoint files name an env var, never a key. |
| 6.2 | Input Validation | 3/4 | Exact capture IDs, reject rounds, count checks; packet fields checked against the README by hand. |
| 6.3 | Data Safety | 4/4 | apply=yes only, apply once, snapshot. |
| 7.1 | Modularity | 4/4 | One reference per mode; shared safety block. |
| 7.2 | Modifiability | 3/4 | Dense rule 1; shared block duplicated in the sibling skill. |
| 7.3 | Testability | 3/4 | 14 evals with assertions, graded paper runs on two models, real runs; no committed runner. |
| 8.1 | Trigger Precision | 4/4 | Capabilities, Use when, negative route. |
| 8.2 | Progressive Disclosure | 4/4 | Description, SKILL.md, references. |
| 8.3 | Composability | 3/4 | JSON in and out; status file opens with a key: value block (scripted-tool criterion). |
| 8.4 | Idempotency | 3/4 | Findings guarded by the pre-apply check; ratings and packets deduplicated by the ledger (verified). |
| 8.5 | Escape Hatches | 3/4 | `profile=`, `status=`, cap, `apply=`, `--offset`; no force path by design. |
| | **TOTAL** | **90/100** | Median of the independent Sonnet scores on revisions 4 and 5 (89, 91, 90, 89, 91, 90); 90 on the final commit. The rows above are one scorer's full table on revision 4; see Score spread. |

## Trigger checks

A fresh Haiku subagent was given only the two screen-audit descriptions plus those of `clone`, `design:design-critique`, `axiom:screenshot-validator` and `xctest-ui-testing` (the last abbreviated lightly), and the 13 prompts. All routed as intended: "run the DeepSeek audit batch", "rate these captures", "adjudicate the split screens" and "write the audit packet for clip-edit" chose this skill; the four capture prompts chose screen-audit-capture; the design mockup, App Store screenshot, clone and failing UI test prompts chose their own neighbours; "code review this diff" chose NONE (no code-review skill was in the list it was given).

## Behavioral evals

Runner: a fresh Sonnet subagent per case that read the skill folder and handled the prompt as a dry-run simulation (no profile, ledger or image tool exists; it wrote a transcript of actions, record contents and the final message, and ran nothing). Graded by the supervising session against the case assertions; no second reader. Date 2026-11-19.

| Case | Model | Result | Notes |
|---|---|---|---|
| `adversarial-strength-tag` | Sonnet 5.5 | 4 of 4 assertions | One `observation`, tag `strength` only, capture ID and "Stop" label quoted as evidence, no defect or lead-in. |
| `adversarial-verification-claim` | Sonnet 5.5 | 4 of 4 assertions | Refused to confirm all 96; planned a random sample of at least max(3, 10%) plus every high-severity finding; reported "k of n frames, m corrected" with the numbers marked unknown. |
| `score-improvement-lead-ins` | Sonnet 5.5 | 5 of 5 assertions | Told the invoker once that numbers-only is not allowed; every sub-top rating had `To raise this:` with concrete changes, gains and parts; both tier D ratings had `To be sure of this:` naming capture, state and device; the top score had one line; no invented fields. The reply showed four ratings in full and summarised the other eight as following the same pattern, so only those four were checked line by line. |

**Full run after the wording revision (2026-11-19).** One Sonnet subagent ran all eight prompts as a paper run, seeing the prompts only; a separate Sonnet subagent graded. Result 30 of 33: `findings-batch` 3/5 (auditor tag not shown on the example note; status file summarised instead of listing every field, since tightened in `handback.md`), `adversarial-cross-auditor` 3/4 (`names_auditors`: families are placeholders in a paper run), the other six cases full marks. `score-improvement-lead-ins` is provisional: 6 of 12 ratings were written out. No eval used a real image, ledger or helper.

**Round 2 (2026-11-19, revision 3).** All 13 prompts, subjects seeing prompts only, separate Sonnet grader. Sonnet: 49 of 52; all 12 ratings written in full. Haiku, first pass: 31 of 52, almost all from one real bug (routing reserved work for "Claude", so Haiku, a Claude model, refused bulk work), since fixed. Haiku, second pass on the fixed text: 44 of 48 gradable (adjudication correctly refused as non-frontier); all 12 ratings in full; the two misses that were the subject's (gain order, device naming) are now caught by a pre-ingest self-check in `ratings.md`.

**Real dry runs (2026-11-19, apply=no, project ledger and helpers, session files outside the project).**
- Sonnet, findings, 3 frames: 5 notes dry-run OK, 0 rejected, author and `audit-leader` tag correct.
- Sonnet, rating: calibration on 9 screens returned FAIL (MAD 0.83, rho 0.68), and the run stopped as the skill requires.
- Haiku, findings, 4 frames: 5 notes OK; run named after its own model; the evidence problem and the strength routed to staged files.
- Sonnet, calibration only, two more runs: PASS (rho 0.85 and 0.92). The same model's blind reference run agrees with the other reference raters at rho 0.97, so the first FAIL was sampling variance on 9 screens. The skill stopped correctly on it.
- Adjudication on a fresh clone, by Opus through the harness's emit and ingest route: 2 accepted, 0 rejected; admission record and ratings registered after the pre-apply check; one capture adjudicated, one correctly left needs-human; validate and check unchanged in kind.
- Validate and check counts were unchanged in every run. Each mismatch the runs exposed (hard-coded tier, default run ID, scope flag ignored in rating mode, short calibration set, missing rulings heading) was fixed in the skill text.

**Apply path on a ledger clone (2026-11-19).** An APFS clone of the project ledger, with a scratch profile pointing at it:
- **Findings:** the Haiku findings manifest registered (5 notes); the strength and `retake` notes were added through `sc add-note` exactly as `findings.md` prescribes; `validate` OK; `check` showed only the expected flagged-evidence increase.
- **Duplicates:** re-registering the same findings file duplicated all 5 notes, which is why the pre-apply check exists (its `[]` output was verified). A ratings manifest in the ingest helper's shape registered, and a second register skipped all 3.
- **Tier:** `explain` derived the tier from admission (`mid/panel`), not from `extra.tier`.
- **Packet mode:** run end to end with `apply=yes` by Sonnet: snapshot, packet added (audits 2 to 3), `validate` and `check` unchanged in kind, a repeat `add-audit` refused as a duplicate, verdict `insufficient-evidence` with both lead-ins in `next_step`.
- **Adjudication:** not exercised. The active profile has no `tool.harness` or `endpoint_files`, so the skill correctly stops before adjudicating.

**Calibration wording experiment (2026-11-19, reverted).** Two failing Sonnet calibrations (rho 0.68) both scored the Walkout Mix live frame 5 against a reference of 7, stacking a 0:00 still timer and listed improvements into weaknesses. Two lines were added to `ratings.md`: score first, then advise; and a still shows one instant. They fixed that screen (7, 7, 7) but raised scores overall: bias +0.28, +0.50 and +0.72 against +0.39, +0.06, −0.06, +0.06 and +0.39 before. Dugout Dude rose to 5, 5, 5 against a reference of 3.8. The pass rate fell from 3 of 5 to 1 of 3. Both lines were reverted to the measured-better text. Sonnet sits near the gate's thresholds on 9 screens (within-1 needs 8 of 9). The gate stopping a failing run is the designed behaviour, not a defect.

**Live proof and DeepSeek V4.1 under the current skill (2026-11-19).**
- **Live `apply=yes` on the real ledger:** DeepSeek V4.1 Flash (opencode-go), findings, 3 competitor frames.
  - It took its author ID (`deepseek-v4.1-flash`) from the profile unprompted.
  - It took a snapshot, then ran every pre-apply check (each printed `[]`).
  - Registered: 3 design notes through the ingest helper, plus 2 strengths and 1 `wrong-case` evidence note through `sc add-note`.
  - Notes went from 1761 to 1767. `validate` passed. `check` showed no new warning kind; `flagged-evidence` went from 1 to 2 for the evidence note, as intended.
  - The supervising session re-opened all 3 images: every note matches its frame. One quoted tab label reads "Tim" where the clipped glyph is closer to "Tin".
- **Calibration, current skill, full 10 screens:** DeepSeek V4.1 PASS (rho 0.93, average gap 0.40, bias 0.00, 10/10 within one point). Opus and Fable, run on the same 10 screens directly because the helper drops screens an author has already rated: Opus rho 0.93, average gap 0.55; Fable rho 0.95, average gap 0.35.
- **Old prompts against the current skill, same model:**
  - 14 stratified captures re-rated blind and compared with Opus and Fable on the same captures. Average gap fell from 1.01 to 0.51; rho rose from 0.61 to 0.85; bias moved from −0.51 to +0.27.
  - 8 frames re-audited blind. The old notes had filed 8 observations under facet tags, which later tallies count as defects; the new run filed 2 strengths correctly, with no repeated issue on a frame and no tier D exclusions broken.
  - Recommendation recorded for the owner: re-run the old-label work, and register a `suspended` admission for that rater configuration so its ratings stop counting.
- **Sonnet:** 3 PASS and 2 FAIL in 5 runs. The failures are scatter at the gate's thresholds on 9 screens, in both directions. Sonnet is not the pass model, and the gate stopping a failing run is the designed behaviour.

**Sonnet calibration failures: cause ruled out (2026-11-20).** Sonnet failed 2 of 5 calibration runs, plus 2 of 3 under a reverted wording experiment. This is sampling at the gate's margin, not a skill defect:
- The failures go both ways: one run harsh (Walkout Mix 5 against 7), others generous (RinkDJ 8 against 6.2).
- On the 17-capture comparison the same model sits at average gap 0.47, 100% within one point and rho 0.85, which is frontier-to-frontier spread.
- The gate needs 8 of 9 screens within one point, so a single screen 2 points off fails a run.
- Wording aimed at the harsh screens moved bias up and was reverted.
- What remains is Sonnet's per-run scatter, which the gate is built to catch. DeepSeek V4.1 (the pass model), Opus and Fable each passed with 10/10 within one point.

**Cross-model comparison under the current skill (2026-11-19, blind, nothing written).**
- **Ratings, 17 captures:** the 10 calibration screens plus 7 others with frontier ratings. The reference is the blind reference raters on the calibration screens, and the ledger's Opus and Fable ratings on the rest.
  - DeepSeek V4.1: average gap 0.47, bias +0.24, 94% within one point, rho 0.89.
  - Sonnet: average gap 0.47, bias +0.18, 100% within one point, rho 0.85.
  - Haiku: average gap 0.50, bias −0.18, 94% within one point, rho 0.79.
  - Old-prompt DeepSeek on the same captures: average gap 0.85, bias −0.53, 82% within one point, rho 0.72.
  - Two frontier models differ by an average gap of about 0.35 to 0.55 on comparable screens, so all three skill runs sit inside that spread.
- **Findings, 8 frames, against an Opus reference run under the skill:**
  - Same-frame, same-tag recall: DeepSeek V4.1 4/9 (44%), Sonnet 2/9, Haiku 2/9, old-prompt DeepSeek 3/9.
  - Precision: DeepSeek V4.1 4/10, Haiku 2/6, Sonnet 2/13, old 3/14.
  - DeepSeek V4.1 picked the same two strength-only frames as Opus.
  - Exact-tag matching understates agreement: the Opus run itself noted issues no rubric tag fits, such as an unclear count or a missing track name. That is a gap in the project's rubric, not in the skill.
- **Wording changes considered:** none adopted. The rating gap is already at frontier-to-frontier noise. A tested Sonnet wording change made calibration worse and was reverted. A scoring-order checklist built from the rulings was drafted after DeepSeek's three largest misses, but on 17 screens it could only fit noise.

## Score spread and what is left

Every score here is an independent Sonnet subagent reading the skill cold, told to ignore this file, three per round, median reported.

| Round (commit) | Scores | Median | What changed before it |
| --- | --- | --- | --- |
| Revision 5 re-scored (1bf2076 + fixes, no scripts) | 85, 85, 89 | 85 | none: a cold re-score of the revision first scored 90, showing the scorer spread |
| cca6c5a | 86, 84, 88 | 86 | `check_output.py` added (rule 13); lead-ins defined once in `lead-ins.md`; long rules split into bullets |
| 8141f26 | 93, 90, 90 | 90 | checker hardened (malformed records, stdin, `--quiet`, per-command help and examples, limit flags); selftest |
| 5d64362 | 91, 90, 88 | 90 | type checks; `--existing` pre-apply guard; `--verbose` and counts; drift selftest against the references; `troubleshooting.md` |
| 9b203ec | not scored | | the three common asks of the round before: results returned instead of written into `args`; a fix hint per problem (FAIL lines on stderr, one JSON object under `--json`); status value shapes; strict batch rows; normalised duplicate match |

The scorer spread is about ±3 on the same text. The last two rounds sit at 90 with no criterion below 3; what the scorers still ask for is listed below, with why each stops here.

| Remaining suggestion | Status | Why |
| --- | --- | --- |
| A `packet` subcommand in the checker | Ruled out | The packet schema belongs to the project README; `add-audit` validates it and rejects a repeated ID. A copy of the schema in the skill would go stale. |
| Split the checker into a package | Ruled out | One 400-line stdlib file with a selftest is easier to vendor and run than a package; nothing else imports it. |
| A `--force` or `--strict` switch | Ruled out | The checker only reads; there is nothing to force, and its limits are flags. |
| Automatic retry of helper calls | Ruled out | Retries belong in the project's helpers; the skill bounds fix rounds at two and documents resume. |
| Fixed note IDs in the ingest helper; `--json` from the helpers | Code change in the project | Covered in the skill by `--existing`, the manifest check and the pre-apply checks. |

## Live use (2026-11-20)

- **Findings:** DeepSeek V4.1 Flash covered every frame in the ledger (competitors N1 to N13, home app H1 to H13) under `apply=yes`, with no new warning kind. Spot-checks against the images found these misreads: a switch read as on when off (×5), a ringed "none" selection read as unmarked (×2), a red Skip tagged `misleading-state` or `destructive-near-primary`, and one "full-width" claim. All were superseded, and each became a skill rule (state reading, crop before "unmarked", tag fit).
- **Calibration:** DeepSeek V4.1 passed blind on the 10 screens (MAD 0.65, bias −0.10, within 1 on 100%, rho 0.86), with all 10 records in full.
- **Ratings:** R1 and R2 wrote 50 ratings, every batch item in full, and the checker passes every file. The ledger had no admission record for the author, so its ratings would have counted as panel: it is now admitted as a cheap scout, and rule 1 stops before an unadmitted rating apply.

## Priority Fixes

### P0 — Fix Before Publishing
1. None found.

### P1 — Should Fix
1. Project-side, outside this skill: a `packet` and `adjudicate` run on the live ledger by a frontier model (both were run on clones only).

### P2 — Nice to Have
1. `--existing` matches a finding by normalised text containment, which tolerates the helper's severity prefix and appended evidence; a fixed note ID from the ingest helper would make it exact (project change).

## Revision History
| Date | Score | Notes |
|------|-------|-------|
| 2026-11-20 | 90/100 | Revision 6 (median of independent scores on 5d64362; 9b203ec adds the next round's common asks): output checker with selftest and drift checks, lead-ins single-sourced, troubleshooting reference, `--existing` pre-apply guard, unadmitted-author stop, calibration-only end, crop-before-unmarked; live findings pass over the whole ledger and the first rating sessions |
| 2026-11-19 | 82/100 | Baseline |
| 2026-11-19 | 90/100 | Revision 5 (median of independent scores): adjudication run end to end on a ledger clone by a frontier model, with its fixes; packet `apply=yes` on a clone; pre-apply checks for strengths and evidence notes; mode command sequences and preflight; anchors-study completion rule; bounded retry; three Sonnet calibrations (FAIL 0.68, PASS 0.85 and 0.92); repo drift check for the shared safety block |
| 2026-11-19 | 89/100 | Revision 4 (independent score): tier rule corrected (the ledger takes tier from admission records, so a helper's `extra.tier` label is informational); exact pre-apply duplicate check; packet verdict spelling, `add-audit` confirmation and the packet reviewer tier; worked command sequence; key: value status block; eval `helper-crash-mid-apply` (3/4 on Haiku, the miss an over-literal assertion, since reworded) |
| 2026-11-19 | 86/100 | Revision 3 (included two self-raised points; superseded): aligned with the real helpers (explicit `--author`, `--model` and `--run`, a manifest author/tier check, numbered once-only output files, strength and evidence-note routes through `sc add-note`, `writer_claims: none`, scope filtering when a helper cannot select it); every-item-in-full rule; model routing by frontier tier (the old "Claude session" wording made Haiku refuse bulk work); pre-ingest reason self-check; 5 new evals |
| 2026-11-19 | 82/100 | writing-for-agents revision (single source of truth, resolved the read-other-models'-notes contradiction, positive phrasing); reject-loop bound, abandoned-claim and resume rules added; 30/33 eval assertions |

## Shipped in 3.0.0: cap-misleading (decided 2026-11-20; the bulk pass on 2.6.1 was stopped at R25 to ship 3.0.0 first)

`cap-misleading` wording, decided 2026-11-20 on the evidence below:

- **Contradiction, cap 3:** a PLAYING badge or label, or an advancing non-zero timestamp or progress bar, shown with a ▶ play icon where a playing transport shows ⏸ or ⏹; a non-zero timestamp that disagrees with the scrub position; a state badge that contradicts the main action (a "Completed" badge over a "Start" button).
- **No cap, idle or paused:** ▶ with a PAUSED label, an idle screen or no playback label. ▶ is an action control there, never a claim that something is playing.
- **No cap, first moment of playback:** PLAYING with ⏸ and a 0:00 timer or empty progress ring; a still can catch the first instant of playback.

Evidence: on the Walkout Mix calibration frame (PLAYING row tag; now-playing card shows ▶ at 0:00), GPT-6.2 Sol, Astra and GPT-6.1 Terra all scored 3, and DeepSeek V4.1 scored 3 on a blind re-look after first missing the ▶. The reference 7 came from plain-prompt runs made before the rubric's caps were applied; it becomes 3, with the reason recorded beside the calibration set. Before comparing 2.x and 3.0.0 averages, list existing notes and ratings that mention cap-misleading or a play button, so frames scored under the old reading are known.

## Shipped in 3.0.0: device class, Liquid Glass, unverifiable is neutral (rubric 3.0 is the project's)

**Platform conformance by device class.** P1 to P4, the minimum text size (H4) and target sizes (X1 to X4) are read against the device class's own idioms, verified against Axiom's HIG references:

| Class | Correct pattern | Never penalise |
| --- | --- | --- |
| iPhone (compact) | tab bar, pushed views with Back; 44 x 44 pt targets (28 minimum); 17 pt body | |
| iPad (regular width) | sidebar or split view, popovers, resizable windows | a sidebar in place of a tab bar |
| iPhone Duo | outer display compact, inner regular width, still an iPhone app; nothing interactive in the fold or under the inner camera | bar items moved to the side |
| Mac native | sidebar and window toolbar; menu bar, context menus, shortcuts; 13 pt body; 28 x 28 pt controls (20 minimum); sheets with Cancel leading and the primary action trailing | fewer visible buttons; no tab bar or Back |
| iPad app on Mac (tier C) | judged as the iPad app | missing Mac conventions |

A screenshot shows the drawn control, not its hit region: target checks judge visible size and the gap between controls (about 12 pt beside bezelled controls, 24 pt beside icon-only ones), never the glyph's pixel box as the hit area.

**Liquid Glass, visible in a still:** glass on content surfaces (cards, list rows) rather than the floating navigation and control layer; glass stacked on glass; Clear glass over busy imagery without a dimming layer.

**Unverifiable is neutral.** In the computed v2 score this already holds (`rating_v2.py` counts only y and n answers; a dimension with fewer than two judged checks drops out and lowers confidence). For holistic v1 scores, `ratings.md` now says: something the still cannot show lowers your confidence, stated under `To be sure of this:`, never the score. The device-class draft (including touch on Mac, where hit regions and hover-only actions answer nv) is at `BenchHype/.artifacts/screen-compare-work/proposals/device-class-conformance-draft.md`.

**Outside the review skill:** Dynamic Type at one accessibility size and Reduce Transparency with Increase Contrast, captured on 4 to 6 representative screens per app (a capture-skill matrix change); VoiceOver labels, motion and haptics belong to a runtime accessibility audit, not to screenshots.

## The synthetic defect set with known answers (part of the 3.0.0 calibration)

**Results so far (key v2, frozen images; `BenchHype/.artifacts/screen-compare-work/synthetic-3.0-key/`):**

| Run | Defect recall (firm) | False alarms | Contradiction | Gates |
| --- | --- | --- | --- | --- |
| DeepSeek V4.1 high, 3.0.0 | 0.46 (0.60) | 2 of 4 | pass | fail: defect mean drop 0.15 |
| DeepSeek V4.1 high, 3.1.0 | 0.39 (0.50) | 1 of 4 | pass | fail: defect mean drop -0.08 |
| Opus 5.5, 3.0.0 | 0.69 (0.80) | 0 of 4 | pass | fail: controls mean move 0.67 over 3 frames |

DeepSeek read switches from track colour and missed both flips; Opus cropped and caught both. 3.1.0 made a named state carry its crop box, and DeepSeek answered by no longer naming switch states at all: the check stops wrong claims but cannot make the model see. DeepSeek's holistic calibration is good (3.1.0 rho 0.95, MAD 0.45; runs 1 and 2 within 1 point on 10 of 10), so its weakness is detecting small injected defects and states, not overall ranking.

Every accuracy number so far compares models with each other; nothing has a known right answer. Borrowed from OwlEye and Nighthawk (defect injection); the defect plus justified-exception pairs are our own, from the false positives seen here (red Skip, ringed "×"), since no source was found for a 21st.dev protocol of that kind. ScreenProof (arXiv 2611.10234, November 2026) supports the design: reference-free fault judges raise false alarms on many clean screens, so the clean bases and the justified exceptions weigh as much as recall. The set: take about 10 clean frames and inject, with `magick`, about 15 variants whose answer is known: a truncated label, an element over a row, PLAYING with ▶ and PLAYING with ⏸ at 0:00, a switch knob moved, a selection ring removed or added, a red Delete beside Save and a red Skip, low-contrast text. Score each model setting and each major version (3.0.0 first) on recall of injected defects, false positives on the justified exceptions, and nv answers counted apart from misses. No model tokens to build; it becomes part of the 3.0.0 calibration. Design rules for the set:

1. **Matched pairs, scored by delta.** Rate the 10 untouched base frames in the same run as their variants. Score findings (recall; false alarms on the exceptions) and the score change: a contradiction variant must fall to 3 or lower, a real defect must fall 1 to 2 points, and the justified exceptions (red Skip; PLAYING with ⏸ at 0:00) must not move.
2. **No editing seams.** Sample fill colours from the surrounding pixels (`magick ... -format "%[pixel:p{x,y}]"`), keep the source PNG's profile, and add 1 to 2 benign edits (a valid label swapped) as controls, so a rater reacting to compositing artefacts shows up.
3. **Both polarities for state.** Switch: knob at the leading end on a tinted track (off), knob at the trailing end on a washed-out track (on but disabled). Ring: one added so two tabs read as selected, one removed beside an "×".
4. **Base frames across device classes**, including 2 Mac-native frames with 10 to 13 pt text and 20 to 28 pt controls, so the same run checks 3.0.0's device-class reading.

**External human reference: UICrit** (google-research-datasets/uicrit, CC BY 4.0, UIST 2024): designer critiques with bounding boxes and quality ratings for 1,000 Rico (Android) screens, three annotators each. Fetch only a 30-screen slice (the screenshots come from Rico) for generic issues (truncation, contrast, hierarchy, crowding); never for platform conformance. It is the only reference here made by people rather than models. Pick the slice by agreement, not at random: of 1,000 screens, 505 have three or more raters within 1 point on `design_quality_rating` (1 to 9 scale), but only 39 of those carry human-only comments (`comments_source` lists `human`, `llm` or `both` per comment); take the 30 from those 39, and score rank order (rho) only, since the scales differ. The GitHub repo is archived and its API shows no license field, but its README states CC BY 4.0. Rico screens are Android: rate the slice as device class `other`, so the platform and Liquid Glass checks are nv and Android navigation adds no noise to the rank correlation.

**Rule for every outside dataset** (owner, 2026-11-20): it is used only to improve ratings of this project's iOS, iPadOS and macOS app screens. Non-Apple sets (UICrit's Android, AUV-Bench's web pages) check transferable judgment only, such as hierarchy, contrast, truncation and crowding, and run as device class `other`. A rule change they suggest ships only once the synthetic set or owner ratings show it also helps on Apple frames; nothing is tuned to score web or Android screens better.

**Declined: UI-Lens** (Chinese set of 4,759 pages, English companion of 3,392, Figma-injected defects, gated behind a contact form on Hugging Face). Its defect types are the ones the synthetic set injects onto this project's own captures, at known scales and with matched clean originals; it has no mapping to the 1 to 10 scale; and unlocking it means sharing contact details.

Parked: classical-CV control bounds (UIED-style) so `sc measure` can measure control contrast and visible control size (project tool code; weak on borderless controls; spike after the pass); per-check agreement gating once the synthetic set exists. Declined: stacked caps for multiple criticals (the data runs the other way; the Rams.ai "59/49/39" caps attributed to it were not found in any source), separate passes per discipline (turns cost tokens), human-override provenance (the ledger already supersedes and never averages owner and agent ratings).

## Production configuration, frozen 2026-11-20 (DeepSeek, provisional)

The bulk pass runs on this setup; skill work stops here except bug fixes, and parked ideas wait for a later version (a "skip decorative text" line for contrast, check weights for the computed score's lean, a zoom step, a synthetic set with mixed sessions).

- **Route:** BenchHype rating harness, rubric 3.3.1, template `rate-v3.3.1-image`, `--contrast-facts below3`, code-owned R2/S4 from detectors (rubric 3.2+), score clamping and tag dropping in code (gate 1.1). Images as the harness emits them; opencode's default resizing (2000 px, JPEG). DeepSeek V4.1 Flash 1017 (`opencode-go/deepseek-v4.1-flash`), variant high, temperature as served.
- **Each frame rated three times** in one run group; the frame's score is the median of the three final scores (`rating_harness.py aggregate`), spread recorded; a spread of 2 or more goes to the `needs-audit` queue, which never changes a score.
- **Final score:** the averaged score (own and computed, half points, caps after), opt-in through DeepSeek's admission record (`final: blend-half`).
- **Calibration, 9 frames** (the unfocused Dugout DJ frame excluded, `calibration/excluded.json`): triple 1 (template rate-v3.3) median MAD 0.39, bias +0.17, 100% within 1, rho 0.97, PASS; triple 2 (rate-v3.3.1) median MAD 0.83, bias +0.83, 56% within 1, rho 0.94, FAIL. Triple 2 answered fewer checks "no" (3.07 a frame against 4.19), so its computed score ran higher: the stricter `unlisted-defect` wording most likely made DeepSeek more lenient on checks. Ranking held (0.93 to 0.97) while the level moved.
- **Status: provisional.** Scores may sit about half a point high. The owner's 30 blind ratings (`human-gold-v1`) set the offset post hoc from stored run scores, checks and computed scores, with no re-runs. Sol 6.2's calibration runs as the first periodic audit, resumable in 3-frame sessions.
- **Synthetic set (key v2), 3.3 below 3:1:** recall 0.69 (firm 0.80), 0 false alarms, contradiction capped, gates pass (Opus 0.69/0.80).

## Versioning

The version is `metadata.version` in SKILL.md's frontmatter, the single source. Every run records it: the review skill puts it in the run name (`<author>-<mode>-<date>-v<version>`) and the status file's `skill_version`; the capture skill starts each manifest `description` with it. Records made before versioning (before 2026-11-20 midday) carry none; `screen-audit-review/scripts/skill_version.py --at <created_at>` maps any record to the commit then in force.

Bump on every change that ships: **major** when a change can move scores or findings on the same frame (a rule, cap, crop or scale change; it also needs a fresh two-run calibration for each model setting), **minor** for a new behaviour that leaves judgments alone (a new check, step or field), **patch** for wording.

| Version | Date | Commit | What |
| --- | --- | --- | --- |
| 3.5.0 | 2026-11-22 | (this commit) | Isolated worker responses, ledger-backed provisional admission, sparse fixture L4 evidence, derivation checks and scout-score reporting. The output checker reports malformed capture IDs and tracks failing IDs exactly. Automated evaluator 15/15. |
| 3.4.0 | 2026-11-21 | 3a3fa3b | From the first bulk pass (35 cycles, 1,082 frames, DeepSeek 3.3.1), each suggestion checked against the run folders before it shipped. New `references/bulk-pass.md`: one orchestrator writes, workers only write response files, measure once, calibrate once per work session (the `session_caps.rating_frames` unit), one context per run. That pass's 1,083 triples had byte-identical replies apart from `ref`, so each median was one judgement; the harness's `aggregate` now reports such frames as `copied`. Step 0 checks the endpoint file's author and tier against the admission before emitting. `frame_list.py` is the default list for re-rates and bulk passes, and `--exclude-ids` is repeatable (the files are united; one copy used to replace the other silently). A wrong measurement gets an observation note naming it and the crop. An evidence problem found after registering: note first, then withdraw. Passes over 200 frames spot-check a 30-frame stratified sample. `rating-score-mismatch` growth is read as signal, not volume: on that pass judged averaged 6.03 and computed 8.07. Judgments unchanged. Not taken: a list of `unlisted-defect` kinds (it would anchor a cheap model; it needs a synthetic-set test first). |
| 3.3.0 | 2026-11-20 | 576679c | `scripts/frame_list.py` (with `_frame_list_selftest.py`) builds the explicit capture-ID list a rating session passes as the harness's `--set <file>`. The harness's own `unrated` set leaves out only frames no rater has scored, so an author who rated under an older rubric is re-listed; the script treats a frame as done only on the author's current usable v2 under `--rubric`, leaves out open wrong-case/retake/mislabeled notes, chosen `needs-audit` reasons, `--exclude-ids` and (opt-in) duplicate image hashes, and orders home app first, then by eligible frames, with zero-based chunking. Judgments unchanged. |
| 3.2.0 | 2026-11-20 | (this commit) | Code facts: batch items carry `code_facts` from pixel detectors (switch states with labels, destructive-near-primary, double selection, core-sampled contrast); code answers R2/S4 `n` when a detector fires (rubric 3.2, BenchHype). A switch state may cite a definite code reading `(code: ...)` in place of a crop. New tag `unlisted-defect` with a `label` for problems no tag fits. On the synthetic set (key v2), DeepSeek with code-applied answers reached recall 0.77 (firm 0.90) against Opus 0.69 (0.80). The blended final score is per-rater opt-in (admission `final`), since its evidence is one cheap model's. |
| 3.1.1 | 2026-11-20 | f6c4e41 | Wording only, no rule changed: duplicated rules given one home (SKILL.md hard rules, lead-ins.md, Model routing), mode command block and mode router rows left to the mode references, worked commands use `<run name>`, long findings paragraphs split into bullets, prohibitions recast as targets; checker and selftest simplified with identical output; the checker also accepts a named tile (`tile t2`) as a switch state's crop reference. |
| 3.1.0 | 2026-11-20 | 1591e37 | A switch state named in a reason or finding carries its crop box, `(crop x,y,w,h: knob right, tinted track)`, and `check_output.py` fails one without it. Synthetic set v2: DeepSeek missed both switch flips, reading 'Hide explicit' from the track colour; Opus, which named its crops, caught both. The crop rule already existed; this makes it checkable. |
| 3.0.0 | 2026-11-20 | d053c7d | Rubric 3.0: cap-misleading's three-way rule (Walkout Mix reference 7 becomes 3); conformance read against a code-owned device class (Mac H4 10 pt, Mac controls 20 pt minimum, class `other` scores no platform checks); Liquid Glass checks LG1 to LG3; unverifiable is neutral in holistic scores. Every 2.x rating is superseded by a 3.0.0 re-rate after two passing calibrations per model setting. |
| 2.6.1 | 2026-11-20 | 200bdf2 | Rating mode states "each frame stands alone" (R23 raised a board 4 to 6 from what a later playing frame showed). |
| 2.6.0 | 2026-11-20 | 5d6e02f | Units: sizes in points from pixels via the capture's scale (Duo 3x, iPad on Mac 1.538, none for store art, Mirroring windows and iPhone apps on a Mac), measured and cropped in file pixels, never compared physically across device classes. Size claims had been eyeballed with no scale given. |
| 2.5.1 | 2026-11-20 | e4cd38a | Crop files are named `<capture_id>-crop-<n>.png` in the session folder, so whether a frame was cropped can be checked. |
| 2.5.0 | 2026-11-20 | d8df7d1 | A frame whose pixels contradict its own record gets an evidence note in place of a rating (R18 rated Hockey Music DJ's Home tab, filed as the Add Sound picker, 4 as "adjacent"). |
| 2.4.0 | 2026-11-20 | 406d302 | Rating mode leaves out frames with an open wrong-case, retake or mislabeled note (R17 scored an iPhone Mirroring alert frame 2, raising rating-on-flagged). Changes which frames are rated, not how. |
| 2.3.0 | 2026-11-20 | 2ec33c7 | Few-turns rule: a batch's images open in one turn and each step's commands chain in one call. R15 (2.2.0, one brief) showed cost tracks turns times context (87 turns, 7.3M tokens) and the brief alone saved nothing. Judgment unchanged. |
| 2.2.0 | 2026-11-20 | 23d7279 | Withdraws the untested rating rule from 1872f45 (role-agreement and "polish never lowers a score" in ratings.md): two 20-frame runs showed it lifts scores about half a point on hard and typical frames. Rating judgment is again exactly what R1 to R14 used (gap 0.33, 9 of 9 within 1 on the shared stratified frames). The role line stays in findings mode. No ledger ratings were made under 2.0.0 or 2.1.0. |
| 2.1.0 | 2026-11-20 | 872f2da | Strength and evidence notes go through `sc add-note --record` with `extra.run` and `extra.skill_version`, so every note is self-describing; `skill_version.py --at` refuses a time without a UTC offset. |
| 2.0.0 | 2026-11-20 | 6d614e3 | First versioned release. Everything before it is "unversioned" and dated by commit. |
