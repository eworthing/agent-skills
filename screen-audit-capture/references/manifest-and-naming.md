# Manifest and naming

Open this when writing capture metadata, a manifest, filenames or coverage rows. Authority for the format is the tool README's "Bulk registration", "Data contract" and "Blocker classes" sections (path in the profile's `tool.readme`); this file is the working checklist.

## Manifest shape

```json
{
  "description": "<lane> session YYYY-MM-DD, <pass name>",
  "captures": [
    {"image": "originals/<file>.png", "metadata": {"capture_id": "...", "case_id": "...", "app": "..."}},
    {"image": "originals/<file>.png", "crop": [0, 64, 1816, 1262], "metadata": {"...": "..."}}
  ],
  "coverage": [{"priority": "P1", "app": "...", "case_id": "...", "device": "...", "orientation": "...",
                "layout_variant": "...", "appearance": "...", "disposition": "captured",
                "evidence_id": "...", "next_action": "..."}],
  "notes": [{"author": "<capture author>", "author_kind": "agent", "kind": "observation",
             "target": {"type": "capture", "capture_id": "..."}, "text": "..."}]
}
```

Required per capture: `capture_id` (profile pattern), `case_id`, `app`, `device`, `orientation`, `evidence_kind`, `capture_build`, `captured_at`; installed and fixture captures add `os`, `layout_variant`, `appearance`; on-Mac runs add `platform_variant`; every capture has `conditions`. Details in the field table below.

Image paths resolve against the manifest's directory. `crop` is `[x, y, width, height]` in original pixels; the original bytes are never edited. One manifest per pass: `add` re-validates every image on each call and is slow per capture.

## Capture metadata fields

