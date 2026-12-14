# Creator feedback for the daily agent

The daily agent and the publisher read this file. Edit it on GitHub (web or app, branch `organized-studio`) whenever you want to steer what happens next. Notes stay in force until you delete them. Keep personal details out.

## Publishing controls

Write either line anywhere in this file, at the start of a line.

- `AUTO-POST: OFF` stops all publishing until you delete the line.
- `HOLD: <ID or date>, …` skips those items, for example `HOLD: Z076, 2026-12-20`. Today's IDs and times are in `automation/days/<date>/publish_plan.json`.

HOLD: 2026-12-14, 2026-12-15

(14 Dec went out through Picsart, see `automation/days/2026-12-14/picsart.json`. 15 Dec goes out through Picsart too. The hold stops the other publisher from posting those days again.)

## Sound notes

- (none yet) Examples: "Less bouncy music." "Lofi is the favourite." "No music on Ginger reels." "Effects too loud."

## Standing notes

- **Never reuse the same picture of a character** (14 Dec 2026). Expression, stance and gaze direction must change with the words. Wild expressions are welcome when the joke wants them. Use the space smartly: put the character where the text breathes, facing the text. In each post spec, set `"pose": "<expression>"` on any slide where the automatic choice wouldn't fit the line. Check the last 3 days' looks in `automation/art_history.json` before overriding. See `05_Production_Guidelines/Pose_Library_Brief.md`.
- Examples of other notes: "More Ginger and Pablo this week." "Skip Z045." "Hooks are too long." "No more food endings for Coco this week." "Make Monday's Reels about office life."

## Posted and how it did (optional)

| Date | ID | What worked or didn't |
| --- | --- | --- |
| | | |
