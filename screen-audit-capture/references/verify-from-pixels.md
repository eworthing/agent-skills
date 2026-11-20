# Verify from the pixels

Open this after every capture, before the frame enters a manifest. The numeric checks below need ImageMagick (`magick`) and `shasum`; `sips` gives pixel size without it. When `magick` is missing, say so in the log and the hand-back ("numeric checks unavailable"), keep the size and SHA-256 checks, and let the one-line description and a side-by-side look stand for the luminance and duplicate checks. Do each check on the image file itself and log the result in one line per frame. When the profile names `helpers.verify_frames`, run it for items 1, 2, 3, 5, 6, 7 (Mac windows) and 8 and log its output, running item 7's command yourself when the helper lacks it; item 4 (looking) stays yours.

## Expected pixels

Look up the expected pixel size for the device model, orientation and channel in the profile (`expected_pixels`, and `channels.mac.expected_pixels` for Mac windows). A frame whose size is not in the set is refused: do not register it, move it to `<session>/superseded-not-device-size/` (or the closest `superseded-*` name) and log why.

## Per-image checklist

1. **Pixel size.** `magick identify -format '%w %h' <png>` (or `sips -g pixelWidth -g pixelHeight <png>`) equals the expected size.
2. **Orientation.** `magick identify -format '%w %h %[orientation]' <png>`. Width greater than height means landscape, and the tag must read `TopLeft` or `Undefined`. Device frames can carry another tag (`LeftBottom` on landscape device screenshots) with portrait-shaped or already-rotated pixels; a tag left in place makes every viewer that honours it, the ledger's thumbnails included, show the frame sideways. Fix into a new file: `magick <in> -auto-orient <out>` applies the tag and resets it; for a portrait-shaped landscape frame with no tag, `magick <in> -rotate 90 <out>` (or `-rotate -90`, whichever makes text upright; a physical device's `landscape-left` frame takes `magick in.png -rotate -90 -strip out.png`, `landscape-right` takes `-rotate 90`, giving 2360x1640 on an iPad 10th generation with tag Undefined). Keep the raw portrait-shaped file under `raw/portrait-shaped/`. Never resample. Re-open the result: pixels landscape, tag `TopLeft` or `Undefined`, status bar and text upright. Write "rotated 90 degrees, pixel-preserving" in `conditions`.
3. **Appearance.** `magick <png> -colorspace Gray -format '%[fx:mean]' info:`. Below about 0.35 suggests dark; above about 0.6 suggests light. Between those, or when the result contradicts the requested appearance, look at the image and record what the app shows. The recorded `appearance` is what the pixels show, not what was requested.
4. **State.** Open the image with the image tool (if only a path or an error comes back, you cannot see images: stop and say so; nothing from this frame registers as verified) and write one line naming the screen, the visible title and the case-defining element. It must match the case's `task` text in `cases.json`; name the `case_id` only after this line. Check the edges for covers: keyboard, coach mark, nag, permission sheet, banner, "rate us" prompt.
   **Complete, not just present.** When the case's task commits or selects something (add, import, assign, save, choose a destination), the commit control and the destination label must be visible in the frame, not only reachable to accessibility. A sheet or editor clipped by a narrow or short window (a cut-off bottom bar, a left edge outside the window) fails this check: retake in a taller window of the same width and record both sizes in `conditions`, or record a blocker; never register the clipped frame. The profile's `known_limitations` lists screens known to clip at a size.
5. **Duplicates and no-change.** `shasum -a 256 <png>` across the session and against the ledger (`check` reports `identical-frame` for the same bytes and crop). Compare with the previous frame: `magick compare -metric AE -fuzz 1% a.png b.png null: 2>&1` (the count goes to stderr; exit status 1 means the frames differ, so guard it under `set -e`). Zero or near-zero changed pixels after a tap means the tap did nothing: a tap helper probably returned false and the run captured anyway.
6. **Black or blank.** A mean luminance near 0, or a single colour, means a locked device, a hidden window or a screen not yet drawn. Do not register it.
7. **Window focus (Mac and on-Mac windows).** The traffic lights at the window's top-left must be coloured (red, yellow, green), not grey: `magick <png> -crop 260x90+0+0 +repage -colorspace HSL -format '%[fx:maxima.g]' info:` above about 0.5. It must be the three lights themselves, red, yellow and green side by side; colour from something else in the corner (an app icon or badge in a full-screen window) does not count, so look at the corner when the number passes. Grey lights mean the window was inactive and is drawn dimmed (title, accent colours, switch tracks), which no user sees: recapture with the window activated. A window shown full screen has no lights; look at the frame instead.
8. **Decoder.** The ledger decodes with ImageMagick and treats any warning as a failure, so run its check yourself: `magick identify -regard-warnings -format '%m %w %h' <png>`. Any stderr line (an `iCCP` colour-profile warning is the usual one, from `screencapture` and some test PNGs) fails registration. Fix into a new file, keeping the original: `sips -s format png <in> --out <fixed>` (re-encodes, keeps the colour profile, pixels unchanged), and if the warning survives, `magick <in> -strip <fixed>` (drops the profile and any orientation tag, so fix orientation first). Re-run the check on the fixed file and register that one, noting the re-encode in `conditions`. The registration dry run is the final decoder check.

## What to log

One line per frame in `<session>/session-log.md`:

`<file> | <case_id> | <one-line screen description> | size ok, orientation ok, appearance <light|dark> (mean 0.xx), no cover, unique`

A frame that fails any item is not registered; log which item failed and what was done (retaken, moved to `superseded-*`, blocker recorded). In the hand-back, count only frames that passed as verified, and say how many were refused.

## Limits of the numeric checks

Mean luminance and pixel compare are coarse: they catch gross errors, not a wrong screen that looks plausible. The one-line description is the real check; write it for every frame, numbers passing or not.

## Who looks at what (orchestrated runs)

The capture agent, whatever its model, opens and describes every frame it puts in a manifest; nothing replaces item 4. An orchestrator checking a subagent's run does not need to re-open every frame:

1. The numeric checks (or `helpers.verify_frames`) ran on every frame and their log lines exist.
2. Open at least one frame per app x device x appearance, and every frame the log flags (refused, retaken, rotated, near-duplicate, appearance between the thresholds).
3. For the rest, a contact sheet shows 12 to 20 frames at once with their file names: `magick montage -label '%f' <frames...> -tile 4x -geometry 480x+8+8 <session>/sheet-<n>.png`. A sheet is for spotting wrong screens, covers and sideways frames; it never replaces the pixel-size check.
4. A wrong frame found by sampling means re-checking that whole app x device batch, not just the frame. Write what was sampled in the hand-back.
