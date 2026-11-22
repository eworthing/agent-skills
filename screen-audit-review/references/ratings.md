# Rating mode

1 to 10 scores per capture, v1 or v2 (the v2 route is at the end).

## Setup

Open the rubric file and the README rulings the profile names (tool README section "Screen ratings"): the scale, anchors, profiles, caps, frame-state rules and rulings live there, never here. Cite an anchor by its own words, so the scale stays the rubric's and never drifts into a paraphrase. Note which checks and caps apply to each case profile (live play versus setup).

On a tier B fixture frame whose seeded content is smaller than real use (the profile’s `fixture_counts`), empty space past the seeded rows supplies no evidence. Answer L4 `nv` and add `To be sure of this:` naming the dense or device capture. Judge the layout at the content it shows, including an empty state or rows that fail to scale.

## Anchors study (no ratings written)

Run the profile's batch helper in anchors mode (`<helpers.batch> --anchors > <session>/anchors-out.json`). Open each anchor image, read its reference score and reason, and use them to set your scale. Done when every anchor image has been opened; list the anchor IDs you opened in the status file, and re-open any you skipped (a mistyped path counts as skipped) before calibration. If the first anchor image will not open as pixels, that is the vision failure: `NO_VISION`, stop.

## Calibration

1. `<helpers.batch> --set calibration --author <your author ID> --limit 10 > <session>/calib.json`; rate every item as below; write `<session>/calib-out.json` in the ingest helper's rating shape (its usage line lists the fields), so the same file serves the report and a later ingest. A calibration set drawn mostly from tier C or D frames gets `To be sure of this:` on those reasons like any other rating; keep each within 400 characters. A set that comes back short (the helper drops screens you already rated) is rated as returned; report its size, and if it falls below the report's minimum, report that and stop.
2. `<helpers.calib_report> <session>/calib-out.json`. It compares your scores with reference scores it reads itself; you never open those. Write the result to the status file. A FAIL stops the pass unless the owner admits the rater provisionally. The admission record names the failing metric. The newest admission for the configuration decides the final method and tier. Read it with `sc explain`. One run can pass by luck (two runs of one setup have scored rho 0.90 and 0.71), so a model, provider and effort setting that has not rated in bulk before needs two calibration runs that both pass and that agree with each other within one point on at least 8 of the 10 screens; a setting already admitted on two passes needs one per work session: a block of up to `session_caps.rating_frames` frames, calibrated once at its start however many worker contexts it uses ([bulk-pass.md](bulk-pass.md)).
3. A calibration-only run ends here, at the report. With a pass or provisional owner admission, ingest the calibration batch as a dry run (or applied under `apply=yes`) with the run name the profile gives. Report both outputs.

## Batch loop

Inside SKILL.md's Workflow step 4. Repeat until the batch helper returns nothing or `session_caps.rating_frames` is reached:

1. `<helpers.batch> --author <your author ID> --limit <rating batch size> > <session>/rating-batch-<n>.json`. The helper skips captures that author already rated; without your author it skips another model's. For any re-rate across rubric versions, and for every bulk pass, build the list with `frame_list.py` and pass it as `--set`: it counts a frame done only when the author's newest usable rating is on the current rubric, where the helper's `unrated` set skips every frame that author ever scored, whatever rubric: `python3 <this skill>/scripts/frame_list.py --tool <tool.cli> --project <ledger.project> --asset-root <ledger.asset_root> --author <your author ID> --out <session>/frames.json`.
2. Leave out any item that carries an open evidence-problem note (`wrong-case`, `retake` or `mislabeled`, kind `defect`; `sc list-notes --capture <id> --kind defect --open` shows it): a score for the wrong screen misleads every average it joins. List those under "Not done" as awaiting recapture, and rate the rest of the batch. An item whose pixels contradict its own record (its title or conditions claim one screen, the frame shows another: [findings.md](findings.md), How the ledger stores them) is treated the same way: register the evidence note by that route and leave the item unrated, never rate it as an adjacent view.
   For each remaining item, open the image first and look at the whole of it; read the `task` and the `profile` (live or setup). Answer in the order the README gives: checks if the route uses them, frame state (`complete` or `partial`), states read from a crop as [findings.md](findings.md) Discipline says (a switch state named in the reason carries its crop box), tags (only from the rubric, only what you can point to, and only where the tag's rubric meaning fits, by the same tag-fit rules as findings: [findings.md](findings.md), the `tag` row; a red safe control is misleading colour, never `destructive-near-primary`; an issue no tag fits stays in the reason, untagged), dimension scores, the overall score, the reason.
3. Write `<session>/rating-out-<n>.json`, a JSON array with one complete object per batch item, `capture_id` copied exactly, and exactly the fields the ingest helper's usage line lists (typically the overall score, each part score, frame state, tags and reason). Before ingesting, check the file: one complete object per batch item; in every reason the `To raise this:` gains are in descending order, and every `To be sure of this:` names a capture, a state and a device and says whether the score could move up, down or both. Fix any reason that fails before the dry run; `check_output.py ratings <batch> <output>` (SKILL.md rule 13) must exit 0.
4. Ingest as a dry run (`<helpers.ingest_ratings> <session>/rating-out-<n>.json --author <your author ID> --model <your model name> --run <run name>`); read the output and the manifest it wrote (author, model and run on the first rating are yours, SKILL.md rule 1; a tier label in `extra` is checked as rule 1 says); fix only rejected items and rerun them, at most two rounds. Add `--apply` (SKILL.md rule 11) after `sc list-ratings --author <your author ID> --capture <first capture in the file> --json` shows none of yours, or `check_output.py ratings ... --existing <your ratings as JSON>` exits 0 (record `pre-apply check <file>: pass|skipped`; the ledger also skips an identical rating registered twice).
5. If the helper refuses a batch because every score is equal, you are not rating: re-open the images and rate again. Never pad scores to get past the check.

## Rules specific to ratings

- **Never write `created_at`** anywhere. The tools add it. A made-up later time outranks your own later ratings and withdrawals and `check` reports it as future-dated.
- **Reason is required from agents**, in your own words, at most 400 characters: what is visible, the main weakness, what you could not judge. Do not repeat the task text.
- **Rate each screen on its own**, never relative to the others in the batch, and use the full range. Cheap models tend to be too kind to weak screens: a screen with a clear problem belongs where the rubric's anchors and caps put it, not in the middle.
- **Your score must agree with your checks.** The caps in the rubric (a missing task control, contradictory indicators read by the rubric's three-way rule, so ▶ on an idle or paused screen and PLAYING with ⏸ at 0:00 are not contradictions, no large Stop while sound plays, a gate where the task is picking a result) bind the score. The rubric file lists them; apply them as written.
- **The number rates the screen, not the evidence.** A blurry, mislabelled or wrong-case capture gets a flagging note (see `findings.md` for the ledger `defect` use), not a low score.
- **Each frame stands alone.** A score comes from the frame's own pixels. What another frame shows (a later playing state, a twin's footer) never moves this frame's score; it goes under `To be sure of this:` as the capture that would settle it.
- **Code facts are measurements.** A batch item's `code_facts` (switch states with their labels, a destructive control beside the primary action, a row with two items selected, low-contrast texts with their ratios, cut texts, the smallest text) come from the image's pixels. Use them in the checks and keep the reason consistent with them: on the v2 route, code itself answers R2 and S4 with `n` when a detector fires, and a reason claiming the opposite contradicts the record. When a measurement contradicts what the pixels plainly show (a segmented control read as switches, an action label counted as cut text), say so in the reason with the crop, and file an `observation` note on the frame naming the measurement and the crop. The measured answer still sets the score, so that note is the record that gets the detector fixed.
- **Read the frame against its device class.** The item's `device_class` decides which patterns are correct (the rubric's `device_classes` block); a frame of class `other` is scored without platform conformance (its platform checks are nv).
- **Unverifiable is neutral.** What the still cannot show (hit regions, hover, menus, motion, a playing state it did not catch) lowers your confidence, stated under `To be sure of this:`, never the score; answer those checks nv.
- **The tier comes from the capture, not the helper.** A batch helper's tier label can be lossy (one label for every installed-app frame); read `platform_variant`, `conditions` and the README's evidence-tier table for the frame's real tier.
- **Tier C and D frames are provisional.** Device scale, empty space and store framing never move the score.
- **Withdrawals** use `score: null` (SKILL.md rule 6), with no parts.
- **Humans and agents are never averaged together.** Do not add, mix or reconcile an owner's rating into yours.

