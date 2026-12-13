# The Unfiltered Zoo • Reels playbook

[Watch Unplugged V4](pilots/v4/unplugged_v4.mp4) · [V4 breakdown and QA](pilots/v4/README.md) · [Daily production example](automation/examples/meeting_reaction.json)

[Watch Unplugged V3](pilots/unplugged_v3.mp4) · [Compare V2](pilots/unplugged_v2.mp4) · [Sound store](sound_store/README.md) · [Collaboration](coordination_chatgpt_claude.md)

**Start with something someone would rather die than admit in the group chat.** Give one animal a way to hide it. Let another animal notice.

For Frankie the thought is “I pressed three keys and spent the rest of the meeting looking busy.” The keyboard is his cover. The loose cable is the evidence. The joke is what he does once he knows Leo knows.

## 1. Decide whether it moves

Imagine removing the caption. If a single drawing already lands the whole joke, make a post. A Reel earns the extra seconds when a look, a choice or a change in the room makes us reinterpret what we just saw. For dialogue scenes keep accessible subtitles and test whether the emotion survives on mute.

| Situation | Opening action | What gives them away | Last image |
|---|---|---|---|
| Siblings borrowing clothes | Ginger smooths her “new” hoodie for a selfie | Rocky walks past wearing the matching trousers | They silently swap laundry tags before Mum enters |
| School group project | Leo bows as the slides end | Frankie is still typing behind the projector | Frankie deletes Leo from the credits during the applause |
| Late shift | Coco turns the café sign to CLOSED | A regular arrives soaked in rain | Coco slides a hot cup through the door and flips the sign back |
| Friends moving away | Pablo sets out two mugs for a call | He remembers the other chair is empty | The screen lights up with the same two mugs at the other end |

Choose one person you'd send it to. Write what they'd reply. “You did this yesterday” is more useful than “relatable.” Change the profession, stakes and mood across the week. Let the quiet stories end quietly.

## 2. Direct the cast

| Cast | Before the reveal | Tell | After |
|---|---|---|---|
| Frankie | Hands moving faster than necessary | Eyes move first, then the head | Frozen hands, double blink, painfully polite smile |
| Leo | Occupies the doorway | One eyebrow rises | Waits for an explanation, then covers his eyes |
| Ginger | Pretends to ignore the room | One ear turns | Holds eye contact a beat too long |
| Rocky | Starts doing the forbidden thing | Checks whether anyone saw | Finishes it while maintaining eye contact |
| Coco | Keeps chewing through the crisis | Stops mid-bite | Offers half his snack or takes the last bite |
| Pablo | Focuses on a tiny detail | Gaze drifts past the other character | Returns to the smallest practical kindness |

Use these as choices. V3 implements Frankie and Leo only. Check the character bibles before drawing a new pose. Keep Frankie's hoodie, broad eyes and cream muzzle legible. Protect Leo's mane silhouette, heavy lids and crown. Let one actor move while the other waits.

## 3. Current production standard

Use [V4](pilots/v4/README.md) as the current reference. An after-work thought drives the performance. Show the distraction before the cover-up, hide the loose cable and let the reaction outlast the explanation. Check the ending with the music stripped away. V3 lost its last keystrokes when a blanket mute was applied to the combined mix. Never mute a mixed timeline to create a musical pause.

Before rendering, follow the [daily spec](automation/SPECS.md). Check the exported image, timing, Foley and vocal character separately. The automated receipt protects delivery from wrong files. The editor owns the audience, humour, pose readability and final listening check.

## Historical worked shot list • Unplugged V3

| Seconds | Where the viewer looks | Sound and cut |
|---|---|---|
| 0–1.62 | Tight on hands and Frankie's contented face. The USB tip is outside the frame. | Two offscreen knocks lead Leo into the shot. |
| 1.62–2.57 | Leo looks down. Frankie accelerates. | Match taps to the low point of alternating hands. |
| 2.57–4.38 | Follow the lifting hand to the loose plug. Leave the wire attached to the keyboard. | Stop the clatter. A short chirp marks the discovery. |
| 4.38–5.55 | Cut to Frankie, hold both blinks, catch the start of the smile. | Leave the bass out. The blink accents get the space. |
| 5.55–7.19 | Show both faces and both hands. Frankie guides the evidence back down. | A soft contact, then a knock on the desk. |
| 7.19–9 | Leo covers his face. Frankie keeps working. | Resume the same key rhythm. End before another explanation. |

Suggested caption — “My timesheet says eight hours and I stand by that.”

**What changed from V2** — The wide opening showed the plug too soon. V3 saves the wide view for the handoff. Compare the first second of both cuts on a phone. If viewers miss the cable, check the silhouette against the background before adding text.

## 4. Picture and sound

- Stage three planes. Soften the distant window, keep faces sharp and give the prop contrast. Check the shot with Instagram controls covering the right edge and bottom.
- Anchor the camera to the thing that changes. Let footsteps lead an entrance. Cut from the evidence to the witness. Stop moving the camera if it distracts from a small expression.
- Use a short English subtitle per spoken phrase. Keep its baseline steady, break at natural pauses and leave eyes, fingers and evidence clear. This pilot has no speech.
- Search local `sound_store/index.html` by object. Check [catalog.json](sound_store/catalog.json) for source and duration. A wooden knock can stand in for a footfall. Reserve comic punctuation for the reveal.
- Keep music out of the most awkward pause. Check the mix on a phone and headphones. V3 targets −16 LUFS integrated and −2 dBTP before AAC encoding. The nine-second AAC export measured −16.7 LUFS integrated and −3.0 dBTP after limiting.

## 5. Rebuild the historical V3 reference

From the repository root with Pillow, NumPy and FFmpeg installed, run these in PowerShell. The render replaces the V3 preview only. Save a new filename for a new cut.

```powershell
python codes/unplugged_v3.py check
python codes/unplugged_v3.py
ffmpeg -hide_banner -i pilots/unplugged_v3.mp4 -af ebur128=peak=true -f null -
```

The first command makes a local check.jpg. Compare it with the [review frames](pilots/unplugged_v3_frames.jpg). Scrub the actual export at each cut. Check pupil position during blinks, finger contact, cable continuity, logo cropping and any accidental blank or frozen frames.

**Handoff** — ChatGPT proposes the private thought, caption and prop. Claude or the current animator names the shot being revised, links the preview and records one unresolved issue. Keep pilots outside the publishing queue. After release compare skips, watch time and shares per reach against similar-length Zoo Reels. Change one thing in the next test.

**Copy for the next pilot**

- Working title and person who would get the joke
- Thought the character won't say out loud
- First action and hidden evidence
- Time of reveal and reaction
- Last frame and sound that ends it
- Muted viewer's explanation
- One frame to fix and one beat to keep

[Original general filmmaking notes](https://github.com/AnshBajpai05/The-Unfiltered-Zoo/blob/b58c2b7a7273bf5d480452571b5ec1f5a64c1679/video_making_help.md)
