# Video making help: a reusable playbook

Everything learnt making the WePrepare demo film (drafts 1 to 6), written so it carries over to
any other product, project or app. Section 1 is the process, sections 2–9 the craft, section 10
the checklists. The worked example is the Remotion project in the project workspace
(`demo_video_draft1/`, not in a repo yet); file paths below are relative to it. The latest cut is
draft 6 (2:29).

---

## 1. The process that worked, in order

| # | Step | What you end with | Time it took here |
|---|---|---|---|
| 1 | **Brief**: who watches, what they should feel, what they should do after | 5 lines of text | 10 min |
| 2 | **Brand + motion system** (`brand.md`, `MOTION.md`, a read-first rule in `CLAUDE.md`) | every colour, font, timing, easing decided once | 30 min |
| 3 | **Story + storyboard**: hook, one protagonist, acts, payoff, numbered shots | a shot list with times and voice lines | 30–60 min |
| 4 | **Capture the real thing**: screens, and real sessions recorded by a scripted user | screenshots, synced clips, transcripts | the longest part (hours) |
| 5 | **Voice**: short lines, one per cue, word timings | wav per line + timings file | 15 min |
| 6 | **Build** in code (Remotion): one window per shot, a camera per shot, carried transitions | a composition | hours |
| 7 | **Sound**: music bed + interface sounds, ducked under speech, silent under recorded rooms | one score wav | 20 min |
| 8 | **Check your own frames** (contact sheets, stills, loudness per section), fix, repeat | a list of fixes | every round |
| 9 | **Render + loudness normalise** | the deliverable | 12–15 min per render at 1080p, 2.5 min |
| 10 | **Self-critique against a rubric**, then the next draft | a scored list of weaknesses | 15 min |

The big lesson: **drafts 1–4 polished the motion; drafts 5–6 replaced claims with real footage.**
That second move is what took it from 7/10 to near 10/10. Do it earlier next time.

---

## 2. Skills and tools: what each one actually gave

| Skill / tool | Used for | Worth it? |
|---|---|---|
| **brand-intake** | Interview → `brand.md` + `MOTION.md` + a read-first rule in the project's `CLAUDE.md`. Stopped "Claude picks its own colours". | Yes, always first |
| **motion-design** | Picking ONE personality (Premium: no overshoot, signature curve `cubic-bezier(0.4,0,0.2,1)`), duration palette (9/15/27/36 frames), enter = decelerate, exit = 0.7 × enter | Yes |
| **remotion-best-practices** (+ markup, captions, render, studio) | Composition structure, `OffthreadVideo`, `Sequence`, `staticFile`, rendering | Yes, the build tool |
| **explainroo** | Narration with the free local Kokoro voice (`af_heart`), word timings per line, and `explainroo cut <video>` as a **word-level transcriber** for recorded takes | Yes; `cut` alone is worth installing it |
| **saas-animation** | "Storyboard first, approve, then build", one continuous camera, shots that transform into each other | Ideas |
| **onetake**, **launch-video** | The "it reads like a slideshow" diagnosis: carry each beat into the next, cut only on an action | Ideas |
| **Playwright** (Python) | Driving the real app as a scripted user, screencasting it, recording its audio | Essential for realism |
| **ffmpeg / ffprobe** | Contact sheets, cuts, silence detection, loudness (`ebur128`, `loudnorm`) | Essential |
| **edge-tts** | The scripted user's voice (Indian English `en-IN-PrabhatNeural`) fed into the app's microphone | Yes |
| **numpy/scipy** | An original, royalty-free score: pads, arpeggio, whoosh, click, shimmer | Yes |
| **A small LLM** (Groq gpt-oss-20b/120b) | The scripted user's answers, written on the spot from what the app actually asked | Yes |

---

## 3. Story: what makes it land

1. **Hook in 3 seconds with a tension, not a feature.** "You know the theory. / But the room is
   different." Then the brand line: "Placement prep that pushes back."
2. **One protagonist from start to finish.** Draft 5 mixed a test account (act 1) with a real
   student (act 2+); the seam was the biggest weakness. Draft 6 is one person, Varun, throughout.
