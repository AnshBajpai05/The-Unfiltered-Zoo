# Creator feedback for the daily agent

The daily agent and the publisher read this file. Edit it on GitHub (web or app, branch `organized-studio`) whenever you want to steer what happens next. Notes stay in force until you delete them. Keep personal details out.

## Publishing controls

Write either line anywhere in this file, at the start of a line.

- `AUTO-POST: OFF` stops all publishing until you delete the line.
- `HOLD: <ID or date>, …` skips those items, for example `HOLD: Z076, 2026-12-20`. Today's IDs and times are in `automation/days/<date>/publish_plan.json`.

HOLD: 2026-12-14, 2026-12-15, 2026-12-16, 2026-12-17, 2026-12-18, P-20261217-19, P-20261217-20, P-20261217-21, P-20261217-22, P-20261217-23, P-20261217-24

(14 Dec went out through Picsart, see `automation/days/2026-12-14/picsart.json`. 15 to 18 Dec go out through Picsart too. The hold stops the other publisher from posting those days again. The three notices for 19, 20 and 21 Dec are already scheduled for 12:00, so only those IDs are held.)

## Sound notes

- (none yet) Examples: "Less bouncy music." "Lofi is the favourite." "No music on Ginger reels." "Effects too loud."

## Standing notes

- **One picture, one complete joke** (creator, 17 Dec 2026): "Don't make posts that continue a context. Nobody has time to read 3 posts to understand the context." Every post is a single image a stranger gets in about 2 seconds. No stories across slides, and no post that needs another post. A carousel needs the creator's yes first. If a scheduled idea has more than one slide, rewrite it as one frame or swap it.
- **Two characters, one exchange** (from the 17 Dec 2026 study of ten animal and character comic accounts): use `"type": "duo"` (see `automation/SPECS.md`). One character speaks, the friend answers, the post ends on the answer. Aim for 12 words or fewer across both bubbles. Keep the caption to one line.
- **Topic mix from 17 Dec 2026 (replaces the 15 Dec mix):** rotate coding and tech, friendship, sleepless 3 AM thoughts, hustle and grind culture, rizz (pickup lines that fail), work and exams. Three different topics a day, at least one of them tech. Friendship shows in all of them.
- **The pose must act out the line** (creator, 17 Dec 2026). Nobody hugs a pillow in an office chat. Before picking a drawing, say what the character is physically doing while speaking. If no drawing fits, change the scene (`scene_set`, `screen`, props) or queue a new pose in `automation/pose_queue.json`. Never use one that contradicts the conversation.
- **Another humour people love: notices** (creator, 17 Dec 2026). A short official-sounding message from one friend to another, made to be sent. Make one of the three daily posts a notice. See `automation/CRITIC.md` section 2d.
- **Questions get shared even more** (creator, 17 Dec 2026). One warm question that brings one person to mind. Trial from 19 Dec: each day is one joke, one notice and one question ("laugh, send, answer"). Rotate the joke through tech, sleepless, grind, rizz, work and exams. See `automation/CRITIC.md` sections 2e and 2f.
- **Mixed posting times** (creator, 17 Dec 2026: "you can have a mixed schedule, up to you"): vary the times from day to day and match them to the post, such as food at dinner time and sleepless jokes late at night. Keep posts at least two hours apart. Every post still needs the creator's yes first.
- **Send bar and moving logo** (creator, 17 Dec 2026): every share post asks the reader to send it, in the character's voice, and the logo sits somewhere different on each post of the day. See `automation/CRITIC.md` section 2g.
- **Free new poses** (creator, 17 Dec 2026: "bring out your creativity and free solution"). When the art tool is down or nothing fits, add a recipe to `codes/pose_remix.py`: new eyes, clothes and props drawn over a drawing we own, chosen for the joke. Never spend credits. At least 15% of the picture must change or the critic treats it as the old drawing. Look at every new remix before using it.
- **Pictures only.** Reels come later.
- **Raise the joke level** (creator, 17 Dec 2026): "they should be enough to bring a smile on face". The answer must flip the setup in six words or fewer. Pass the smile test in `automation/CRITIC.md` section 2c first. Approved as the new standard: So is a cold, So weak, I need some space. P-20261217-04 to -12 are spares, not the standard.

- **Real jokes, with spice** (creator, 15 Dec 2026). The old 16 Dec set was rejected: "there is no spice in memes, they are not even jokes." Every comedy post needs a punchline with a target (manager-speak, exams, job portals, appraisals, the character's own excuse). Run the joke test in `automation/CRITIC.md` section 2b before scoring. Poke systems and excuses, never a real person or group.
- **Hashtags people relate to** (creator, 15 Dec 2026): five per post, matched to the topic. They asked for about ten; Instagram reportedly caps posts at five, so use the five best. See `04_Content_Strategy/Caption_and_Hashtag_Guide.md`.
- **Use props.** `"quote"` (a speech bubble for a manager, HR or an examiner) and `"sheet"` (exam paper, offer letter, auto-reply, inbox) let the picture carry part of the joke. See `automation/SPECS.md`.

- **Never reuse the same picture of a character** (14 Dec 2026). Expression, stance and gaze direction must change with the words. Wild expressions are welcome when the joke wants them. Use the space smartly: put the character where the text breathes, facing the text. In each post spec, set `"pose": "<expression>"` on any slide where the automatic choice wouldn't fit the line. Check the last 3 days' looks in `automation/art_history.json` before overriding. See `05_Production_Guidelines/Pose_Library_Brief.md`.
- Examples of other notes: "More Ginger and Pablo this week." "Skip Z045." "Hooks are too long." "No more food endings for Coco this week." "Make Monday's Reels about office life."

## Posted and how it did (optional)

| Date | ID | What worked or didn't |
| --- | --- | --- |
| 12 Dec | Welcome poster (1 slide) | 2 likes |
| 13 Dec | P-20261213-11 Group chat (1 slide) | 2 likes |
| 14 Dec | P-20261214-01 Leo in a meeting (2 slides) | 1 like |
| 14 Dec | P-20261214-02 Frankie sends one text (4 slides) | 1 like |
| 15 Dec | Z134 Frankie's lunch (5 slides) | 1 like |
| 15 Dec | Z083 Old code (3 slides) | 3 likes, the best so far |
| 15 Dec | Z127+Z021+Z002+Z004 Which one was your week (5 slides) | 1 like |
| 16 Dec | P-20261216-01 Corporate to English (3 slides) | 2 likes |
| 16 Dec | P-20261216-02 Unit 4 (3 slides) | 1 like |
| 16 Dec | P-20261216-03 Out of office (2 slides) | 2 likes |

Public likes read on 17 Dec 2026, 08:50 IST. No public comments. The account had 3 followers, so treat this as a hint, not proof.
