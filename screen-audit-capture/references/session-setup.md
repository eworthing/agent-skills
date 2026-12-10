# Session setup

Open this when planning a session, before each batch, and at the hand-back. It holds the pre-flight checks, appearance control, permission parity, fixture state and the session-log template. Project values (routes, permissions, sizes, test home) come from the profile fields named below; the rules for authorisations are in [safety-and-authorisation.md](safety-and-authorisation.md).

## Plan columns

Each matrix row in the plan names: app, case, device, orientation, appearance, layout, channel, **provider**, `route` (the exact taps) and planned disposition. Check each route once before the pass. If you cannot find the route, record `blocked` with a `next_action`. `provider` is where the screen's content comes from: `fixture` (the home app's disposable fixture data) or `real` (a live catalog, library or account the app reads). Read the profile's `known_limitations` and `provider_cases` at plan time: a case the fixture cannot show (for example a preview control that needs a preview URL the fixture lacks) is planned on `real` or as `blocked` with the limitation quoted, before any attempt.

## Live cases and the accessibility pass

- **Live cases** (the profile's live cases: a board, playback or queue) plan a row with sound playing beside the idle row, where the channel can play disposable content: a still of an idle console cannot show whether Stop is there, so the review leaves that check unjudged.
- **Accessibility pass**, when the matrix asks for one: 4 to 6 representative screens per app at one accessibility text size, then with Reduce Transparency and Increase Contrast on. The settings are switched as SKILL.md hard rule 3 says for appearance (Appearance control below), and `conditions` names each one, so a rater can tell such a frame from a default one.

## Choosing what to capture

By default the plan follows the gaps (`sc gaps`). When the invoker asks for captures that serve decisions, read first, in this order: the ledger's decision candidates whose cheapest next step needs a better frame (the README's "Decide list"); cases where no comparable pair exists on both sides at tier A, B or C (a tier D still alone never makes a pair); then the general gaps. Each plan row names the candidate or case it serves.

## Why is a case empty?

For a case with no captured row: run `sc gaps --case <case_id> --group-by blocker-class`; read the profile's `known_limitations`; search the session logs and helper output for failed taps or waits on that case; then give each row a disposition (`blocked` with class, `unavailable` with evidence, or a planned capture). A case with only store stills has tier D evidence: valid and labelled, but no device capture, so its device rows stay open.

## Pre-flight, before each batch

Done when every item below has a line in the session log.

1. **Authorizations.** The `authorizations` block exists in the log, even if empty. Anything the batch needs that no entry covers (a permission prompt, a setting, the Mac pointer, temporary code) is asked for now, quoting the action, not discovered mid-batch.
2. **Availability.**
   - Physical device: the owner confirms it is unlocked and not in use. Where the project has its own device helper or marks a device as protected, go through the helper and leave a protected device alone. Look at the screen first (`xcrun devicectl device capture screenshot --device <udid> --destination <png>` needs no runner): an "Enable UI Automation, Touch ID to continue with XCTest" sheet, a lock screen or someone's app means automation will time out ("Timed out while enabling automation mode"); only the owner clears the sheet. Note the device's Auto-Lock setting from the profile (`devices_auto_lock`) or ask, and keep each run shorter than it. The owner says they need the device: stop at the next frame, and record the remaining rows `pending` with "paused for owner" as `next_action`.
   - Mac pointer work (desktop driver, Mac UI tests): these take the real pointer and keyboard. Read the idle time (`ioreg -c IOHIDSystem | awk '/HIDIdleTime/ {print $NF/1000000000; exit}'`, seconds) and look at a screenshot first. Idle under a minute means someone is using the Mac: ask before starting. Taking the pointer needs an entry of kind `pointer-control`.
3. **Network.** An offline or poor-network case needs Wi-Fi or Airplane Mode changed: a system setting, so the owner does it or an entry of kind `system-setting` names it; record `found` and restore it straight after that case.
4. **Quiet.** Read the volume (`osascript -e 'output volume of (get volume settings)'`). Ask at plan time whether to mute. Muting is a system setting: only under an entry of kind `system-setting`, with `found` recorded and the volume restored at the hand-back unless the entry says `keep`.
5. **Appearance** (below): the current mode is read and recorded, and the batch's mode is set explicitly.
6. **Permission parity** (below) for every row whose `provider` is `real`.
7. **Fixture state** (below) is recorded.

## Appearance control

