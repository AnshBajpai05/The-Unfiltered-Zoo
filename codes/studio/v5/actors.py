"""V5 rigs. Same drawings as V4 (studio/actors.py) with the ending's expressions and swinging hoodie strings."""

import skia as sk

from ..actors import eyes, gold, olive, skin
from ..ink import blink, ink, paper, pulse, ramp
from .timing import DING, PHONES, STOP


def frankie(d, t, x, y, tilt, mouth, squash):
    back = ramp(t, PHONES, PHONES + 0.25)  # back to the opening pose: the loop point
    up = ramp(t, 0.87, 1.03) * (1 - back)
    panic = pulse(t, 1.12, 1.31, 2.34, 2.55)
    caught = pulse(t, 3.82, 4.05, 5.63, 5.98)
    freeze = pulse(t, DING, DING + 0.06, PHONES - 0.12, PHONES + 0.04)
    stop = pulse(t, STOP, STOP + 0.06, 15.7, 15.95)
    stare = pulse(t, 17.0, 17.3, 20.3, 20.4)  # watching the clock
    smug = ramp(t, 5.66, 6.06) * (1 - back) * (1 - stare)
    side = pulse(t, 10.55, 10.7, 11.02, 11.18)  # side-eye as Leo sits down
    rival = pulse(t, 12.75, 12.9, 13.05, 13.2)  # game on
    hum = pulse(t, 13.5, 13.65, 14.8, 14.95)  # smug speed-typing
    plug = pulse(t, 15.0, 15.15, 15.85, 16.0)
    follow = pulse(t, 16.0, 16.15, 16.55, 16.7)  # watches the plug go over the edge
    share = pulse(t, 22.15, 22.35, 24.6, 24.8)
    laugh = pulse(t, 23.5, 23.6, 24.3, 24.6)
    shut = blink(t, 0.38, 1.53, 3.01, 5.27, 5.58, 7.83, 9.53, 10.38, 11.62, 12.28, 17.8, 19.4, 21.8)
    glance = (
        pulse(t, 0.88, 1.02, 1.36, 1.5)
        + pulse(t, 2.81, 2.94, 3.18, 3.27)
        + pulse(t, 3.75, 3.95, 5.28, 5.4)
        + pulse(t, 5.63, 5.78, 7.92, 8.02)
    )
    shock = max(panic, caught, freeze, 0.7 * stop)
    with d.at(x, y, tilt, 1 + 0.035 * squash, 1 - 0.08 * squash):
        head = "M -117 -10 C -135 -96 -39 -131 -3 -74 C 41 -136 131 -92 119 -14 Q 159 33 114 68 C 55 111 -47 101 -108 73 Q -162 44 -117 -10 Z"
        outline = d.p(head, skin)
        with d.clip(outline):
            d.p("M -156 0 Q -112 103 99 51 L 162 23 L 149 113 L -140 110 Z", "62788616")
            d.p(
                "M -128 51 C -74 0 80 5 123 62 Q 92 118 -46 104 Z",
                (0, 20, 0, 94, "fff2bb", "ffd998", "e8a762"),
            )
            d.p("M -109 65 Q 0 107 118 58 Q 60 122 -86 98 Z", "9bc88646")
            for s in (-1, 1):
                with d.at(108 * s, 25, 0, s, 1):
                    d.e(0, 9, 17, 6, "60e48336")
                    for a, b, r in [(-4, -4, 4), (6, -10, 5), (12, 0, 3), (-9, 3, 2)]:
                        d.e(a, b, r, r * 0.9, "807d8719")
        d.p(head, None, 5)
        for s in [-1, 1]:
            with d.at(63 * s, -33, 5 * s - 3):
                eyelid = (0.42 * (1 - up) + 0.18 * up + 0.18 * smug) * (1 - shock)
                for amount, level in ((side, 0.45), (stare, 0.5), (laugh, 0.58)):
                    eyelid = eyelid * (1 - amount) + level * amount
                eyelid += 0.3 * hum
                eyes(
                    d,
                    (
                        glance * 22 + 3 - s * 4 + 25 * side + 18 * rival + 20 * plug
                        + 26 * follow - 20 * stare + 22 * share,
                        13 - 21 * glance - 7 * shock - 10 * smug * glance - 4 * side
                        - 2 * rival + 14 * plug + 10 * follow + 16 * stare + 4 * share,
                    ),
                    min(1, eyelid + (1 - eyelid) * shut),
                    shock,
                )
                brow = (-14 * shock + 15 * smug + 12 * side - 16 * rival + 10 * hum) * s
                with d.at(0, -57 - 7 * shock - 5 * freeze, brow):
                    d.p("M -24 3 Q -10 -11 17 -5 Q 26 -2 21 1 Q -3 -4 -24 3", ink)
            d.e(s * 9, 9, 2.6, 3.8, "533518")
        smile = 1 - up + smug + 0.5 * side + 0.6 * hum + 0.8 * laugh - 0.6 * rival - 0.5 * plug
        w = 46 + 15 * smile - 34 * shock
        a = 43 - 9 * smile + 9 * shock
        b = 41 + 25 * smile - 8 * shock
        gape = 2 + mouth * 39 + 25 * caught * (1 - shut) + 14 * freeze + 10 * laugh
        lip = (
            sk.Path()
            .moveTo(-w, a)
            .quadTo(0, b, w, a - 6 * smug)
            .quadTo(0, b + gape, -w, a)
            .close()
        )
        d.p(lip, "461920", 3)
        with d.clip(lip):
            d.e(-1, (a + b) / 2 + gape * 0.44 + 5, w * 0.62, 10, "f48a75")
        if smile > 0.6:
            d.l((-w - 3, a + 5, -w - 5, a - 2, -w + 5, a - 5), 2.5)
        if 4 < t < 6.2:
            with d.at(-114, 10 + 32 * ramp(t, 4, 6.15)):
                d.p("M 0 -11 Q -15 9 0 12 Q 14 8 0 -11", "9addf2", 2)
                d.e(-2, 4, 2, 3, "ffffff")


