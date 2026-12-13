# Daily studio

Every day at **6:00 AM India time** a cloud Claude agent makes **2 Reels and 2 picture posts** and leaves them ready to upload. Nobody has to ask. You review and post. Nothing is ever posted automatically.

## What arrives each morning

A folder named after the date, for example `2026-12-14`:

| File | What it is |
| --- | --- |
| `…_reel_1_<ID>.mp4`, `…_reel_2_<ID>.mp4` | 1080 × 1920 Reels, 12–16 s, captions burned in, original sound effects |
| `…_reel_N_<ID>_cover.png` | Cover image for the Reel. Upload it as the cover. |
| `…_post_N_<ID>_01.png` (`_02`, … for carousels) | 1080 × 1350 posts. Upload the numbered PNGs in order. |
| `…_captions.txt` | Caption, hashtags, alt text and the send target for all four |

**Where:** the [`daily-media` branch](https://github.com/AnshBajpai05/The-Unfiltered-Zoo/tree/daily-media) on GitHub, one folder per date. Each day's entry in [log.md](log.md) links it. On a phone, open the file in the GitHub app or a signed-in browser and use **Download** (the ⋯ menu), then upload from your gallery.

Suggested order: Reel 1 around lunch, Post 1 in the afternoon, Reel 2 in the evening, Post 2 late evening. Adjust once Insights show when your followers are online.

## How it decides what to make

- [`schedule.json`](schedule.json) plans every day from 14 Dec 2026 to 24 Feb 2027 from the whole idea bank: 150 bank scenes, sibling memes, Me & Twin, Small victories, Caught in the act and the trend remixes. Four different lead characters a day where possible. Time-sensitive pieces are pinned: Zoo Rewind on 30 Dec, Resolutions day 3 on 3 Jan.
- The bank's Reel scripts last until **11 Jan 2027**. After that, Claude writes two brand-new Reels a day. From 25 Feb it writes the posts too. New ideas are saved in [`originals/`](originals/) so they are never repeated.
- Each day's working files (the specs) are committed to [`days/`](days/), so you can see exactly what was made.

## Steering it without prompting

Edit [`feedback.md`](feedback.md) on GitHub, on branch `organized-studio`. The phone app works. The agent reads it before every run. Examples: "More Ginger this week", "Skip Z045", "Hooks too long".

## Controls

- **Pause, resume or change the time:** claude.ai/code/routines → *Unfiltered Zoo daily studio*.
- **See what a run did:** the same page lists each run with its full log.
- **Re-plan from a date:** `python codes/daily.py build && python codes/daily.py schedule 2027-01-01`, then commit.
- **Make one day by hand:** `python codes/daily.py scaffold DATE`, edit the JSON, `python codes/daily.py render DATE`. Files land in `days/DATE/out/`.

## Honest limits

- The art is the approved character art, framed and animated (zoom, pop, shake, night mode). Characters don't change pose or lip-sync, and there are no voices. These are text-led Reels, which read well on mute. Custom poses still need new artwork, for example from ChatGPT, dropped into a spec by hand.
- Each run uses your Claude plan's usage.
- If a run fails, nothing is posted and the next morning tries again. The run log says why.

## Files

[DAILY_RUN.md](DAILY_RUN.md) is the agent's instructions. [SPECS.md](SPECS.md) is the JSON format. [trend_remixes.json](trend_remixes.json) holds render-ready versions of the trend remixes. The code is [codes/daily.py](../codes/daily.py) (plan, scaffold, render, deliver) and [codes/zoo_render.py](../codes/zoo_render.py) (drawing and video). Fonts are Baloo 2 and Patrick Hand under the SIL Open Font License, in [codes/fonts/](../codes/fonts/).
