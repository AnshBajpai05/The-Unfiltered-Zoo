"""Unplugged. One continuous performance and a top-down insert with shared key timing."""

import math as m
from pathlib import Path

import skia as sk

from .actors import arm, frankie, gold, hoodie, leo, paw
from .ink import Pen, ink, paper, pulse, ramp
from .timing import press

ROOT = Path(__file__).resolve().parents[2]


def office(d):
    d.r(-50, -50, 650, 1100, 0, (0, 22, 0, 680, "192034", "384356", "324451"))
    d.r(6, 30, 476, 454, 16, "152136", 7)
    d.r(14, 42, 460, 413, 6, (0, 50, 0, 455, "485986", "a77a93", "ffb575", "ffe599"))
    for r, c in [(115, "24ffb061"), (85, "41ffbc63"), (60, "ffffdda0")]:
        d.e(117, 277, r, r, c)
    for x, y in [(12, 175), (107, 224), (323, 145), (228, 248)]:
        d.p(
            sk.Path()
            .moveTo(x, y)
            .quadTo(x + 17, y - 9, x + 31, y - 6)
            .quadTo(x + 55, y - 20, x + 77, y - 4)
            .lineTo(x + 128, y)
            .close(),
            "6affe2b9",
        )
    for j in range(2):
        for i in range(11):
            x = 14 + 42 * i
            y = 296 + 49 * j + 40 * m.sin(i * 76 + j * 554)
            d.r(x, y, 42, 455 - y, 1, ["a06b6580", "555374"][j])
            for k in range(3):
                for f in range(4):
                    if (i * k + f) % 3:
                        d.r(x + 5 + k * 12, y + 11 + f * 17, 6, 8, 1, "8bffcc7b")
    for x in (47, 222, 420):
        d.r(x, 40, 11, 425, 1, "34324b")
    for y in range(44, 137, 22):
        d.r(10, y, 475, 14, 2, "302e47")
        d.l((11, y + 13, 472, y + 13), 2, "956568")
    d.r(0, 451, 499, 25, 2, "232739")
    d.l((0, 452, 492, 452), 4, "c58b76")
    d.r(0, 475, 540, 193, 4, (-30, 464, 460, 631, "875451", "4d3744", "24283b"))
    for x, y in [(43, 504), (99, 512), (472, 517)]:
        with d.at(x, y, 7 * m.sin(x)):
            d.r(-25, 0, 50, 52, 1, "f3b760" if x == 43 else "e08160")
            for j in range(3):
                d.l((-17, 13 + 7 * j, 7 + 3 * j, 12 + 7 * j), 2, "a9664c")
    for x in (0, 500):
        with d.at(x, 440):
            for i in range(-2, 3):
                with d.at(0, 0, 22 * i):
                    d.p("M 0 1 Q -32 -39 1 -97 Q 22 -52 0 1", "3f6760", 2, "203144")
                    d.l((0, -9, -6, -42, 0, -85), 2, "83945c")
            d.p("M -32 -25 L 29 -25 L 23 12 L -23 12 Z", "a55741", 3)
    d.r(30, 358, 294, 340, 71, "282333", 5)
    d.r(40, 363, 275, 301, 66, "644754", 3)
    d.r(52, 376, 251, 254, 52, "423446", 2)