The profile's `appearance_control` says, per surface, who switches appearance and by which route: `simulator` (agent, `simctl ui`, profile-listed simulators only), `in_app` (the app's own appearance setting, if it has one), `device` and `mac` (`owner`, or `agent-authorised` with the route). OS menus move between releases, so the route text comes from the profile, never from memory.

- **Prefer the app's own setting.** An appearance picker inside the app under test changes only that app and leaves the system alone; it counts as in-app data. Record it in `conditions` ("app appearance set in <route>") and restore the app's original value at the end.
- **System appearance** on a device or the Mac is the owner's unless an `authorizations` entry of kind `system-setting` names it. With the entry, the agent may switch it by the profile's route (on a physical device, through the Settings app: [channels.md](channels.md), Route A). Record `found` first: the selected option and the Automatic switch (for example "Light, Automatic on, Light Until Sunset"), and restore both.
- **Automatic is neither Light nor Dark.** A system on Automatic flips at sunset in the middle of a batch (on 2026-11-20 the iPad switched itself to Dark at about 16:40, setting "Light Until Sunset"). Read the mode before each batch and at the start of every app, not once per session; set Light or Dark explicitly (owner or authorised agent); confirm from the first frame's pixels and again on the batch's last frame; restore the mode you found (Automatic included) at the hand-back. After sunset the same flip is a free dark window: capture the dark frames then, and leave the Automatic switch as found.
- The recorded `appearance` is always what the pixels show.
- **Forced theme.** Before a dark pass over an app, capture one screen in each system appearance. If the two frames show the same UI (a dark-only or light-only app), the app forces its theme: register only the frame that shows the theme, as the appearance it shows, with the system setting in `conditions`; close the other appearance's rows `unavailable` with "app forces <dark|light>" and the two frames as evidence; and skip the switching, and the replay, for that app.

## Permission parity

A screen that reads a real catalog or library fails quietly when its permission is missing: the app shows no results or an error that looks like an app defect. Before a batch with `provider: real` rows:

1. Look up the permission each case needs in the profile's `provider_cases`.
2. Check the grant without changing it: the system privacy pane the profile names (`permission_checks`), or the app's own status screen. The app absent from the pane means it has never asked.
3. Missing grant: the row's precondition is unmet, not the app's behaviour. Request it only through the app's own connect or authorise control, and only when an `authorizations` entry covers that permission prompt. Otherwise record `blocked`, `blocker_class: owner-action`, `blocker_clearable_by: owner`, `next_action` naming the grant.
4. **Re-check after every install of a test build.** Reinstalling an app, which XCUITest runs can do, may reset its grants; the 2026-11-19 trial lost a media grant this way and four rows looked like app failures.
5. Write the grant state in `conditions` ("media access granted in the installed app").

## Fixture state

Disposable data drifts: a flow that saves adds a duplicate next time ("That name is already used"), and editors accumulate entries.

- Start each session from a fresh test home or reset fixture when the profile gives one (`test_home`, `fixture_reset`); record which in the log.
- Prefer non-mutating routes: open the editor, capture, then Cancel or Back instead of Save. For a destination frame, use an existing fixture assignment or the profile's disposable player rather than creating a new one each run.
- Log the fixture state at the start and end of each batch (what was added, what was restored). At the hand-back restore what the run changed to the state the session found, and report anything left changed.

## Session-log template

`<session>/session-log.md`, sections in this order:

```text
# <lane> session YYYY-MM-DD
## Scope and matrix          one line per row: app | case | device | orientation | appearance | layout | channel | provider | route | planned disposition
## Authorizations            the yaml block (empty list if none), then one line per use: <auth id> covers <prompt or action>
## Pre-flight                availability, quiet (volume found), appearance found and set, permission checks, fixture state
## Commands and result bundles  each build, test and capture command with its result-bundle or output path
## Captures                  one verify line per frame (verify-from-pixels.md), grouped by app, device, appearance, channel
## Refused frames            file | failed check | step that produced it | what was done
## Blockers                  app | case | device | blocker_class | blocker_clearable_by | exact text or observed behaviour | next_action
## Temporary code            the authorizations entry, the diff, why, and the git status line after the revert; or "none"
## Fixture state and cleanup what changed, what was restored, settings restored to their found values
## Ledger counts             pre and post: captures, rows by disposition, warning kinds and messages added or removed
## Unverified                anything not re-opened, written as "not checked"
```
