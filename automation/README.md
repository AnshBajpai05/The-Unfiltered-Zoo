# Daily studio

Every day at **5:00 AM India time** a cloud Claude agent makes the day's posts: **currently 3 picture posts a day, in shapes that keep changing (solo, or 2–5 image clusters), and no Reels** while the Reel model is rebuilt (creator decision, 14 Dec 2026; see [plan.json](plan.json)). It works a day ahead when it can. **Nothing is posted until you say yes:** open a Claude chat, look at the day's posts, approve them, and Claude publishes or schedules them through Picsart (since 14 Dec 2026). The older token-based publisher in [INSTAGRAM_SETUP.md](INSTAGRAM_SETUP.md) was never switched on.

## What arrives each morning

A folder named after the date, for example `2026-12-14`:

| File | What it is |
| --- | --- |
| `…_reel_1_<ID>.mp4`, `…_reel_2_<ID>.mp4` | 1080 × 1920 Reels, 10–20 s, captions burned in, original music and sound effects |
| `…_reel_N_<ID>_cover.jpg` | Cover image for the Reel |
| `…_post_N_<ID>_01.jpg` (`_02`, … for carousels) | 1080 × 1350 posts. Shapes shuffle: a solo image, a 2-slide pair or a 5-slide cluster. |
| `…_captions.txt` | Caption, hashtags, alt text and the send target for all four |

**Where:** the public media host https://github.com/AnshBajpai05/unfiltered-zoo-media (one folder per date, served at https://anshbajpai05.github.io/unfiltered-zoo-media/ so Instagram can fetch it). If that host fails, files fall back to the private [`daily-media` branch](https://github.com/AnshBajpai05/The-Unfiltered-Zoo/tree/daily-media) and that day is not auto-posted. Each day's entry in [log.md](log.md) links the right place. Each post's Instagram link is recorded in `days/<date>/publish_plan.json`.

Sound: each Reel gets original background music generated in code, in one of six moods (playful, sneaky, bouncy, dreamy, lofi, tender) or silence for deadpan, plus sound effects. Samples to listen to are in `automation/sound_samples/` on the creator's PC. Put sound feedback under *Sound notes* in [feedback.md](feedback.md).

## How it decides what to make

- [`schedule.json`](schedule.json) plans every day from 14 Dec 2026 to 31 Jan 2027 from the whole idea bank: 150 bank scenes, sibling memes, Me & Twin, Small victories, Caught in the act and the trend remixes. Four different lead characters a day where possible. Time-sensitive pieces are pinned: Zoo Rewind on 30 Dec, Resolutions day 3 on 3 Jan.
- The bank's Reel scripts last until **11 Jan 2027**. After that, Claude writes two brand-new Reels a day. From 1 Feb it writes the posts too. New ideas are saved in [`originals/`](originals/) so they are never repeated.
- Each day's working files (the specs) are committed to [`days/`](days/), so you can see exactly what was made.

## Steering it without prompting

Edit [`feedback.md`](feedback.md) on GitHub, on branch `organized-studio`. The phone app works. The agent reads it before every run. Examples: "More Ginger this week", "Skip Z045", "Hooks too long".

## Controls

- **Stop posting:** add a line `AUTO-POST: OFF` to [feedback.md](feedback.md). **Skip one item:** `HOLD: <ID>`.
- **Change posting times:** `slot_times` in [instagram.json](instagram.json) *and* the publisher's schedule at claude.ai/code/routines.

- **Pause, resume or change the time:** claude.ai/code/routines → *Unfiltered Zoo daily studio*.
- **See what a run did:** the same page lists each run with its full log.
- **Re-plan from a date:** `python codes/daily.py build && python codes/daily.py schedule 2027-01-01`, then commit.
- **Make one day by hand:** `python codes/daily.py scaffold DATE`, edit the JSON, `python codes/daily.py render DATE`. Files land in `days/DATE/out/`.

## Honest limits

- The art is the approved character art, framed and animated (zoom, pop, shake, night mode). Characters don't change pose or lip-sync, and there are no voices. These are text-led Reels, which read well on mute. Custom poses still need new artwork, for example from ChatGPT, dropped into a spec by hand.
- Each run uses your Claude plan's usage: one production run (about 2 minutes) and four short publisher runs a day.
- Instagram's own music library can't be attached through the API, hence the generated music.
- If a run fails, nothing is posted and the next run tries again. The run log at claude.ai/code/routines says why.

## Files

[DAILY_RUN.md](DAILY_RUN.md) is the agent's instructions. [SPECS.md](SPECS.md) is the JSON format. [trend_remixes.json](trend_remixes.json) holds render-ready versions of the trend remixes. The code is [codes/daily.py](../codes/daily.py) (plan, scaffold, render, deliver) and [codes/zoo_render.py](../codes/zoo_render.py) (drawing and video). Fonts are Baloo 2 and Patrick Hand under the SIL Open Font License, in [codes/fonts/](../codes/fonts/).