def hoodie(d, x, y, angle, swing=0.0):
    """swing: degrees. The drawstrings hang from their eyelets and lag behind the body."""
    with d.at(x, y, angle):
        d.p(
            "M -107 93 Q -106 23 -81 4 Q -144 -20 -102 -64 Q 0 -97 104 -61 Q 147 -20 89 11 Q 112 35 108 103 Z",
            olive,
            5,
        )
        d.p(
            "M -94 -39 Q -87 -5 -13 5 L 0 26 Q 14 1 93 -12 Q 68 13 14 18 L 0 42 Q -3 14 -70 12 Z",
            "222719",
        )
        d.l((-101, -28, -96, -3, -39, 1), 3, "92a24f")
        d.l((-54, 86, -43, 62, 45, 62, 54, 88), 3, "1f2818")
        for s in [-1, 1]:
            d.e(s * 24, 13, 6, 6, "b99555", 2)
            with d.at(s * 24, 14, swing * (1 + 0.25 * s)):
                d.l((0, 0, s * 4, 7, s * 9, 42), 7)
                d.l((0, 0, s * 4, 7, s * 9, 42), 4, paper)
                d.r(s * 9 - 3, 37, 7, 11, 3, "d49445", 1.5)


def leo(d, x, y, t, mouth):
    unrub = ramp(t, 9.9, 10.35)
    weary = ramp(t, 8.12, 8.51) * (1 - unrub)
    clock_look = pulse(t, 10.0, 10.18, 10.62, 10.8) + pulse(t, 17.0, 17.3, 20.3, 20.4)
    keys_look = pulse(t, 11.0, 11.2, 12.5, 12.6)
    battle = pulse(t, 12.6, 12.8, 14.8, 14.95)
    rival = pulse(t, 13.15, 13.3, 13.5, 13.65)
    plug = pulse(t, 15.0, 15.15, 16.6, 16.75)
    conspire = pulse(t, 16.6, 16.72, 16.9, 17.0)
    freeze = pulse(t, DING, DING + 0.06, PHONES - 0.12, PHONES + 0.04)
    lean = pulse(t, 22.1, 22.3, 23.4, 23.6)
    phone_look = ramp(t, PHONES + 0.1, PHONES + 0.35) * (1 - lean)
    chuckle = max(pulse(t, 21.25, 21.35, 21.9, 22.1), pulse(t, 23.7, 23.8, 24.5, 24.75))
    tilt = -7 + 10 * ramp(t, 3.66, 4.26) + 13 * weary - 9 * unrub + 5 * phone_look - 6 * rival - 8 * lean
    with d.at(x, y, tilt):
        mane = "M -30 -108 Q -46 -121 -78 -108 L -61 -101 Q -103 -99 -120 -52 L -106 -61 Q -136 -25 -136 16 L -120 4 Q -135 38 -109 77 L -105 58 Q -91 98 -52 111 L -55 99 Q -32 129 5 132 L 0 122 Q 54 129 82 92 L 74 111 Q 115 89 121 46 L 127 66 Q 144 29 122 -9 L 137 0 Q 132 -44 98 -73 L 119 -68 Q 90 -110 40 -103 Q 51 -117 69 -116 Q 39 -131 6 -116 Q -23 -135 -47 -126 Z"
        d.p(mane, (-35, -127, 45, 105, "ba6327", "823817", "4f2016", "351720"), 5)
        for s in (-1, 1):
            with d.at(0, 0, 0, s, 1):
                d.p("M 58 -87 Q 87 -79 100 -51 Q 84 -67 81 -59 Q 40 -44 58 -87", "d97a29")
                d.p("M 82 -43 Q 117 -21 120 3 L 103 -12 Q 119 9 103 56 Q 99 27 72 18 Z", "a04a1d")
                d.p("M 78 27 Q 99 73 70 91 L 70 79 Q 52 107 20 108 L 33 73 Z", "692610")
                d.e(75, -49, 27, 29, gold, 4)
                d.e(74, -48, 16, 19, "91421f", 3)
        d.p(
            "M -83 -14 C -79 -88 -26 -83 2 -70 C 39 -85 79 -56 79 -9 L 89 7 L 78 4 Q 78 26 90 37 L 73 36 Q 50 86 -3 80 Q -71 78 -80 37 L -93 41 L -83 18 L -94 23 Z",
            gold,
            4,
        )
        d.p(
            "M -70 -55 Q -41 -106 4 -77 Q -9 -95 6 -105 Q 7 -90 21 -89 Q 58 -98 75 -60 Q 46 -77 15 -62 Q -3 -53 -9 -64 Q -33 -78 -70 -55",
            "a84c1b",
            3,
        )
        d.l((-47, -79, -26, -87, -9, -75), 3, "ee903e")
        d.p(
            "M -51 43 Q -2 8 46 39 Q 51 82 1 91 L -5 83 L -19 90 Q -55 75 -51 43",
            (0, 31, 0, 88, "ffe7ab", "eca456"),
            3,
        )
        for s in [-1, 1]:
            with d.at(s * 33 - 6, -8, 4 * s):
                closed = max(blink(t, 3.35, 6.78, 11.3, 17.6, 19.3, 22.9), weary, 0.42 * battle, 0.5 * chuckle) * (1 - freeze)
                shape = d.e(0, 0, 26, 23, "fff5d8", 3)
                with d.clip(shape):
                    d.e(
                        -10 - 7 * clock_look + 3 * phone_look - 8 * rival - 8 * conspire + 6 * plug - 8 * lean,
                        3 + 8 * pulse(t, 3.16, 3.42, 4.72, 4.93) + 9 * clock_look + 9 * phone_look
                        + 8 * keys_look + 9 * plug - 4 * freeze,
                        10 - 3 * freeze,
                        13 - 3 * freeze,
                        ink,
                    )
                    d.e(-13, 0, 2, 2, "fffceb")
                    z = -5 + 31 * closed - 6 * freeze
                    d.p(
                        sk.Path().moveTo(-30, -29).lineTo(30, -29).lineTo(30, z - s * 4).lineTo(-30, z + s * 4).close(),
                        "ed932a",
                        4,
                    )
                if closed > 0.95:
                    d.l((-20, 6, 0, 17, 20, 6), 4)
                lift = 16 * int(s == 1) * pulse(t, 3.91, 4.28, 7.92, 8.18) + 13 * freeze + 7 * clock_look - 6 * battle
                with d.at(0, -31 - lift, (-11 - 12 * battle) * s):
                    d.p("M -26 -2 Q -12 -10 18 -8 Q 26 -8 25 -1 Q 20 5 -8 0 L -26 1", "693219", 2)
        d.e(-9, 56, 11 + 5 * mouth + 4 * chuckle, 10 * mouth + 0.4 + 5 * freeze, "3b1821")
        d.l((-29, 59 - 7 * chuckle, -13, 46 + 9 * chuckle, 10, 56 - 7 * chuckle), 3.5)
        for s in [-1, 1]:
            d.e(-9 + s * 20, 33 - 3 * chuckle, 28, 19, (0, 10, 0, 52, "ffeeb9", "ffc470"), 2.5, "b26926")
            for i in range(3):
                d.e(-9 + s * (25 + 6 * (i % 2)), 28 + i * 6, 1.6, 1.6, "76401d")
                d.l((-9 + s * 42, 31 + 6 * i, s * 67, 26 + i * 8, s * 89, 30 + 13 * i), 1.6)
        d.p("M -31 18 Q -13 7 14 16 Q 18 24 -9 34 Q -25 30 -31 18", "402020", 3)
        d.l((-22, 19, -14, 16, -6, 18), 2, "97503b")
        with d.at(40, -118 - 10 * freeze, 13 + 9 * freeze):  # the crown jumps at the ding
            d.p("M -28 0 L -39 -38 L -12 -22 L -3 -51 L 12 -22 L 36 -41 L 27 0 Z", gold, 4)
            d.r(-30, -7, 60, 10, 4, "ffdb68", 3)
            for a, b in [(-39, -38), (-3, -51), (36, -41)]:
                d.e(a, b, 4, 4, "ffd85f", 2)
            d.e(0, -16, 4, 6, "b83e22", 1.5)