| Field | Rule |
| --- | --- |
| `capture_id` | Required; the profile's pattern; stable; includes app slug, device, orientation or window class, case, and appearance when the ledger pattern does |
| `case_id` | Required; must exist in `cases.json`; the case the frame actually shows, not the one intended |
| `app` | Required; exact registry name (match by bundle ID, never by file name) |
| `device` | Required; ledger spelling (for example `iPhone`, `iPad`, `Mac`) |
| `device_model` | Model and identifier, for example `iPad (10th generation) (iPad13,18)` |
| `orientation` | Required; `Portrait`, `Landscape`, or the ledger's not-applicable spelling for Mac |
| `appearance` | `light`, `dark` or `unspecified`; from the pixels, not the setting. An app that forces light in a dark system is `light`, and `conditions` says so |
| `evidence_kind` | Required; `installed-app`, `fixture`, `public-still`, `official-demo`, `archived-simulator` |
| `capture_build` | Required; app version and build from the device or plist; `unknown` only with a reason |
| `os` | Installed and fixture captures; the OS of the device that rendered the frame |
| `layout_variant` | Installed and fixture captures; ledger spelling; `iPad-on-Mac ...` or `iPhone-on-Mac ...` for on-Mac runs. It carries what the review reads the device class from (the class decides which navigation patterns are correct, and the review never takes it from the pixels), each as a suffix after a comma: an iPad window that is not full screen adds `Split View 70%`, `Split View 50%`, `Split View 33%`, `Slide Over` or `Stage Manager window`; an iPhone Duo frame keeps `cover display, closed` or `inner display, open` and adds `Split View leading half` or `Split View trailing half` when split, and `partly folded` for a part-folded pose; an iPad or iPhone app on a Mac ends `wide`, `narrow` or `fixed`. A frame with none of these is read as full screen; one that needs a suffix and lacks it is judged without its platform checks |
| `platform_variant` | Required for on-Mac runs: `iPad app on Mac (Designed for iPad)` or `iPhone app on Mac (Designed for iPhone)` |
| `captured_at` | ISO 8601 with UTC offset, the real capture time (file time). Never invent one |
| `title` | One line naming the visible state, quoting a visible label |
| `source`, `destination` | Where the flow started and where its result goes; `Not applicable (<reason>)` when none |
| `conditions` | Channel, driver (agent-device session, XCUITest helper, Mirroring, computer use), rotation applied, covers dismissed, account and fixture state, authorisations granted for this run, "No owner interaction" or what the owner did, window points and pixels for Mac |
| `pixels_per_point` | Image pixels per point of the UI shown: 3 for 3x phones (the iPhone Duo is 3x on both displays; some smaller iPhones are 2x); 2 for a native iPad or Retina Mac window; for iPad-on-Mac use the profile’s measured scene scale times the display backing scale (for example 0.769 × 2 = 1.538) or omit the override to use the ledger default; omit for store art, for iPhone Mirroring windows (the window is Mac pixels showing the phone scaled, so 2 per Mac point is not the phone's scale: about 2.3 px per phone point on a 902 px window) and for iPhone apps on a Mac. A wrong value silently shifts every measured text size |
| `crop_intent` | `bare-screen`, `window-with-title-bar` or `store-art-bezel` |
| `comparison` | `[{case_id, grade, reason}]`; grade is `exact`, `partial` or `adjacent`, with a reason |
| `original_url` | HTTPS listing asset URL, public stills only |

For on-Mac captures also add one note per capture: kind `observation`, tag `not-native`, text "NOT NATIVE: iPad app on Mac; recapture on a real device before relying on it". The viewer derives its recapture filter from `platform_variant` and `layout_variant`; the note makes it visible in note filters.

## Wording the checker scans

`check` raises `weak-evidence-hint` when a captured frame's text (`title`, `notes`, `conditions`) contains words that suggest the frame is covered or unfinished: "coach mark", "unsaved", "untrimmed", "not set" and similar. Describe what is visible, not what was removed: write "tip popovers were closed" rather than "coach-mark dismissed", "the draft is still open" rather than "unsaved". A hint that is a true statement about the frame (a visible "Not set" label) stays; otherwise reword before registering.

## Filenames and capture IDs

Take the filename and capture-ID patterns from the profile's `id_patterns`. When that pattern is written for another evidence kind (an `installed-...` pattern for a fixture frame), copy the convention of existing captures of the same app and evidence kind in the ledger's `captures.json`, and say so in the session log. A neutral example of a filename: `<app-slug>-<device>-<orientation>-<case-slug>-<appearance>.png`, for instance `example-app-ipad-landscape-catalog-results-dark.png`. Rules:

- The name and the metadata must agree. `check` raises `appearance-label` when an ID or title says Dark and the `appearance` field says Light. Fix the metadata or the capture ID before registering, never the original bytes.
- A short visible label may be appended when it helps locate the screen.
- Never reuse an ID. A re-take gets a new ID; the earlier frame moves to `<session>/superseded-*/`.

## Vocabulary

Copy exact spellings of `device`, `orientation`, `layout_variant` and `platform_variant` from existing rows (`sc status` and the viewer facet lists show them; the profile's `vocabulary` field says where they are listed). Rows close only on exact strings: `n/a` and `Not applicable` are different strings, as are `native device` and `native installed app`, and a split spelling silently leaves rows open. `check` reports `vocabulary-near-duplicate` when it sees one.

## Coverage rows

- The key is the six fields app, case_id, device, orientation, layout_variant, appearance. A row whose key already exists replaces it, so run `sc snapshot` first when replacing.
- A `captured` row needs a matching app, case, device, orientation and layout, and, for explicit Light and Dark rows, the same appearance. Public and archived captures close only their own reference variants.
- An `equivalent` row points to a representative capture in another orientation, with verified equivalence.
- Every row that is not `captured` needs a `next_action`.
- A `blocked` row needs `blocker_class`, `blocker_clearable_by` (enums in SKILL.md, Stop conditions step 1; the README's "Blocker classes" is the authority) and a `next_action`. Blocker fields are rejected on `captured` and `equivalent` rows, so clear them when a row closes.
- The manifest's `coverage` array (or `set-coverage`) is the only write path for rows. Never edit `coverage.tsv` or any other ledger file by hand: a row that cites a capture not yet registered fails `validate`.
- `unavailable` rows carry evidence that the app lacks the feature, platform, orientation or appearance (for example "app forces light"), cited in `next_action` or a note.
- Missing variants are never silent: every requested matrix row ends as `captured`, `pending`, `blocked`, `unavailable`, `equivalent` or `out-of-scope`.

## Notes

Notes are append-only. A note whose ID is already registered with identical content is skipped; the same ID with different content rejects the manifest. To change a note, give the new one a new ID and `supersedes: "<earlier id>"`; never edit the earlier note. Give notes a `created_at` so re-running the manifest is safe.

## Resuming after a partial register

A manifest whose captures are partly registered is rejected whole, so first filter it to the frames not yet in the ledger (its `captures.json` under `ledger.project`), keeping only notes that target those frames:

```sh
python3 - <manifest> <ledger.project>/captures.json <session>/manifest-<pass>-rest.json <<'PY'
import json, sys
src, caps, out = sys.argv[1:4]
have = json.load(open(caps)); have = {c["capture_id"] for c in (have if isinstance(have, list) else have["captures"])}
m = json.load(open(src)); m["captures"] = [c for c in m["captures"] if c["metadata"]["capture_id"] not in have]
keep = {c["metadata"]["capture_id"] for c in m["captures"]}
m["notes"] = [n for n in m.get("notes", []) if n.get("target", {}).get("capture_id", "") in keep or "capture_id" not in n.get("target", {})]
json.dump(m, open(out, "w"), indent=1); print(len(keep), "captures left to register")
PY
```

Coverage rows stay in the filtered manifest: a row whose key exists is replaced, so `sc snapshot` first.

## Registration order

For every manifest, follow the registration order in SKILL.md, Workflow steps 5 and 6 (dry run and every reject read, snapshot, register, validate, check).

## Ledger counts before and after

`check --json` gives each issue an `id` of the form `<kind>:<position>`, which shifts when any issue is added or removed, so compare issues by kind and message, not by `id`. Before the run and after `validate`:

```sh
sc check --all --json > <session>/check-pre.json    # and check-post.json after the run
python3 - <session>/check-pre.json <session>/check-post.json <<'PY'
import json, sys
load = lambda p: {(i["severity"], i["kind"], i["message"]) for i in json.load(open(p))}
pre, post = load(sys.argv[1]), load(sys.argv[2])
for tag, items in (("added", post - pre), ("removed", pre - post)):
    for severity, kind, message in sorted(items):
        print(tag, severity, kind, message)
PY
```

Every added warning is explained in the hand-back or fixed; equal counts with a different set still count as a change.

## Publishing the viewer

`build` refuses an output folder that holds files it did not write, so never build into a folder a server is serving.

1. Build into a new folder (SKILL.md, Workflow step 7) and validate it.
2. Copy that folder's contents into the served folder the profile names (`ledger.viewer_build_parent` and the live viewer folder), replacing the files; keep the file server running.
3. Reload the page with a cache-busting query (`?v=<build time>`) and check that the Captures count equals the number of records in `captures.json`. With a browser tool, confirm which tab a script runs in before reading the count.
