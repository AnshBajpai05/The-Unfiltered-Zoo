# Sound check · The Unfiltered Zoo

Both trials keep the December 14 picture edits intact. Listen once at ordinary phone volume, then on headphones. Keep the same volume between versions.

| Reel | Original | Stereo revision | Listen for |
| --- | --- | --- | --- |
| You're late | [Original](https://anshbajpai05.github.io/unfiltered-zoo-media/2026-12-14/2026-12-14_reel_1_R-20261213-02.mp4) | [Play revision](youre-late.mp4) | The paper lands with Frankie. The band drops out from 5.7 to 7.2 seconds for Ginger. A soft rustle accompanies Coco moving his pillow. |
| Pair programming | [Original](https://anshbajpai05.github.io/unfiltered-zoo-media/2026-12-14/2026-12-14_reel_2_Z122.mp4) | [Play revision](pair-programming.mp4) | A short burst of keys leads into the search tab. Listen for the pause at 8.55 seconds and the chair as the senior joins in. |

The revisions use the same animated frames, captions and timing. No spoken voice track. The first original was quieter, so turn it up a little for a fair comparison.

## Audition the music

[Playful](playful.mp3) · [Tender](tender.mp3) · [Lo-fi](lofi.mp3) · [Sneaky](sneaky.mp3) · [Dreamy](dreamy.mp3) · [Bouncy](bouncy.mp3)

[Effects sampler](effects.mp3) in order, one sound every 1.5 seconds

| Seconds | Sound | Seconds | Sound |
| --- | --- | --- | --- |
| 0.1 | Pop | 10.6 | Snore |
| 1.6 | Tick | 12.1 | Thud |
| 3.1 | Chime | 13.6 | Buzz |
| 4.6 | Ding | 15.1 | Paper |
| 6.1 | Whoosh | 16.6 | Keys |
| 7.6 | Marker | 18.1 | Chair |
| 9.1 | Click | 19.6 | Cloth |

## Reuse the mix

Install dependencies from [requirements-daily.txt](../codes/requirements-daily.txt). Run `python codes/test_audio.py`. The two review JSON files are copies of the dated specs with music and cues changed. Keep the originals in the dated plan until the creator approves a replacement.

- Set `music` to a listed mood or `none`. A stable ID selects a key and subtle timing variations. Each mood has its own written phrase.
- Use `music_breaks` for an array of [start, end] intervals in seconds. The bed dips while effects continue. `music_gain` defaults to 1.
- Add scene cues in `sfx` with t in seconds, sfx name, optional gain (1 is normal) and pan (−0.8 left through 0.8 right). Beat-level cues also work. Avoid stacking a cue twice.
- Judge the AAC export, since encoding and loudness processing affect peaks. Check the reveal on mute too.

Feedback format: Reel, timestamp, what distracts you, what to keep. Example: “Pair programming, 3.3s, soften the keys, keep the pause.”
