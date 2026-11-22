# Hand-back

The same file is written when a session stops early (cap reached, blocker, `NO_VISION`).

## The status file

Name: the invoker's `status=<file>`, else `out-status-<mode>.txt` in the session folder. It opens with a `key: value` block that scripts can read (`mode`, `scope`, `apply`, `model`, `frames_reviewed`, `frames_remaining`, `added`, `staged`, `rejected`, `strengths`, `spot_checked`, `validate_ok`, `new_warning_kinds`, `not_done_count`, `skill_version`), then the fields below. Write it even when you stop at Step 0. It is plain text, short, and lists every field name below with its value, "none", "not done", or "n/a (<mode>)" for a field the mode has no use for (frames remaining in packet mode); a summary such as "all fields" does not count.

| Field | Content |
| --- | --- |
| Mode and scope | mode, scope, `apply=yes\|no`, profile path, date, your model name, author ID and auditor tag |
| Vision | `OK`, or `NO_VISION` (then stop; nothing else is required but "nothing registered") |
| Frames reviewed | counts by group: home app, competitors (or the scope's own groups) |
| Frames remaining | re-run the batch helper with a large limit and count; give the number |
| Added | findings or ratings added (applied) or staged (dry run) |
| Strengths | a line of its own, never folded into Added: count, route used (batch helper or `sc add-note`), applied or staged |
| Author check | the `author` and auditor tag seen on the first record of each dry-run manifest |
| Applied files | each output file applied, once each, with its `pre-apply check <file>: pass|skipped` line |
| Writer claim | claimed and released, or `none` with the invoker's confirmation that no other writer ran |
| Rejected | count, and why each class was rejected |
| Top tags | the three most common tags in what you wrote |
| Spot-check | "spot-checked k of n frames, m findings corrected" and the IDs of corrections |
| Ledger checks | `sc validate` and `sc check --all` counts before and after, with any new warning kind named first |
| Snapshot | path of the snapshot taken, or "none (dry run)" |
| Manifests | paths of manifests: registered, or dry-run only |
| Hard to judge | frames or cases you could not judge, and which frame would settle each |
| Hard-to-apply rules | rules in the README or rubric you found unclear |
| Authorisations | any prompt authorised for this run, quoted; else "none used" |
| Not done | explicit list: what the invoker asked for that you did not do, and why |

Report cheap-scout ratings as “scout scores, not verdicts” and quote the `rating-scout-only-verdict` count from `sc check --all`.

Rating mode adds: the calibration result (PASS or FAIL with the report), the lowest and highest scores given and the screens they went to. Adjudicate mode adds: the capture IDs adjudicated, those left `needs-human`, and the adjudicator author ID. Packet mode adds: the packet IDs and the verdicts.

## Lead-in checks

Run the checks in [lead-ins.md](lead-ins.md) (Checks before hand-back) and report the line it names. Then `check_output.py status <status file>` must exit 0: it confirms the `key: value` block has every key, so scripts can read it (add `--json` for a JSON copy of the result).

## The second artifact

The registered manifest (or the dry-run manifest paths) is the second artifact. A status file without it, or a manifest without a status file, is an incomplete hand-back.

## Resuming an interrupted run

Re-run in the same session folder. A helper that crashed or timed out mid-ingest may or may not have registered: run the pre-apply check for that file before anything else, and treat `[]` as not applied. Rerun it once; a second failure of the same file is a stop-and-report. Read the last status file and the batch and output files; the batch helper skips frames already applied, so a dry-run pass restarts from its staged output files instead. Confirm the writer claim is still yours, compare `sc check --all` counts with the last status file, and continue from the first unprocessed batch.

## Before you write it

- Counts come from the CLI and the helpers ([fairness-and-verification.md](fairness-and-verification.md), Other checks).
- Say what the numbers do not support (a tag rate across auditors, a screen's score from scouts alone, a tier C frame's score as final).
- Mark each statement with the claim vocabulary ([fairness-and-verification.md](fairness-and-verification.md)): what you saw in the images, apart from what you read in the ledger.
