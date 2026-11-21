# Inventory mode and like-for-like coverage

Open this when the invoker asks for like-for-like coverage, for "every screen", or for features and settings the home app lacks. It adds two tracks to the normal matrix run.

## Track A: like-for-like

For each competitor app and device class the home app has cases for, every case the home app has gets a row per orientation and appearance, ending as `captured`, `unavailable` (the app lacks the screen; the note names where you looked) or `blocked` (sign-in, paywall, inert control, missing content). Create the rows after the app's inventory (Track B), so a row exists only where it can mean something. A forced-theme app has one appearance; the other appearance's rows close `unavailable` ([failure-patterns.md](failure-patterns.md)).

## Track B: inventory

1. **Crawl read-only.** The profile's `helpers.inventory_crawler` walks an installed app on the physical iPad through agent-device: tabs, lists, detail screens, menus and settings, depth-first, in place, with a screenshot per new screen and a `screens.json` map. It never presses delete, remove, clear, reset, sign out or in, purchase, subscribe, upgrade, share, send, play, preview, announce, save, confirm, connect, custom or upload, never types (help, FAQ, support, contact and feedback rows are pressed and captured, owner 2026-11-20; a hand-off to Mail is captured, nothing is sent, and the crawler relaunches the app), never passes a system alert (it records the text and stops that branch), and caps depth, screens and minutes. Pass `--shallow "<label,label>"` for a tab whose rows play sound when tapped: the tab's screen is recorded, nothing inside it is pressed. Run apps one at a time; device commands are serial.
   Crawler limits seen on 2026-11-20: roughly one screen a minute (13 to 17 s for the tuned version), so budget about 10 minutes for 10 to 14 screens; back-navigation from a sheet is not always reliable (a "could not return" line in `screens.json`'s `log` means the crawl relaunched and may have skipped siblings, so top up missed tabs by hand); the crawler does not press anything while a keyboard is up (its predictive-text buttons are not navigation); starting a game or similar in-app session is acceptable (it is just another screen), but never press anything that plays audio or writes shared data; and an icon labelled "Edit" or "Custom" can open the system Photos picker, which shows personal photos: leave that frame out.
2. **Review the map and the frames before registering.** Look at every frame. A frame of a system picker (Photos, Files, share sheet) is not app UI and can show personal content: leave it out. A paywall, an upgrade modal and a sign-in screen are captured, never operated.
3. **Triage each screen into a case.** Use an existing case when its `match` text fits. When nothing fits, add a case (below); when a screen is truly one-off, use `inventory-other` and say what it is in the note.
4. **Register** portrait first: a `captured` row for the frame, a `pending` row for the landscape counterpart (`next_action` says it is owed), and `unavailable` rows for the other appearance when the app forces its theme. Run the landscape and appearance pass for a screen when you are on it again, or as its own batch.
5. **`idea` notes.** For every screen that shows a feature, setting, wording or layout the home app may lack, add a note on the capture: `kind: observation`, `tags: ["idea", "competitor-feature"]`, text starting `IDEA for <home_app>:` (the profile's `home_app`) with what it is and why it might matter to the user the profile's `product_context` names. State what the home app does only when you checked it; otherwise write "compare with ...". An idea is a candidate for the backlog, not a decision.

## Adding a case

`register` has no `cases` key, so a new case is a hand edit of `cases.json`, the one sanctioned hand edit:

1. `sc snapshot`.
2. Add `"<case-id>": {"title", "task", "match", "group"}`. `task` is what an operator is trying to do; `match` says what the frame must show so another app's frame can be compared; `group` is the screen type the viewer filters on ("Screen type (case group)", at most 60 characters). A case without a group shows as Ungrouped.
3. `sc validate`.

Read the `group` values already in `cases.json` and reuse one before inventing another. Case IDs are lowercase with hyphens. Prefer a specific case (`audio-output-settings`) to a catch-all, so two apps' frames can be compared; `inventory-other` is for the genuinely one-off screen (Track B step 3).

## Recapturing a frame that an earlier channel took badly

When a frame is retaken on a better channel (an unfocused iPad-on-Mac window recaptured on the physical iPad):

1. Write the metadata fresh from the new device: `device` iPad, its own `orientation`, `layout_variant` with any Split View or Slide Over suffix, `pixels_per_point` from the new device. Never copy fields from the old frame.
2. The old rows have a different `layout_variant`, so old and new rows sit side by side. Name the capture it replaces in `conditions` ("Replaces installed-...-mac-ipad-wide-light-... (iPad-on-Mac, unfocused window)") and add an observation note tagged `recapture` on the old capture pointing to the new one, so per-app counts and the review prefer the iPad frame and do not double-count.
3. Leave the old records as they are: no edit, no delete.

## Hand-back additions

Screens found per app, frames registered, cases added (with groups), frames left out and why, and the `idea` notes written, one line each.
