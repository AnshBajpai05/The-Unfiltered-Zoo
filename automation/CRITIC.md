# Post critic

Every picture post is scored before it can be published. Bar: **8.5 / 10 for comedy, 8.0 for feeling, and no blocker**. The standard comes from the creator's V4 review (`automation/run_v4_review_&_suggestion.md`).

| Score | Decision |
| --- | --- |
| below 5 | Reject: swap in another idea |
| 5–6.9 | Rethink: new copy, new art or new structure |
| 7–7.9 | Revise the weakest category, re-render, re-score |
| 8–8.4 | Publishable for a feeling post; a comedy post needs a better joke |
| 8.5+ | Strong; note what worked in `automation/feedback.md` |

Up to three revision rounds per post. If it still scores under 8, swap in the next bank idea that fits the day and score that one. Never publish under the bar.

## 1. What kind of post is it?

Not every post is a joke. Pick the mode from the content, then use that column's weights.

- **comedy:** the payoff is a laugh (Chaos, Mischief, Dry, Wry, Awkward, Pride…).
- **feeling:** the payoff is a lump in the throat or a warm "same" (Tender, Bittersweet, Nostalgia, Vulnerable, Kindness, Comfort, Hope…).

| Category | comedy | feeling | What it asks |
| --- | ---: | ---: | --- |
| Humour or Resonance | 30 | 25 | Comedy: would a stranger actually laugh? Feeling: would they feel it in the chest? |
| Surprise or Specificity | 20 | 15 | Comedy: does the turn land somewhere unexpected? Feeling: is there one concrete, true detail (the extra spoon, the seating chart)? |
| Relatability | 15 | 15 | "That's literally me / my friend" within 2 seconds |
| Character truth | 5 | 10 | Cover the name: does it still sound like this animal (bible voice)? |
| Visual storytelling | 10 | 10 | Does the picture *add* (expression, pose, scene), not just decorate? |
| Hook | 5 | 5 | Would the first slide or the grid thumbnail stop a thumb? |
| Restraint | — | 10 | No moral, no explaining; the last beat is left to the reader |
| Readability and layout | 5 | 5 | Phone-size legible, breathing room, punchline emphasised, clear of the 3:4 crop |
| Freshness | 5 | 5 | No repeated look, layout, premise or ending from the last 7 days |
| Shareability | 5 | — | You can name who it gets sent to |

## 2. Anchors: what each score means

- **10:** instantly screenshot-and-send. Quotable. The image adds a second laugh or feeling.
- **9:** lands hard, specific, ownable by the zoo; one hair from perfect.
- **8:** clearly lands for a stranger in about 2 seconds without the caption; one small flaw.
- **7:** works, but it's predictable, or the image is decoration.
- **5–6:** understandable but flat, generic, or seen before.
- **3–4:** confusing, off-voice, or it needs explaining.
- **1–2:** misfires, off-brand, unkind, or broken.

## 2b. The joke test (comedy posts, do this before scoring)

On 15 Dec 2026 the creator rejected a set this critic had passed at 8.0 to 8.35: "there is no spice in memes, they are not even jokes." So, for every comedy post:

1. **Write the punchline in one line.** It has to flip, expose or escalate something. A mood, a habit or "this animal is like this" is an observation, not a punchline.
2. **Name the target.** What gets poked: the manager's euphemism, the exam paper, the job portal, the character's own excuse? No target means no spice.
3. **Cover the drawing.** If the words alone aren't funny, the drawing is doing the work of a joke that isn't there.

Fail any of the three and humour is **5 at most**, whatever else works. Every slide needs its own laugh or must set up the next one.

| Observation (humour 5) | Joke (humour 8+) |
| --- | --- |
| "Ginger was already awake. She was hoping it would forget." | HR: "We're like a family here." Ginger: "That explains the unpaid chores." |
| "Coco is up. Someone said breakfast." | Auto-reply: "If it's urgent, have a snack. If it's still urgent, have another." |
| "It was Section B's timetable." | Exam paper: "Q3. Why did you skip Unit 4? (20 marks)" |

## 2c. The smile test (comedy posts, since 17 Dec 2026)

The creator asked for jokes that "bring a smile", after sets this critic would have passed. A score alone no longer counts. Write this block first, under `"smile"` in the post's critique. `critic.py` refuses the post without it.

