# Capture channels

Open this when choosing or running a capture channel. Names, device lists and commands for the project come from the profile's `channels` block; this file holds the generic procedure. Every channel ends with the pixel checks in [verify-from-pixels.md](verify-from-pixels.md).

## Representative fixture gate

Read the profile’s `fixture_counts`, `density_cases` and `provider_cases` before a fixture pass. Use the profile’s named source for any case listed in `density_cases` or whose task mentions density, a full board or library, scanning or whitespace. A case whose `provider_cases` entry says `provider: real` uses the real provider. Resolve a missing representative route as blocked, with the next action. Record the profile’s fixture counts in `conditions` for every fixture frame.

## Simulator

Best for home-app fixtures at native pixels. Competitor apps usually cannot install on a simulator.

- **Preconditions:** the simulator is listed under `channels.simulator.sims` in the profile. Never touch simulators the profile forbids (for example a gate's "... Copy" devices): shutting one down mid-run fails someone else's run.
- **Drive:** use the profile's capture channel command, which sets up the disposable fixtures; fixtures come only from that command.
- **Capture:** `xcrun simctl io <udid> screenshot --type=png <out.png>` returns native pixels.
- **Status bar:** `xcrun simctl status_bar <udid> override --time <full ISO 8601 timestamp, e.g. 2026-01-09T09:41:00.000Z>`. Only an ISO date string also fixes the date; a bare `9:41` sets the time and leaves the date live.
- **Appearance:** `xcrun simctl ui <udid> appearance dark` or `light`, only on profile-listed simulators. Confirm from the pixels afterwards. A capture command may sweep both appearances or change the status bar and leave them changed: after each run, read `xcrun simctl ui <udid> appearance` and restore the state you found, and keep only the frames the plan asks for.
- **Proves:** the home app's UI under fixtures and controlled responses. **Cannot prove:** live account data, real playback, native-device scale. Note any profile caveat (for example silent playback from a fake transport) in `conditions`; never switch transports to get sound.

## Physical iPhone or iPad

Select agent-device or XCUITest by the profile’s case route and the control link it needs. If a case changes Wi-Fi, airplane mode or Bluetooth, verify that the change leaves the active control link usable. If it would cut the link, use the alternative the profile names or record the case as blocked.

### agent-device session

A persistent session on the device: it returns the app's accessibility tree with `@refs`, taps by ref or label, and keeps the app's state while you rotate the device, switch appearance and come back. Measured on an iPad (iOS 27.3), 2026-11-20: first `open` 18 s (builds and installs the runner once), then 1 to 5 s per action, 1 s per native screenshot, 7 s for a full rotate-and-capture. The XCUITest plan-file helper took about 35 s per blind run and relaunched the app every run.

- **Preconditions:** the profile's `channels.device_agent_device` gives the CLI path, the signing env vars and the device UDID. The device is paired, unlocked, Developer Mode on. The runner (an XCTest host) is signed with the profile's team id; the first `open` installs it. An "Enable UI Automation" sheet on the device is the owner's to clear: look at the screen first ([session-setup.md](session-setup.md), Pre-flight, Availability).
- **Run it from bash** (not zsh, which does not split a flag string held in a variable: `Unknown flag: --platform ios --udid ...`). Write the flags inline on every call, or use a function. Export the profile's env vars first. Pass `--platform ios --udid <udid>` on every command, since several devices are present.
- **Discover, then act.** Do not guess labels. `agent-device open <bundle-id> --foreground --platform ios --udid <udid>` starts or foregrounds the app (it never restarts a running app, so a state you reached stays) and prints the interactive tree. Then:
  - `press @e12 --settle` or `press 'label="Appearance"' --settle` taps and prints the UI diff; continue from the diff and run `snapshot -i` only when it lacks the next target. Refs go stale after a mutation: copy them from the latest output.
  - `scroll down --settle`, `fill @e7 "text" --settle`, `back --settle`, `wait text "..."`.
  - `screenshot <out.png>` writes the device's native frame (iPad 10th generation: 1640x2360).
  - `orientation landscape-left|landscape-right|portrait` rotates the device. The frame stays portrait-shaped (1640x2360) with the content turned: rotate it back losslessly by [verify-from-pixels.md](verify-from-pixels.md) item 2. Not on every device: on an iPhone 16 Plus (iOS 27.2, measured 2026-11-21) the landscape screenshot arrives already upright at 2796x1290, so rotate only when the raw frame is taller than it is wide.
  - `alert get` reads a system alert; `alert accept|dismiss` acts on it. Act only under an `authorizations` entry that names it ([safety-and-authorisation.md](safety-and-authorisation.md)); a modal inside the app (an "Update" or analytics sheet) is read the same way and needs the same entry.
  - `settings appearance` does not support a physical iOS device (simulators, Android and the macOS host only). Switch the device's appearance through Settings under a `system-setting` authorisation: `open com.apple.Preferences --foreground`, press `Appearance`, press the `Dark` or `Light` option, read the pane first and record `found` (selection and the Automatic switch). `open <app> --foreground` then returns to the app with its state intact. Restore the found selection at the end; the Automatic switch stays on unless the entry says otherwise (it kept its state when an option was pressed). The sample buttons expose their label as the time and the mode (`"9:41, Light"`, `"9:41, Dark"`), so `press 'label="Light"'` misses; press the button's centre by coordinate and read `[selected]` back (the iPhone 16 Plus, 430x932 pt, has Light at about (145, 290) and Dark at about (285, 290) after `press 'label="Appearance"'`).
- **Order.** To save time, reach a state once, then capture all its variants before moving on: portrait in the current appearance, rotate and capture landscape, rotate back; where you switch appearance yourself (simulator, the app's own setting), switch it, capture portrait and landscape again and switch back: four variants take about 30 s. Where the system appearance needs the owner, do every case in the current appearance first, switch once, then replay each state from its recorded refs (about 1 to 2 minutes per app), then restore.
- **Check for a forced theme** before spending the dark pass on every case ([session-setup.md](session-setup.md), Forced theme); a forced-theme app needs no replay.
- **Gotchas measured on the iPad (2026-11-20):**
  - **Ambiguous label.** A text and a button often share a label and `press 'label="X"'` answers `AMBIGUOUS_MATCH`. Add the role: `press 'role=button label="X"'`, or press the ref.
  - **System alerts** (Apple Music access, and similar) do not need `alert`: on the physical iPad `alert get` answers "not supported on this device", but the alert appears in `snapshot -i` as `[alert]` with `[button]` children. After the trigger, the next snapshot may fail for up to about 10 s with a runner watchdog error ("still finishing a previous command"): wait and retry. Press the authorised button by `role=button label="Allow"` and quote the entry.
  - **A tap can commit.** Read the row's context before tapping a result ([safety-and-authorisation.md](safety-and-authorisation.md), "A tap that commits").
  - **Submit and dismiss the keyboard.** After `fill`, the keyboard stays up and covers the frame. Press the keyboard's `return` or `search` key (`press 'role=button label="return"'`), confirm the results, then capture. `fill` reported "Filled 17 chars" and the text was correct on iPadOS 27.3, but read the field back.
  - **Units.** `press <x> <y>` takes points (the iPad 10th generation is 820 x 1180; the iPhone 16 Plus is 430 x 932), not screenshot pixels (half of 1640 x 2360, or a third of 1290 x 2796). Prefer refs and labels.
  - **Landscape sidebar.** In iPad landscape the root shell may replace the tab bar with a sidebar. Use the `Show Sidebar`/`Hide Sidebar` control, scroll the sidebar to reach Library or Settings, and tap outside to close it before capturing. A snapshot marks content `[covered]` while the sidebar is open, and top-tab coordinates hit the sidebar instead; confirm it is closed in the pixels before a frame enters a manifest.
  - **A screenshot can carry alpha.** Base appearance checks on the visible app surface. Transparent pixels may carry white RGB. The ledger composites PNG thumbnails on white, and the full viewer frame uses its theme surface. Keep the original alpha. Sample an opaque part of the app for a luminance check.
  - **System picker views report rects they do not honour.** The iOS music-library picker (a remote view) listed `cell "song"` and pressed a different row (Albums, Artists) at the rect it reported, and coordinate taps at the visual row missed too, depending on scroll. In landscape the same refs resolved correctly, and `back` worked where label and coordinate presses did nothing. Use `back`, and after two misses record the two-strike blocker rather than keep tapping: a mis-tap on a media row can start playback.
  - **Sheets scroll with a gesture.** `scroll down` scrolled the page behind a sheet; to scroll inside the sheet use `gesture fling up|down <x> <y> <distance>` at a point on the sheet.
  - **Fresh start.** `open <app> --foreground` keeps state; `open <app> --foreground --relaunch` restarts the app. Use relaunch to reach a known entry state, plain open to return from Settings.
  - **Status bar.** The top-left shows "back to <previous app>"; it is cosmetic, not a defect.
  - **Coach-mark tips chain.** Some apps show a tip popover on every screen and the next tip appears the moment you close one. The accessibility tree is sparse while a tip is up (a `dismiss popup` window, a small `Close` button, a `TipView` image or a tip-specific icon). Clear them in a loop before capturing: read `snapshot -i --json`, find the `Close` button narrower than 30 pt, press its centre, wait 2 s, repeat until none remains, then capture. A frame taken right after a close can still catch the next tip, so look at every frame. In zsh `A press $r` passes "x y" as one argument: split first (`read tx ty <<< "$r"; A press $tx $ty`).
  - **Commit control below the fold in landscape.** A form whose Save sits under the viewport in landscape fails the commit-control check: after rotating, `gesture fling up <x> <y> <distance>` until the commit control and the controls that set the value are both visible, capture, then rotate back. Record the scroll in the frame's `notes`.
  - **Typing.** `agent-device type` typed one character and answered `TEXT_INPUT_NOT_FOCUSED` on iPadOS 27.3 (Apple FB24932647, XCUITest text entry drops characters on physical iOS 27 devices). Use `fill <ref-or-selector> "text"`, then read the field back. An alert-style text field (a "New Team" prompt) takes `fill 'role=text-field' "..."`.
  - **Inert controls.** Some apps ignore every press on a list row (Import and Search Apple Music rows in the Ultimate Hockey DJ and Ultimate Dugout DJ apps): the settle summary reads `+0 -0` and a screenshot compare shows only the clock changing. Two identical attempts end it (blocked, `other`); do not keep retrying.
- **Four variants in one command, `quad <bundle> <slug> <case>`** (on top of `pair`): capture portrait and landscape in the current appearance, switch the iPad's appearance through Settings (about 7 s, the app keeps its state), return, capture both again, and compare the two portrait frames' luminance. A difference under about 0.03 means a forced theme: keep one appearance and close the other `unavailable`. Read the current appearance first (the Settings pane shows which button is selected). A state with a keyboard, tip or alert up is cleared before it. About 27 s a state.
- **Register in one command:** `.artifacts/screen-compare-work/inventory/register_ipad.py <spec.json> <manifest.json>` builds the manifest for a batch of quad frames (fresh iPad metadata, "Replaces ..." wording naming the old iPad-on-Mac captures, a `recapture` note on each, forced-theme and blocked rows), then dry-run, snapshot, `register`, `validate` (wrapper `reg.sh <slug>`). Skip a capture ID already in the ledger. Look at every frame on a contact sheet first.
  - **Fields that `fill @ref` does not reach.** In some apps (WalkUp, Baseball Walk-Up Songs, Dugout DJ's sheets) `fill @e9 "text"` answers "Filled" but the field stays empty. Tap the field by its screen position first (`press <x> <y>`), then `fill <x> <y> "text"`; confirm in a screenshot. A search field inside a sheet may accept `fill <x> <y>` only after the sheet's keyboard is up. After typing, dismiss the keyboard before the frame (return, search or done; the keyboard's own hide key on iPadOS 27 sits at about (788, 1132) in portrait).
  - **Numeric fields** (jersey, team size) open a small number pad over the form; tap another field or the form background before the frame, or the pad covers the heading.
  - **Verify the appearance switch.** `setmode` must read the Settings pane back (the selected 9:41 button) and fail if it is not the one asked for; a switch that silently fails produces two identical "light" and "dark" frames. A `quad` pair whose two portrait frames differ by less than about 0.03 in mean luminance is a forced theme: keep one frame, rename it to the theme it shows, close the other appearance `unavailable`.
  - **Press the right row.** A coordinate tap on a list near a support or contact row can open Mail (a mailto): the app returns, nothing is sent, but Mail's first-launch "Add Account" screen then needs no action. Prefer labels and refs over coordinates in settings screens. Help, FAQ, Support, Contact and Feedback rows are in scope (owner 2026-11-20: capture them to compare help patterns, file under the help case): open them by label, capture, never type into or send a message, and return. If a row hands off to Mail or another app, capture that screen too, then `open <bundle> --foreground` to come back.
  - **A hand-off to Safari is one frame.** A row that opens a web page (Help & FAQ, About) leaves the app: the page is in front only until the runner's next command, and a rotate or snapshot returns the app. Take the screenshot as the very first command after the press, portrait only, and register it as a web page, not app UI (file it under the help case with a `-faq-web` suffix, `extra`).
  - **Sheets and popovers may not survive the switch.** A popover (a fade list, a menu), a picker sheet or a scroll position can close or reset when the appearance changes or the device rotates, so `quad`'s second pair then shows the screen underneath. Contact-sheet every `quad` batch and register only the pairs whose state matches (`only` per frame); move the others to `superseded-*/`.
  - **The runner can restart mid-session.** After a long run the session's `xcodebuild` restarted and every command timed out; `devicectl device capture screenshot` showed the "Enable UI Automation / Touch ID to continue with XCTest" sheet. Only the owner clears it: stop, report it, and leave the sheet. Note the system appearance the last `quad` left (restore it once the runner is back).
- **Capture helper (bash/zsh):** `pair <app-slug> <appearance> <case>` = screenshot portrait, `orientation landscape-left`, screenshot to `raw/portrait-shaped/`, `orientation portrait`, rotate that file (verify item 2) into `originals/`, print both sizes. Keeps the four-variant loop to one command per state.
- **Claims:** the CLI records a per-device claim for the session; a claim left by a dead session blocks other commands until the daemon that owns it releases it. `agent-device devices` shows it ("claimed by session ..."). If the claim names this repo's session it is already yours; otherwise wait or ask. Leave claim files to the daemon; never delete them by hand.
- **Proves:** native installed-app UI at device pixels (tier A), with the element tree as evidence of what is on screen. **Cannot prove:** anything behind a sign-in or paywall you may not pass.

### XCUITest plan helper

- **Preconditions:** the profile's `channels.device_xcuitest.helper` names a committed test class and run command. If it says `none` or the file does not exist, treat this route as unavailable: record the blocker (`hardware` or `other`, clearable by `owner`). Writing a helper yourself is temporary code: only under an `authorizations` entry of kind `temporary-code` ([safety-and-authorisation.md](safety-and-authorisation.md)).
- **Known limits (2026-11-20):** the plan is a file path on the Mac, which the runner on a physical device cannot read ("Cannot read the capture plan"); the helper needs the plan passed inline (env var) to work on hardware. The helper is blind (taps by label or coordinate, no element dump), relaunches the app every run, and a `wait` on a missing label aborts the run before any screenshot. Use it when the profile selects XCUITest for the case.
- **Owner steps:** the owner unlocks the device and confirms it is idle (pre-flight in [session-setup.md](session-setup.md)). Device appearance follows `appearance_control`.
- **Drive:** the helper launches the other app by bundle ID (`XCUIApplication(bundleIdentifier:)`). Tap helpers return a Bool; that Bool must gate the capture, or a failed tap produces a duplicate frame.
- **System alerts:** reach the runner through the springboard app element (`com.apple.springboard`) or an interruption monitor. Pass one only when an `authorizations` entry covers that prompt. When the helper's plan takes an alert list (for example entries of `text_contains`, `button` and `quote`), write one entry per matched authorisation, with `quote` copied from it, and nothing else; the helper's printed line for each dismissed alert is the log evidence.
- **Proves:** native installed-app UI at device pixels (tier A). **Cannot prove:** anything behind a sign-in or paywall you may not pass.

#### Run and export recipe

Use the profile's helper command when it has one. When the profile gives the parts instead (`channels.device_xcuitest`: `project`, `scheme`, `test_id`), the helper does this:

```sh
xcodebuild build-for-testing -project <project> -scheme <scheme> -destination 'id=<udid>' -allowProvisioningUpdates
xcodebuild test-without-building -project <project> -scheme <scheme> -destination 'id=<udid>' \
  -only-testing:<test_id> -resultBundlePath <session>/raw/<run>.xcresult   # a new path per run
xcrun xcresulttool export attachments --path <session>/raw/<run>.xcresult --output-path <session>/raw/<run>-att
```

- Build once per code or build change; repeat only `test-without-building` per run. Each install of the test build can reset the app's grants: re-check permission parity after it.
- The export writes `manifest.json`: per test, each attachment's `exportedFileName`, `suggestedHumanReadableName` and `timestamp` (UNIX seconds). Name originals from `suggestedHumanReadableName`, dropping any trailing `_<n>_<UUID>` the runner added, and take `captured_at` from `timestamp`. Map names through the manifest, never by file order.
- Then the decoder and orientation fixes in [verify-from-pixels.md](verify-from-pixels.md): device PNGs can carry an orientation tag, and landscape frames can arrive portrait-shaped.

## iPhone Mirroring

- **When:** only when the profile (`channels.mirroring.allowed`) or the invoker says the owner approved it for this run. Otherwise this channel is closed.
- **Why it is a window capture:** native device capture is impossible, because Mirroring needs the phone locked and a locked framebuffer is black.
- **Capture:** the Mirroring window at 2x (profile `channels.mirroring.window_pixels` gives the expected size). Write "Mirroring window" in `conditions`; `crop_intent` is `window-with-title-bar` unless you crop to the screen.
- **Never** click links shown in the mirrored app. Owner prompts (appearance, unlock) stay with the owner.
- **Proves:** installed-app UI as the phone rendered it, at window scale. **Cannot prove:** native pixel dimensions.

## Mac

- **Surfaces:** native Mac build, or an iPad or iPhone app running on the Mac. Keep them distinct in `platform_variant` and `layout_variant`.
- **iPad-on-Mac is a fallback.** An app that is installed on the physical iPad is captured there, not as an iPad app on the Mac. Use iPad-on-Mac only when the app cannot be captured on a physical iPad (not installed there, no device path, or a feature only the Mac build shows), and write the reason in `conditions`. Owner decision, 2026-11-20, after 121 of 185 ledger iPad-on-Mac frames were found unfocused.
- **Scout here first.** An iPad app that is also installed on the Mac has the same labels there: read its tree with the desktop driver's element map (or Accessibility Inspector) and learn the flow in seconds, then replay it on the device. Scouting is not capture: a frame from the Mac still registers as iPad-on-Mac.
- **Launch:** start the app with `open -n <App>.app --args <launch flags>`. Running the binary inside the bundle directly can start a process with no window. A test home or other environment value goes in with `open --env VAR=<value>`, which reaches only that process; changing the session environment (`launchctl setenv`) is a system setting.
- **Find the window by ID** (read-only; prints ID, owner, width and height in points for on-screen windows). Window titles change with the screen shown, so target the ID:
  ```sh
  swift - "<App Name>" <<'EOF'
  import CoreGraphics
  let owner = CommandLine.arguments.dropFirst().first ?? ""
  let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID) as? [[String: Any]] ?? []
  for w in list where (w[kCGWindowLayer as String] as? Int) == 0 && (owner.isEmpty || (w[kCGWindowOwnerName as String] as? String) == owner) {
    let b = w[kCGWindowBounds as String] as? [String: Any] ?? [:]
    print(w[kCGWindowNumber as String] ?? "", w[kCGWindowOwnerName as String] ?? "", b["Width"] ?? "", b["Height"] ?? "")
  }
  EOF
  ```
- **Size the window** to the profile's points (`channels.mac.window_points` for native layouts, `ipad_on_mac_window_points` for iPad apps) with the desktop driver's set-bounds command by window ID (below), not by dragging; UI tests often cannot resize a Mac window. Re-read the window list to confirm the size. Some apps ignore resizing: record the fixed size in `conditions`.
- **Focus the window first.** An inactive window is drawn dimmed: grey traffic lights, a grey title, and on iPad-on-Mac apps switches with a grey track even when on. Users see the app in focus, so activate it right before each capture (`osascript -e 'tell application id "<bundle ID>" to activate'`, then a short pause), since the terminal or driver running the capture takes focus back. The pixel check (verify-from-pixels.md, Window focus) confirms it.
- **Capture:** `screencapture -l <windowID> -o -x <out.png>` (window only, no shadow, no sound, native Retina pixels). Attached windows such as sheets are included unless `-a` is passed; look at the frame to confirm the sheet is there. If a sheet is still missing, capture the window's screen rectangle instead, `screencapture -x -R<x>,<y>,<w>,<h> <out.png>` with the bounds in points from the window list, and check nothing else overlaps it. A driver's element-map screenshot is usually 1x and fails the pixel-size check; use it for driving only.
- **Then** the decoder fix and pixel checks in [verify-from-pixels.md](verify-from-pixels.md).
- **iPad apps on Mac** render at the profile's scale; verify the capture's pixels against `expected_pixels`. A frame showing a column count no real iPad shows means the window was not at device size.
- **Phone-only apps** keep their fixed window. Record the window points and pixels in `conditions`.
- **Appearance:** the app's own appearance setting when it has one; system appearance per `appearance_control` ([session-setup.md](session-setup.md)).
- **Owner steps:** permission dialogs, local-network prompts, and the pointer itself (an entry of kind `pointer-control`).
- **Label:** every on-Mac capture of an iPad or iPhone app is non-native (tier C), labelled as SKILL.md hard rule 4 says ([manifest-and-naming.md](manifest-and-naming.md) gives the note text).
- **Proves:** the layout and behaviour of that app on the Mac. **Cannot prove:** native iPad or iPhone rows (touch targets, scale, rotation).

## Desktop driver

Mac apps without a committed UI test are driven by a desktop-automation tool: the profile's `desktop_driver` names it and its commands (a CLI such as Peekaboo, the host's computer-use tools, or another harness; a host's simulator or device tools drive simulators the same way). Host tools differ by host, so the profile, not this skill, maps each capability to the tool name the host offers. The skill needs these capabilities; the Peekaboo column is one example:

| Capability | Used for | Peekaboo 4 example |
| --- | --- | --- |
| List windows with IDs and bounds | Targeting by ID | `peekaboo window list --app <app> --json` |
| Set window bounds by ID | Device-size and narrow windows | `peekaboo window set-bounds --window-id <id> --x <x> --y <y> --width <w> --height <h>` |
| Bring an app to the foreground | Before any click | `peekaboo app switch --to <app> --foreground` |
| Element map | Finding controls | `peekaboo see --app <app> --json` (its screenshot is 1x) |
| Set a field's value | Search text | `peekaboo set-value <text> --on <element id> --app <app>` |
| Click, type | Driving | `peekaboo click <query or element>`, `peekaboo type <text>` (each command's `--help` for targets) |

Behaviour to expect from any driver:

- **Foreground first.** Element actions on a background app, and on sheets and dialogs, may be refused or land elsewhere. Switch the app to the foreground, then act; a coordinate click can work where an element click fails focus checks.
- **Read back, then retry.** A typing or click command can report failure while the action happened. Read the field value or re-capture before retrying; setting a field's value directly is more deterministic than typing into it.
- **Change channel for controls the driver cannot address.** A control missing from the accessibility tree (some menus, radio groups) cannot be reached by element; try a coordinate click once, then the other Mac channel (UI test or desktop driver), then record the two-strike blocker ([failure-patterns.md](failure-patterns.md)).
- The driver takes the real pointer: pre-flight availability and an entry of kind `pointer-control` first.

## Public stills and demos

- Store listing images and official demos are tier D evidence (SKILL.md hard rule 5), `evidence_kind` `public-still` or `official-demo`.
- **Record:** the asset URL (HTTPS, the listing asset itself), pixel size, SHA-256, region and date accessed, and whether a bezel or overlay is present (`crop_intent: store-art-bezel` when the bezel is in the image).
- **Download** only from the listing URL the invoker or profile gives. Keep the downloaded bytes unmodified; crop through the manifest's `crop`, never by editing the original.
- **Appearance:** leave `unspecified` when the image does not show it. Do not infer it from the store's page theme.
- **Proves:** the visible UI at that moment. **Cannot prove:** build, runtime behaviour, other orientations or devices.

## Choosing

**iPhone-only apps are captured on the physical iPhone, never on the iPad.** An app whose `UIDeviceFamily` is 1 only runs on an iPad in a compatibility window (375 x 667 pt at 2x, 750 x 1334 px, an iPhone SE shape); its aspect, scale and room do not match a modern iPhone (430 x 932 pt, 3x), the expand toggle crops the app, and the iPad's own coordinates do not match the accessibility tree. Read the family before an iPad run: `/usr/libexec/PlistBuddy -c 'Print UIDeviceFamily' <app>/Wrapper/*.app/Info.plist` on the Mac copy. When the iPhone is unavailable the rows stay open (`blocked`, `hardware`, clearable by the owner); register nothing from the compatibility window. Owner decision, 2026-11-20.

| Channel | Can capture | Cannot | Evidence tier |
| --- | --- | --- | --- |
| Simulator | Home-app fixtures at native pixels; only profile-listed sims | Most competitor apps (cannot install) | B |
| Physical device, agent-device session or XCUITest plan helper | Installed apps by bundle ID, native pixels, both orientations; the accessibility tree shows what is on screen and keeps state across rotation and appearance changes; first choice whenever a case can run here | Anything, when the profile names neither route (record the blocker); behind a system "Enable UI Automation" sheet only the owner clears | A |
| iPhone Mirroring | Phone apps through the Mirroring window, with owner approval for this run | Native framebuffer (locked phone is black); clicking links | A by ledger rule, not native pixels; labelled "Mirroring window" |
| Mac (UI test or desktop driver) | Native Mac apps; iPad or iPhone apps on Mac in a window (fallback only for an app that cannot run on the physical iPad) | Native iPad or iPhone rows | A native Mac, C on-Mac |
| Public stills and demos | Store listing images, official demos | Device rows; anything unlabelled | D |

If the app is installed on the physical iPad, capture it there; iPad-on-Mac is the fallback, with the reason in `conditions`.

Prefer the strongest evidence a case can have: a physical device through the profile’s selected route (tier A); the profile's simulator for home-app fixture cases (tier B); the Mac for apps with a Mac or iPad-on-Mac edition; Mirroring only with owner approval; public stills last and always labelled. When a case can run on both a physical device and a simulator, capture on the device; an existing simulator row is no reason to skip the device capture. Where a channel is unavailable, close the row with the right disposition (`blocked` with a blocker class) rather than substituting a weaker channel silently.

A device frame whose matrix row already exists under a simulator `layout_variant` gets a row under the device's own `layout_variant`. Changing the spelling on existing captures or rows is a ledger edit the CLI has no command for: write a `todo` note on those captures naming the old and new values, list it in the hand-back, and leave the records as they are.
