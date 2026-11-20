# Findings mode

Open when: the mode is `findings` (per-frame tagged notes). Read `fairness-and-verification.md` too.

A finding is a specific, checkable thing you can see in one frame, stored as a note that shows in the viewer's notes list. This mode is not scoring.

## Batch loop

Commands come from the profile's `helpers`; flags below are the usual ones. The helper's own usage line and header win wherever they differ (its flag for the home app may carry the app's name), and every author or model flag names you (SKILL.md Step 0 item 2).

1. `sc check --all`; note the counts. With `apply=yes`, `sc snapshot` and note the path.
2. Build batch `<n>`: `<helpers.batch> --audit [<home-app flag> | --competitors] [--own-only] --author <your author ID> --limit <findings batch size> > <session>/audit-batch-<n>.json`. The helper skips frames that already carry an audit note. `--own-only` is for a same-auditor pass; read in the helper's usage whose audits it skips, since it may key on one auditor tag rather than yours. If it does not key on yours, stop and ask the invoker which frames the pass should cover. A plain coverage pass needs no `--own-only`: the batch then skips frames any auditor has covered, which is what a coverage pass wants.
3. For each item: open the image, read the case `task` text, look at the whole image, then write 1 to 5 findings. Every item gets its own finding set, written out in full.
4. Write `<session>/findings-out-<n>.json`, a JSON array and nothing else, one object per batch item:
   `[{"capture_id": "<id>", "findings": [{"kind": "...", "severity": "...", "tag": "...", "text": "...", "evidence": "..."}]}]`
   Copy `capture_id` exactly from the batch. Count the objects against the batch items before ingesting; the counts match. `check_output.py findings <batch> <output> --strengths <strengths file> --evidence <evidence file>` (SKILL.md rule 13) checks this and the field rules, and must exit 0.
5. Dry run: `<helpers.ingest_findings> <session>/findings-out-<n>.json --author <your author ID>`. It validates and prints what it would add; open the manifest it wrote and confirm the author and auditor tag on the first note. Fix every reject and rerun, at most two rounds.
6. Add `--apply` only when the invoker wrote `apply=yes` for this run, once per output file. It takes a snapshot, then registers; the next batch skips the audited frames. Record each applied file name in the status file, so no file is applied twice. Before each `--apply`, check the ledger too: `sc list-notes --author <your author ID> --capture <first capture in the file> --json` must print `[]` (or run `check_output.py findings ... --existing <your notes as JSON>`, which checks every item). Anything else means the file was applied (perhaps by a run that died before its status file): skip it. Checking the first capture is enough because `register` stages and validates a whole manifest before writing, so a file is applied all or nothing (README, bulk registration). Record each result as `pre-apply check <file>: pass|skipped` in the status file. On a completion pass over frames that already carry your notes, the first-capture check cannot print `[]`; check instead that no note of yours on each capture has the exact text you are about to add, and record `pre-apply check <file>: text-match none|skipped <k>`. A correction to one of your own notes is a new note with `--supersedes <earlier note id>`, never a second copy. Re-registering a findings file duplicates every note, because helper-made notes carry no fixed ID.
7. Without apply, the batch would repeat, so move on with `--offset 0,8,16,...` (a new offset per batch) and list the manifest paths in the status file.
8. Stop at the session cap (`session_caps.findings_frames`) or an empty batch. Every image you open (frames and crops) stays in your context, and a model provider may refuse a request past a fixed image count. Open each frame once, crop only to settle a quoted detail, and when the run nears the provider's limit, end the session cleanly after the current batch (status file written) so a fresh session resumes; the pre-apply checks make the resume safe.

## The finding object

| Field | Rule |
| --- | --- |
| `kind` | `defect`, `observation` or `question` (below) |
| `severity` | `high` (blocks or misleads the task), `medium` (slows the operator or risks a slip), `low` (polish) |
| `tag` | exactly one tag from the rubric's tag list whose `meaning` (in the rubric file) fits the issue; the rubric file and README section named in the profile are the only source. `misleading-state` means an indicator contradicts the state, not that information is missing. `destructive-near-primary` needs a control that actually destroys or discards something; a safe control merely styled in a destructive colour (a red Skip) is misleading colour, which takes the neutral route. When no tag's meaning fits (for example missing information), record the issue as a neutral observation through the strengths route below, auditor tag only, naming the issue, and list it under "Hard-to-apply rules" so the owner can add a tag |
| `text` | 15 to 350 characters in your own words: name the element, the problem and why it matters for the task |
| `evidence` | up to 150 characters: text copied exactly from the screen, or the element you point to (for example the header text, or "red square left of the volume control") |

Count: 1 to 5 findings per frame, strengths included, at most 2 of kind `observation`. A frame whose only finding is a strength is left out of the batch output file; its strength goes to the strengths file (below), so the count of output objects plus strength-only frames plus evidence-only frames (a frame whose only note is an evidence note) equals the batch items.

### Kinds

- `defect`: a design problem that would cost the operator time, a wrong tap or a missed state.
- `observation`: a notable fact or a strength.
- `question`: something you cannot judge from this frame; say which other frame would settle it.

**How the ledger stores them.** A design problem in the app is not an evidence defect. The ingest helper stores it as kind `observation` with the tag `design-defect`. Kind `defect` in the ledger is reserved for problems with the capture itself (the wrong case, a mid-transition frame, a frame identical to another), and it flags the capture as questionable evidence. Write your design problems as `defect` in the batch output and let the helper store them; hand-register a ledger `defect` note only for an evidence problem. Tell an evidence problem from an adjacent screen by the capture's own record: when its title or conditions claim one screen and the pixels show another, the capture is wrong (`wrong-case` when the screen is another case, `mislabeled` when the device, orientation or appearance claim is what the pixels contradict, `retake` when the right screen was caught in the wrong state; all evidence problems); when the record honestly describes a neighbouring screen filed under the case, it is `adjacent-view`, judged on the case task. For an evidence problem, write it to `<session>/evidence-notes-<n>.json` as `[{"capture_id": ..., "tag": "wrong-case" or "retake", "text": ...}]` and leave it out of the batch output. Under `apply=yes`, after the same kind of check (`sc list-notes --author <your author ID> --capture <id> --kind defect --json` prints `[]`), register each with `sc add-note --record` as for strengths below, with `"kind": "defect"` and `"tags": ["<tag>", "<your auditor tag>"]`, so it carries the run and skill version in `extra`; under `apply=no` list the file in the status file as staged.

### Strengths

A strength is kind `observation` with the tag `strength` and no facet tag, because a facet tag on a strength is counted as a defect of that facet in later tallies. A clean screen gets one observation naming its strongest point, with `strength`.

An ingest helper that checks tags against the rubric vocabulary rejects `strength` (it is not a facet), and one that adds a facet tag to every note mislabels it. Either way, keep strengths out of the batch output file and write them to `<session>/strengths-<n>.json` as `[{"capture_id": ..., "text": ..., "evidence": ...}]`, with the same evidence rule as any finding (visible text quoted exactly). Under `apply=yes`, after the batch applies, register each with the CLI, which accepts any lowercase tag. Before each one, `sc list-notes --author <your author ID> --capture <id> --tag strength --json` must print `[]` (anything else: it is already registered, skip it; record `pre-apply check strengths-<n>: pass|skipped <k>`), since `sc add-note` makes a new note every time:
`sc add-note --record <session>/note-<id>.json`, the file holding `{"author": "<your author ID>", "author_kind": "agent", "kind": "observation", "tags": ["strength", "<your auditor tag>"], "target": {"type": "capture", "capture_id": "<id>"}, "text": "<text> Evidence: <evidence>", "extra": {"run": "<run name>", "skill_version": "<skill version>"}}` (the record form carries `extra`, so the note shows which run and skill version wrote it, as ingested notes do)
Under `apply=no`, list the file in the status file as staged. A neutral `observation` (a notable fact, such as instruction-like text in the image) that no rubric tag fits takes the same route, with the auditor tag only. Count strengths separately in the status file. Never give a strength a facet tag to get it past a helper.

## Say how to fix it, and how sure you are

Every `defect` ends its `text` with `To raise this:`, and every `question` (and any defect resting on what the frame cannot show) with `To be sure of this:`, as [lead-ins.md](lead-ins.md) defines. In findings: the tag already names the problem, so the remedy names the facet it lifts; several defects on one frame go largest gain first, high severity before low; within 350 characters keep the problem to one clause and the remedy to one or two changes.

Worked example, design change (placeholder names):
`<app> / <case>`, kind `defect`, severity `medium`, tag from the rubric list, evidence "Stop" icon beside "Delete". Text: "Stop is a small icon next to Delete, so a rushed tap can hit the wrong one. To raise this: make Stop a full-width bar at the bottom (safety); move Delete behind a long-press (safety)."

Worked example, evidence gap (placeholder names):
`<app> / <case>`, kind `question`, severity `low`. Text: "This tier D store still shows no sound playing, so Stop cannot be judged. To be sure of this: capture the live board on a device with a sound playing; the defect, if any, would be a small Stop, and a large labelled one would close it."

## What to leave out

Every finding must be visible in this frame. No generic praise or advice ("improve contrast"): say where. The exclusions and frame-state rules are the README's rulings (search the README for "ruling"; they sit with the screen-ratings sections), and apply here as they do to ratings. In short, do not report:

- device scale, empty space or grey toggles on tier C or D frames (an on-Mac run, store art);
- sample or demo data (generic track names, placeholder copy);
- a correctly disabled control, or Stop or progress on an idle frame;
- features the screen was never meant to have (unmet wishes);
- a row cut off at a pinned bar, beyond a `low` defect;
- an adjacent frame judged on anything other than what it shows of the task;
- an unrelated cover (dialog, coach mark, publisher badge): audit the surface underneath, and report the cover only when it hides a control the task needs;
- an on-Mac runtime failure message: judge how the screen words it (cause, retry), not the failure;
- stacked excluded items piled onto one real weakness.

For the home app, judge its own screen. For a simulator or fixture frame (tier B), judge layout and states, not the sample data.

## Discipline

- One finding per frame per issue per author. Judge the frame first; then read your own author's open notes on it (`sc list-notes --author <your author ID> --capture <id> --open`) and drop any finding that restates one of them. Notes by other authors, including a historical or suspended label, are not coverage: write your full finding set regardless of them. Each frame stands alone: an issue visible on two frames of the same screen (light and dark twins, other layouts) gets its own note on each frame, since counts are per frame. Other models' scores in that field wait until your findings are written ([fairness](fairness-and-verification.md)).
- Quote visible text exactly, with its capitalisation and punctuation.
- Judge each element in its role: a selected segment, tab or source in a selector is navigation state, not a competing primary action.
- Read a state before you claim it, from a crop: any claim that rests on where something sits (a switch knob, a ring, a highlighted row, which side a control is on) is made from a crop of that control, since a whole-screen look misplaces small elements. Read the theme and the contrast baseline from the whole frame and the control's geometry from the crop, one crop level deep. Name the crop's box in full-frame pixels with the claim, in the text itself, as `(crop x,y,w,h: knob right, tinted track)`, and mark nothing on the image itself; `check_output.py` fails a switch state named without one, since a state guessed from the whole frame misreads dark tinted tracks. Each crop turn resends the whole session, so cut every crop a frame needs in one command and open them together, at most three per frame, each saved as `<session>/crops/<capture_id>-crop-<n>.png` so a later check can tell which frames were cropped. Centre the target in the crop; pad a small control by about its own width (enough to show the whole track or ring, not the whole row), and a row by the rows above and below, which are background for comparison only. Say the geometry before the state, in screen terms: which side the knob touches (left or right) and the track fill (accent, grey, washed out), then the state read against the layout direction ("knob touches the right end, accent-filled track: on" in a left-to-right layout; a washed-out track with the knob on is on but disabled). A switch is on only when its knob sits at the trailing end (the right in a left-to-right layout) over a tinted track; a knob at the leading end over a grey track is off, in light and dark alike. A selection is marked by a ring, outline, fill or checkmark: look for one (including on an X or "none" choice, whose ring is often thin and grey) and crop the control row before calling a state unmarked, and check inherited settings on the same screen before attributing a colour or value.
- Every note you register carries the auditor tag from the profile and your author ID (SKILL.md rule 1). A helper that cannot take your author, or derives the wrong auditor tag from it, is a stop-and-report before any `--apply`.
- Judge conformance against the frame's device class: the batch item's `device_class` (code-owned, from the capture record), whose correct patterns and "never penalise" items are in the rubric's `device_classes` block. A sidebar on a regular-width iPad, a Mac window with no tab bar or Back, an iPhone Duo with bar items on the side are correct there; a frame of class `other` gets no platform finding. Liquid Glass findings are only the three the rubric names (glass on content, glass stacked on glass, Clear glass over busy media with no dimming), never a system sidebar, toolbar capsule, sheet or popover.
- Sizes are in points; images are in pixels. The rubric's sizes (44 pt targets, 11 pt text, 10 pt on a Mac, 28 pt Mac controls with 20 the minimum) are points: points = pixels / the capture's pixels per point (its `pixels_per_point`, else iPhone and iPhone Duo 3, iPad 2, Mac 2, an iPad app on a Mac 1.538). Store art, iPhone Mirroring windows and iPhone apps on a Mac have no known scale: make no point-size claim there. Measure and crop in the image file's own pixels (`magick identify -format '%w %h'`), not the size you are shown, since a viewer may scale a large image down. A point is not the same physical size on every device, so never compare point sizes across device classes as if they were.
- What a still cannot show is not a finding: hit regions, hover and tooltips, menus not captured open, keyboard shortcuts, motion, VoiceOver labels, a state the frame did not catch. Name the capture that would show it under `To be sure of this:` in a `question`, or leave it out.
- Not sure whether something is visible? Look again at the edges and zoom a crop before writing it. If you still cannot tell, write a `question`.

## Done when

The batch output file validated in a dry run (or applied under `apply=yes`), the counts from `sc validate` and `sc check --all` are recorded, `check_output.py` exited 0 on every output file, and the spot-check is done. Then write the status file ([handback.md](handback.md)).