def desk(d):
    d.r(-40, 616, 635, 400, 0, (0, 615, 0, 902, "f9b86c", "c77748", "7c3b34"), 5)
    d.l((0, 621, 540, 621), 3, "ffd091")
    for j in range(24):
        x = (j * 99) % 586 - 55
        y = 623 + j * 9
        d.l((x, y, x + 52, y - 4, x + 102, y + 3, x + 184, y), 1.3, "658c4330")
    d.r(37, 631, 411, 129, 23, "a65639")
    d.r(37, 627, 411, 128, 22, "36444d", 3)
    d.r(42, 632, 401, 118, 19, None, 1, "88928c")
    d.r(-10, 816, 560, 18, 2, "5a302b", 4)
    d.r(-10, 834, 560, 160, 2, "663632")
    d.r(72, 847, 395, 106, 8, "8b4a36", 3)
    d.r(212, 862, 116, 15, 6, "432a29", 2)
    with d.at(443, 801, -8):
        d.r(-41, -30, 85, 86, 2, "ffce6a")
        d.p("M 16 56 L 44 27 L 44 56 Z", "d99548")
        for y in (-13, 0, 13):
            d.r(-31, y, 7, 7, 1, None, 1, "63333a")
            d.l((-17, y + 3, 19, y + 3), 1.5, "ac5d46")
            d.l((-31, y + 4, -26, y + 7, -21, y - 4), 1.5, "476347")
    # Digital clock on the front corner
    d.r(95, 764, 106, 46, 8, "352131", 3)
    d.r(101, 770, 94, 32, 6, "1c202a")
    for j in range(3):
        with d.at(112 + j * 26 + (j > 0) * 6, 776):
            for seg in [
                (0, 0, 11, 0),
                (0, 1, 0, 9),
                (0, 10, 11, 10),
                (11, 10, 11, 20),
                (11, 20, 0, 20),
            ] + ([(11, 0, 11, 10)] if j == 2 else []):
                d.l(seg, 2.6, "ffa657")
    for y in [781, 791]:
        d.e(133, y, 1.5, 1.5, "ffba61")
    with d.at(16, 657, -3):
        d.e(0, 2, 50, 8, "70351c23")
        d.e(35, -40, 19, 21, None, 12, ink)
        d.e(35, -40, 19, 21, None, 6, paper)
        d.r(-34, -74, 68, 72, 13, (0, -60, 33, -60, "fff0c3", "deb076"), 3)
        d.e(0, -71, 34, 8, "7c4224", 3)
        d.e(0, -29, 11, 7, "444a2b")
        for i in [-1, 0, 1]:
            d.e(i * 10, -43 + abs(i) * 4, 4, 5, "444a2b")
        for x in [-10, 3]:
            d.l((x, -84, x + 12, -107, x - 14, -106, x + 4, -126), 3, "99ffefd0")


def keyboard(d, t):
    d.r(-135, -35, 270, 85, 11, "211d2b", 3)
    d.r(-135, -39, 270, 79, 10, "aaa3a2", 3)
    for j in range(3):
        for i in range(11):
            if j == 2 and 2 < i < 8:
                continue
            space = j == 2 and i == 2
            x = -125 + i * 23
            y = -32 + j * 23
            w = 111 if space else 19
            down = max(
                [press(t, s) for s in [-1, 1] if i == (8 if s == 1 else 2) and j == 1]
                + [0]
            )
            d.r(x, y, w, 20, 4, "5a4850", 1.3)
            d.r(
                x,
                y + down * 3,
                w,
                16,
                4,
                "ff9158" if i == 10 or i + j == 0 else "fff0d0",
                1.4,
            )
            if not space:
                d.l((x + 6, y + 6 + down * 3, x + 11, y + 6 + down * 3), 1.3, "966b54")
    d.e(125, -35, 1.5, 1.5, "722c33")


def phone(d):
    d.r(-33, -59, 66, 118, 10, "2e2a43", 4)
    d.r(-30, -57, 60, 111, 9, (-30, -56, 27, 40, "78d8cb", "249698", "155363"), 2)
    d.r(-26, -52, 25, 29, 6, "163840", 1.5)
    for i in range(2):
        d.e(-17, -44 + 12 * i, 5, 5, "151427", 1, "99f7ea")
    d.e(-7, -38, 2, 2, paper)
    d.p(
        "M -12 3 L -15 -10 L -5 -6 Q 1 -9 5 -6 L 16 -10 L 13 4 Q 12 14 0 14 Q -11 14 -12 3",
        "fff8cb",
        1.6,
    )
    for s in [-1, 1]:
        d.l((s * 4, 2, s * 9, 1), 2)
    d.e(0, 5, 2, 1, ink)


