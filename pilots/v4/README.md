# Unplugged • 5:59 PM

[Watch the 10-second cut](unplugged_v4.mp4) · [Inspect 12 exported frames](frames.jpg) · [Audio and image checks](review.json) · [Compare V3](../unplugged_v3.mp4)

**Private thought** — I finished early. I still have to look busy until six.

**Caption option** — All my work is done. This is the performance review.

| Time | Action | Listen for |
|---|---|---|
| 0–1.56 | Frankie snickers at his phone. His eyes dart up before he moves. | The first footfalls enter from the right. |
| 1.56–2.48 | From overhead, the phone lands face down and his paws scramble to the keys. | A desk knock followed by uneven tapping. |
| 2.48–4.07 | Frankie mutters while Leo follows the cable. | The music cuts out as the USB plug comes up. |
| 4.07–6.08 | Leo asks a question without words. Frankie gulps and decides what to do. | Low rising hum, room tone, a catch in the throat. |
| 6.08–7.91 | Frankie nods and politely lowers the evidence. | Two nasal syllables. The second lasts longer. |
| 7.91–10 | Faster typing. Leo drops his forehead into his paw. | The keys return before the last sigh finishes. |

## Review

On mute, check that the phone, loose plug and push-down read in that order. On a phone speaker, check whether the two characters are distinguishable with eyes closed. The automated checks measure signal presence and timing. They cannot rate the joke or the naturalness of a synthetic voice. This pilot has no publication entry.

## Rebuild from the repository root

Use Python 3.12 and FFmpeg or the bundled imageio-ffmpeg binary. No API key or remote generation is used.

```powershell
python -m pip install -r codes/requirements-daily.txt
python -m unittest discover -s codes
python codes/unplugged_v4.py --verify
python codes/unplugged_v4.py
```

The last command replaces this pilot, frame sheet and report only after successful checks. The earlier cuts remain separate. V2 and V3 retain their original review videos. Their scripts now preserve the returning key sounds on rebuild.

## Where to change things

- [timing.py](../../codes/studio/timing.py) drives paw contact and key sound from one list. [actors.py](../../codes/studio/actors.py) draws the eyelids, mouth, mane, arms and clothing. [office.py](../../codes/studio/office.py) stages the desk and camera.
- [voices.py](../../codes/studio/voices.py) defines original pitch and breath curves. Mouth movement follows short windows of vocal energy. [score.py](../../codes/studio/score.py) mixes separate music, room, keyboard, Foley and vocal tracks. The desk and plug use edited CC0 sounds from the [library](../../sound_store/README.md).
- [review.py](../../codes/studio/review.py) decodes the MP4, compares the AAC waveform to the mix and tests isolated stem projections. A missing final typing burst fails even when music remains audible. [test_studio.py](../../codes/test_studio.py) reproduces this failure.
- The custom two-character staging belongs to this film. For other stories use the [daily reaction example](../../automation/examples/meeting_reaction.json) or author fresh choreography.
