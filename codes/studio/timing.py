"""One clock for the two rigs, Foley and rewindable shot previews."""

from .ink import pulse

FPS = 30
TOTAL = 10
# Time, expression, relative level, stereo position
VOICES = [
    (0.07, "frankie_snicker", 0.85, -0.14),
    (1.18, "frankie_gasp", 0.92, -0.1),
    (2.48, "frankie_busy", 0.62, -0.1),
    (4.14, "leo_question", 0.94, 0.2),
    (5.06, "frankie_gulp", 0.79, -0.12),
    (6.56, "frankie_mhm", 0.8, -0.1),
    (8.42, "leo_sigh", 0.88, 0.16),
]
KEYS = [
    1.87,
    2.01,
    2.15,
    2.26,
    2.4,
    2.58,
    2.71,
    2.82,
    2.95,
    3.04,
    3.15,
    3.24,
    3.36,
    3.44,
    3.54,
    3.64,
    3.73,
    3.83,
    7.91,
    8.04,
    8.15,
    8.25,
    8.32,
    8.42,
    8.53,
    8.6,
    8.72,
    8.79,
    8.88,
    8.96,
    9.05,
    9.13,
    9.21,
    9.31,
    9.39,
    9.48,
    9.57,
    9.66,
    9.75,
    9.85,
    9.94,
]


def press(t, side):
    return max(
        pulse(t, k - 0.08, k - 0.008, k + 0.011, k + 0.085)
        for k in KEYS[int(side == 1) :: 2]
    )
