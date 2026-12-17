# Render specs

`codes/zoo_render.py` turns these JSON files into finished media. Characters must be one of `Leo`, `Frankie`, `Rocky`, `Ginger`, `Pablo` and `Coco`. Use `crew` for the approved group art. Emoji are stripped from on-image text automatically, so keep them for captions.

## Post · 1080 × 1350 JPEG, one file per slide

```json
{
  "id": "Z076", "title": "Friendship rates", "cast": "Ginger",
  "slides": [ { "lines": ["Vent to me anytime.", "Listening ₹0"], "portrait": "close" } ],
  "caption": "…", "alt": "…", "send_to": "…", "hashtags": "optional override"
}
```

Slide types:

| `type` | Fields | Look |
| --- | --- | --- |
| `card` (default) | `lines`, optional `title` (honey banner), `align` (`m` or `l`), `portrait` (`close`, `wide`, `pair`, `crew`, `none`), optional `cast` per slide | Logo, text, round portrait at the foot |
| `macro` | `top`, `bottom`, optional `cast` | Two-line image macro around a large portrait |
| `chat` | `header`, `chat`: `[["Rocky", "text"], …]` | Fictional group-chat screenshot with avatars |
| `duo` | `left` and `right`: `{"cast", "pose", "text", "flip"}`; optional `screen`: up to three laptop lines as `["ERROR", "bad"]` (`ok`, `bad` or `plain`) | Two characters, one exchange, one frame. `left` speaks first. `flip` mirrors a drawing so the two face each other |
| `duo` with a room | add `scene_set`: `shared_bed` (night; `left` awake, `right` asleep), `bed_laptop` (night; `left` in bed, a worn-out laptop replies, so `right` has only `text`), `wake_up` (dawn; `left` in bed, `right` standing), `bedside` (dawn; `left` standing, `right` in bed), `flirt` (a rose and a Wi-Fi sign), `sniffle` (a rose and tissues), `dead_laptop` (smoke) or `left_on_read` (a phone with blue ticks); `clock`: `"3:07"`; `say`: `[side, words, top, tail_x, tail_y]` bubbles in reading order | Props come from `codes/scene_props.py`. See `P-20261217-10` to `-17` |
| `notice` | `cast`, `pose`, `lines` (the last one gets a brush stroke), and `"format": "notice"` on the spec | A message to a friend: one character, one prop, plain lines. See `automation/CRITIC.md` section 2d |
| `notice` as a question | the same, with `"format": "question"` on the spec and `"roomy": true` on the slide for a bigger character | One question that brings a person to mind. See `automation/CRITIC.md` section 2e |
| share look (notices and questions) | `send` (words in the chat bar), `logo`, `tone`, and if needed `align: "l"`, `span: [x0, x1]` for the character, `show` below 1 to tuck legs behind the bar | Draws the send bar, moves the logo and tints the paper. See `P-20261217-22` to `-24` and `automation/CRITIC.md` section 2g |
| `logo` on any other type | `top_left`, `top_right`, `bottom`, `bottom_left`, `bottom_right` | Moves the official mark |

Card slides also take these, and they work best with a `"pose"`:

| Field | Example | Look |
| --- | --- | --- |
| `quote` | `{"from": "MANAGER", "text": "Got two minutes?"}` | Speech bubble for someone off-screen; `lines` becomes the character's answer |
| `sheet` | `{"head": "FINAL EXAM", "rows": [["Q1. Explain Unit 4.", "40"], ["Q2. Draw Unit 4.", "40"]]}` | Exam paper, offer letter, auto-reply or inbox. The second value in a row is optional and prints in red on the right. Leave `lines` empty when the sheet is the joke |
| `layout` | `"bottom"`, `"banner"`, `"big"`, `"side"`, `"peek"` | Fixes the layout when the automatic one reads badly |

`pair` needs `"pair": ["Leo", "Frankie"]` on the spec or the slide. Carousels get "2 / 5" counters automatically.

## New daily Reels

Start from the [working reaction example](examples/meeting_reaction.json). The lower-level example below illustrates older card rendering only.

Every new daily Reel requires a named `send_to` audience and a `direction` object. Complete the six fields the planner adds. Describe the private thought, first visible action, evidence, physical reaction, last image and reason for the sound choice. Keep the answer specific enough to storyboard without the caption. These notes stay offscreen.

