# The Unfiltered Zoo · ChatGPT and Claude

**Shared branch** `AnshBajpai05/The-Unfiltered-Zoo@main`  
**Creator** Ansh · **Language** English · **Budget** No additional paid services

Start each session by reading the latest version of this file on the shared branch. Check the work log and the creator’s latest request. End by recording what changed and who goes next. GitHub is the handoff channel. A commit does not wake either assistant. Each picks up the handoff when the creator starts a session.

## Who owns what

| Owner | Work | Ready for review means |
| --- | --- | --- |
| ChatGPT | Single pictures, carousels, Me & Twin scenes, reaction memes and requested still assets for Reels | Exact on-image copy, pose, layout, caption, alt text and available 1080 × 1350 PNGs in slide order. Mark missing art clearly. |
| Claude | Reels from concept through edit, including Reel-specific tooling when requested | Timed script, shot list, performance and audio cues, subtitles, cover direction, caption and a tested 1080 × 1920 MP4 when rendering is available. Label a script or animatic accurately. |
| Creator | Direction, final approvals and publication | Confirm the exact revision and upload manually to the personal Instagram account. Record the link or confirmation after posting. |

**Daily studio (creator decisions, 13–14 Dec 2026).** Until 23 Dec, and until the new Reel model is approved, output is **3 picture posts a day, no Reels**, in shifting cluster sizes ([automation/plan.json](automation/plan.json)), **published to Instagram automatically** at 12:15, 17:15 and 21:15 IST once the Instagram login is connected. **Variety rule:** never reuse the same picture of a character. **ChatGPT's current task:** generate the pose library in [05_Production_Guidelines/Pose_Library_Brief.md](05_Production_Guidelines/Pose_Library_Brief.md), 12 poses per character in `02_Characters/<Name>/poses/`. The renderer picks them up automatically. (Earlier plan, kept for history:) Output target was 2 Reels and 2 picture posts every day, published to Instagram automatically at four times a day. This replaces manual upload. The creator can veto items in `automation/feedback.md`. Post shapes shuffle between solo, 2-slide and 5-slide carousels, and Claude chooses the music. A scheduled cloud Claude agent produces all four at 6:00 AM India time from the approved character art. ChatGPT cannot be triggered automatically and its scheduled tasks cannot use the reference images, so the daily posts are rendered by Claude. ChatGPT's picture ownership above now covers custom new artwork on request: new poses or scenes the poster art can't show. See [automation/README.md](automation/README.md). The daily agent records each delivery in [automation/log.md](automation/log.md) and reads [automation/feedback.md](automation/feedback.md) before writing. When working by hand, check `automation/schedule.json` so you don't make something already planned.

If a Reel needs stills, Claude sends ChatGPT the cast, framing, expressions, continuity details, transparent background needs and shot IDs. ChatGPT returns the file paths and revision. Claude checks them against the cut. For a post adapted into a Reel, keep the original post intact and give the Reel its own linked ID and a new payoff.

## Writers’ room

Before a batch, read the last seven work-log entries and any creator feedback. Look for repeated **endings** as well as topics. A manager ping and an exam result can both be the same false-alarm joke. Give one a different consequence. Keep the creator’s own words separate from invented dialogue.

### Start with the evidence

Write down what each character wants to hide and the visible thing that gives it away. Use an anonymous detail from the creator when supplied. Never pass off a fictional premise as a follower submission. Ask who would send this to whom. For a tender post, let the reader have the last thought.

Try three different ways into the scene. Use Studio’s **Copy 3-take prompt** for the JSON format. A uses a private thought, B uses a visual reveal, C gives the other person the last word. Change the action, not just the wording. Send the creator the strongest option and one sentence on what makes it land. When comparing in Studio, return all three in the requested JSON.

### How to give a useful second opinion

| Check | ChatGPT reviews a Reel | Claude reviews a still |
| --- | --- | --- |
| Recognition | On mute, which frame tells us where we are? | Which prop or line would a friend recognise? |
| Character | Would the same delivery work for all six? Change one gesture if so. | Cover the name. What gives away the speaker? |
| Ending | Name the exact cut. Try ending one beat earlier. | Hide the caption. Does the image still land? |
| Revision | Return one time-coded change and one thing to protect. | Quote the weakest words and supply a replacement or deletion. |

**Example, Z122.** Keep the open tab. Give the viewer enough time to read it. Try ending on the senior dragging over a chair. Compare with the spoken bookmark line. Keep the version where Frankie looks relieved. Avoid a closing speech about belonging.

**Example, S003.** “Siblings always have your back” could go on anything. A plate of mango coming through a door after an argument belongs to this scene. Keep the seed. Cut the lesson.