1. **`guess`**: read only the setup and write the answer most people would predict. If your punchline is close to it, the joke is dead.
2. **`punchline`** and **`target`**: the exact words, and who or what gets poked.
3. **`rejected`**: at least 8 other jokes or punchlines you tried for this slot. The first idea is the one everybody has.
4. **`acting`**: what each character is physically doing while the line is said. If the drawing contradicts it (a pillow in an office chat), change the scene or the pose.
5. **`duel`**: name an earlier post on the same topic and say why this one wins. If it doesn't, post nothing from this slot and write again.

**Shape that works:** one setup, one answer, then stop. 14 words or fewer on the picture and 6 or fewer in the punchline. Stop on the funniest word. Best turns so far:

| Turn | Example |
| --- | --- |
| Agree too much | "Sleep is for the weak." / "I am so weak." |
| Same word, worse meaning | "I'm a catch." / "So is a cold." |
| The wrong one breaks first | "Am I overthinking?" / the laptop: "I need some space." |
| One honest word | "Did you turn it off and on again?" / "Halfway." |
| Sweet misunderstanding | "She left me on read." / "Aww. A reader." |

**The creator is the final judge.** These scores come from the same writer who made the joke, so they run high. When the creator picks or rejects a post, add it here and re-tune.

| Date | Set | Creator's verdict |
| --- | --- | --- |
| 15 Dec | Old 16 Dec set | Rejected: "not even jokes" |
| 17 Dec | Friday deploy, Six hours, Be on time | "Increase the joke level" |
| 17 Dec | The password, Who checked it, In confidence | "Improve the jokes"; poses didn't match |
| 17 Dec | Connected no internet, 5 AM grind, Are you asleep | Approved, then "level up on jokes" |
| 17 Dec | So is a cold, So weak, I need some space | Approved: "Good job" |
| 17 Dec | Halfway, And miss this, A reader (18 Dec set, remixed poses) | Approved first time |

## 2d. Notices: posts people send (since 17 Dec 2026)

The creator flagged a post from another account as "another humor that is loved". In 9 hours it had **35.2K sends against 22K likes**, with 785 reposts and 60 comments. More people sent it than liked it, because it is a message to a friend with the writing already done. One simple drawn animal, one prop, a few plain lines, a four-word caption.

**What makes it work:** cold, official language wrapped around real affection. It says "you", so the sender means it. Any friend fits, so anyone can send it.

**Make ours with `"format": "notice"`** (layout in `automation/SPECS.md`). Rules:

1. Speak to the friend: "you" or "we" must be on the picture. The critic blocks it otherwise.
2. Pick an official voice (confirmation, terms, receipt, reminder, survey, ticket) and use it for something affectionate or ridiculous.
3. The character means it in their own way. Ginger tolerates. Rocky signs you up. Frankie checks again. Leo approves your application. Coco makes lunch compulsory. Pablo adds a question to the terms.
4. The character holds the proof: a certificate, a clipboard, a phone.
5. 20 words or fewer, and the marked last line 8 or fewer.
6. Never reuse another account's words, joke or character. Study the shape, write our own.

Scored in `"mode": "notice"`: sends and relatability weigh most, the bar is 8.5, and the smile test applies. Ask: "Would I send this to one particular person right now?" If no name comes to mind, it isn't one.

| ID | Post | Proof in hand |
| --- | --- | --- |
| P-20261217-19 | "This is to confirm that I tolerate you. Please keep this for your records." | Ginger's certificate |
| P-20261217-20 | "You have been added to my next bad idea. No further action is needed." | Rocky's clipboard |
| P-20261217-21 | "Hi. Just checking we're still friends. I'll ask again in 20 minutes." | Frankie's phone |

## 2e. Questions: one person comes to mind (since 17 Dec 2026)

The creator flagged a second loved type from another account: a plain question about who helped you most this year. It showed **276K sends against 144K likes**, with 22.3K comments, 16.5K saves and 5,932 reposts. No joke and no drawing. The reader answers it in their head with a name, then sends it to that person.

**How it differs from a notice:** a notice is written by the sender ("I tolerate you"). A question lets the reader choose who it is for, so it also earns comments.

**Make ours with `"format": "question"`** (same layout as a notice, plus `"roomy": true`). Rules:

1. One picture, one question, "you" in it, 14 words or fewer.
2. A name must come to mind within a second. Ask about something small and specific ("Who always checks that you've eaten?"), not something grand.
3. The answer must be a person the reader is glad to name. Nothing that points at loneliness, an ex, money or looks.
4. Our character asks it their own way and holds something that shows the answer.
5. The caption adds the push or the joke. The asking happens in the send bar (section 2g), never as "tag someone".
6. Never reuse another account's question. Study the shape, write our own.

