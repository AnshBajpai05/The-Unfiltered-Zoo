"""One clock for V5, 26 seconds. 0-10 s keep V4's performance. 10-26 s are new.

 0.00  Frankie's phone: "How to look productive without working" (screen hook) or the POV caption.
10.00  Leo lowers his paw and checks the 5:59 clock. "Hm."
10.45  He sits beside Frankie. Both fake-type on one keyboard.
12.60  It turns into a typing battle. Each speeds up to outdo the other.
14.95  Dead stop. Both look at the loose plug. Leo flicks it off the desk. Frankie nods.
16.95  The clock. 5:59. Both stare at it, barely typing.
20.40  6:00. Ding. Both freeze.
20.90  Phones out, in sync. Snicker, chuckle.
22.10  Leo shows Frankie his phone. Same video.
24.80  The camera pushes into Frankie's phone, which is the first frame again.
"""

import math

from ..ink import pulse, ramp
from ..timing import KEYS as V4_KEYS
from ..timing import VOICES as V4_VOICES

FPS = 30
TOTAL = 26
SIT = (10.45, 10.95)
BATTLE = (12.6, 14.95)
STOP = 14.95
PLUG = (15.0, 15.9)      # close-up on the evidence
FLICK = (15.95, 16.7)    # Leo pushes it off the desk
STARE = (16.95, 20.35)
DING = 20.4
PHONES = 20.9
SHARE = (22.1, 24.8)
LEO_SCREEN = (22.45, 23.45)
LOOP_PUSH = 24.8


def _accelerate(start, end, step, floor, factor):
    out, t = [], start
    while t < end:
        out.append(round(t, 3))
        step = max(floor, step * factor)
        t += step
    return out


DUET = [round(11.0 + 0.128 * i, 3) for i in range(12)]
F_BATTLE = _accelerate(12.95, 14.88, 0.11, 0.074, 0.955)
F_STARE = [18.05, 19.1]
KEYS = V4_KEYS + DUET + F_BATTLE + F_STARE  # Frankie alternates paws through this list

LEO_KEYS = [11.08, 11.35, 11.61, 11.87, 12.12, 12.37] + _accelerate(12.6, 14.86, 0.2, 0.112, 0.93) + [18.55, 19.75]
ALL_KEYS = sorted(KEYS + LEO_KEYS)

VOICES = V4_VOICES + [
    (10.02, "leo_hmm", 0.82, 0.18),
    (13.55, "frankie_hum", 0.72, -0.12),
    (14.05, "leo_grunt", 0.8, 0.16),
    (15.2, "frankie_gulp#2", 0.7, -0.12),
    (16.72, "frankie_mhm#2", 0.66, -0.1),
    (20.48, "frankie_gasp#2", 0.7, -0.1),
    (21.05, "frankie_snicker", 0.8, -0.14),
    (21.3, "leo_chuckle", 0.86, 0.16),
    (23.55, "frankie_snicker#3", 0.84, -0.12),
    (23.78, "leo_chuckle#2", 0.9, 0.14),
]

# Things that shake the desk: the coffee ripples and the keyboard jumps.
IMPACTS = [1.83, 3.43, 7.36, 10.95, 13.4, 14.2, STOP, 16.55, DING]


def press(t, side):
    return max(
        pulse(t, k - 0.08, k - 0.008, k + 0.011, k + 0.085)
        for k in KEYS[int(side == 1) :: 2]
    )


def leo_press(t):
    return max(pulse(t, k - 0.1, k - 0.01, k + 0.015, k + 0.1) for k in LEO_KEYS)


def settle(t, a, b, over=0.12, freq=2.3, decay=7.0):
    """Ease from 0 to 1 between a and b, overshoot, then a damped wobble back to 1."""
    if t <= a:
        return 0.0
    if t < b:
        u = (t - a) / (b - a)
        return u * u * (3 - 2 * u) * (1 + over * u**3)
    s = t - b
    return 1 + over * math.cos(2 * math.pi * freq * s) * math.exp(-decay * s)


def windup(t, a0, a, b, back=0.14, **kw):
    """Anticipation: a small move the wrong way before the real move."""
    if a0 < t < a:
        return -back * math.sin(math.pi * (t - a0) / (a - a0))
    return settle(t, a, b, **kw)


def shake(t, at=IMPACTS, amp=1.0):
    """Sum of short decaying jolts after each desk impact."""
    out = 0.0
    for i in at:
        s = t - i
        if 0 <= s < 0.5:
            out += amp * math.sin(2 * math.pi * 11 * s) * math.exp(-9 * s)
    return out


def ripple_ages(t, at=IMPACTS, life=0.9):
    return [t - i for i in at if 0 <= t - i < life]


def keyboard_jolt(t):
    return max(press(t, -1), press(t, 1)) + leo_press(t) * 1.6


def phones_out(t):
    return ramp(t, PHONES - 0.02, PHONES + 0.3)


def clock_text(t):
    return "6:00" if t >= DING else "5:59"
