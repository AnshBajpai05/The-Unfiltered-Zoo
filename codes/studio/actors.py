"""Local hand-drawn vector rigs. Eyelids mask fixed eyeballs. Paw targets drive the sleeves."""

import math as m

import skia as sk

from .ink import blink, ink, paper, pulse, ramp

skin = (-32, -100, 26, 85, "e4ed64", "adbd23", "758521")
olive = (-80, -25, 40, 90, "687733", "354422", "212818")
gold = (-45, -75, 18, 85, "ffcc5c", "ffa329", "d96412")


def eyes(d, gaze, lid, shock):
    d.e(0, 0, 49, 51, "889619", 4)
    white = d.e(0, 2, 45, 46, (0, -43, 0, 39, "ffdfad", "fff8e8", "fff5dc"), 3)
    with d.clip(white):
        u, v = gaze
        r = 18 - 8 * shock
        d.e(u, v, r, r + 2, "271616")
        d.e(u - 4, v - 5, 3, 3, "fffcee")
        d.e(u + 4, v + 4, 1.5, 1.5, "ffe1b9")
        y = -51 + lid * 103
        d.p(
            sk.Path()
            .moveTo(-57, -56)
            .lineTo(57, -56)
            .lineTo(57, y - 6)
            .quadTo(4, y + 5, -57, y + 6)
            .close(),
            (-20, -44, 12, 38, "ccd73a", "9cab1d"),
            4,
        )
    if lid > 0.93:
        d.l((-34, 28, 0, 44, 31, 26), 3)
    d.l((-40, -22, -26, -48, 1, -46), 3, "fff09a")


def frankie(d, t, x, y, tilt, mouth, squash):
    up = ramp(t, 0.87, 1.03)
    panic = pulse(t, 1.12, 1.31, 2.34, 2.55)
    caught = pulse(t, 3.82, 4.05, 5.63, 5.98)
    smug = ramp(t, 5.66, 6.06)
    shut = blink(t, 0.38, 1.53, 3.01, 5.27, 5.58, 7.83, 9.53)
    glance = (
        pulse(t, 0.88, 1.02, 1.36, 1.5)
        + pulse(t, 2.81, 2.94, 3.18, 3.27)
        + pulse(t, 3.75, 3.95, 5.28, 5.4)
        + pulse(t, 5.63, 5.78, 7.92, 8.02)
    )
    shock = max(panic, caught)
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
            for side in (-1, 1):
                with d.at(108 * side, 25, 0, side, 1):
                    d.e(0, 9, 17, 6, "60e48336")
                    for a, b, r in [(-4, -4, 4), (6, -10, 5), (12, 0, 3), (-9, 3, 2)]:
                        d.e(a, b, r, r * 0.9, "807d8719")
        d.p(head, None, 5)
        for s in [-1, 1]:
            with d.at(63 * s, -33, 5 * s - 3):
                eyelid = (0.42 * (1 - up) + 0.18 * up + 0.18 * smug) * (1 - shock)
                eyes(
                    d,
                    (
                        glance * 22 + 3 - s * 4,
                        13 - 21 * glance - 7 * shock - 10 * smug * glance,
                    ),
                    eyelid + (1 - eyelid) * shut,
                    shock,
                )
                with d.at(0, -57 - 7 * shock, (-14 * shock + 15 * smug) * s):
                    d.p("M -24 3 Q -10 -11 17 -5 Q 26 -2 21 1 Q -3 -4 -24 3", ink)
            d.e(s * 9, 9, 2.6, 3.8, "533518")
        # The lip contour, not just the volume, changes between vowels.
        smile = 1 - up + smug
        w = 46 + 15 * smile - 34 * shock
        a = 43 - 9 * smile + 9 * shock
        b = 41 + 25 * smile - 8 * shock
        gape = 2 + mouth * 39 + 25 * caught * (1 - shut)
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


def hoodie(d, x, y, angle):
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
            d.l((s * 24, 14, s * 28, 21, s * 33, 56), 7)
            d.l((s * 24, 14, s * 28, 21, s * 33, 56), 4, paper)
            d.r(s * 33 - 3, 51, 7, 11, 3, "d49445", 1.5)


def arm(d, x, y, u, v, bow, lion=False):
    # Two segments joined at an elbow, with overlap at the cuff.
    mid = ((x + u) / 2 + bow, (y + v) / 2 + 22)
    color = "e88a23" if lion else "485629"
    d.l((x, y, *mid, u, v), 49, ink)
    d.l((x, y, *mid, u, v), 41, color)
    d.l(
        (x - 5, y - 10, mid[0], mid[1] - 14, u, v - 9),
        6,
        "ffc054" if lion else "727f39",
    )
    if not lion:
        with d.at(u, v, m.degrees(m.atan2(v - mid[1], u - mid[0]))):
            d.r(-29, -24, 27, 48, 8, "384322", 3.5)
            for i in range(5):
                d.l((-23, -16 + i * 8, -12, -16 + i * 8), 2, "637332")


