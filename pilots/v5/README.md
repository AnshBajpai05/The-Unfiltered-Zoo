# Unplugged V5 · 26 seconds · two opening hooks

[Screen hook cut](unplugged_v5_screen.mp4) · [POV hook cut](unplugged_v5_pov.mp4) · [Frames, screen](frames_screen.jpg) · [Frames, POV](frames_pov.jpg) · [Checks](review_screen.json) · [V4](../v4/README.md) · [Next: talking V6 script](../v6/SCRIPT.md)

Built against [the V4 review](../../automation/run_v4_review_&_suggestion.md). The first 10 seconds keep V4's performance. Everything after is new.

| Review point | What V5 does |
| --- | --- |
| D. Opening hook | Two cuts to A/B test. **Screen:** opens on Frankie's phone, "How to look productive without working", Step 3: LOOK BUSY. **POV:** V4's opening with "POV: your manager walks in at 5:59 PM". |
| E. Ending | Leo gives up, sits beside Frankie and fakes typing too. It becomes a typing battle. Dead stop on the loose plug; Leo flicks it off the desk and Frankie nods. They stare at the 5:59 clock. 6:00, ding, both freeze, phones out in sync. Leo is watching the same video. |
| B. Physical weight | Anticipation before the phone slam, overshoot and bounce when it lands, overshoot on Frankie's startle and Leo's sit. Hoodie strings swing from body velocity. Coffee ripples after every desk impact. The keyboard jolts on hard keystrokes. Leo's crown jumps at the ding. |
| C. Voices | Four new wordless lines (Leo hm, chuckle and grunt; Frankie hum) and a take system (`name#k`), so repeated reactions vary. Spoken dialogue comes in V6. |
| Seamless loop | The last second pushes into Frankie's phone (screen cut) or back to his opening framing (POV cut), so the end flows into the first frame. |
| Hidden jokes | To-do note: ☑ look busy ☑ say 'noted' ☐ 6:00 = run. The phone's status bar reads 5:59 at low battery. Up next: "Keyboard sounds · 10 hours", "Fake loading bar for your screen". Sticky notes on the desk insert spell LOOK BUSY. |

## Timeline

| Time | Beat |
| --- | --- |
| 0–10 | V4: phone, footsteps, slam, cable, gulp, nod, push-down, facepalm |
| 10.0–11.0 | Leo lowers his paw, checks the clock ("hm"), sits |
| 11.0–12.6 | Both fake-type, calm |
| 12.6–14.95 | Typing battle: both speed up, music climbs |
| 14.95–16.9 | Dead stop. Close-up on the plug. Leo flicks it off the desk; Frankie nods |
| 16.95–20.35 | The clock. 5:59, colon blinking, ticks, finger drumming |
| 20.4 | 6:00. Ding |
| 20.9–22.1 | Phones out in sync. Snicker, chuckle |
| 22.1–24.8 | Leo shows his phone: the same tutorial. Both laugh |
| 24.8–26 | Push back into the opening frame |

## Rebuild

```powershell
python -m pip install -r codes/requirements-daily.txt
python codes/unplugged_v5.py --stills .        # quick contact sheet, no encode
python codes/unplugged_v5.py                   # both cuts, audited; replaces files only after the checks pass
python codes/unplugged_v5.py --verify          # re-check the existing files
```

The V5 rigs, staging and score live in [codes/studio/v5/](../../codes/studio/v5/). V4's modules in `codes/studio/` are unchanged, so V4 still rebuilds as before.

## Review on a phone

Watch the screen cut first, then the POV cut. Which first second makes you keep watching? Check the battle, plug and clock section for pace: does it hold for 26 seconds? Listen for whether the ding lands, and whether the two characters' mumbles stay distinct with eyes closed.