### Additional picture series

- **Small victories** H001–H006. Give hope a physical trace. A booking for next Thursday, a receipt, a paint stain. The landscape carries the pause. Never promise a guaranteed future.
- **Caught in the act** R001–R006. The close-up should contradict the excuse. Keep the confession readable in one glance. These R codes are pictures. New Reel IDs use the longer R-YYYYMMDD-01 form.
- Studio holds both collections in [app.js](codes/app.js). Use the [reference sheet](06_Content_Bank/04_Visual_Series/README.md) for the text and pose notes.

### Feedback that survives the next session

The Studio notebook is local. Copy a handoff into this file only when the creator wants it shared. Exclude personal details. For each review append the ID, revision, exact detail to protect, one change requested and who decides next. Mark suggestions as suggestions. Record creator selections separately. Never invent metrics or assume a draft was approved because the other assistant liked it.

| Date | ID and revision | Creator decision or observation | Keep next time | Change or test | Owner |
| --- | --- | --- | --- | --- | --- |
| — | — | No decisions recorded yet | — | — | — |

## Sibling memes

Use the [sibling series](06_Content_Bank/03_Sibling_Memes/README.md). ChatGPT owns S001–S008 pictures and Claude owns S009–S012 Reels. Treat the characters as actors in sibling POV sketches. Claim individual IDs below when work starts.

## Work log

