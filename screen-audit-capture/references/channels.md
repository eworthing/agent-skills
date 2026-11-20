# Capture channels

Open this when choosing or running a capture channel. Names, device lists and commands for the project come from the profile's `channels` block; this file holds the generic procedure. Every channel ends with the pixel checks in [verify-from-pixels.md](verify-from-pixels.md).

## Simulator

Best for home-app fixtures at native pixels. Competitor apps usually cannot install on a simulator.

- **Preconditions:** the simulator is listed under `channels.simulator.sims` in the profile. Never touch simulators the profile forbids (for example a gate's "... Copy" devices): shutting one down mid-run fails someone else's run.
- **Drive:** use the profile's capture channel command, which sets up the disposable fixtures; fixtures come only from that command.
- **Capture:** `xcrun simctl io <udid> screenshot --type=png <out.png>` returns native pixels.
- **Status bar:** `xcrun simctl status_bar <udid> override --time <full ISO 8601 timestamp, e.g. 2026-01-09T09:41:00.000Z>`. Only an ISO date string also fixes the date; a bare `9:41` sets the time and leaves the date live.
- **Appearance:** `xcrun simctl ui <udid> appearance dark` or `light`, only on profile-listed simulators. Confirm from the pixels afterwards. A capture command may sweep both appearances or change the status bar and leave them changed: after each run, read `xcrun simctl ui <udid> appearance` and restore the state you found, and keep only the frames the plan asks for.
- **Proves:** the home app's UI under fixtures and controlled responses. **Cannot prove:** live account data, real playback, native-device scale. Note any profile caveat (for example silent playback from a fake transport) in `conditions`; never switch transports to get sound.

## Physical iPhone or iPad via XCUITest

- **Preconditions:** the profile's `channels.device_xcuitest.helper` names a committed test class and run command. If it says `none` or the file does not exist, treat this channel as unavailable: record the blocker (`hardware` or `other`, clearable by `owner`). Writing a helper yourself is temporary code: only under an `authorizations` entry of kind `temporary-code` ([safety-and-authorisation.md](safety-and-authorisation.md)).
- **Owner steps:** the owner unlocks the device and confirms it is idle (pre-flight in [session-setup.md](session-setup.md)). Device appearance follows `appearance_control`.
- **Drive:** the helper launches the other app by bundle ID (`XCUIApplication(bundleIdentifier:)`). Tap helpers return a Bool; that Bool must gate the capture, or a failed tap produces a duplicate frame.
- **System alerts:** reach the runner through the springboard app element (`com.apple.springboard`) or an interruption monitor. Pass one only when an `authorizations` entry covers that prompt. When the helper's plan takes an alert list (for example entries of `text_contains`, `button` and `quote`), write one entry per matched authorisation, with `quote` copied from it, and nothing else; the helper's printed line for each dismissed alert is the log evidence.
- **Proves:** native installed-app UI at device pixels (tier A). **Cannot prove:** anything behind a sign-in or paywall you may not pass.

### Run and export recipe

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
- **Capture:** `screencapture -l <windowID> -o -x <out.png>` (window only, no shadow, no sound, native Retina pixels). Attached windows such as sheets are included unless `-a` is passed; look at the frame to confirm the sheet is there. If a sheet is still missing, capture the window's screen rectangle instead, `screencapture -x -R<x>,<y>,<w>,<h> <out.png>` with the bounds in points from the window list, and check nothing else overlaps it. A driver's element-map screenshot is usually 1x and fails the pixel-size check; use it for driving only.
- **Then** the decoder fix and pixel checks in [verify-from-pixels.md](verify-from-pixels.md).
- **iPad apps on Mac** render at the profile's scale; verify the capture's pixels against `expected_pixels`. A frame showing a column count no real iPad shows means the window was not at device size.
- **Phone-only apps** keep their fixed window. Record the window points and pixels in `conditions`.
- **Appearance:** the app's own appearance setting when it has one; system appearance per `appearance_control` ([session-setup.md](session-setup.md)).
- **Owner steps:** permission dialogs, local-network prompts, and the pointer itself (an entry of kind `pointer-control`).
- **Label:** every on-Mac capture of an iPad or iPhone app is non-native (tier C): `platform_variant`, `layout_variant`, a NOT NATIVE note, and a coverage row kept open for the real-device recapture.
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

- Store listing images and official demos are tier D `public-still` or `official-demo` evidence: valid, always labelled, never counted as a device capture.
- **Record:** the asset URL (HTTPS, the listing asset itself), pixel size, SHA-256, region and date accessed, and whether a bezel or overlay is present (`crop_intent: store-art-bezel` when the bezel is in the image).
- **Download** only from the listing URL the invoker or profile gives. Keep the downloaded bytes unmodified; crop through the manifest's `crop`, never by editing the original.
- **Appearance:** leave `unspecified` when the image does not show it. Do not infer it from the store's page theme.
- **Proves:** the visible UI at that moment. **Cannot prove:** build, runtime behaviour, other orientations or devices.

## Choosing

Prefer the strongest evidence a case can have: a physical device through the committed helper (tier A); the profile's simulator for home-app fixture cases (tier B); the Mac for apps with a Mac or iPad-on-Mac edition; Mirroring only with owner approval; public stills last and always labelled. When a case can run on both a physical device and a simulator, capture on the device; an existing simulator row is no reason to skip the device capture. Where a channel is unavailable, close the row with the right disposition (`blocked` with a blocker class) rather than substituting a weaker channel silently.

A device frame whose matrix row already exists under a simulator `layout_variant` gets a row under the device's own `layout_variant`. Changing the spelling on existing captures or rows is a ledger edit the CLI has no command for: write a `todo` note on those captures naming the old and new values, list it in the hand-back, and leave the records as they are.