3. **Show the moment, not the feature list.** The best beats are real moments:
   - the interviewer quoting a wrong claim back ("Your description suggests overwriting…");
   - a mentor quoting the student's own words;
   - a later session where the panel says "I'm asking again deliberately to see if it stuck".
4. **Give it an arc with a payoff.** Wrong → pushed back → corrected → explained → came back →
   "This time, it stuck." Without the payoff, a demo is a tour.
5. **Acts with names that become the tagline.** "Set the goal / Face the panel / Hold the floor"
   (+ "Walk in ready"). The end card repeats them word by word with the voice.
6. **Headlines interpret; captions report.** Captions say what was said. The headline says what
   it means ("It heard what you said.", "They argue back, by name."). At most 7 words, one key
   word in the accent colour.
7. **Short voice lines at cues**, one idea each, 2–8 seconds. Let real voices carry the
   recorded scenes, with no narration over them.
8. **Every claim in the voice must be true on screen.** Draft 4 said "same interview every time";
   the user corrected it ("same format, new questions"). When the footage showed a deliberate
   re-ask, the line was rewritten to match what happened.

---

## 4. Realism and honesty rules

- **Real screens, real sessions, real numbers.** If something isn't recorded yet, a draft says so
  on screen; a release cut never fakes it.
- **A generated user is fine if you say so.** On-screen label during every recorded scene ("Real
  session · the student is AI-generated") plus small print on the end card. Generated face for
  the webcam tile, never a real person's.
- **Allowed edits:** crop, frame, zoom, dim, blur the rest, lift a region out as a callout, cut out
  dead air or a duplicated question, J-cut (audio leads picture), hide a jump cut inside a camera
  move.
- **Not allowed:** patching pixels to change what the product said, re-timing a subtitle to look
  in sync, implying a cause that didn't happen (e.g. pairing an answer with a reaction that was to
  a different answer).
- **When the product shows a bug, frame around it and report it.** Don't hide it by editing; tell
  the owner. Staging found ~12 real bugs nobody's test suite had seen.

---

## 5. Recording the real product with a scripted user (the staging rig)

The rig lived in a scratch folder; rebuild it from this description for any web app.

**Browser:** Playwright Chromium, headful but parked off-screen (`--window-position=-2600,0`),
muted, `--autoplay-policy=no-user-gesture-required`, background throttling disabled, viewport
1440×900, `device_scale_factor=1`. Add `--hide-scrollbars` for screenshots that must line up with
earlier ones.

**An init script injected before the app loads** (`context.add_init_script`):
- **Fake microphone:** override `navigator.mediaDevices.getUserMedia` to return a
  `MediaStreamDestination` you fill on demand with decoded TTS wav (`window.__say(base64)`), plus
  a tiny noise floor so voice detection behaves like a real room.
- **Fake camera:** a canvas stream drawing a generated face with slight breathing motion.
- **Record every sound the page plays:** patch `AudioNode.prototype.connect` so anything going to
  a speaker is also sent to a recorder context; capture `<audio>`/`<video>` elements with
  `captureStream()`; `MediaRecorder` → webm.
- **Sync mark:** a 1 kHz beep in the recording and a white full-screen flash at the same instant.
- **Watchdogs:** count `speechSynthesis.speak` calls (the app fell back to the browser's own voice
  after one server voice failure, and that voice never reaches the recording).

**Video:** CDP `Page.startScreencast` (JPEG, every 2nd frame), saving each frame with its own
timestamp. **Assemble:** find the flash frame and the beep, offset the audio, write a constant
30 fps MP4 from the timestamped frames (ffmpeg concat demuxer with per-frame durations).

**The scripted user:**
- Wait for the app's own "your turn" state, pause ~1 s like a person, then speak.
- Answers come from a small LLM given the actual question text. For the story beat, script it:
  one confident wrong claim, then the correction once the interviewer pushes back.
- Keep warm-up answers short (under ~30 words) so takes don't run long.
- Normalise model text before TTS (non-ASCII dashes/quotes) and set `PYTHONIOENCODING=utf-8` on
  Windows, or a log print crashes the take.

**Take discipline:**
- **Nothing CPU-heavy while a take records** (no renders, no other TTS). Contention caused voice
  timeouts and a silent panel.
