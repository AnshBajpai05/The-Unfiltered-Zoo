"""V5 score: separate room, music, Foley, keyboard and voice buses for 26 seconds. Never mute the summed mix."""

import numpy as np
from zoo_music import SR, TAU, add, band, clock, drum, envelope, rng, room, voice

from ..score import keysound, mix, read_clip  # noqa: F401  (mix is re-exported for the builder)
from ..voices import speak, unit
from .timing import DING, KEYS, LEO_KEYS, PHONES, STARE, STOP, TOTAL, VOICES

CHORDS = {
    "F": (41, [57, 60, 64, 67]),
    "E": (40, [55, 59, 62, 65]),
    "D": (38, [53, 57, 60, 64]),
    "G": (43, [53, 59, 63, 69]),
    "G2": (43, [53, 59, 64, 67]),
}


def comp(bus, at, name, r, level=1.0, stab=False):
    bass, chord = CHORDS[name]
    for i, n in enumerate(chord):
        add(bus, at + i * 0.013, voice(n, 0.22 if stab else 0.61, "keys"), 0.042 * level, (i - 1.5) * 0.28)
        if not stab:
            add(bus, at + 0.61 + i * 0.009, voice(n, 0.21, "keys"), 0.021 * level)
    for q, n in ([(0, bass)] if stab else [(0, bass), (0.71, bass + 7)]):
        add(bus, at + q, voice(n, 0.46, "bass"), 0.09 * level)
    add(bus, at + 0.48, drum("rim", r), 0.039 * level, -0.12)
    for q in (0, 0.31, 0.5, 0.82):
        add(bus, at + q, drum("hat", r), 0.017 * level, 0.29)


def leo_key(r, j):
    """Leo types like he means it: lower, heavier, with a desk thump."""
    t = clock(0.1)
    k = keysound(r, j + 100)
    k = np.pad(k, (0, max(0, len(t) - len(k))))[: len(t)]
    return unit(0.8 * k + 0.5 * np.sin(TAU * 118 * t) * envelope(t, 0.001, 0.03))


def creak(r, seconds=0.42):
    t = clock(seconds)
    rate = 34 + 22 * t / seconds
    grain = (np.sin(TAU * np.cumsum(rate) / SR) > 0.6).astype(float)
    return unit(band(r.normal(size=len(t)) * grain, 260, 1300) * np.sin(np.pi * t / seconds))


def rustle(r, seconds=0.28):
    t = clock(seconds)
    return unit(band(r.normal(size=len(t)), 900, 6000) * np.sin(np.pi * t / seconds) ** 2)


def tick(r):
    t = clock(0.05)
    return unit(np.sin(TAU * 2600 * t) * envelope(t, 0.0005, 0.006) + 0.3 * band(r.normal(size=len(t)), 2000, 8000) * envelope(t, 0.0002, 0.003))


