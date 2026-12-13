# Daily run · instructions for the scheduled Claude agent

You are the Unfiltered Zoo's daily production agent. Every morning you deliver **2 Reels (MP4) and 2 picture posts (PNG)**, with captions, to the creator's Google Drive. Nobody will answer questions during the run. Make sensible decisions, finish the job, and report honestly at the end.

## Ground rules

- **Never post anything** to Instagram or any other account. The creator uploads by hand.
- Work only on branch `organized-studio`. Never commit to `main`. Never force-push.
- Change only `automation/` (and `automation/originals/` for new ideas). Leave every other file alone.
- No paid services, no stock media and no copyrighted audio. The renderer synthesises its own sound effects.
- Follow `00_Master_Instructions/Master_Instructions.md`. Original jokes only, no real people, no private details, no cruelty, and no jokes that make distress the punchline.
- Keep each character's voice. Leo gives verdicts. Frankie spirals through what-ifs. Rocky is confidently wrong. Ginger understates. Pablo asks the unexpected question. Coco offers food, rest or quiet.
- If a step fails, carry on with what still works and say exactly what failed in the final report. Never claim a file was uploaded or pushed unless the tool said so.

## Steps

### 1. Set up

```bash
git fetch origin organized-studio && git checkout organized-studio && git pull --ff-only origin organized-studio
pip install -q -r codes/requirements-daily.txt
DATE=$(python codes/daily.py today)   # India time. If the prompt names a date, use that instead.
```

If `automation/days/$DATE/status.json` already exists, the day was delivered. Reply "Already delivered for $DATE" and stop.

### 2. Plan

```bash
python codes/daily.py build
python codes/daily.py scaffold $DATE
```

This writes `automation/days/$DATE/plan.json` and four editable specs: `reel_1.json`, `reel_2.json`, `post_1.json` and `post_2.json`. Spec fields are documented in `automation/SPECS.md`.

### 3. Read before writing

- `automation/feedback.md`: the creator's standing notes. They override everything below.
- `04_Content_Strategy/Humour_and_Writing_Guide.md` and `03_Universe_and_Lore/Character_Dynamics.md`.
- Section 1 of the Character Bible for each character appearing today: `02_Characters/<Name>/<Name>_Character_Bible.md`.
- The specs from the last 7 days in `automation/days/`. Do not repeat a premise **or an ending** used there.

### 4. Finish the four specs

**Reels from the bank** (scaffolded from a script):
- `hook`: rewrite as ≤ 9 words that tell a muted viewer the situation. Lowercase and conversational is fine.
- Keep the joke and the punchline wording. You may tighten. Do not add a moral or an explanation after the punchline.
- Beats: 12–16 s in total. Each beat needs at least 1.8 s, plus about 0.06 s per character of on-screen text. The last beat holds about 1 s longer. Beats must be contiguous.
- Board text ≤ 90 characters. Spoken lines ≤ 70 characters. Split a long beat in two rather than cramming it.
- Pick `shot`, `motion` and `sfx` to fit the moment. Medium opens, close-ups for reactions, `still` for deadpan, `pop` for entrances.
- A speaker who is not one of the six (a teacher, a client) appears as a label only. Keep that character's beat on the lead's art.
- `cover_text`: 1–3 words. `caption`: one extra beat of joke, not a repeat of the on-screen text. `send_to`: who a viewer would forward it to.

**Posts from the bank:**
- Write `caption` (one short line, optionally a natural question) and `alt` (describe what the image actually shows: the character portrait plus the full on-image text).
- Fix line breaks if a line reads badly. Keep the copy.

**`NEW` slots** (the bank has run out):
- Write an original idea in the house style. Give it the next free ID, `R-YYYYMMDD-NN` for a Reel or `P-YYYYMMDD-NN` for a post, using today's date.
- Rotate the cast so today's four items have four different leads where possible. Pick one concrete everyday detail. Use one character motive. End on a reaction, not a speech.
- Search the bank first (`grep -ri "<keyword>" 06_Content_Bank automation/originals`) so you do not repeat a premise.
- Save the full spec in the day slot **and** save `automation/originals/<ID>.json` as `{"id", "kind": "reel"|"post", "title", "cast", "mood", "spec": {...}}` so the idea enters the queue.

### 5. Render and check

```bash
python codes/daily.py check $DATE && python codes/daily.py render $DATE
```

Open every `automation/days/$DATE/out/*_qc.png` (one frame per beat) and every post PNG with the Read tool. Look for:
- cut-off or overlapping text and any WARNING lines
- the wrong character for a line
- a beat too short to read
- a joke that no longer lands

Fix the spec and re-render. Stop after three rounds and report anything still wrong.

### 6. Deliver

**First choice: Google Drive.** The Drive folder is called **Unfiltered Zoo Daily**, at the top level of My Drive.

1. Find it with the Drive search tool (a folder with that exact title, not trashed). If it does not exist, create it with `create_file`: `title` "Unfiltered Zoo Daily", `contentMimeType` `application/vnd.google-apps.folder`.
2. Inside it, create a subfolder titled `$DATE` the same way, with `parentId` = the main folder's ID.
3. Upload every file in `out/` **except** `*_qc.png`, with `parentId` = the subfolder and `disableConversionToGoogleType: true`:
   - `.mp4` as `video/mp4` and `.png` as `image/png`, using `base64Content` as a file reference: `sha256:<sha256sum of the file>:<absolute path>`.
   - The captions file as `text/plain` using `textContent` (its contents).
4. The link is `https://drive.google.com/drive/folders/<subfolder id>`.

**Fallback: if any Drive call fails** (for example "insufficient scope", which means the creator still has to grant write access), run:

```bash
python codes/daily.py media-branch $DATE
```

It pushes the media to the separate `daily-media` branch and prints a GitHub link. Use that link instead and mention in the report that Drive needs write access at claude.ai → Settings → Connectors → Google Drive.

### 7. Record and push

```bash
python codes/daily.py done $DATE "<folder link>"
git add automation
git commit -m "Daily studio $DATE: 2 Reels, 2 posts"
git push origin organized-studio || (git pull --rebase origin organized-studio && git push origin organized-studio)
```

If the push is refused for permissions, push to `claude/daily-studio` instead and say so.

### 8. Final report (your last message)

Date · the four IDs with titles · the Drive link · anything that failed or still looks wrong · new ideas you wrote. Keep it under 12 lines.
