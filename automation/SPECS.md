# Render specs

`codes/zoo_render.py` turns these JSON files into finished media. Characters must be one of `Leo`, `Frankie`, `Rocky`, `Ginger`, `Pablo` and `Coco`. Use `crew` for the approved group art. Emoji are stripped from on-image text automatically, so keep them for captions.

## Post · 1080 × 1350 PNG, one file per slide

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

`pair` needs `"pair": ["Leo", "Frankie"]` on the spec or the slide. Carousels get "2 / 5" counters automatically.

## Reel · 1080 × 1920 MP4, 30 fps, H.264 + AAC

```json
{
  "id": "R-20261213-04", "title": "Three steps",
  "hook": "Leo's 3-step guide to never being wrong", "hook_until": 2.4,
  "cover_text": "never wrong", "cover_cast": ["Leo"],
  "beats": [
    {"start": 0, "end": 1.8, "cast": "Leo", "shot": "medium", "motion": "pop", "sfx": "pop"},
    {"start": 1.8, "end": 3.8, "cast": "Leo", "board": "Step 1: Have an opinion.", "sfx": "marker"},
    {"start": 7.8, "end": 9.8, "cast": "Frankie", "shot": "close", "line": "You said the opposite.", "speaker": "Frankie"}
  ],
  "caption": "…", "send_to": "…", "room_tone": true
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

The hook shows in a banner until `hook_until` (default: the end of the first beat, at most 3 s). The renderer shrinks the art when a beat carries more text. Every Reel also produces a cover PNG and a `_qc.png` contact sheet (one frame per beat) for checking.

Safe zones: everything important stays between y = 130 and 1460. Instagram's caption and buttons cover the area below that.