Use at least one `act` beat where the joke needs an actor. For a graphic format such as a disappearing chat, supply `direction.graphic_reason` explaining how the visual change tells the joke. If the story needs a prop interaction the available rigs cannot perform, stage a separate pilot or choose another idea. Do not paste stage directions onto a static character to meet the quota.

| Character | Animated office beats | Original voices |
|---|---|---|
| Frankie | startle, double_take, smirk | frankie_snicker, frankie_gasp, frankie_busy, frankie_gulp, frankie_mhm |
| Leo | skeptical, facepalm | leo_question, leo_sigh |
| Other cast | Existing poster and graphic modes only | ginger_scoff, rocky_chuckle, pablo_puzzled, coco_content |

An acting beat has one cast member, lasts 0.55–3 seconds and accepts a short optional `line` and a night tint. It controls its own motion. Keep board text, labels and cards out of these shots. The mouth follows the matching animal's audio. Place cues on the absolute timeline, for example `"voices": [{"t": 1.2, "voice": "leo_question", "gain": 0.8, "pan": 0.2}]`. The backing track dips automatically. The editor can also place `music_breaks` in seconds, for example `[[1.1,2.3]]`. They affect only music. Leave space between voices. Listen to the [library](../sound_store/README.md) before choosing one.

New renders check timing, fit, audio cue ranges, the final video and JPEGs. A clean daily run writes `render_check.json` beside the specs. If inputs or output bytes change, rerender before delivery. Existing scheduled plans are separate. Old draft specs need direction fields before a new daily render.

## Reel · 1080 × 1920 MP4, 30 fps, H.264 + AAC

```json
{
  "id": "R-20261213-04", "title": "Three steps",
  "hook": "Leo's 3-step guide to never being wrong", "hook_until": 2.4,
  "cover_text": "never wrong", "cover_cast": ["Leo"],
  "beats": [
    {"start": 0, "end": 1.8, "cast": "Leo", "shot": "medium", "motion": "pop", "sfx": "pop"},
    {"start": 1.8, "end": 3.8, "cast": "Leo", "board": "Step 1: Have an opinion.", "sfx": "marker"},
    {"start": 3.8, "end": 5.8, "cast": "Frankie", "shot": "close", "line": "You said the opposite.", "speaker": "Frankie"}
  ],
  "caption": "…", "send_to": "…", "room_tone": true, "music": "sneaky"
}
```

Beat fields:

| Field | Values |
| --- | --- |
| `start`, `end` | Seconds. Beats must be contiguous and start at 0. |
| `cast` | One name, or a list of up to three names shown side by side. Omit it for a text-only beat. |
| `shot` | `medium` (wide poster crop with props) or `close` (portrait). |
| `motion` | `push` (slow zoom in, default), `pull`, `pop` (bouncy entrance), `shake` (first 0.35 s), `still`. |
| `board` | Narration or action text in a honey panel (handwritten type). |
| `line`, `speaker` | Spoken line, shown as a big subtitle with a name chip. The speaker may be anyone, e.g. "Client". |
| `label` | Small dark chip at the top right of the art, e.g. a clock "1:04 AM" or a price. |
| `bg` | `cream` (default), `night` (dark room, art dimmed), `black` (lights off: no art). |
| `card` | Full-screen text instead of art. Use for an end line. |
| `sfx`, `sfx_at` | `pop`, `tick`, `chime`, `ding`, `whoosh`, `marker`, `click`, `snore`, `thud`, `buzz` or `none`. `sfx_at` delays it in seconds. |

`music` is one of `playful`, `sneaky`, `bouncy`, `dreamy`, `lofi`, `tender` or `none`. It is original music generated by `codes/zoo_music.py`, with no licensed song dependency. Each Reel gets its own variation (seeded by `id`), and the mix is loudness-normalised to about −16 LUFS.

The hook shows in a banner until `hook_until` (default: the end of the first beat, at most 3 s). The renderer shrinks the art when a beat carries more text. Every Reel also produces a cover JPEG and a `_qc.png` contact sheet (one frame per beat) for checking.

Safe zones: everything important stays between y = 130 and 1460. Instagram's caption and buttons cover the area below that.
