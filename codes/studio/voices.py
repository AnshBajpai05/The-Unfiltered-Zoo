"""Original wordless performances. Syllables are pitched glottal pulses and filtered air.
Each tuple holds onset, length, vowel, pitch contour in Hz, effort and air fraction.
"""

from functools import lru_cache

import numpy as np
from scipy.signal import iirpeak, lfilter
from zoo_music import SR, TAU, band, clock, rng

LINES = {
    "frankie_snicker": [
        (0, 0.18, "i", [285, 367, 298, 218], 0.72, 0.31),
        (0.196, 0.145, "e", [313, 405, 267], 1, 0.28),
        (0.36, 0.24, "m", [266, 285, 201, 176], 0.69, 0.14),
    ],
    "frankie_gasp": [
        (0, 0.21, "a", [274, 440, 539, 430], 1, 0.69),
        (0.2, 0.085, "m", [332, 242], 0.35, 0.25),
    ],
    "frankie_busy": [
        (0, 0.13, "m", [202, 237, 213], 0.72, 0.09),
        (0.133, 0.104, "b", [265, 247, 203], 0.94, 0.16),
        (0.24, 0.21, "m", [216, 280, 289, 184], 0.7, 0.12),
    ],
    "frankie_gulp": [
        (0.02, 0.122, "o", [224, 180, 125], 0.67, 0.35),
        (0.15, 0.13, "u", [157, 328, 255], 1, 0.21),
        (0.285, 0.10, "m", [207, 148], 0.49, 0.19),
    ],
    "frankie_mhm": [
        (0, 0.19, "m", [218, 259, 238, 224], 0.87, 0.1),
        (0.227, 0.355, "m", [256, 354, 358, 332, 268, 180], 1, 0.1),
    ],
    "leo_question": [
        (0, 0.137, "u", [93, 107, 99], 0.53, 0.23),
        (0.11, 0.55, "m", [91, 96, 102, 129, 178, 188, 161], 1, 0.09),
    ],
    "leo_sigh": [
        (0, 0.32, "m", [135, 128, 112, 88], 0.82, 0.2),
        (0.236, 0.77, "a", [109, 104, 89, 76, 64], 0.95, 0.82),
    ],
    "ginger_scoff": [
        (0, 0.08, "i", [244, 155], 0.35, 0.98),
        (0.095, 0.31, "e", [241, 208, 162, 141], 1, 0.66),
    ],
    "rocky_chuckle": [
        (0, 0.13, "a", [171, 254, 174], 1, 0.31),
        (0.16, 0.12, "a", [191, 237, 166], 0.83, 0.31),
        (0.33, 0.2, "e", [221, 193, 130], 0.6, 0.4),
    ],
    "coco_content": [(0, 0.73, "m", [105, 132, 150, 144, 104, 94], 0.88, 0.08)],
    "leo_hmm": [(0, 0.42, "m", [112, 118, 104, 92], 0.85, 0.12)],
    "leo_chuckle": [
        (0, 0.11, "e", [128, 142, 120], 0.9, 0.45),
        (0.15, 0.1, "e", [124, 136, 115], 0.8, 0.45),
        (0.29, 0.16, "a", [118, 126, 98], 0.7, 0.5),
    ],
    "leo_grunt": [(0, 0.3, "u", [98, 112, 108, 95], 1, 0.35)],
    "frankie_hum": [
        (0, 0.14, "m", [262, 294, 280], 0.7, 0.1),
        (0.17, 0.14, "m", [300, 330, 315], 0.75, 0.1),
        (0.34, 0.3, "m", [340, 392, 380, 330], 0.85, 0.1),
    ],
    "pablo_puzzled": [
        (0, 0.25, "b", [165, 183, 155], 0.66, 0.25),
        (0.31, 0.37, "o", [168, 170, 199, 232, 204], 1, 0.2),
    ],
}
FORMANTS = {
    "i": (335, 2180, 2920),
    "a": (710, 1260, 2670),
    "e": (505, 1870, 2570),
    "m": (285, 1020, 2110),
    "o": (483, 893, 2330),
    "u": (366, 730, 2090),
    "b": (525, 1420, 2110),
}


def unit(x):
    return x / max(1e-7, np.max(np.abs(x)))


def takes(name):
    """'frankie_gulp#3' is take 3 of frankie_gulp: same shape, different pitch, pace and breath."""
    base, _, k = name.partition("#")
    lines = LINES[base]
    if not k:
        return lines
    k = int(k)
    j = rng(name)
    pitch = 1 + 0.07 * np.sin(1.9 * k)
    pace = 1 + 0.09 * np.cos(1.3 * k)
    air = 0.05 * np.sin(2.7 * k)
    return [
        (a * pace, d * pace, v, [p * pitch * (1 + 0.03 * j.normal()) for p in ps], w, min(0.95, max(0.0, f + air)))
        for a, d, v, ps, w, f in lines
    ]


@lru_cache(None)
def speak(name):
    r = rng(name)
    lines = takes(name)
    result = clock(max(a + b for a, b, *_ in lines)) * 0
    size = {"frankie": 1.19, "leo": 0.81, "coco": 0.85, "ginger": 1.08}.get(
        name.split("_")[0], 1
    )
    for a, d, v, pitches, weight, air in lines:
        t = clock(d)
        f = np.interp(t, np.linspace(0, d, len(pitches)), pitches)
        f *= (
            1
            + 0.016 * np.sin(TAU * 6 * t)
            + 0.022 * np.interp(t, t[::504], r.normal(size=len(t[::504])))
        )
        phase = TAU * np.cumsum(f) / SR
        source = sum(np.sin(i * phase + 0.045 * i) * i ** (-1.1) for i in range(1, 26))
        source *= 1 + 0.08 * np.sin(0.5 * phase)
        breath = unit(band(r.normal(size=len(t)), 190, 5200))
        excitation = source * (1 - air) + breath * (air * 2.5 + 0.095)
        tone = np.zeros(len(t))
        for freq, amp in zip(
            FORMANTS[v], (1, 0.23, 0.09) if v == "m" else (1, 0.68, 0.32)
        ):
            b, c = iirpeak(freq * size, 5, fs=SR)
            tone += amp * unit(lfilter(b, c, excitation))
        tone = unit(tone + 0.17 * excitation + 0.31 * air * breath)
        if v == "m":
            tone = unit(tone + 0.36 * np.sin(phase))
        env = np.sin(np.pi * t / d) ** 0.6
        i = round(a * SR)
        n = min(len(result) - i, len(t))
        result[i : i + n] += (tone * weight * env)[:n]
    return 0.72 * unit(band(result, 65, 7800))
