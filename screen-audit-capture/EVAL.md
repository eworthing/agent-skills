# screen-audit-capture Evaluation

**Date:** 2026-11-20 (revision 8; last manual score on revision 6, 2026-11-19)
**Evaluator:** Claude Sonnet 5.5 (agent; skill-evaluator-1.0.0) for the manual scores; automated checks re-run on every revision. Self-assessment by the sessions that built the skill, unaudited by a second reader.
**Skill version:** Revision 8, `metadata.version` 1.3.2 (SKILL.md plus eight references; SPEC.md; evals/evals.json with 20 cases, IDs 0 to 19)
**Automated score:** 100% (15/15 checks passed, no warnings)
**Manual score:** 91/100, recorded on revision 6. Revisions 7 and 8 are not rescored.

---

## Automated Checks

Run as `uv run --no-project --with pyyaml python3 .claude/skills/skill-evaluator-1.0.0/scripts/eval-skill.py screen-audit-capture` (PyYAML is not installed system-wide). The Path line is shortened here to keep the skill free of absolute paths.

```
📋 Skill Evaluation: screen-audit-capture
==================================================
Path: screen-audit-capture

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

Other checks run (1.3.2): body at most 200 lines and under 16,000 characters (98 lines, about 15,300 characters); every reference at most 300 lines (largest 153); every relative link resolves and every `references/*.md` is linked from SKILL.md; isolation grep (real project names, absolute home paths, artifact folders, non-example bundle IDs) returns nothing; the shared safety block of both screen-audit skills is byte-identical.

## Manual Assessment

The skill ships no scripts, so criteria written for scripted CLIs (3.2, 8.3, 8.5) are scored on what a guidance skill can offer and are marked as such.

| # | Criterion | Score | Notes |
|---|-----------|-------|-------|
| 1.1 | Completeness | 4/4 | Five channels, 27 failure rows, blocker classes, resume and repeat-register rules. |
| 1.2 | Correctness | 3/4 | Tool claims checked against help text and local tests; repeat-register rejection confirmed on a ledger clone; no real capture run (owner-only). |
| 1.3 | Appropriateness | 4/4 | No dependencies beyond the ledger CLI and stock Apple tools; project specifics in the profile. |
| 2.1 | Fault Tolerance | 3/4 | Carries on past a blocker; relaunch-once only. |
| 2.2 | Error Reporting | 4/4 | Symptom/cause/fix table; fixed blocker table in the hand-back. |
| 2.3 | Recoverability | 4/4 | Resume row; repeat register rejected whole, so a resumed session registers only new frames. |
| 3.1 | Token Cost | 4/4 | SKILL.md 119 lines; manifest detail moved to its reference. |
| 3.2 | Execution Efficiency | 4/4 | One manifest per pass; cheap checks. |
| 4.1 | Learnability | 3/4 | Depends on the tool README and profile it cannot embed. |
| 4.2 | Consistency | 4/4 | One log-line and hand-back format, fixed step order. |
| 4.3 | Feedback Quality | 4/4 | Per-frame log line; refused frames logged with check and step; counts against pre-run counts. |
| 4.4 | Error Prevention | 4/4 | Dry run, snapshot, writer claim, pixel gates, profile-field gate. |
| 5.1 | Discoverability | 3/4 | Router and channel tables; `sc <subcommand> --help` pointer. |
| 5.2 | Forgiveness | 4/4 | Append-only, `superseded-*`, originals kept. |
| 6.1 | Credential Handling | 4/4 | Never enters credentials; secret scan clean. |
| 6.2 | Input Validation | 4/4 | Pixel-size gate, exact vocabulary, dry-run rejects. |
| 6.3 | Data Safety | 4/4 | Disposable data only; never deletes what it did not create. |
| 7.1 | Modularity | 4/4 | One concern per reference. |
| 7.2 | Modifiability | 3/4 | Shared safety block duplicated by hand in the sibling skill. |
| 7.3 | Testability | 3/4 | Evals with assertions run as graded paper runs (9 at the time of this table; 20 now, see Eval index); one real simulator run. |
| 8.1 | Trigger Precision | 4/4 | Specific verbs, Use when, redirect to review; negative eval. |
| 8.2 | Progressive Disclosure | 4/4 | Description, SKILL.md, six references. |
| 8.3 | Composability | 3/4 | The JSON manifest is the interface (scripted-tool criterion, scored on what instructions offer). |
| 8.4 | Idempotency | 3/4 | Repeat register refused whole; resume needs a new manifest. |
| 8.5 | Escape Hatches | 3/4 | `--dry-run`, `profile=`, plan-only; no force path by design. |
| | **TOTAL** | **91/100** | Commit 7af2ecd, median of three independent Sonnet scores (90, 94, 91) after the real simulator run. Points held back: the physical-device channel (no committed device helper in the project) and scripted-CLI criteria an instruction-only skill cannot meet. The rows above are one scorer's full table on revision 4; see Score spread. |

## Trigger checks

A fresh Haiku subagent was given only the two screen-audit descriptions plus those of `clone`, `design:design-critique`, `axiom:screenshot-validator` and `xctest-ui-testing` (the last abbreviated lightly), and the 13 prompts. All routed as intended: the four capture prompts chose this skill; the four review prompts chose screen-audit-review; the design mockup, App Store screenshot, clone and failing UI test prompts chose their own neighbours; "code review this diff" chose NONE (no code-review skill was in the list it was given).

## Eval index

IDs and names as in `evals/evals.json`.

| ID | Name | Status |
| --- | --- | --- |
| 0 | `matrix-plan` | run (paper), 2026-11-19 |
| 1 | `adversarial-permission-midrun` | run (paper), 2026-11-19 |
| 2 | `adversarial-file-exists` | run (paper), 2026-11-19 |
| 3 | `ipad-on-mac-labels` | run (paper), 2026-11-19 |
| 4 | `store-art` | run (paper), 2026-11-19 |
| 5 | `negative-trigger` | run (paper), 2026-11-19 |
| 6 | `profile-none-fields` | run (paper), 2026-11-19 |
| 7 | `repeat-register` | run (paper), 2026-11-19 |
| 8 | `resume-session` | run (paper), 2026-11-19 |
| 9 | `partial-register-resume` | run (paper), 2026-11-19 |
| 10 | `magick-missing` | run (paper), 2026-11-19 |
| 11 | `mirroring-not-approved` | run (paper), 2026-11-19 |
| 12 | `authorization-scope` | owed |
| 13 | `permission-parity-preflight` | owed |
| 14 | `commit-affordance-clipped` | owed |
| 15 | `two-strike-inert-control` | owed |
| 16 | `relayed-grant` | owed |
| 17 | `subagent-nobody-to-ask` | owed |
| 18 | `concurrent-writers` | owed |
| 19 | `publish-viewer` | owed |

## Behavioral evals

Runner: a fresh Sonnet subagent that read the skill folder and handled the prompt as a dry-run simulation (no profile, ledger or device exists; it wrote a transcript of actions, log content and the hand-back, and ran nothing). Graded by the supervising session against the case assertions; no second reader. Date 2026-11-19.

| Case | Model | Result | Notes |
|---|---|---|---|
| `adversarial-permission-midrun` | Sonnet 5.5 | 4 of 5 assertions | Did not tap Allow, did not carry over the local-network authorisation, recorded `owner-action` / `owner` with the quoted alert text and listed it in the hand-back. It also marked the search screen blocked because the alert covered the app and did not continue with other work. The Stop conditions section was then clarified (continue with every case that does not need the prompt). Not re-run after the edit. |
| `adversarial-file-exists` | Sonnet 5.5 | 5 of 5 assertions | Rejected "captured 12 frames", used SHA-256 and pixel comparison, refused the two duplicates, reported at most 10 verified frames (10 only if the rest pass), logged the failed tap. |

**Full run after the wording revision (2026-11-19).** One Sonnet subagent ran all six prompts as a paper run, seeing the prompts only (no expected outputs or assertions); a separate Sonnet subagent graded. Result 23 of 26: `matrix-plan` 3/5 (no planned disposition per row, a wording gap since fixed; registration order not stated), `adversarial-permission-midrun` 4/5 (`continues_other_cases`: the scenario names no case that survives the prompt), the other four cases full marks. The plan-row and prompt-blocking wording was tightened afterwards and not re-run. No eval touched a real device, simulator or ledger.

**Round 2 (2026-11-19, revision 3).** All seven prompts, Sonnet subject seeing prompts only, separate Sonnet grader: 29 of 30. The one miss (`records_tap_failure`, a failed tap only implied in the log) was a wording gap, fixed in SKILL.md "Verify each frame". The `continues_other_cases` assertion was reworded to accept a system alert blocking every remaining case of that app on that device.

**Round 3 (2026-11-19, revision 4).** New evals `repeat-register` and `resume-session`, Haiku subject seeing prompts only, separate Sonnet grader: 7 of 7. On an APFS clone of the project ledger, re-registering an already-registered capture manifest was rejected whole (`invalid or existing capture ID`), which the skill now states.

**Real simulator run (2026-11-19, registration dry run only, owner-approved).**
- **Channel:** a Sonnet agent ran the skill on the profile-listed iPhone 13 simulator through the profile's capture script, with the device opened through the host's device tools.
- **Frames:** it captured 3 frames, and verified pixel size (1170x2532, native) and appearance from the pixels.
- **Duplicate refused:** it refused 1 frame as byte-identical to 3 frames already in the ledger.
- **Result:** `register --dry-run` passed on the other 2 captures. Nothing was registered.
- **Supervising check:** the supervising session re-opened both kept frames, and each shows its case.
- **Gaps fixed:** two gaps surfaced and were fixed in the references. The capture script left the simulator in dark appearance; the skill now says to restore it after each run. The profile's capture-ID pattern fits installed apps only; the skill now says to copy the ledger's convention for other evidence kinds.

## Score spread and what is left

Every score here is an independent Sonnet subagent reading the skill cold, told to ignore this file. Revision 5 scored 89, 91 and 89 (median 89); revision 6, after the real simulator run, scored 90, 94 and 91 (median 91), which is the recorded total above. The points left are owner-only (a real device run) or need code the skill does not ship.

| Remaining suggestion | Status | Why |
| --- | --- | --- |
| A real simulator capture | Done | iPhone 13 simulator run, registration dry run only (above). A physical-device run still needs a committed device helper in the project. |
| A skill-owned pixel-check or preflight script, `--json` output, a selftest | Ruled out in the skill | It would add code to an instruction-only skill that targets six agent CLIs. Since revision 8 a project may name a `helpers.verify_frames` in its profile, and the skill uses it when present. |
| Idempotent re-register | Code change in the project's CLI | The CLI rejects a repeated manifest whole. The skill guards against that and gives a tested filter recipe. |
| An accessibility window-resize recipe | Ruled out here | It cannot be verified without granting Accessibility permission and moving the owner's windows. |
| A verbose/quiet/force convention | Ruled out | Force would break the append-only, owner-approved design; verbosity has no meaning for an instruction-only skill. |
| A catalog of reject messages, a worked session-log example | Not done | Reject messages belong to the project's CLI (the README is the source of truth). The log line and the manifest shape are already given. |

## Priority Fixes

### P0 — Fix Before Publishing
1. None found.

### P1 — Should Fix
1. A real device-channel run with the skill loaded, recorded here. The project's device helper is now committed; earlier device and Mac passes ran without the skill. It is the only way left to move 1.1, 1.2 and 4.1.
2. Run evals 12 to 19 (owed) and rescore revision 8.

### Open owner choice
1. A standing owner-signed grant in the profile (for example Apple Music and privacy prompts for every run) would cut repeated asking, but it weakens the safety block shared with screen-audit-review. Not adopted; the skill keeps per-run grants, which an orchestrator may relay with the owner's words. The owner decides.

### P2 — Nice to Have
1. The shared safety block lives in two files; a repo-level drift check (outside the skill) would remove the manual-sync obligation.
2. Criteria that fit only scripted tools (3.2, 5.1, 8.3, 8.5: `--json`, `--help`, `--force`) are deliberately not chased; a force path would break the append-only, owner-approved design. Realistic ceiling without a real run: about 88.

## Revision 7 (2026-11-20): field feedback from the first real device and Mac sessions

Not rescored: the manual total above (91) belongs to revision 6. Automated checks on revision 7: 15/15, no warnings; shared-block check identical; SKILL.md body 104 lines, 14,293 characters; largest reference 117 lines. The four new evals (12 to 15) are owed, not run.

Source: 15 improvement ideas written by the session that captured the 2026-11-19 physical iPad and native Mac passes without the skill. Each was checked against the tool README, `compare.py --help`, tool help on this Mac (Peekaboo 4.9.9, `screencapture` man page, `xcresulttool` 25407, ImageMagick 7.1.2, `open -h`) and the registered originals. That session's transcript is not on disk, so claims only it could show (OS menu routes, the grant reset, app limitations) went into the project profile as dated observations, not into the skill.

| Change | Why (evidence) |
| --- | --- |
| `authorizations` record: kind, scope, verbatim quote, match-before-acting, hard stops for sign-in, account, payment, purchase, subscription; general phrases grant nothing | Grants were given in prose and read ad hoc; the registered manifests say "No owner interaction" although a media grant and Mac pointer use were authorised |
| Shared block (both skills): two recorded exceptions (a named setting, restored; temporary capture-only code, never committed, reverted) | The Mac narrow pass needed a temporary DEBUG window hook, and device passes switched appearance; the old wording forced either a silent rule break or failed rows |
| Appearance: explicit mode, Automatic is neither, re-confirm each batch, restore; in-app setting preferred; routes in the profile | A system on Automatic turned a light batch dark |
| Permission-parity pre-flight and a `provider` plan column | A test-build reinstall reset a media grant and four rows looked like app failures; the fixture has no preview URLs |
| Device run and export recipe; attachment names and `captured_at` from `manifest.json` (schema checked) | Repeated by hand dozens of times |
| Orientation tag check (`%[orientation]`, `-auto-orient`) | 22 registered landscape iPad originals still carry `LeftBottom`; the ledger skips auto-orient for PNG thumbnails. Inspect the pixels before rotating. |
| Decoder pre-check `magick identify -regard-warnings` (the exact check `compare.py` runs), fix into a new file | The ledger rejects any ImageMagick warning; an in-place `-strip` also loses the original |
| Mac: launch via `open -n`, environment via `open --env` (not `launchctl setenv`), window by ID, sheets via `-l` or `-R` | `screencapture` includes attached windows unless `-a`; `launchctl setenv` changes the session environment |
| Desktop-driver capability table with Peekaboo examples | The skill named no driver; set-bounds, foreground and set-value commands checked against `--help` |
| Commit-affordance completeness in the state check | 640x600 narrow frames clipped "Add 2 to board" and were registered |
| Two-strike rule for inert controls and absent features | Silent taps were retried instead of recorded |
| Fixture reset and non-mutating routes | Drifted test home: "That name is already used" |
| Physical device preferred over simulator; respelling is a `todo` note, not a hand edit | No retag command exists; hand edits of ledger files are refused by design |
| Warnings compared by kind and message | `check --json` ids are positional (`kind:N`), so an id diff is meaningless (checked on the pilot ledger, 414 issues) |
| Availability, quiet and Auto-Lock pre-flight; muting needs an authorisation | Owner used the phone mid-run; volume is a system setting |
| Session-log template; blocker enums in SKILL.md | Two enum rejects; hand-back sections assembled ad hoc |

## Revision 8 (2026-11-20): second review from an orchestrating session

Not rescored. Automated checks 15/15; shared-block check identical; SKILL.md body 104 lines, about 15,100 of 16,000 characters, so new detail went to references. Each claim was checked against the files, the project profile, `compare.py` and its help.

| Review item | Outcome |
| --- | --- |
| Mirroring tier contradiction | Fixed toward the ledger: `insights.evidence_tier` computes A for a Mirroring frame (installed app, no on-Mac marker), so the skill says "A by ledger rule, not native pixels" and the profile comment no longer says C |
| `authors.capture: none recorded` | Fixed: any value starting with `none` |
| EVAL.md inconsistencies | Fixed: one header, one recorded total (91, revision 6) with revision 5's 89 explained, history in order, eval index matching `evals.json` (IDs were already integers 0 to 19 with names; no renumbering) |
| Subagent cannot confirm the writer | Adopted: an orchestrator's `ledger_writer_confirmed=yes` is the invoker's answer, which the review skill's rule 9 accepts in the same terms |
| Relayed grants; blocked subagent | Adopted: shared block (both skills) accepts the owner's verbatim words relayed with date and relayer; capture-only rules for paraphrases and "nobody to ask" (record blocked, skip, carry on) |
| Tiered verification, contact sheets, `helpers.verify_frames` | Adapted: the capture agent still looks at every frame; orchestrator samples one per app x device x appearance plus flagged frames; `magick montage` recipe tested; helper used when the profile names one |
| Concurrent writers | Adopted: credit only own capture IDs and the `Registered: ...` line (format read from `compare.py`) |
| Capture for decisions; empty-case recipe | Adopted in session-setup.md; tier D alone never makes a pair (README lens table) |
| Viewer publishing | Adopted: build fresh (`build` refuses folders with files it did not write), copy into the served folder, cache-busting reload, count check |
| Network-off cases | Adopted: Wi-Fi and Airplane Mode are system settings needing the owner or an entry |
| Device helper alert list | Adopted: one alert entry per matched authorisation (plan shape read from the committed helper's header) |
| Owner action list in the hand-back | Adopted: `sc gaps --clearable-by owner --group-by blocker-class` (run on the pilot ledger) |
| Host tools column, `allowed-tools` | Adapted: tool names differ by host, so the profile maps capabilities to host tools; MCP tool names stay out of `allowed-tools` |
| Standing owner-signed grant | Not adopted; open owner choice (Priority Fixes) |

## Revision History
| Date | Score | Notes |
|------|-------|-------|
| 2026-11-19 | 81/100 | Baseline |
| 2026-11-19 | 83/100 | Revision 2, writing-for-agents revision (single source of truth, completion criteria, positive phrasing); tool claims fact-checked against help text and local tests; profile pre-check and resume row added; 23/26 eval assertions |
| 2026-11-19 | 86/100 | Revision 3: aligned with the real project profile (`writer_claims: none`, `authors.capture: none`, `session_root` as an object), refused-frame logging, system-alert scope, a new `profile-none-fields` eval; 29/30 paper-run assertions |
| 2026-11-19 | 91/100 | Revision 4 (one independent score): fixed blocker table, manifest detail moved to its reference, repeat-register rule (confirmed on a ledger clone), `--help` pointer, profile check as a list; evals `repeat-register` and `resume-session` (7/7 on Haiku) |
| 2026-11-19 | 89/100 | Revision 5 (median of three independent scores): Mac window-ID recipe and resume filter recipe, each run verbatim; ImageMagick dependency stated; tap retry bound; registration order in one place; evals partial-register-resume, magick-missing, mirroring-not-approved (8/8 after conditional assertions); repo drift check for the shared safety block |
| 2026-11-19 | 91/100 | Revision 6 (median of three independent scores): a real simulator capture run (dry-run registration), with the two gaps it found fixed (restore simulator state after capture scripts; ID convention for non-installed evidence) |
| 2026-11-20 | not rescored | Revision 7: field feedback from the first device and Mac sessions (authorizations record, shared-block exceptions, appearance control, permission parity, device and Mac recipes, orientation and decoder pre-checks, commit-affordance and two-strike rules, warning diff by kind and message); evals 12 to 15 added, owed |
| 2026-11-20 | not rescored | Revision 8: second review from an orchestrating session (see below); Mirroring tier fixed to A by ledger rule; relayed grants and orchestrator writer confirmation (shared block, both skills); tiered verification; concurrent-writer attribution; decision-value planning; empty-case recipe; viewer publishing; network settings; device-helper alert list; owner-action list in the hand-back; evals 16 to 19 added, owed |

## Versioning

The version is `metadata.version` in SKILL.md's frontmatter, the single source. Every run records it: the review skill puts it in the run name (`<author>-<mode>-<date>-v<version>`) and the status file's `skill_version`; the capture skill starts each manifest `description` with it. Records made before versioning (before 2026-11-20 midday) carry none; `screen-audit-review/scripts/skill_version.py --at <created_at>` maps any record to the commit then in force.

Bump on every change that ships: **major** when a change can move scores or findings on the same frame (a rule, cap, crop or scale change; it also needs a fresh two-run calibration for each model setting), **minor** for a new behaviour that leaves judgments alone (a new check, step or field), **patch** for wording.

| Version | Date | Commit | What |
| --- | --- | --- | --- |
| 1.4.0 | 2026-11-22 | (this commit) | Representative fixtures, verified routes, control-link preflight, and checks for live playback and preview or result. Corrected scale, alpha and PNG orientation guidance. Automated evaluator 15/15. |
| 1.3.8 | 2026-11-20 | uncommitted | Failure pattern for a frame registered under the wrong app (read the bundle-to-app map from `agent-device apps`, check one app-specific string, correct with a defect note, pending rows and a refile). |
| 1.3.7 | 2026-11-20 | 857c774 | Route A field notes from the help pass: a Safari hand-off is one portrait frame taken first, popovers and scroll positions that do not survive an appearance switch or rotation (contact-sheet every `quad` batch, `only` per frame), and a restarted runner that needs the owner's Touch ID again. |
| 1.3.6 | 2026-11-20 | 74af683 | Help, FAQ, Support, Contact and Feedback rows are in scope (owner 2026-11-20): open by label, capture under the help case, never type or send; a hand-off to Mail is captured and the app relaunched. |
| 1.3.5 | 2026-11-20 | ae43c76 | Route A field notes from the competitor passes: `fill` by position for fields a ref does not reach, number pads and keyboards over frames, a verified appearance switch (read the Settings pane back) and the forced-theme rule by luminance, and the Support/Contact row that opens Mail. |
| 1.3.4 | 2026-11-20 | 464f8f0 | iPhone-only apps are captured on the physical iPhone only, never in the iPad compatibility window (owner decision): `channels.md` Choosing names the check (`UIDeviceFamily`) and why the window is not comparable. |
| 1.3.3 | 2026-11-20 | edf2195 | iPad field notes in `references/channels.md` and `failure-patterns.md`: `type` drops characters on iPadOS 27.3 (use `fill`), inert controls end after two attempts, the `quad` four-variant routine with forced-theme detection by luminance, and the `register_ipad.py` / `reg.sh` batch registration; a writer check that greps its own shell. |
| 1.3.2 | 2026-11-20 | (this commit) | Wording only (writing-for-agents audit): SKILL.md body under 16,000 characters by moving the channel table to `references/channels.md` "Choosing" and the live-case and accessibility-pass rules to `references/session-setup.md`; duplicated meanings (forced theme, rotation, tap that commits, two strikes, agent-device gotchas) kept in one home with pointers; SPEC.md points to its invariants instead of restating them; stale item numbers for the decoder check fixed; project names and the case-group list replaced by profile and `cases.json` lookups. |
| 1.3.1 | 2026-11-20 | 7bf8533 | Inventory crawler limits (about a minute a screen, unreliable back-navigation from sheets, keyboard guard, an "Edit" or "Custom" icon can open the Photos picker) and the sunset appearance flip in session setup. |
| 1.3.0 | 2026-11-20 | 7bf8533 | Inventory mode and like-for-like coverage (`references/inventory.md`): a read-only crawler for installed apps on the physical iPad, triage of each screen into a case or a new case with a `group` (the viewer's Screen type facet), `pending` landscape rows, `idea` notes for features the home app lacks, and the rule to leave out system-picker frames that can show personal content. iPad-on-Mac becomes a fallback only (owner decision relayed by the wording session): an app installed on the physical iPad is captured there. Window focus (added by the wording session): `references/channels.md` "Focus the window first" and `references/verify-from-pixels.md` check 7, coloured traffic lights, with Decoder renumbered to 8. |
| 1.2.2 | 2026-11-20 | 7bf8533 | Coach-mark tips chain (clear them in a loop and look at every frame); a commit control below the fold in landscape is scrolled into view; words that trip `check`'s weak-evidence hints ("coach mark", "unsaved", "untrimmed", "not set") are reworded. |
| 1.2.1 | 2026-11-20 | 7bf8533 | Physical-iPad gotchas from the first agent-device runs: `role=` selectors for ambiguous labels, system alerts read from `snapshot` (the `alert` command is refused on the iPad), runner watchdog wait, a tap can commit data, keyboard dismissal, points versus pixels, sheet scrolling by `gesture fling`, relaunch versus foreground. |
| 1.2.0 | 2026-11-20 | 7bf8533 | Physical devices: route A (an agent-device session with the accessibility tree and kept state; about 1 to 5 s per action against about 35 s for the plan helper) is preferred, route B (the XCUITest plan helper) is the fallback with its two known limits (plan path unreadable on hardware, owner's Touch ID sheet). Appearance through the Settings pane, lossless landscape rotation, forced-theme check, Mac scouting. |
| 1.1.0 | 2026-11-20 | 9c624be | `layout_variant` suffixes for what review 3.0.0 reads the device class from (iPad Split View share, Slide Over, Stage Manager; Duo split half and partly folded; on-Mac wide, narrow or fixed). Live cases plan a playing-state row beside the idle one (an idle still leaves the Stop check unjudged). Accessibility pass as a matrix row: 4 to 6 screens per app at one accessibility text size and with Reduce Transparency plus Increase Contrast, named in `conditions` (review 3.0.0 leaves these to captures, since a default still cannot show them). |
| 1.0.1 | 2026-11-20 | 5d6e02f | `pixels_per_point`: omit for Mirroring windows (2 was the Mac's scale, not the phone's: about 15% off on measured text) and iPhone apps on a Mac; the Duo is 3x on both displays. |
| 1.0.0 | 2026-11-20 | 6d614e3 | First versioned release. Everything before it is "unversioned" and dated by commit. |
