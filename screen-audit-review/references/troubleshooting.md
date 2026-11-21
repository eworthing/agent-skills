# Troubleshooting

Each row names the symptom, its usual cause and the next action. Anything not listed is a stop-and-report: record it in the status file under "Not done".

## Step 0 and setup

| Symptom | Cause | Next action |
| --- | --- | --- |
| No profile found, or several | profile search hit 0 or 2+ files | Ask the invoker for `profile=<path>`; never pick one |
| The first image comes back as a path, text or error | the session cannot see images | Write `NO_VISION` to the status file, register nothing, stop |
| A helper's usage names another model's author, model or run by default | a helper written for an earlier model | Pass yours explicitly (SKILL.md Step 0 item 2); if a value is fixed and not yours, stop and report |
| The dry-run manifest's first record shows another author, tag or run | a helper-fixed value | Stop and report; apply nothing (rule 1) |
| No admission record fits your author before a rating `--apply` | the author was never admitted | Stop and report unless the invoker admitted you or said to apply unadmitted (rule 1) |
| `writer_claims: none` and nobody to ask | no claim mechanism | Record "asked, unanswered"; `apply=no` carries on, `apply=yes` stops before the first `--apply` (rule 9) |
| Calibration report says FAIL | the scale is off the reference raters | Stop all rating work; put the report in the status file |
| The endpoint file's `author` or `rater_tier` differs from your profile author or its admission | an endpoint made for another setting | Stop before emitting; use the profile's endpoint (SKILL.md Step 0 item 6) |

## check_output.py

Each `FAIL` line goes to stderr with its fix after `->`; `--json` gives each problem a `message` and a `fix`.

| Message | Next action |
| --- | --- |
| `batch item(s) not rated` / `have no findings, strength or evidence note` | Write the missing items in full (rule 10); never summarise |
| `capture_id not in the batch` | Copy the ID exactly from the batch file |
| `capture_id repeated` | Merge the two records into one per capture |
| `defect without 'To raise this:'`, `question without 'To be sure of this:'`, `score below the top without ...` | Add the lead-in ([lead-ins.md](lead-ins.md)) |
| `text is N characters` / `reason is N characters` | Shorten the problem clause; keep the lead-ins |
| `a strength belongs in the strengths file` | Move it to `strengths-<n>.json` ([findings.md](findings.md), Strengths) |
| `every score is equal` | Re-open the images and rate again; never pad |
| `already rated` / `already registered under your author` | The file, or that item, was applied before: skip it |
| `remove created_at` | Delete the field; the tools add it |
| Exit 2 (`unreadable`, `not JSON`, `expected a JSON array`) | Fix the file itself: valid JSON, an array of objects |
| `status key ... must be yes or no` / `must give a number (or n/a)` | Start the value with the word or number; any explanation may follow it |
| Exit 2 `rows without a capture_id` | The batch file is damaged: rebuild it with the batch helper |

## Ingest and ledger

| Symptom | Next action |
| --- | --- |
| Ingest rejects after two fix-and-rerun rounds | List the rejected items under "Not done" and move on |
| The helper rejects the tag `strength` or adds a facet tag | Route strengths through `sc add-note` ([findings.md](findings.md), Strengths) |
| An ingest died mid-run | Resume per [handback.md](handback.md): `--existing` or the pre-apply check decides what is already in |
| `sc check --all` shows a new warning kind | Name it first in the status file; do not apply further files until you know its cause |
| A capture is `needs-human` after adjudication | Leave it for the owner; list it in the status file |
| An evidence problem (wrong case, mislabelled appearance) found after your rating is registered | Register the `wrong-case` or `mislabeled` defect note first ([findings.md](findings.md)), then withdraw your rating (`score: null`). Whether the frame is valid evidence for another case is a capture decision: leave it to screen-audit-capture's wrong-case route |
| `aggregate` reports copied captures | The runs were answered in one context: report the copied count, and answer later runs each in its own context ([bulk-pass.md](bulk-pass.md)) |