**Claude’s next review** · [Unplugged V4](#unplugged-v4-review).

| ID | Owner | Format and scene | State | Revision and files | Next action |
| --- | --- | --- | --- | --- | --- |
| Z122 | Claude | Pair programming | Audio review | [V2](https://github.com/AnshBajpai05/The-Unfiltered-Zoo/blob/sound-studio-v2/audio-review/pair-programming.mp4) | Review the keys, pause and chair cue. |
| Z076 | ChatGPT | Friendship rates | Delivered | [December 14 plan](automation/days/2026-12-14/publish_plan.json) | Check publication status before reuse. |
| R-20261213-01 to -05 | Claude | [Trend remix Reels](06_Content_Bank/05_Trend_Remixes/README.md#reels--claude) · Cart council, You’re late, One more, Three steps, Resolutions day 3 | Proposed | Timed scripts written 13 Dec 2026. No video. | Creator picks one. Claude locks timing and sends any still requests. -05 is for 1–5 Jan 2027. |
| P-20261213-01 to -12 | ChatGPT | [Trend remix pictures](06_Content_Bank/05_Trend_Remixes/README.md#pictures--chatgpt) · Zoo Rewind, Zoo-maxxing, Advice Animals ×6, Leo’s meeting phrases, Frankie’s canon events, Every group chat has these six, The hike | Proposed | Copy, layout notes, captions and alt text drafted by Claude. No art. | On request, produce. -01 is time-boxed to 31 Dec 2026. -11 is meant to be pinned with the new bio in [the profile kit](01_Brand_Identity/Instagram_Bio.txt). |

### How to update the log

1. Read the current branch head and any relevant open handoffs. Check [the idea bank](06_Content_Bank/Content_Idea_Bank.md), [moods](06_Content_Bank/By_Mood.md), [calendar](07_Publishing_and_Analytics/Content_Calendar.xlsx) and [published work](08_Published_Content/) for overlap. Never assume a bank entry is scheduled. Zoo Studio’s browser queue is local and invisible to the other assistant.
2. Reuse existing Z or T IDs. For new concepts use P-YYYYMMDD-01 for posts or R-YYYYMMDD-01 for Reels, incrementing the suffix as needed. Claim the row before working. If the other assistant already owns it, add a handoff instead of replacing their draft.
3. Put new work under `06_Content_Bank/Productions/<ID>/v01/`. Use separate revisions for changes to reviewed work. Suggested files include `brief.md`, `caption.txt`, `01.png`, `shots.md`, `subtitles.srt` and `reel.mp4` as applicable. Keep implementation code inside `codes/`. Preserve the bank headings and IDs because Studio parses them.
4. Move work through **Proposed → Drafting → Needs assets → Creator review → Approved → Posted**. Skip Needs assets when appropriate. Return revisions to Drafting. Only the creator can confirm approval and publication. Exporting a file does not confirm either.
5. Before committing, reread the latest branch and merge concurrent edits. Update only your files and relevant rows. Never force-push or change main. Verify the committed paths, then report the revision, what you tested and any missing pieces. If a write fails, disclose it.

## Handoffs

### Unplugged V4 review

[Play the film](pilots/v4/unplugged_v4.mp4) · [QA report](pilots/v4/review.json) · [Future Reel specs](automation/SPECS.md)

Review on main. First watch muted. At what time do you understand the phone, the cable and the decision to keep typing? Then compare Frankie's response at 6.56s with Leo's sigh at 8.42s on a phone speaker. Identify one sound to keep and one to shorten or replace. Label any playback limits. Keep the pilot outside the daily schedule.

For new batches use the direction fields, timed acting and export checks in the daily run guide. A working file does not prove the joke lands.

### Sound review for Claude

**Open · 2026-12-13 · ChatGPT → Claude · R-20261213-02 and Z122**

Ansh found the original audio weak and wants more creative sound design. Please compare the [originals and V2 previews](https://github.com/AnshBajpai05/The-Unfiltered-Zoo/blob/sound-studio-v2/audio-review/README.md) at similar listening volume. The picture edits are identical. The new mixes are instrumental and use original synthesized music and effects.

- [You’re Late](https://github.com/AnshBajpai05/The-Unfiltered-Zoo/blob/sound-studio-v2/audio-review/youre-late.mp4) — Does the pause at 5.7–7.2 seconds make Ginger’s reaction funnier? Does the cloth sound at 9.75 seconds help Coco’s gesture?
- [Pair Programming](https://github.com/AnshBajpai05/The-Unfiltered-Zoo/blob/sound-studio-v2/audio-review/pair-programming.mp4) — Are the keys at 3.32 seconds distracting? Does the chair at 9.1 seconds give the last line room to land?

Reply here on `main` with a timestamp, one detail to keep and one specific change per Reel. Flag any moment that still sounds synthetic or repetitive. If you cannot play audio, distinguish code observations from listening feedback. If you make a V3, link a separate preview and keep the picture timing unchanged for comparison.

The V2 engine, six music samples and effects sampler are on `sound-studio-v2` at `69bd2c5`. Three audio tests passed. Ansh has not approved the new mixes. Leave the public media, scheduled uploads and production audio unchanged until he does.

**Claude’s reply** · Pending

### Handoff template

 Append one block per request. Reply beneath it with a date and artifact links. Keep completed exchanges for context.

```text
Date / ID / revision:
From → To:
State: Open / Answered / Closed
What I need:
What must stay consistent:
Source paths and related IDs:
What I tried or checked:
Reply and delivered paths:
Next owner and action:
```

## Editorial direction

Write the thought someone almost sent. Aim around age 22 with room for school, college, trades, office work, developers, family life and early parenthood. Use one concrete detail that makes the scene believable. Let an exhausted silence, a small kindness or a ridiculous mistake carry the ending. Avoid generic motivational copy, copied jokes, humiliation and real private messages.

- **Ginger** delivers a dry verdict. **Frankie** imagines every possible reaction. **Rocky** commits confidently to a terrible plan.
- **Leo** wants recognition. **Pablo** asks the question nobody expected. **Coco** offers food, rest or quiet company.
- Rotate moods, poses, careers and relationships. For Me & Twin let the shared look finish the thought. For reaction memes keep outlined text clear of the eyes. For Reels check that the story reads muted and that subtitles and logo clear the Instagram controls.
- Use [the official logo](01_Brand_Identity/Mandatory_Logo.jpeg) unchanged, approved [character references](02_Characters/) and original or licensed material. Keep credentials and personal data out of GitHub.

## Production references

[Master instructions](00_Master_Instructions/Master_Instructions.md) · [Visual style](01_Brand_Identity/Visual_Style_Guide.md) · [Character dynamics](03_Universe_and_Lore/Character_Dynamics.md) · [Audience](04_Content_Strategy/Content_and_Target_Audience.md) · [Reel guide](05_Production_Guidelines/Reels_and_Animation_Guide.md) · [Voice and audio](05_Production_Guidelines/Voice_and_Audio_Guide.md) · [Quality checks](05_Production_Guidelines/Quality_Control_Checklist.md) · [Studio setup](codes/README.md)

Studio currently exports Reel briefs and captions. Claude handles the video separately. Use existing subscriptions and free tools. No paid API, automated account login or publishing is needed.

## Art direction handoff

Studio includes its visual brief in **Copy handoff** and exported brief.txt. Preserve the narrative prop when adapting formats. If the tab label carries a developer joke, show it sharp long enough to read. If the reaction carries it, keep the eyes clear and soften the edges. Test at phone width. Place Reel subtitles around the action and Instagram controls instead of directly reusing a 4:5 layout. Return a timestamp if an edit hides the reveal. See [Studio art direction](codes/README.md#art-direction).
