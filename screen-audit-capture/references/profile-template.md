# Project profile

Open this when no profile exists or a profile field is missing. The project keeps one profile: a Markdown file with a single fenced YAML block, so any CLI's model can read it without a parser. The skill never holds project specifics; it reads them from here.

## Finding it

The discovery order and the stop rule are in SKILL.md, "Before anything" step 1. A missing field that the run needs is a stop-and-ask, never a default.

## Schema

```yaml
profile_version: 1
home_app: <name>
product_context: <one sentence: who uses the app and the core task>
tool: {cli: <path to compare.py>, readme: <path>, rubric: <path to rubric json>}
ledger: {project: <dir>, asset_root: <dir>, snapshots: <dir>, viewer_build_parent: <dir>}
cases: <path to cases.json>
apps_registry: <path to project.json>
session_root: <dir pattern, e.g. <root>/<lane>-YYYY-MM-DD/, or {parent: <dir>, pattern: "<lane>-YYYY-MM-DD"}>
disposable_fixtures: {team: <name>, board: <name>, player: <name>, playlist: <name>}
authors: {capture: <agent id, or none>}
helpers: {<name>: <command>, verify_frames: <optional command that runs the numeric pixel checks on a folder>}
session_caps: {batch_size: <n>}
writer_claims: <dir or file where an agent claims a scope before writing, or none>
channels:
  simulator: {command: <capture command>, sims: [<names>], forbidden_sims: ["* Copy"], notes: <caveats>}
  device_agent_device: {cli: <path to the agent-device bin>, env: {AGENT_DEVICE_IOS_TEAM_ID: <team>, AGENT_DEVICE_IOS_BUNDLE_ID: <runner bundle id>}, devices: {<name>: <udid>}, notes: <e.g. "needs bash; physical iOS appearance via the Settings pane">}   # route A, preferred when present
  # inventory (optional): helpers.inventory_crawler: {script: <path>, usage: <crawl.py <bundle> <slug> <out-dir> [--depth N] [--max-screens N] [--minutes N] [--shallow "labels"]>}
  device_xcuitest: {helper: <test class and run command, or "none">, devices: [<names>], project: <.xcodeproj>, scheme: <name>, test_id: <Target/Class/test>, notes: <e.g. "test target uses a synchronized folder">}
  mirroring: {allowed: <owner-approved yes/no>, window_pixels: <WxH>}   # the ledger computes tier A for these (installed app on the phone); pixels are window scale, never native
  mac: {capture: <command>, window_points: {wide: <WxH>, narrow: <WxH>}, ipad_on_mac_window_points: {landscape: <WxH>, portrait: <WxH>}, expected_pixels: {wide: <WxH>, narrow: <WxH>, landscape: <WxH>, portrait: <WxH>}}
desktop_driver: {name: <tool and version, or none>, list: <cmd>, set_bounds: <cmd>, foreground: <cmd>, element_map: <cmd>, set_value: <cmd>, click: <cmd>}
appearance_control:
  simulator: agent (simctl ui, listed sims only)
  in_app: {<app>: <route to the app's own appearance setting, or none>}
  device: {who: <owner | agent-authorised>, route: <OS version: menu path>}
  mac: {who: <owner | agent-authorised>, route: <OS version: menu path>}
capture_launch_options: {<flag>: <what it sets up, e.g. a window size or fixture>}
test_home: <path a test or capture launch uses as its home, and how to start it fresh>
fixture_reset: <command or steps that restore the disposable fixtures, or none>
provider_cases: {<case_id>: {provider: <fixture | real>, permission: <e.g. media library>}}
permission_checks: {<permission>: <OS version: where the grant is visible, read-only>}
devices_auto_lock: {<device>: <minutes>}
known_limitations: [<app, case or screen: observed behaviour and date>]
expected_pixels: {<device model + orientation>: <WxH>}
id_patterns: {capture_id: <pattern>, filename: <pattern>}
vocabulary: <where the ledger's exact device and layout spellings are listed>
authorised_prompts: []
```

## Field meanings and what capture needs

| Field | Meaning | Capture needs it |
| --- | --- | --- |
| `profile_version` | Schema version | yes |
| `home_app` | The app the audit is about | yes |
| `product_context` | Who uses the app and the task; frames which screens matter | no (useful) |
| `tool` | CLI, README and rubric paths; the CLI is what `sc` calls | yes (`cli`, `readme`) |
| `ledger` | Project dir, asset root (both passed to every CLI call), snapshots dir, parent for viewer builds | yes |
| `cases` | `cases.json` with the task text per case; read, never copied | yes |
| `apps_registry` | App names, groups and bundle IDs; match apps by bundle ID | yes |
| `session_root` | Where capture sessions live | yes |
| `disposable_fixtures` | Names the agent may create and enter | yes |
| `authors.capture` | Author ID for notes the capture run writes; absent or a value starting with `none` means your own model ID (SKILL.md, "Before anything" step 1) | no |
| `helpers` | Commands the run may execute besides the CLI | when a channel uses one |
| `session_caps` | Batch limits | no (review skill uses them) |
| `writer_claims` | Where to claim a scope before writing; live claim means stop; `none` means confirm with the invoker | yes |
| `channels` | Per-channel commands, devices, simulators (and forbidden ones), caveats | yes |
| `expected_pixels` | Pixel size per device model and orientation | yes |
| `id_patterns` | Capture-ID and filename patterns | yes |
| `vocabulary` | Where exact spellings are listed | yes |
| `desktop_driver` | The Mac desktop-automation tool and its command per capability ([channels.md](channels.md), Desktop driver) | when the Mac channel uses one |
| `appearance_control` | Who switches appearance per surface and the route, per OS version | yes, for any dark or light pass |
| `capture_launch_options` | Launch flags that set up a capture state (window size, fixture) without code changes | no (saves temporary code) |
| `test_home`, `fixture_reset` | Where fixture state lives and how to start fresh | when fixtures persist between runs |
| `provider_cases`, `permission_checks` | Cases that read a real catalog or library, the permission each needs, and where to check the grant | yes, for `real` provider rows |
| `devices_auto_lock` | Auto-Lock per physical device, to keep runs shorter | no (useful) |
| `known_limitations` | Observed app behaviours that block cases (missing feature, inert control, screens that clip at a size), with dates | no (read at plan time) |
| `authorised_prompts` | Empty by default; a run's own authorisations go in its session log, never here | no (never a source of authorisation) |

Fields in the schema that only the review skill uses (`authors.findings`, `helpers` for batching and ingest, `session_caps.findings_frames` and `rating_frames`) may be present and are ignored here.
