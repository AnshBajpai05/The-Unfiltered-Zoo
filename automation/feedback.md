# Creator feedback for the daily agent

The daily agent and the publisher read this file. Edit it on GitHub (web or app, branch `organized-studio`) whenever you want to steer what happens next. Notes stay in force until you delete them. Keep personal details out.

## Publishing controls

Write either line anywhere in this file, at the start of a line.

- `AUTO-POST: OFF` stops all publishing until you delete the line.
- `HOLD: <ID or date>, …` skips those items, for example `HOLD: Z076, 2026-12-20`. Today's IDs and times are in `automation/days/<date>/publish_plan.json`.

HOLD: 2026-12-14, 2026-12-15, 2026-12-16

(14 Dec went out through Picsart, see `automation/days/2026-12-14/picsart.json`. 15 and 16 Dec go out through Picsart too. The hold stops the other publisher from posting those days again.)

## Sound notes

- (none yet) Examples: "Less bouncy music." "Lofi is the favourite." "No music on Ginger reels." "Effects too loud."

## Standing notes

- **Real jokes, with spice** (creator, 15 Dec 2026). The old 16 Dec set was rejected: "there is no spice in memes, they are not even jokes." Every comedy post needs a punchline with a target (manager-speak, exams, job portals, appraisals, the character's own excuse). Run the joke test in `automation/CRITIC.md` section 2b before scoring. Poke systems and excuses, never a real person or group.
- **Topic mix from 17 Dec 2026:** at least 2 of the 3 daily posts are about **work or exams/college** (meetings, managers, appraisals, leave, salary, job hunting, deadlines, syllabus, attendance, vivas, results). The third can be any everyday thing most people live through: money, sleep, family, food, phones, weekends. Use what the calendar gives you (self-reviews and leave in December, results, appraisal season). Sentimental posts: two a week at most.
- **Hashtags people relate to** (creator, 15 Dec 2026): five per post, matched to the topic. They asked for about ten; Instagram reportedly caps posts at five, so use the five best. See `04_Content_Strategy/Caption_and_Hashtag_Guide.md`.
- **Use props.** `"quote"` (a speech bubble for a manager, HR or an examiner) and `"sheet"` (exam paper, offer letter, auto-reply, inbox) let the picture carry part of the joke. See `automation/SPECS.md`.

- **Never reuse the same picture of a character** (14 Dec 2026). Expression, stance and gaze direction must change with the words. Wild expressions are welcome when the joke wants them. Use the space smartly: put the character where the text breathes, facing the text. In each post spec, set `"pose": "<expression>"` on any slide where the automatic choice wouldn't fit the line. Check the last 3 days' looks in `automation/art_history.json` before overriding. See `05_Production_Guidelines/Pose_Library_Brief.md`.
- Examples of other notes: "More Ginger and Pablo this week." "Skip Z045." "Hooks are too long." "No more food endings for Coco this week." "Make Monday's Reels about office life."

## Posted and how it did (optional)

| Date | ID | What worked or didn't |
| --- | --- | --- |
| | | |
