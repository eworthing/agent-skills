# Lead-ins

This file is the single definition; the mode references add only their worked examples.

A judgment without the way up is not useful, and a confident number on thin evidence misleads. Neither has a field of its own, so both go inside existing fields under two fixed lead-ins that can be found by search. No schema change is assumed.

## The two lead-ins

1. **`To raise this:`** ends every score below the top of the scale, every `defect` finding and every packet verdict where a better screen is possible.
   - Name concrete screen changes: what to move, resize, relabel, add or remove. Never "improve contrast".
   - Order them by gain, largest first. A rating puts the estimated gain in points, estimated from the rubric's anchors and caps, never from a new scale.
   - Name the part each change lifts (clarity, speed, safety, or the rubric's own parts).
   - End with what a perfect score needs, if that is more than the list.
2. **`To be sure of this:`** follows whenever the judgment rests on what the frame cannot show: store art, mid-transition, no playing state, tier C or D (for a packet verdict, tier B too), no device capture, and for a packet verdict also a verdict-carrying capture resting on scouts only (who rated is never a reason on a single rating).
   - Name the capture, state and device that would settle it.
   - Say which way the judgment could move: a score up, down or both; a finding dropped or worse; a verdict flipped.
   - Every `question` finding, and every `tradeoff` or `insufficient-evidence` verdict, carries it.
3. **A top score** gets one line on why nothing would improve it, in place of both.

## Where each goes

| Mode | Field | Limit |
| --- | --- | --- |
| findings | the end of `text` (a helper may append the evidence after it) | 350 characters for the whole text |
| rating, adjudication | `reason` | 400 characters, even where a tool allows more: an ingest helper may cut a longer reason silently, and the cut lands on the lead-ins at its end |
| packet | each finding's `next_step`; `reason` carries the tier letters and may name the gap; a scorecard row below the top score puts `To raise this:` in its `notes` | the README schema |

When the limit cannot hold it, shorten the problem first and keep the lead-ins. A rating that still does not fit registers the rest as an `observation` note on the capture with `sc add-note`, starting with the same lead-in. That overflow note is an `observation`, not a `todo` or `question` note added with `sc add-note`: an open one of those kinds flags the capture as questionable evidence. (A `question` finding in a findings batch is different and always carries `To be sure of this:`.) A strength needs neither lead-in.

An invoker asking for numbers only is told once that the lead-ins are required, and the reply gives each score with its full reason, one line per capture.

## Checks before hand-back

A pass is incomplete while any check fails. Fix the item, or list it under "Not done".

- Every score below the top, and every `defect`, carries `To raise this:` with concrete changes ordered by gain.
- Every judgment resting on missing evidence, and every `question`, carries `To be sure of this:` with a capture, state and device.
- Every top score has its one line.
- Packet findings with an `insufficient-evidence` or `tradeoff` verdict, or tier B, C or D evidence, have `To be sure of this:` in `next_step`.

`scripts/check_output.py` checks the findings and rating files mechanically (presence of the lead-ins, the limits, one record per batch item); ordering and concreteness stay yours to read. Report in the status file: "lead-ins present on k of n scores below top" (count by search in what you wrote).
