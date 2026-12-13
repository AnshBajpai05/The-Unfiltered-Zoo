"""A dry mic, Foley, room and music each have their own bus. Never clear the summed track."""

import subprocess as sp
from pathlib import Path

import numpy as np
from zoo_music import SR, TAU, add, band, clock, drum, envelope, rng, room, voice

from .timing import KEYS, TOTAL, VOICES
from .voices import speak, unit

ROOT = Path(__file__).resolve().parents[2]


def read_clip(name, ffmpeg):
    file = next((ROOT / "sound_store").glob("*/" + name + ".mp3"))
    audio = sp.check_output(
        [
            ffmpeg,
            "-v",
            "error",
            "-i",
            str(file),
            "-ac",
            "1",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(audio, "<f4")
    return unit(x[np.flatnonzero(abs(x) > 0.012)[0] :])


def keysound(r, j):
    t = clock(0.083)

    def hit(f):
        return (
            0.36 * np.sin(TAU * f * t) + 0.22 * np.sin(TAU * 1.67 * f * t)
        ) * envelope(t, 0.0004, 0.012) + band(
            r.normal(size=len(t)), 780, 7200
        ) * envelope(t, 0.0001, 0.004)

    tap = hit(r.uniform(370, 690))
    up = hit(r.uniform(870, 1220))
    return unit(
        tap
        + 0.38 * np.roll(up, int(r.uniform(0.023, 0.046) * SR))
        + 0.21 * np.sin(TAU * (155 if j % 6 else 90) * t) * envelope(t, 0.001, 0.014)
    )


def stems(ffmpeg):
    r = rng("closing time")
    t = clock(TOTAL)

    def bus():
        return np.zeros((len(t), 2))

    bgm, foley, dialog, keys = bus(), bus(), bus(), bus()
    amb = band(r.normal(size=bgm.shape), 85, 690) * 0.018 + 0.0024 * np.sin(
        TAU * 122 * t[:, None]
    )
    # Short swung electric piano figure, answered after the eight-beat pause.
    for j, (at, bass, chord) in enumerate(
        [
            (0, 41, [57, 60, 64, 67]),
            (1, 40, [55, 59, 62, 65]),
            (2, 38, [53, 57, 60, 64]),
            (3, 43, [53, 59, 63, 69]),
            (7.91, 41, [57, 60, 64, 67]),
            (8.91, 43, [53, 59, 64, 67]),
        ]
    ):
        for i, n in enumerate(chord):
            add(bgm, at + i * 0.013, voice(n, 0.61, "keys"), 0.042, (i - 1.5) * 0.28)
            add(bgm, at + 0.61 + i * 0.009, voice(n, 0.21, "keys"), 0.021)
        for q, n in [(0, bass), (0.71, bass + 7)]:
            add(bgm, at + q, voice(n, 0.46, "bass"), 0.09)
        add(bgm, at + 0.48, drum("rim", r), 0.039, -0.12)
        for q in (0, 0.31, 0.5, 0.82):
            add(bgm, at + q, drum("hat", r), 0.017, 0.29)
    for at, n in [
        (0.63, 72),
        (0.79, 76),
        (1.04, 74),
        (2.05, 65),
        (2.32, 69),
        (3.21, 71),
        (3.47, 74),
        (3.78, 77),
        (7.02, 76),
        (7.29, 72),
        (8.02, 69),
        (9.35, 64),
        (9.52, 67),
        (9.76, 71),
    ]:
        add(bgm, at, voice(n, 0.31, "pluck"), 0.057, 0.21)
    bgm *= np.interp(t, [0, 3.85, 3.94, 6.92, 7, 9.84, 10], [1, 1, 0, 0, 1, 1, 0.07])[
        :, None
    ]
    for j, k in enumerate(KEYS):
        add(keys, k, keysound(r, j), r.uniform(0.145, 0.237), 0.13 * (-1) ** j)
    for at, name, level, pan in VOICES:
        clip = speak(name)
        add(dialog, at, clip, 0.34 * level, pan)
        bgm *= np.interp(
            t - at,
            [-0.09, 0, len(clip) / SR, len(clip) / SR + 0.14],
            [1, 0.38, 0.38, 1],
        )[:, None]
    for at, name, level, pan in [
        (1.83, "wood_knock", 0.24, -0.31),
        (3.43, "cable_connect", 0.14, 0.29),
        (7.36, "keyboard_enter", 0.23, 0.25),
        (8.48, "impact_thud", 0.13, 0.21),
    ]:
        add(foley, at, read_clip(name, ffmpeg), level, pan)
    # Heel, toe and a faint swish in the right channel
    for j, at in enumerate([0.82, 1.19, 1.6, 2.05, 2.53, 3.02]):
        u = clock(0.22)
        heel = band(r.normal(size=len(u)), 82, 290) * envelope(u, 0.001, 0.045)
        heel += 0.045 * np.sin(TAU * 103 * u) * envelope(u, 0.004, 0.048)
        add(foley, at, unit(heel), 0.135 + 0.013 * j, 0.52 - 0.068 * j)
        add(
            foley,
            at + 0.07,
            unit(band(r.normal(size=len(u)), 340, 2400) * envelope(u, 0.005, 0.018)),
            0.047,
            0.25,
        )
    for at, dur, g in [
        (1.3, 0.33, 0.115),
        (3.26, 0.4, 0.052),
        (6.16, 0.47, 0.043),
        (7.13, 0.31, 0.056),
        (8.1, 0.37, 0.08),
    ]:
        u = clock(dur)
        add(
            foley,
            at,
            unit(band(r.normal(size=len(u)), 200, 1900) * np.sin(np.pi * u / dur) ** 2),
            g,
        )
    return {
        "room": amb,
        "music": room(bgm, "jazz", 0.1),
        "foley": foley,
        "keys": keys,
        "voice": room(dialog, "booth", 0.064),
    }


def mix(buses):
    y = sum(buses.values())
    y = band(y, 45, 16200)
    n = round(SR * 0.015)
    y[:n] *= np.linspace(0, 1, n)[:, None]
    y[-n:] *= np.linspace(1, 0, n)[:, None]
    return 0.86 * np.tanh(y * 2.75)


def mouth(at, actor):
    for start, name, *_ in VOICES:
        if name.startswith(actor):
            x = speak(name)
            i = round((at - start) * SR)
            if 0 <= i < len(x):
                return min(1, np.std(x[max(0, i - 940) : i + 1024]) * 4.4)
    return 0