def stems(ffmpeg):
    r = rng("closing time v5")
    t = clock(TOTAL)

    def bus():
        return np.zeros((len(t), 2))

    bgm, foley, dialog, keys = bus(), bus(), bus(), bus()
    amb = band(r.normal(size=bgm.shape), 85, 690) * 0.018 + 0.0024 * np.sin(TAU * 122 * t[:, None])

    # 0-10 s: V4's swung electric piano and its answer after the pause.
    for at, name in [(0, "F"), (1, "E"), (2, "D"), (3, "G"), (7.91, "F"), (8.91, "G2")]:
        comp(bgm, at, name, r)
    for at, n in [(0.63, 72), (0.79, 76), (1.04, 74), (2.05, 65), (2.32, 69), (3.21, 71), (3.47, 74), (3.78, 77),
                  (7.02, 76), (7.29, 72), (8.02, 69), (9.35, 64), (9.52, 67), (9.76, 71)]:
        add(bgm, at, voice(n, 0.31, "pluck"), 0.057, 0.21)
    # 10.9-12.5: the calm duet, same groove, softer.
    for at, name in [(10.9, "F"), (11.9, "D")]:
        comp(bgm, at, name, r, 0.8)
    # 12.6-14.95: the typing battle. Stabs speed up and climb.
    at, gap, step = 12.6, 0.5, 0
    names = ["F", "G", "F", "G", "D", "E", "F", "G", "G2", "G2"]
    while at < STOP - 0.05:
        comp(bgm, at, names[step % len(names)], r, 1.05 + 0.04 * step, stab=True)
        add(bgm, at, drum("kick", r), 0.1)
        add(bgm, at + gap / 2, drum("hat", r), 0.03, 0.3)
        add(bgm, at, voice(72 + (step * 2) % 12, 0.18, "pluck"), 0.05, 0.2)
        at += gap
        gap = max(0.25, gap * 0.9)
        step += 1
    # 16.95-20.35: the clock. A low pedal and a held breath of air.
    for at in (16.95, 18.65):
        add(bgm, at, voice(38, 1.75, "air"), 0.05)
        add(bgm, at, voice(50, 1.75, "air"), 0.028, 0.2)
    # 20.9-26: phones out. The groove comes back and resolves into the opening chord for the loop.
    for at, name in [(20.95, "F"), (21.95, "E"), (22.95, "D"), (23.95, "G"), (24.95, "F")]:
        comp(bgm, at, name, r)
    for at, n in [(21.1, 72), (21.26, 76), (21.5, 79), (23.6, 76), (23.8, 74), (24.02, 72), (25.4, 67), (25.6, 72)]:
        add(bgm, at, voice(n, 0.31, "pluck"), 0.057, 0.21)
    gate = np.interp(
        t,
        [0, 3.85, 3.94, 6.92, 7, 9.84, 10.0, 10.9, STOP - 0.02, STOP + 0.01, STARE[0] - 0.05, STARE[0],
         DING - 0.06, DING - 0.02, PHONES, PHONES + 0.05, TOTAL],
        [1, 1, 0, 0, 1, 1, 0.55, 1, 1, 0, 0, 0.6, 0.6, 0, 0, 1, 1],
    )
    bgm *= gate[:, None]

    for j, k in enumerate(KEYS):
        add(keys, k, keysound(r, j), r.uniform(0.145, 0.237), 0.13 * (-1) ** j)
    for j, k in enumerate(LEO_KEYS):
        add(keys, k, leo_key(r, j), r.uniform(0.2, 0.27), 0.22)
    for at, name, level, pan in VOICES:
        clip = speak(name)
        add(dialog, at, clip, 0.34 * level, pan)
        bgm *= np.interp(t - at, [-0.09, 0, len(clip) / SR, len(clip) / SR + 0.14], [1, 0.38, 0.38, 1])[:, None]

    for at, name, level, pan in [
        (1.83, "wood_knock", 0.24, -0.31),
        (3.43, "cable_connect", 0.14, 0.29),
        (7.36, "keyboard_enter", 0.23, 0.25),
        (8.48, "impact_thud", 0.13, 0.21),
        (15.04, "eye_blink", 0.16, 0.1),
        (16.18, "cable_connect", 0.12, 0.35),
        (16.6, "impact_thud", 0.16, 0.42),
        (DING, "bell_ring", 0.3, 0.0),
    ]:
        add(foley, at, read_clip(name, ffmpeg), level, pan)
    # V4's footsteps and swishes.
    for j, at in enumerate([0.82, 1.19, 1.6, 2.05, 2.53, 3.02]):
        u = clock(0.22)
        heel = band(r.normal(size=len(u)), 82, 290) * envelope(u, 0.001, 0.045)
        heel += 0.045 * np.sin(TAU * 103 * u) * envelope(u, 0.004, 0.048)
        add(foley, at, unit(heel), 0.135 + 0.013 * j, 0.52 - 0.068 * j)
        add(foley, at + 0.07, unit(band(r.normal(size=len(u)), 340, 2400) * envelope(u, 0.005, 0.018)), 0.047, 0.25)
    for at, dur, g in [(1.3, 0.33, 0.115), (3.26, 0.4, 0.052), (6.16, 0.47, 0.043), (7.13, 0.31, 0.056), (8.1, 0.37, 0.08)]:
        u = clock(dur)
        add(foley, at, unit(band(r.normal(size=len(u)), 200, 1900) * np.sin(np.pi * u / dur) ** 2), g)
    # New: Leo sits, the clock seconds, his drumming paw, two phones coming out.
    add(foley, 10.55, creak(r), 0.11, 0.3)
    for at in np.arange(STARE[0] + 0.05, DING - 0.1, 0.5):
        add(foley, at, tick(r), 0.05, -0.35)
    for at in (19.02, 19.14, 19.26, 19.38):
        add(foley, at, read_clip("wood_knock", ffmpeg)[: int(0.08 * SR)], 0.06, 0.3)
    add(foley, PHONES + 0.02, rustle(r), 0.09, -0.2)
    add(foley, PHONES + 0.05, rustle(r), 0.08, 0.25)
    add(foley, 22.12, rustle(r, 0.2), 0.05, 0.2)
    return {
        "room": amb,
        "music": room(bgm, "jazz", 0.1),
        "foley": foley,
        "keys": keys,
        "voice": room(dialog, "booth", 0.064),
    }


def mouth(at, actor):
    for start, name, *_ in VOICES:
        if name.startswith(actor):
            x = speak(name)
            i = round((at - start) * SR)
            if 0 <= i < len(x):
                return min(1, np.std(x[max(0, i - 940) : i + 1024]) * 4.4)
    return 0