def paw(d, x, y, a=0, press=0, lion=False):
    with d.at(x, y, a):
        d.e(0, 0, 35, 26, gold if lion else skin, 4)
        for j in (-1, 0, 1):
            h = 13 + (5 if j == 0 else 0) + press * (3 if j == 0 else -3)
            d.e(
                j * 20,
                h,
                12,
                14 - press * 2,
                (-6, 0, 1, 31, "ffcc69", "e79931")
                if lion
                else (0, -6, 0, 30, "d6e250", "95ad28"),
                3,
            )
            d.l((j * 20 - 5, h - 3, j * 20 - 3, h - 6), 2, "fff4a0")


def leo(d, x, y, t, mouth):
    weary = ramp(t, 8.12, 8.51)
    with d.at(x, y, -7 + 10 * ramp(t, 3.66, 4.26) + 13 * weary):
        # Separate tufts rather than a ring of identical lobes.
        mane = "M -30 -108 Q -46 -121 -78 -108 L -61 -101 Q -103 -99 -120 -52 L -106 -61 Q -136 -25 -136 16 L -120 4 Q -135 38 -109 77 L -105 58 Q -91 98 -52 111 L -55 99 Q -32 129 5 132 L 0 122 Q 54 129 82 92 L 74 111 Q 115 89 121 46 L 127 66 Q 144 29 122 -9 L 137 0 Q 132 -44 98 -73 L 119 -68 Q 90 -110 40 -103 Q 51 -117 69 -116 Q 39 -131 6 -116 Q -23 -135 -47 -126 Z"
        d.p(mane, (-35, -127, 45, 105, "ba6327", "823817", "4f2016", "351720"), 5)
        for s in (-1, 1):
            with d.at(0, 0, 0, s, 1):
                d.p(
                    "M 58 -87 Q 87 -79 100 -51 Q 84 -67 81 -59 Q 40 -44 58 -87",
                    "d97a29",
                )
                d.p(
                    "M 82 -43 Q 117 -21 120 3 L 103 -12 Q 119 9 103 56 Q 99 27 72 18 Z",
                    "a04a1d",
                )
                d.p("M 78 27 Q 99 73 70 91 L 70 79 Q 52 107 20 108 L 33 73 Z", "692610")
                d.e(s * 0 + 75, -49, 27, 29, gold, 4)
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
                closed = max(blink(t, 3.35, 6.78), weary)
                shape = d.e(0, 0, 26, 23, "fff5d8", 3)
                with d.clip(shape):
                    d.e(-10, 3 + 8 * pulse(t, 3.16, 3.42, 4.72, 4.93), 10, 13, ink)
                    d.e(-13, 0, 2, 2, "fffceb")
                    z = -5 + 31 * closed
                    d.p(
                        sk.Path()
                        .moveTo(-30, -29)
                        .lineTo(30, -29)
                        .lineTo(30, z - s * 4)
                        .lineTo(-30, z + s * 4)
                        .close(),
                        "ed932a",
                        4,
                    )
                if closed > 0.95:
                    d.l((-20, 6, 0, 17, 20, 6), 4)
                lift = 16 * int(s == 1) * pulse(t, 3.91, 4.28, 7.92, 8.18)
                with d.at(0, -31 - lift, -11 * s):
                    d.p(
                        "M -26 -2 Q -12 -10 18 -8 Q 26 -8 25 -1 Q 20 5 -8 0 L -26 1",
                        "693219",
                        2,
                    )
        d.e(-9, 56, 11 + 5 * mouth, 10 * mouth + 0.4, "3b1821")
        d.l((-29, 59, -13, 46, 10, 56), 3.5)
        for s in [-1, 1]:
            d.e(
                -9 + s * 20,
                33,
                28,
                19,
                (0, 10, 0, 52, "ffeeb9", "ffc470"),
                2.5,
                "b26926",
            )
            for i in range(3):
                d.e(-9 + s * (25 + 6 * (i % 2)), 28 + i * 6, 1.6, 1.6, "76401d")
                d.l(
                    (-9 + s * 42, 31 + 6 * i, s * 67, 26 + i * 8, s * 89, 30 + 13 * i),
                    1.6,
                )
        d.p("M -31 18 Q -13 7 14 16 Q 18 24 -9 34 Q -25 30 -31 18", "402020", 3)
        d.l((-22, 19, -14, 16, -6, 18), 2, "97503b")
        with d.at(40, -118, 13):
            d.p(
                "M -28 0 L -39 -38 L -12 -22 L -3 -51 L 12 -22 L 36 -41 L 27 0 Z",
                gold,
                4,
            )
            d.r(-30, -7, 60, 10, 4, "ffdb68", 3)
            for a, b in [(-39, -38), (-3, -51), (36, -41)]:
                d.e(a, b, 4, 4, "ffd85f", 2)
            d.e(0, -16, 4, 6, "b83e22", 1.5)