def insert(d, t):
    # A separate top-down desk drawing. The phone lands next to the keyboard.
    d.r(-30, -30, 630, 1050, 0, (-10, 200, 600, 720, "ffbf76", "af5942"))
    for i in range(20):
        d.l((0, i * 51, 538, i * 51 + 13), 1.6, "678d5032")
    d.r(-25, 248, 605, 465, 32, "33444e", 7)
    d.r(-17, 258, 583, 442, 26, None, 2, "879689")
    with d.at(107, 148):
        d.e(61, 0, 24, 14, None, 12, ink)
        d.e(61, 0, 24, 14, None, 6, paper)
        d.e(0, 0, 61, 61, paper, 4)
        d.e(0, 0, 52, 52, "572a20", 4)
        d.l((-38, 18, -14, 54, 33, 33), 6, "b56737")
    q = ramp(t, 1.55, 1.91)
    with d.at(299 - q * 193, 60 + q * 356, 41 - 53 * q, 1.82 - 0.59 * q):
        d.r(-31, -49, 70, 118, 9, "59201723")
        phone(d)
    for i in range(5):
        with d.at(98 + 81 * i, 788, 4 * i - 10):
            d.r(-28, 0, 57, 61, 2, "e99856" if i % 2 else "ffcf73", 2)
            for j in range(3):
                d.l((-16, 13 + j * 9, 9 + j * 3, 12 + j * 9), 2, "975b46")
    with d.at(416, 447, 3, 1.66):
        keyboard(d, t)
        for s in [-1, 1]:
            a = press(t, s)
            y = 28 + 66 * (1 - ramp(t, 1.65 + 0.08 * s, 1.87 + 0.08 * s)) + 9 * (1 - a)
            x = s * 68 + 6 * m.sin(t * 25)
            arm(d, x + s * 27, 356, x, y, 7 * s)
            paw(d, x, y, 180 - 8 * s, a)


def lead(d, t, voice):
    lean = ramp(t, 2.05, 3.07)
    tired = ramp(t, 8.18, 8.69)
    x = 635 - 266 * lean
    y = (
        319
        + 10 * m.cos(t * 14) * (1 - lean)
        + 16 * ramp(t, 3.05, 3.48)
        + 28 * tired
        - 14 * pulse(t, 4.02, 4.34, 4.73, 5.08)
    )
    with d.at(x, y):
        d.p("M -73 60 Q 0 20 90 62 Q 161 123 148 374 L -89 361 Z", gold, 4)
        d.p("M -49 92 Q 24 84 46 160 L 64 350 L -50 350 Z", "ffcc80", 3)
        d.p("M 56 181 Q 104 210 102 337 L 140 347 Q 151 203 86 121 Z", "bd5e1a")
        for k in range(3):
            d.l((73, 198 + k * 8, 86, 195 + k * 9), 2, "8f451b")
    leo(d, x, y, t, voice)
    return x, y


def frame_actor(d, t, mouth, lv):
    lx, ly = lead(d, t, lv)
    hide = ramp(t, 1.28, 1.61)
    start = ramp(t, 1.1, 1.32)
    shocked = pulse(t, 3.81, 4.08, 5.7, 6.08)
    nod = pulse(t, 6.45, 6.59, 6.64, 6.82) + pulse(t, 6.85, 6.99, 7, 7.16)
    x = 178 + 14 * (1 - start) - 13 * shocked + 13 * nod
    y = (
        425
        + 32 * (1 - start)
        + 8 * m.sin(24 * t) * (1 - start)
        - 15 * shocked
        + 12 * nod
        + 3 * (press(t, 1) + press(t, -1))
    )
    hoodie(d, x, 540 + 7 * nod, -2 + nod * 4)
    frankie(
        d,
        t,
        x,
        y,
        8 * (1 - start) - 6 * shocked + 6 * nod - 3,
        mouth,
        shocked + nod * 0.6,
    )
    desk(d)
    # Monitor back at the left of the desk, seen edge on.
    with d.at(-34, 460, -4):
        d.r(-67, -119, 118, 325, 12, "1a1928", 4)
        d.r(45, -112, 10, 298, 4, "94aaa4", 2)
    with d.at(211, 681):
        keyboard(d, t)
    if t > 1.58:
        with d.at(46, 708, -17, 0.61, 0.45):
            phone(d)
    lift = pulse(t, 3.44, 4.09, 6.75, 7.36)
    grab = pulse(t, 3, 3.44, 7.37, 7.74)
    u = 418 - 43 * lift
    v = 691 - 195 * lift + 3 * lift * m.sin(5 * t)
    for c, w in [(ink, 10), ("605167", 4)]:
        d.l((344, 679, 386, 672, 462 - 16 * lift, 800 - 210 * lift, u, v), w, c)
    if t > 2.2:
        a = u + 20 + 44 * (1 - grab)
        b = v - 10 - 98 * (1 - grab)
        a += lx - 369
        rub_time = ramp(t, 8.09, 8.51)
        if rub_time:
            a += (366 - a) * rub_time
            b += (367 + 10 * m.sin(9 * t) - b) * rub_time
        arm(d, lx + 102, ly + 168, a, b, 40, True)
        paw(d, a, b, 79 + 76 * ramp(t, 8.09, 8.51), 0, True)
    with d.at(u, v, -7):
        d.r(-14, -47, 28, 50, 5, "332c40", 3)
        d.r(-11, -70, 22, 24, 1, "ede2ca", 3)
        for s in [-1, 1]:
            d.r(s * 5 - 2, -64, 4, 6, 1, "493e45")
        for i in range(3):
            d.l((-8, -11 - 5 * i, 9, -11 - 5 * i), 1.7, "736178")
        if 4.04 < t < 4.43:
            for s in [-1, 0, 1]:
                d.l((s * 22, -80 + 10 * abs(s), s * 33, -94 + 12 * abs(s)), 4, "fff5ba")
    if t < 1.6:
        with d.at(154 - 54 * hide, 551 + 136 * hide, -12 + 20 * hide):
            phone(d)
    for s in [-1, 1]:
        p = press(t, s)
        a = 210 + 67 * s + 10 * m.sin(t * 14 + 2 * s)
        b = (
            609
            + 42 * p
            + 17 * pulse(t, 1.85, 1.93, 3.91, 4.05)
            + 17 * ramp(t, 7.83, 7.91)
        )
        if s == 1:
            reach = pulse(t, 6.1, 6.68, 7.4, 7.83)
            a += (u - 21 - a) * reach
            b += (v - 54 - b) * reach
        if t < 1.57:
            a = 154 + s * 41 - 54 * hide
            b = 573 + 130 * hide
        arm(d, x + s * 80, 551, a, b, s * (56 if a < 315 else -20))
        paw(d, a, b, -s * 95 * (1 - hide) - 16 * p, p)


