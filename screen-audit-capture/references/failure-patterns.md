# Failure patterns

Open this when a capture looks wrong, a run stalls, or registration rejects. Each row: symptom, cause, fix, and what to record. When none fits, record the symptom plainly in `<session>/session-log.md`, register nothing from that frame, and continue with the next case.

| Symptom | Cause | Fix and record |
| --- | --- | --- |
| App did not launch, or sits on onboarding, a coach mark, a trial nag or a "rate us" prompt | First launch, expired state, launch hang | Relaunch once. Dismiss a non-permission cover with its close control. If the process hung after sign-in, quit and relaunch the app. Record covers dismissed in `conditions`. A sign-in gate is a blocker (`account`, `owner`) |
| Frame identical or near-identical to the previous one, and the tap helper returned false | Element not found, but the run captured anyway | Make the helper's Bool gate the capture. Re-query the element once and retry the tap once; a second miss records a blocker (`other`, clearable by `agent`) for that case. Never register the frame; note the step in the log |
| A control is on screen and the tap or click succeeds, but nothing changes (the pixel compare shows no change), or the feature the case needs is absent | App behaviour, not a capture failure: an inert or gated control, a menu without the option, a control outside the accessibility tree | **Two strikes:** after two identical attempts with no visible response (one by another route if the channel offers one, such as a coordinate click), stop retrying. The feature is absent: close the row `unavailable` with the observed evidence. The control exists but does nothing: `blocked`, `blocker_class: other`, clearable by `none` (or `owner` when an entitlement or account could unlock it). Write the exact behaviour in `next_action`, for example "No clip editor is offered: the per-song menu shows only Delete". Move to the next case |
| Permission or system alert in the frame (springboard alert, macOS permission dialog) | First access to media library, Apple Music, microphone, local network | Stop. Record `blocker_class: owner-action`, `blocker_clearable_by: owner` and the exact prompt text, unless the invoker authorised that prompt for this run. Then the owner or the authorised step clears it, and the log quotes the authorisation |
| Landscape frame is portrait-shaped, or a landscape frame shows sideways in the viewer | The device screenshot came in the panel's native portrait shape, or kept an orientation tag such as `LeftBottom` | Fix orientation and tag into a new file ([verify-from-pixels.md](verify-from-pixels.md) item 2); say "rotated 90 degrees, pixel-preserving" in `conditions`. Already registered with a tag: a `defect` note tagged `retake` on the capture, and a corrected frame under a new ID |
| Black frames from a physical iPhone | Device locked (Mirroring requires it) | Use Mirroring-window capture only with owner approval; otherwise blocker `hardware`, clearable by `owner` |
| Mac frame shows more tile columns than any real iPad | Window not at device size | Resize to the profile's points through accessibility; retake; move wrong-size frames to `superseded-not-device-size/` |
| Frame registered as Dark but the app renders Light | The app forces a theme | Register the observed appearance. `conditions` states the system setting. The other mode's row gets `unavailable` with that evidence |
| File name says "dark", metadata says light | Renamed late | `check` reports `appearance-label`. Fix the metadata or capture ID before registering; never change the original bytes |
| Sheet closed before the capture | Race between action and screenshot | Wait for the element, not a sleep; retake |
| Playing state with no sound, or a frozen 0:00 | Home-app fixtures use a fake transport (profile note) | Expected. Say "silent fixture playback" in `conditions`. Never switch transports to get sound |
| Row stays open after a captured frame | Vocabulary mismatch (`n/a` versus `Not applicable`, `native device` versus `native installed app`) | Copy the exact spelling from existing rows. `check` reports `vocabulary-near-duplicate` |
| `add` is slow per capture | Each call re-validates every image | Use one `register` manifest per pass |
| Registration rejected for a duplicate note ID | Re-registering a changed note | Give it a new ID with `supersedes`; never edit the earlier note |
| `build` refuses the output folder | Leftover assets from an earlier build | Use a fresh, empty directory; keep the previous build |
| iCCP or decoder rejection on registration | The PNG carries a colour-profile chunk ImageMagick warns about, and the ledger treats warnings as failures | Run the decoder check and fix of [verify-from-pixels.md](verify-from-pixels.md) item 7 on every frame before the dry run; keep the original and register the fixed file, noting it in `conditions` |
| Gate or test simulator shut down mid-run | Used a simulator the profile forbids (a gate's copy) | Stop using it. Never touch the gate's simulators; use the profile's capture simulators. Report it |
| A crash of the app or test host, or a "quit unexpectedly" dialog | Helper or app trap | Stop; do not rerun. Report the crash report path if the profile names a lister. Never dismiss the dialog or change crash-reporter settings: that is owner-only |
| Wrong case captured (screen shows another state) | Drove to the wrong state or the app redirected | Do not register under the intended case. Register under the case it shows, or discard to `superseded-*` with a reason |
| Capture of a case the app cannot do | Feature missing on this platform, build or orientation | Close the row `unavailable` with evidence, or `out-of-scope` with the reason; never leave it silent |
| Session interrupted (crash of the agent, lost shell, cap hit mid-pass) | Run ended before registration | Resume in the same session folder: read `session-log.md`, list files in `originals/` with no log line, run the pixel checks on those instead of recapturing, then continue the plan from the first row with neither a verified frame nor a disposition. Re-run the dry run before registering; if part of a manifest was already registered, filter it first (recipe in [manifest-and-naming.md](manifest-and-naming.md), "Resuming after a partial register") |
| Helper named in the profile does not exist | Profile out of date or helper never committed | Treat the channel as unavailable and record the blocker. Writing one is temporary code and needs an `authorizations` entry of kind `temporary-code` |
| A catalog or library screen shows no results, an error or a connect button where content should be | The app's permission for that provider is missing or was reset by a test-build reinstall | Check permission parity ([session-setup.md](session-setup.md)) before calling it app behaviour. Grant only under an `authorizations` entry, through the app's own control; otherwise blocker `owner-action`, clearable by `owner` |
| A "light" batch comes out dark, or appearance changes mid-batch | System appearance on Automatic | Set Light or Dark explicitly and re-confirm from the pixels each batch ([session-setup.md](session-setup.md), Appearance control). Register frames with the appearance they show |
| A sheet or dialog is missing from a Mac window capture | The capture took only the main window | `screencapture -l` includes attached windows; otherwise capture the window rectangle with `-R` ([channels.md](channels.md), Mac). A driver's own screenshot may miss sheets and is 1x |
| Sheet or editor clipped at a narrow or short window; the commit control is cut off | Window too small for that screen | Not a valid frame for a commit case. Retake taller at the same width, or record a blocker ([verify-from-pixels.md](verify-from-pixels.md) item 4) |
| A save fails with "already used", or an editor shows entries from earlier runs | Disposable fixture state drifted across runs | Reset or fresh test home; prefer Cancel or Back routes ([session-setup.md](session-setup.md), Fixture state). Frames showing drifted state are retaken |
| A Mac app launched from its binary shows no window | Started outside Launch Services | Launch with `open -n <App>.app --args ...`, environment through `open --env` ([channels.md](channels.md)) |
| The owner needs the device or the Mac mid-run, or the device auto-locks | Shared hardware | Stop at the next frame; record remaining rows `pending` with "paused for owner"; resume later from the log |

## Registration rejects

Messages as the ledger CLI prints them (`register --dry-run` names the capture number or ID first). The CLI's own `--help` and README stay the authority.

| Message | Fix |
| --- | --- |
| `invalid or existing capture ID: '<id>'` | The ID breaks the profile pattern or is already registered. A retake gets a new ID; a partly registered manifest is filtered first ([manifest-and-naming.md](manifest-and-naming.md), "Resuming after a partial register") |
| `manifest capture <n>: no image at <path>` | Image paths resolve against the manifest's folder; fix the path, not the file |
| `manifest capture <n> needs metadata and image` | The entry lacks one of the two keys |
| `asset outside approved root: <path>` | The image resolves outside `ledger.asset_root` (a symlink counts by its target); copy the original inside the asset root |
| `installed or fixture capture needs layout_variant, capture_build, captured_at and os` | Add the missing metadata fields |
| `appearance must be light, dark or unspecified` | Use one of the three, read from the pixels |
| `crop must be x,y,width,height in source pixels` / `crop exceeds original bounds` | Recompute the crop in original pixels, inside the image |
| `crop_intent must be one of ...` | Use `bare-screen`, `window-with-title-bar` or `store-art-bezel` |
| `blocker_class` or `blocker_clearable_by` value rejected | Use only the enum values in SKILL.md, Stop conditions step 1; leave both empty on `captured` and `equivalent` rows |
| `validate` rejects coverage rows citing evidence IDs that do not exist | `coverage.tsv` was edited by hand before its captures were registered. Undo your own edit from the snapshot taken before it, then put the rows in the manifest's `coverage` array, which registers the captures first. Never edit ledger files by hand |