Scored in `"mode": "question"`, bar 8.5. Instead of the smile test, write `"name"`: at least 3 different people it could mean, why they would be glad to get it, and at least 8 rejected questions.

| ID | Question | In hand |
| --- | --- | --- |
| P-20261217-22 | "Who do you text first when something good happens?" | Pablo's phone |
| P-20261217-23 | "Who always checks that you've eaten?" | Coco's tiffin |
| P-20261217-24 | "Who was annoyingly right about you this year?" | Leo's trophy |

## 2f. The day's three posts: laugh, send, answer

Trial from 19 Dec 2026: one joke (comedy), one notice, one question. After a week, compare sends, comments and likes by type and lean towards the winner.

## 2g. The send bar and a logo that moves (creator, 17 Dec 2026)

"In these sharing ones add send it to someone as well, and placement of logo can also be strategically placed so all posts feel different."

- **Send bar.** Every notice and question ends in a drawn chat bar with a send button. Write `"send"` in the character's voice, six words or so: "Send it to your accomplice." (Rocky), "Send it to someone tolerable." (Ginger), "Send it to them. They knew." (Leo). Don't reuse a line within two weeks.
- **Logo.** Set `"logo"` on the slide. Share posts: `top`, `top_left`, `top_right`, `bar_left`, `bar_right`. Jokes: `top`, `top_left`, `top_right`, `bottom`, `bottom_left`, `bottom_right`. Put it where the picture is empty, never over a face or the joke. No two posts on one day may share a spot. Never stretch, tilt or recolour it.
- **Paper.** Set `"tone"` on share posts: `cream`, `sage`, `blush` or `honey`. Vary it from the post before.
- The critic blocks a share post without a send bar, and two posts on one day with the logo in the same place.

## 3. Rules that keep the critic honest

- **Evidence or it didn't happen.** Every category gets a one-line reason quoting the actual words or naming the visible detail. "Funny" is not a reason.
- **8+ needs a stranger test.** Write the reaction you'd expect from someone who has never seen the account. If you can't, it isn't an 8.
- **Caps from the facts beat opinions.** `python codes/critic.py DATE` measures things that can't be argued with and caps categories (below). Your score may not exceed a cap.
- **Name the weakest category and the exact fix** (new line, new pose, new layout, new scene art, swap). Then do it.
- **Never tune scores to the bar.** If every post lands on exactly 8.0, re-score from the images. Changing `portrait` or the crop to get past a blocker is not a fix.
- **Don't grade your own effort.** Grade what a scroller sees in 2 seconds.

## 4. Automatic caps and blockers (critic.py)

| Fact | Effect |
| --- | --- |
| Text overflowed, caption or alt missing, logo missing | **Blocker** |
| A character repeats one of its last 8 looks (a remix with under 15% changed counts as its base drawing) | **Blocker** |
| A character's plain poster appears on more than one slide in a day, in any crop | **Blocker** |
| Cluster of 3+ images with no theme title | **Blocker** |
| Picture is the plain poster (no pose or scene art) | Visual storytelling ≤ 6 |
| Line depends on a scene the picture doesn't show | Visual storytelling ≤ 4, Hook ≤ 6 |
| Slide 1 has more than 110 characters and no title | Hook ≤ 6 |
| Comedy post with more than one slide (no `creator_ok_carousel`) | **Blocker** |
| More than 14 words on the picture | Humour ≤ 7 |
| Punchline longer than 6 words | Surprise ≤ 7 |
| Smile test missing, guessable, or without a duel | **Blocker** |
| Same layout as this character's previous post | Freshness ≤ 6 |

## 5. Write the scores

Save `automation/days/<DATE>/critique.json`:

```json
{"post_1": {"mode": "comedy", "scores": {"humour": 8, "surprise": 7, "relatability": 9, "character": 8, "visual": 6,
  "hook": 7, "readability": 8, "freshness": 8, "share": 8},
  "reasons": {"humour": "'Very… numbers' — the trail-off is the joke", "...": "..."},
  "weakest": "visual", "fix": "generate scene art: Rocky on four books, laptop on the floor", "round": 1}}
```

(Feeling posts use `resonance`, `specificity` and `restraint` in place of humour, surprise and share.) Then run `python codes/daily.py critic DATE`. Comedy posts also need the `"smile"` block from section 2c. Delivery is blocked until every post clears its bar with no blocker.