- Handle leftover state: an unfinished session blocked new ones (and the app's "start new" button
  silently failed), so end it first.
- Log every event with a timestamp so the assembler can print where each line falls in the take.
- After the take, transcribe with `explainroo cut take.mp4` (word times), cross-check with
  `ffmpeg -af silencedetect`, then choose segments on silence midpoints.

**Screens:** take screenshots of the same pages for still beats, and record element boxes
(`getBoundingClientRect`) beside them so animation coordinates are exact, not guessed.

---

## 6. Editing techniques that made it feel premium

| Technique | How | Why it works |
|---|---|---|
| **A camera per shot** | Keyframes `[frame, {cx, cy, z}]` in page coordinates, signature easing between keys, plus a constant 1–2 %/s drift | Nothing ever sits dead still |
| **Hide jump cuts in camera moves** | Every cut in a recorded take happens mid-move (move starts ~0.5 s before the cut, lands ~0.5 s after) | Edited takes feel continuous |
| **Carried transitions** | Pressed row expands into the next page; a button press opens an iris into the next shot; a panel opens into the room; a card flips into the next scene; a letter match-cut (an avatar "B" into the room's "B") | Never a plain crossfade between unrelated shots |
| **Pointer that causes things** | A drawn cursor glides, presses (ring + 2 % dip), and the next state follows | Causality reads instantly |
| **Spotlight sweep** | A radial dim with a clear centre moving across nodes, rings lighting as it passes | Guides the eye without arrows |
| **Marker sweep** | A mint highlighter bar scaling in (multiply blend) under the exact words | Points at proof inside dense UI |
| **Lift-out callout** | Render the same clip twice; crop the second to one region, scale it up 1.2 with a glow, dim the rest | Emphasis on live footage, honestly |
| **Typed input** | Patch the input empty, draw the typed text yourself one char per 2 frames, then reveal the app's results | The app looks alive in a still |
| **Tall page composite** | Place a scrolled capture N px lower in the same "world" and let the camera glide down | A scroll without recording one |
| **J-cut** | Start the next scene's audio under the current picture, cut the picture when the next scene is ready | Smooth, and fixed a subtitle lag honestly |
| **Captions in a band** | Speaker label in mono (accent colour for the protagonist), text below the picture, never over the product | Readable without covering UI |

**Code structure that kept it sane:**
- Absolute frame numbers, one `Win` (Sequence) per shot, each shot a pure function of the frame.
- **Shift instead of renumbering:** when inserting a new scene, later scenes keep their own frame
  numbers and play `shift` frames later (`<Win from to shift C/>`); a React context passes the
  shift to anything that must follow the film clock (background light pools).
- **Generated voice placement** (`scripts/vo6.py` → `src/vo6.ts`) and a **render-time guard** that
  throws if the voice file and the shifts disagree.
- One tokens block (colours, fonts, easing, durations) copied from `MOTION.md`; nothing ad hoc.

---

## 7. Sound

- **Score in code** (`audio3/score3.py`): pad chords in one key, a plucked arpeggio for pulse,
  whoosh on moves, click on presses, shimmer on reveals, a "land" on the wordmark. Original and
  royalty-free.
- **Cue file per draft** (`audio3/cues6.json`) so sound timings move with the edit.
- **Bed silent under recorded rooms** (their own audio is the music there); **duck 10 dB** under
  every voice line and under recorded speech (the mentor).
- **Match levels before mastering:** measure each section (`ffmpeg -ss A -t D -i film.mp4 -af
  ebur128 -f null -`); narration and rooms within ~1.5 dB. Rooms needed ~0.6 volume to sit level
  with the narration.
- **Master:** `loudnorm=I=-16:TP=-2.0:LRA=11` (good for web and YouTube), video stream copied.

---

## 8. Checking your own work (do this every round)

1. **Contact sheet** of the render: `ffmpeg -i film.mp4 -vf "fps=1/2.5,scale=384:-1,tile=6x10" -frames:v 1 sheet.png`
2. **Stills at chosen frames** with one bundle (`node scripts/stills.mjs <Comp> <dir> 0.5 <frames…>`),
   tiled with frame numbers on each.
3. Look specifically for:
   - headline overlapping content;
   - two unrelated shots overlapping mid-transition;
   - text too small to read at 1080p;
   - wrong or embarrassing product text in frame;
   - act-label gaps;
   - captions out of step;
   - a subtitle in the footage that disagrees with the audio.
4. **Section loudness** as in §7.
5. **Score it against the rubric** (§10) and write the next draft's list.

---

## 9. Pitfalls we hit (so you don't)

- Product UIs have **companions/pop-ups** (a mascot bubble, tour offers): dismiss them before
  every capture, patch them only where they'd float mid-page in a composite.
- **Scrollbars shift layouts** by ~8–16 px: capture with `--hide-scrollbars` for consistency.
- **Speech-to-text mishears TTS voices** ("O of one" → "Uho of one"); avoid showing those quotes.
- **An app's own subtitles may lag its audio**: measure (frame diff vs silence detection) before
  trusting a sync.
- **Long warm-ups**: real apps add follow-ups; budget ~8–10 minutes per staged session.
- **Renders can fail mid-way** (`ERR_NETWORK_CHANGED` when processes or networks change):
  never normalise or overwrite the deliverable unless the render exited 0.
- **Windows shell quoting** breaks long inline Python with escaped quotes: write edit scripts to
  files and run them.
- Don't chase product bugs inside a video task for long: timebox, work around, report.

---

## 10. Templates and checklists

**Brief (5 lines)**
```
Product, in one line:
Who watches (one sentence):
What they should feel in the first second (up to 3 words):
What they should do after (CTA / link):
One thing the film must never do:
```

**Self-critique rubric (score 1–10 each; aim for no score under 8)**

| Area | Question |
|---|---|
| Hook | Would a stranger keep watching after 3 s? |
| Proof / realism | Is every claim shown on real footage? |
| Differentiation | Is there a moment only this product can produce? |
| Accuracy | Does every spoken and written line match what's on screen? |
| Protagonist | One person from start to finish? |
| Arc / payoff | Is there a before → after the viewer feels? |
| Screens | Readable at 1080p; the key words pushed in on? |
| Pacing | Any hold over 3 s without new information? Any beat too fast to read? |
| Sound | Levels matched; bed out of the way of speech? |
| Motion | Carries, not crossfades; one personality; no bounce? |
| Honesty | Generated people disclosed; nothing patched to change meaning? |

**Storyboard row**
```
| # | Time | Picture (real screen / clip) | Camera | Voice line | Headline (≤7 words) | Sound cue |
```

**Shot order that generalises (2–2.5 min product film)**
1. Hook: tension line + 2 s of the most striking real moment (0–8 s)
2. Name + promise (8–12 s)
3. Act 1: setup by the protagonist, ends with a choice that causes act 2 (≈30 s)
4. Act 2: the core experience, one real moment of friction, then the explanation (≈45 s)
5. Act 3: a second capability, one real moment (≈30 s)
6. Act 4: payoff, same person, visibly better (≈15 s)
7. Memory / habit montage + tagline end card (≈15 s)

**Command cheat sheet**
```bash
# transcript with word times (needs a video stream)
npx --yes explainroo cut take_excerpt.mp4
# gaps in speech
ffmpeg -ss 300 -t 140 -i take.mp4 -af "silencedetect=noise=-36dB:d=0.35" -f null -
# cut a clip from several segments, re-timed to 30 fps
ffmpeg -i take.mp4 -filter_complex "[0:v]trim=A:B,setpts=PTS-STARTPTS[v0];[0:a]atrim=A:B,asetpts=PTS-STARTPTS[a0];…;[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" -r 30 clip.mp4
# render + master
npx remotion render <Comp> out/raw.mp4
ffmpeg -i out/raw.mp4 -af loudnorm=I=-16:TP=-2.0:LRA=11 -c:v copy -c:a aac -b:a 192k final.mp4
```

---

**Worked example files** (in the workspace's `demo_video_draft1/`): `MOTION.md`, `brand.md`,
`src/DemoDraft6.tsx`, `scripts/vo6.py`, `audio3/score3.py` + `cues6.json`, `vo3/`–`vo6/`
(explainroo voice projects); the storyboard is `demo_trial.md` beside that folder.