class Office:
    def __init__(self):
        surf = sk.Surface(1080, 1920)
        c = surf.getCanvas()
        c.scale(2, 2)
        office(Pen(c))
        blurred = sk.Surface(1080, 1920)
        blurred.getCanvas().drawImage(
            surf.makeImageSnapshot(),
            0,
            0,
            sk.SamplingOptions(),
            sk.Paint(ImageFilter=sk.ImageFilters.Blur(5, 5)),
        )
        self.back = blurred.makeImageSnapshot()
        self.logo = sk.Image.open(str(ROOT / "pilots/wordmark.jpeg"))

    def draw(self, t, fr, le):
        surface = sk.Surface(1080, 1920)
        c = surface.getCanvas()
        c.scale(2, 2)
        d = Pen(c)
        if 1.56 <= t < 2.48:
            insert(d, t)
        else:
            if t < 1.56:
                cx, cy, z = 187, 461, 1.33 + 0.31 * ramp(t, 0.8, 1.36)
            elif t < 4.07:
                a = ramp(t, 3.39, 4.1)
                cx, cy, z = 220 + 108 * a, 423 - 35 * a, 1.49 + 0.01 * a
            elif t < 4.96:
                cx, cy, z = 356, 375, 1.55 + 0.07 * ramp(t, 4.1, 4.94)
            elif t < 6.08:
                cx, cy, z = 168, 434, 1.68 + 0.05 * ramp(t, 4.96, 6)
            else:
                cx, cy, z = 270, 480, 1
            cx = max(270 / z, min(540 - 270 / z, cx))
            cy = max(480 / z, min(960 - 480 / z, cy))
            with d.at(270 - z * cx, 480 - z * cy, 0, z):
                c.drawImageRect(
                    self.back,
                    sk.Rect.MakeXYWH(-9, -9, 558, 978),
                    sk.SamplingOptions(sk.FilterMode.kLinear),
                )
                frame_actor(d, t, fr, le)
        d.r(
            0,
            0,
            540,
            960,
            0,
            (0, 0, 0, 960, "62211328", "00211328", "00211328", "23211328"),
        )
        d.r(30, 76, 124, 32, 9, "ffedd0", 1.6)
        c.drawImageRect(
            self.logo,
            sk.Rect.MakeXYWH(35, 78, 114, 28),
            sk.SamplingOptions(sk.FilterMode.kLinear),
        )
        return surface.makeImageSnapshot().toarray(
            colorType=sk.ColorType.kRGBA_8888_ColorType
        )
