# Bulk pass

A rating pass larger than one session's cap (`session_caps.rating_frames`), or one split across worker contexts. Every rule in SKILL.md and [ratings.md](ratings.md) still holds; this file adds the shape that keeps a long pass honest.

## Roles

- **One orchestrator** is the only writer (SKILL.md rule 9). It runs Step 0, builds the frame list, emits the run folders, ingests, registers, aggregates and writes the status file.
- **Workers** answer requests and write response files, nothing else. A worker never runs `register`, `rate`, `add-note`, `snapshot` or an `--apply`: two writers on one ledger is how a pass files work twice or under the wrong run.

## Before the first cycle

1. Step 0 once, including the endpoint check (SKILL.md Step 0 item 6): a wrong `--endpoint` files every rating of the pass under its author.
2. Build the whole pass's list with `frame_list.py` ([ratings.md](ratings.md), Batch loop step 1). A frame is done only when the author's newest usable rating is on the current rubric, so an older rubric's ratings never hide a frame.
3. Measure every listed frame once and store the result (the profile's measure command), so the code-applied answers have stored facts and the harness reuses them instead of measuring again per run.
4. Calibrate once per work session ([ratings.md](ratings.md), Calibration step 2): at the start of each block of up to `session_caps.rating_frames` frames, however many worker contexts that block uses. Write that reading in the status file: "calibration: once per work session of N frames".

## Each cycle

1. Chunk the list (`frame_list.py --chunk N --chunk-index i`), or rebuild it from the ledger after the previous cycle registered. To leave out frames still in flight, pass every earlier cycle's ID file, one `--exclude-ids` each; the files are united.
2. Emit the run folders (`<tool.harness> run ... --emit-requests`), one per run of the repeated rating.
3. **One context per run.** Each run folder of a repeated rating (a triple) goes to a fresh worker that has not seen the other runs' replies. Runs answered in one context are one judgement written K times: their median is that one rating and their spread measures nothing. `aggregate` reports such frames as `copied`, and the status file gives the copied count. When separate contexts cost too much, emit one run per frame and report the pass as single ratings.
4. Brief each worker with: the run folder and its request files, the author ID, "write only the response files the requests name", "read no other response file, in this run or any other; verify only your own files", "judge from the image and the assigned request", and the response format the request carries. Read each worker's response count against its request count before ingesting.
5. Ingest each run folder, register its manifest serially (dry run first, `sc snapshot` before the first real registration of the session), then `aggregate --runs <the K folders>`. Run `sc validate` and `sc check --all` after the cycle's registrations.
6. Update the rolling status file (`<session>/status-rolling.md`): cycle number, frames registered, copied and wide-spread counts from `aggregate`, and the `Data-quality issues:` line from `check`.

## Warnings at volume

Name every warning kind whose count grew, with the count, and read what it says before calling it volume. `rating-score-mismatch` (judged and computed at least 2 apart) growing across a pass means the rater's checks and its own score disagree: report the mean judged-minus-computed gap, because a blended final moves every score by about half of it.

## Hand-back

The status file covers the whole pass ([handback.md](handback.md)), and adds: cycles run, how runs were answered (one context per run, or one context for all), the copied count, the calibration reading, and the spot-check sample ([fairness-and-verification.md](fairness-and-verification.md), Spot-check protocol, the large-pass sample).