## Say how to raise the score, and how sure it is

Both lead-ins go in the rating's `reason`, within 400 characters, as [lead-ins.md](lead-ins.md) defines; a low-confidence score says so under `To be sure of this:`, never behind a confident number.

Worked example, design change (placeholder names):
`<app> / <case>, score 6.` Reason: "Tiles readable; Stop is a small icon beside Delete. To raise this: widen Stop to a full-width bar (+2, safety); move Delete behind a long-press (+1, safety); wrap tile names to two lines (+1, clarity). To reach 10: also show the playing tile's name in the Stop bar (+1, speed)."

Worked example, evidence gap (placeholder names):
`<app> / <case>, score 6, tier D store art.` Reason: "Board layout is clear but no sound is playing in the still. To raise this: label the two unnamed icons (+1, clarity); show Stop under the playing tile (+1, safety). To be sure of this: capture the live board on a device with a sound playing (tier A); the score could fall if Stop is small, or rise if it is large and labelled."

Top score example: "10: task control, state and exit are plain and a wrong tap is prevented; nothing to change."

## v2 route (structured ratings through the harness)

The rating harness never writes the ledger; it writes a run folder, and `sc register` loads it. The route that keeps an agentic tool in the loop:

1. `python3 <tool.harness> run --endpoint <endpoint file> --project <ledger.project> --set <set> --out <RUN_DIR> --seed <n> --emit-requests <RUN_DIR>` writes one request file per capture and calls no model. Take the harness command and endpoint file from the profile; the endpoint file names an environment variable for a key, never the key.
2. Answer each request: write the reply text exactly as you would return it, into the `response_file` the request names. Each run of a repeated rating (a triple) is answered in its own context, one that has not seen the other runs' replies; runs answered in one context are one judgement copied, and `aggregate` reports them as `copied` ([bulk-pass.md](bulk-pass.md), Each cycle). Judge from the image and the request text. Request and response filenames use the blind ref.
3. `python3 <tool.harness> run --ingest-responses <RUN_DIR>` applies the harness gates, writes `<RUN_DIR>/manifest.json` and `<RUN_DIR>/rejects.jsonl`, and prints what is pending. A reply refused by a retry gate gets a second request (`<id>.a2.json`) with the gate and its detail appended; answer that one.
4. `sc register --manifest <RUN_DIR>/manifest.json --dry-run`, fix, then register only under `apply=yes` (after `sc snapshot`).
5. One response alone: `sc rate --v2 response.json --run <RUN_ID> --capture <ID>`.

Read the README "Rating v2" and "Pilot harness" sections for the response fields, gates and the escalation states. Rater admission is the owner's decision: you may write a draft with the harness's admit command when the invoker asks, never an admitted record for yourself.

## Done when

All batches ingested as dry runs or applied; `sc validate` and `sc check --all` counts recorded; spot-check done; status file written ([handback.md](handback.md)) with the lowest and highest scores you gave, and the screens they went to.
