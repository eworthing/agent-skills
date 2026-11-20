# Profile template (fields the review skill uses)

Open when: no profile was found, or a field the workflow needs is missing.

The project keeps one Markdown profile with a single fenced YAML block. The capture skill reads a larger version of the same file; this page lists only what review uses. Never guess a field: if it is absent, say which one and stop that step.

## Discovery order

The order and the stop rule are in SKILL.md, Step 0 item 1.

## Fields

```yaml
profile_version: 1
home_app: <name>                  # the app the audit is about; the home-app group in counts
product_context: <one sentence: who uses the app and the core task>
tool: {cli: <path to compare.py>, readme: <path>, rubric: <path to rubric json>, harness: <path to rating harness>}
ledger: {project: <dir>, asset_root: <dir>, snapshots: <dir>}
cases: <path to cases.json>       # task text per case; read it, never copy it
apps_registry: <path to project.json>
authors:
  findings: {<family>: {author: <this project's stable author ID for that model>, tag: <auditor tag>}}   # one entry per model family; a catch-all entry may say the author is the model ID you pass
  ratings: {<family>: {author: <model id>, run_tier: <tier>}}
  adjudicator: <agent id>
helpers:                          # each a script path plus its usage line (flags, defaults, input shape)
  batch: {script: <path>, usage: <usage line>}
  ingest_findings: {script: <path>, usage: <usage line>}
  ingest_ratings: {script: <path>, usage: <usage line>}
  calib_report: {script: <path>, usage: <usage line>}
session_caps: {findings_frames: <n>, findings_batch_size: <n>, rating_frames: <n>, rating_batch_size: <n>}
writer_claims: <dir or file where an agent claims a scope before writing, or none>
endpoint_files: <where the harness endpoint files are; they name an environment variable, never a key>
authorised_prompts: []            # empty by default; a run's authorisations go in its log, never here
```

| Field | What review does with it |
| --- | --- |
| `home_app` | splits counts into home app and competitors; the batch helper's home-app and competitor flags (names as its usage gives them) |
| `product_context` | the operator and task behind every rating question |
| `tool.cli`, `ledger.*` | define the `sc` function (`--project` and `--asset-root` before the subcommand) |
| `tool.readme`, `tool.rubric` | the authority for tags, scale, anchors, caps and rulings; read, never copy |
| `tool.harness`, `endpoint_files` | rating v2 and adjudication routes |
| `cases` | the task text you read for each frame |
| `apps_registry` | exact app names |
| `authors` | the author ID, auditor tag and tier for each model. Use the entry's `author` exactly as written: it is this project's stable label for that model, even when it is spelled differently from the model's own name; only a model with no entry uses its own model ID. Notes need an auditor tag: a family missing from `authors.findings` with no catch-all entry is a stop-and-report. A family missing from `authors.ratings` rates under its own model ID, and the status file says the profile has no entry for it |
| `helpers` | batch, ingest and calibration commands; read each usage line and script header for flags, defaults (especially a default author or model) and input shape |
| `session_caps` | frames per session and per batch, per mode |
| `writer_claims` | where to claim a scope and refuse a held one; `none` means no claim mechanism (SKILL.md rule 9) |
| `authorised_prompts` | normally empty; never a source of authorisation |

A profile can hold more fields than these. Ignore the ones not listed. The capture skill's template describes channels, devices and naming; review does not touch them.
