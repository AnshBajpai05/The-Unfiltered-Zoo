"""Unplugged V5 staging. Reuses V4's room and props; adds the phone-screen hook, the 10-26 s ending,
physical follow-through (anticipation, overshoot, swinging strings, coffee ripples, keyboard jolts)
and a camera path that lands back on the first frame so the Reel loops."""

import math as m
from functools import lru_cache

import skia as sk

from ..actors import arm, paw
from ..ink import Pen, ease, ink, paint, paper, pulse, ramp
from ..office import ROOT, office, phone
from .actors import frankie, hoodie, leo
from .timing import (
    BATTLE,
    DING,
    LEO_SCREEN,
    LOOP_PUSH,
    PHONES,
    SIT,
    STARE,
    STOP,
    TOTAL,
    clock_text,
    keyboard_jolt,
    leo_press,
    phones_out,
    press,
    ripple_ages,
    settle,
    shake,
    windup,
)

DIGITS = {  # seven segments: a top, b upper right, c lower right, d bottom, e lower left, f upper left, g middle
    "0": "abcdef", "5": "afgcd", "6": "afgcde", "9": "abcdfg",
}


@lru_cache(None)
def typeface(face):
    name = {"bold": "Baloo2.ttf", "hand": "PatrickHand-Regular.ttf"}[face]
    return sk.Typeface.MakeFromFile(str(ROOT / "codes" / "fonts" / name))


def text(d, s, x, y, size, color, face="bold", align="l"):
    font = sk.Font(typeface(face), size)
    if face == "bold":
        font.setEmbolden(True)
    w = font.measureText(s)
    x -= {"l": 0, "m": w / 2, "r": w}[align]
    d.c.drawString(s, x, y, font, paint(color))
    return w


def digit(d, ch, x, y, color, w=11, h=20, b=2.6):
    seg = {
        "a": (0, 0, w, 0), "b": (w, 0, w, h / 2), "c": (w, h / 2, w, h), "d": (0, h, w, h),
        "e": (0, h / 2, 0, h), "f": (0, 0, 0, h / 2), "g": (0, h / 2, w, h / 2),
    }
    for k in DIGITS[ch]:
        a, b0, c, e = seg[k]
        d.l((x + a, y + b0, x + c, y + e), b, color)


def desk(d, t):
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
    # Hidden joke: the to-do note. Readable when paused.
    with d.at(443, 801, -8):
        d.r(-41, -30, 85, 86, 2, "ffce6a")
        d.p("M 16 56 L 44 27 L 44 56 Z", "d99548")
        text(d, "TO DO", -33, -14, 10, "63333a")
        for i, (line, done) in enumerate([("look busy", True), ("say 'noted'", True), ("6:00 = run", False)]):
            yy = 2 + i * 15
            d.r(-33, yy - 8, 7, 7, 1, None, 1, "63333a")
            if done:
                d.l((-32, yy - 4, -29, yy - 1, -24, yy - 10), 1.6, "476347")
            text(d, line, -22, yy, 9.5, "63333a", "hand")
    # Digital clock: 5:59 until the ding, then 6:00. The colon blinks while they stare at it.
    flash = pulse(t, DING, DING + 0.03, DING + 0.25, DING + 0.6)
    d.r(95, 764, 106, 46, 8, "352131", 3)
    d.r(101, 770, 94, 32, 6, "1c202a" if flash < 0.5 else "3a2a2a")
    if flash:
        d.r(98, 767, 100, 40, 7, None, 4 * flash, "ffd36b")
    color = "ffa657" if t < DING else "ffd36b"
    s = clock_text(t)
    digit(d, s[0], 112, 776, color)
    digit(d, s[2], 144, 776, color)
    digit(d, s[3], 170, 776, color)
    if not (STARE[0] < t < DING) or int(t * 2) % 2 == 0:
        for y in [781, 791]:
            d.e(133, y, 1.5, 1.5, "ffba61")
    # Coffee: jolts with the desk, ripples after every impact.
    with d.at(16 + 1.6 * shake(t), 657, -3):
        d.e(0, 2, 50, 8, "70351c23")
        d.e(35, -40, 19, 21, None, 12, ink)
        d.e(35, -40, 19, 21, None, 6, paper)
        d.r(-34, -74, 68, 72, 13, (0, -60, 33, -60, "fff0c3", "deb076"), 3)
        d.e(0, -71, 34, 8, "7c4224", 3)
        for age in ripple_ages(t):
            rx = 5 + 28 * age / 0.9
            alpha = int(210 * (1 - age / 0.9))
            d.e(0, -71, rx, rx * 0.22, None, 1.6, f"{alpha:02x}e9b07c")
        d.e(0, -29, 11, 7, "444a2b")
        for i in [-1, 0, 1]:
            d.e(i * 10, -43 + abs(i) * 4, 4, 5, "444a2b")
        for x in [-10, 3]:
            w = 3 * m.sin(t * 3 + x)
            d.l((x, -84, x + 12 + w, -107, x - 14 - w, -106, x + 4 + w, -126), 3, "99ffefd0")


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
            down = 0
            if j == 1 and i in (2, 8):
                down = press(t, 1 if i == 8 else -1)
            if j == 1 and i == 10:
                down = leo_press(t)
            d.r(x, y, w, 20, 4, "5a4850", 1.3)
            d.r(x, y + down * 3, w, 16, 4, "ff9158" if i == 10 or i + j == 0 else "fff0d0", 1.4)
            if not space:
                d.l((x + 6, y + 6 + down * 3, x + 11, y + 6 + down * 3), 1.3, "966b54")
    d.e(125, -35, 1.5, 1.5, "722c33")


def screen(d, t, who="frankie"):
    """The phone screen, full frame: the opening hook and Leo's reveal."""
    d.r(-20, -20, 580, 1000, 0, "0d1017")
    text(d, "5:59", 26, 40, 15, "f4efe6")
    d.r(470, 27, 30, 14, 3, None, 2, "f4efe6")
    d.r(473, 30, 8, 8, 1, "ffb347")
    for i in range(4):
        d.r(436 + i * 7, 38 - i * 3, 4, 4 + i * 3, 1, "f4efe6")
    # The video itself: a pair of hands typing furiously at nothing.
    d.r(0, 96, 540, 304, 0, (0, 96, 0, 400, "2a3a5a", "1b2438"))
    d.r(0, 330, 540, 70, 0, "3b2f3f")
    d.r(185, 222, 170, 108, 9, "c9d2e3", 3, "0d1017")
    d.r(195, 232, 150, 86, 5, "7fa4c9")
    for i in range(4):
        d.r(205, 244 + i * 16, 60 + 40 * ((i * 7) % 3), 7, 3, "e5eefb")
    d.r(165, 328, 210, 14, 6, "9aa4b8", 3, "0d1017")
    for s in (-1, 1):
        bob = 9 * abs(m.sin(t * 26 + s))
        d.e(270 + 48 * s, 352 - bob, 26, 17, "f2c9a0", 3, "0d1017")
        for k in (-1, 0, 1):
            d.l((270 + 48 * s + 12 * k, 356 - bob, 270 + 48 * s + 12 * k, 366 - bob), 2, "0d1017")
    d.r(22, 114, 178, 34, 17, "ffcf73")
    text(d, "STEP 3: LOOK BUSY", 34, 137, 14, "30191b")
    time_label = "0:42 / 1:30" if who == "frankie" else "1:12 / 1:30"
    text(d, time_label, 518, 384, 12, "f4efe6", align="r")
    prog = 0.47 + 0.012 * t if who == "frankie" else 0.8 + 0.01 * (t - LEO_SCREEN[0])
    d.r(0, 400, 540, 5, 0, "3a4257")
    d.r(0, 400, 540 * prog, 5, 0, "ffb347")
    d.e(540 * prog, 402, 7, 7, "ffcf73")
    text(d, "How to look productive", 22, 452, 28, "ffffff")
    text(d, "without working", 22, 486, 28, "ffffff")
    text(d, "Desk Hacks · 2.1M views · 3 days ago", 22, 515, 14, "9aa3b5")
    for i, label in enumerate(["98K", "Share", "Save"]):
        d.r(22 + i * 118, 534, 106, 38, 19, "1f2533")
        text(d, label, 75 + i * 118, 559, 15, "f4efe6", align="m")
    d.e(44, 612, 20, 20, "ffcf73")
    text(d, "Desk Hacks", 74, 618, 17, "f4efe6")
    d.r(404, 596, 114, 34, 17, "ffcf73")
    text(d, "Follow", 461, 619, 15, "30191b", align="m")
    text(d, "Up next", 22, 676, 17, "9aa3b5")
    for i, title in enumerate(["Keyboard sounds · 10 hours", "Fake loading bar for your screen"]):
        y = 694 + i * 96
        d.r(22, y, 150, 84, 8, ["3f5a7a", "5a4a6a"][i])
        d.e(97, y + 42, 14, 14, "ffffff55")
        text(d, title, 186, y + 30, 16, "f4efe6")
        text(d, "Desk Hacks · " + ["4.8M", "960K"][i] + " views", 186, y + 54, 13, "9aa3b5")
    # Whose phone it is: the paw holding it.
    if who == "frankie":
        with d.at(492, 912, -18):
            d.r(-40, 10, 140, 120, 30, "485629", 4)
            paw(d, 0, 0, 200)
    else:
        with d.at(488, 905, -14):
            d.r(-40, 14, 140, 120, 30, "e88a23", 4)
            paw(d, 0, 0, 200, 0, True)


def insert(d, t):
    """Top-down desk. The phone lands with a bounce; the coffee ripples; the keyboard jumps."""
    d.r(-30, -30, 630, 1050, 0, (-10, 200, 600, 720, "ffbf76", "af5942"))
    for i in range(20):
        d.l((0, i * 51, 538, i * 51 + 13), 1.6, "678d5032")
    d.r(-25, 248, 605, 465, 32, "33444e", 7)
    d.r(-17, 258, 583, 442, 26, None, 2, "879689")
    with d.at(107 + 2 * shake(t), 148):
        d.e(61, 0, 24, 14, None, 12, ink)
        d.e(61, 0, 24, 14, None, 6, paper)
        d.e(0, 0, 61, 61, paper, 4)
        coffee = d.e(0, 0, 52, 52, "572a20", 4)
        with d.clip(coffee):
            for age in ripple_ages(t):
                r = 6 + 50 * age / 0.9
                d.e(0, 0, r, r, None, 2.4, f"{int(220 * (1 - age / 0.9)):02x}d79a6a")
        d.l((-38, 18, -14, 54, 33, 33), 6, "b56737")
    q = settle(t, 1.55, 1.86, over=0.07, freq=4.5, decay=11)
    lift = max(0.0, q - 1) * 6
    with d.at(299 - q * 193, 60 + q * 356, 41 - 53 * q, 1.82 - 0.59 * q + lift):
        d.r(-31, -49, 70, 118, 9, "59201723")
        phone(d)
    notes = ["LOOK", "BUSY", "", "6:00", ""]
    for i in range(5):
        with d.at(98 + 81 * i, 788, 4 * i - 10):
            d.r(-28, 0, 57, 61, 2, "e99856" if i % 2 else "ffcf73", 2)
            if notes[i]:
                text(d, notes[i], 0, 38, 14, "75402f", "hand", "m")
            else:
                for j in range(3):
                    d.l((-16, 13 + j * 9, 9 + j * 3, 12 + j * 9), 2, "975b46")
    with d.at(416 + 3 * shake(t), 447 + 2 * keyboard_jolt(t), 3 + 0.6 * shake(t), 1.66):
        keyboard(d, t)
        for s in [-1, 1]:
            a = press(t, s)
            y = 28 + 66 * (1 - ramp(t, 1.65 + 0.08 * s, 1.87 + 0.08 * s)) + 9 * (1 - a)
            x = s * 68 + 6 * m.sin(t * 25)
            arm(d, x + s * 27, 356, x, y, 7 * s)
            paw(d, x, y, 180 - 8 * s, a)


def lead(d, t, voice):
    lean = ramp(t, 2.05, 3.07)
    tired = ramp(t, 8.18, 8.69) * (1 - ramp(t, 9.9, 10.4))
    sit = settle(t, *SIT, over=0.1, freq=2.6)
    battle = pulse(t, 12.6, 12.8, 14.8, 14.95)
    freeze = pulse(t, DING, DING + 0.06, PHONES - 0.12, PHONES + 0.04)
    share = pulse(t, 22.1, 22.35, 24.4, 24.7)
    chuckle = max(pulse(t, 21.25, 21.35, 21.9, 22.1), pulse(t, 23.7, 23.8, 24.5, 24.75))
    x = 635 - 266 * lean + 22 * sit - 34 * share
    y = (
        319
        + 10 * m.cos(t * 14) * (1 - lean)
        + 16 * ramp(t, 3.05, 3.48)
        + 28 * tired
        - 14 * pulse(t, 4.02, 4.34, 4.73, 5.08)
        + 64 * sit
        - 9 * freeze
        + 4 * leo_press(t)
        + 3 * m.sin(2 * m.pi * 7 * t) * chuckle
        + 2 * battle * m.sin(2 * m.pi * 9 * t)
    )
    with d.at(x, y):
        d.p("M -73 60 Q 0 20 90 62 Q 161 123 148 374 L -89 361 Z", (-45, -75, 18, 85, "ffcc5c", "ffa329", "d96412"), 4)
        d.p("M -49 92 Q 24 84 46 160 L 64 350 L -50 350 Z", "ffcc80", 3)
        d.p("M 56 181 Q 104 210 102 337 L 140 347 Q 151 203 86 121 Z", "bd5e1a")
        for k in range(3):
            d.l((73, 198 + k * 8, 86, 195 + k * 9), 2, "8f451b")
    leo(d, x, y, t, voice)
    return x, y


def frankie_pose(t):
    back = ramp(t, PHONES, PHONES + 0.3)
    start = settle(t, 1.1, 1.32, over=0.18, freq=3.2, decay=9) * (1 - back)
    shocked = pulse(t, 3.81, 4.08, 5.7, 6.08)
    nod = (
        pulse(t, 6.45, 6.59, 6.64, 6.82)
        + pulse(t, 6.85, 6.99, 7, 7.16)
        + pulse(t, 16.66, 16.76, 16.8, 16.92)
    )
    freeze = pulse(t, DING, DING + 0.06, PHONES - 0.12, PHONES + 0.04)
    stop = pulse(t, STOP, STOP + 0.05, 15.6, 15.9)
    side = pulse(t, 10.55, 10.7, 11.02, 11.18)
    laugh = pulse(t, 23.5, 23.6, 24.3, 24.6)
    hum = pulse(t, 13.5, 13.65, 14.8, 14.95)
    share = pulse(t, 22.15, 22.35, 24.6, 24.8)
    x = 178 + 14 * (1 - start) - 13 * shocked + 13 * nod + 6 * side + 10 * share
    y = (
        425
        + 32 * (1 - start)
        + 8 * m.sin(24 * t) * (1 - min(1, start))
        - 15 * shocked
        + 12 * nod
        + 3 * (press(t, 1) + press(t, -1))
        - 12 * freeze
        - 8 * stop
        + 4 * m.sin(2 * m.pi * 8 * t) * laugh
        + 3 * m.sin(2 * m.pi * 5 * t) * hum
    )
    tilt = 8 * (1 - start) - 6 * shocked + 6 * nod - 3 + 4 * hum * m.sin(2 * m.pi * 2.5 * t) + 5 * laugh * m.sin(2 * m.pi * 4 * t)
    return x, y, tilt, shocked + nod * 0.6 + 0.5 * freeze, nod


def frame_actor(d, t, mouth, lv):
    lx, ly = lead(d, t, lv)
    x, y, tilt, squash, nod = frankie_pose(t)
    px, py, *_ = frankie_pose(max(0.0, t - 0.1))
    swing = max(-28, min(28, -1.3 * (x - px) + 0.6 * (y - py) + 6 * shake(t)))
    hoodie(d, x, 540 + 7 * nod, -2 + nod * 4, swing)
    frankie(d, t, x, y, tilt, mouth, squash)
    desk(d, t)
    with d.at(-34, 460, -4):
        d.r(-67, -119, 118, 325, 12, "1a1928", 4)
        d.r(45, -112, 10, 298, 4, "94aaa4", 2)
    with d.at(211 + 0.8 * shake(t), 681 + 1.3 * keyboard_jolt(t), 0.5 * shake(t)):
        keyboard(d, t)
    hide = windup(t, 1.16, 1.28, 1.6, back=0.16, over=0.0)
    q2 = phones_out(t)
    if 1.58 < t:  # face down on the desk, then picked back up into the opening pose
        with d.at(46 + 108 * q2, 708 - 157 * q2, -17 + 5 * q2, 0.61 + 0.39 * q2, 0.45 + 0.55 * q2):
            phone(d)
    # The cable and its plug. Lifted as evidence (V4), then flicked off the desk (V5).
    lift = pulse(t, 3.44, 4.09, 6.75, 7.36)
    grab = pulse(t, 3, 3.44, 7.37, 7.74)
    flick = ramp(t, 16.15, 16.5)
    fall = ramp(t, 16.42, 16.7)
    u0 = 418 - 43 * lift
    v0 = 691 - 195 * lift + 3 * lift * m.sin(5 * t)
    u = u0 + 150 * flick
    v = v0 + 190 * fall
    for c, w in [(ink, 10), ("605167", 4)]:
        d.l((344, 679, 386, 672, 462 - 16 * lift + 40 * flick, 800 - 210 * lift - 40 * flick + 60 * fall, u, v), w, c)
    if t > 2.2:
        rub = ramp(t, 8.09, 8.51)
        unrub = ramp(t, 9.9, 10.35)
        a = u0 + 20 + 44 * (1 - grab) + lx - 369
        b = v0 - 10 - 98 * (1 - grab)
        if rub:
            a += (366 - a) * rub
            b += (367 + 10 * m.sin(9 * t) - b) * rub
        go = ramp(t, 10.35, 10.95) * unrub
        ta, tb = 322 + 3 * m.sin(t * 4), 646 + 14 * leo_press(t)
        a += (ta - a) * go
        b += (tb - b) * go
        reach = pulse(t, 15.95, 16.15, 16.55, 16.75)
        a += (u - 6 - a) * reach
        b += (v - 34 - b) * reach
        b -= 34 * pulse(t, DING, DING + 0.05, PHONES - 0.05, PHONES + 0.1)
        b -= 60 * pulse(t, STOP, STOP + 0.05, 15.75, 15.95)  # paw off the keys at the dead stop
        ph = phones_out(t)
        share = pulse(t, 22.1, 22.35, 24.4, 24.7)
        ga, gb = lx - 4 - 70 * share, ly + 96 - 20 * share
        a += (ga - a) * ph
        b += (gb - b) * ph
        angle = 79 + 76 * rub * (1 - go) + (24 - 79) * go * (1 - ph) + (150 - 79) * ph
        if ph > 0.05:
            with d.at(a - 6, b - 44, -6 - 12 * share, 0.82):
                phone(d)
        arm(d, lx + 102, ly + 168, a, b, 40, True)
        paw(d, a, b, angle, leo_press(t) * (1 - ph), True)
    with d.at(u, v, -7 + 85 * fall):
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
    freeze_lift = pulse(t, DING, DING + 0.05, PHONES - 0.05, PHONES + 0.1)
    stop_pop = pulse(t, STOP, STOP + 0.04, 15.7, 15.95)
    for s in [-1, 1]:
        p = press(t, s)
        a = 210 + 67 * s + 10 * m.sin(t * 14 + 2 * s)
        b = 609 + 42 * p + 17 * pulse(t, 1.85, 1.93, 3.91, 4.05) + 17 * ramp(t, 7.83, 7.91)
        if s == 1:
            reach = pulse(t, 6.1, 6.68, 7.4, 7.83)
            a += (u0 - 21 - a) * reach
            b += (v0 - 54 - b) * reach
        angle = -16 * p
        if t < 1.57:
            a = 154 + s * 41 - 54 * hide
            b = 573 + 130 * hide
            angle = -s * 95 * (1 - hide) - 16 * p
        b -= 28 * freeze_lift + 14 * stop_pop
        a += (154 + s * 41 - a) * q2
        b += (573 - b) * q2
        angle = angle * (1 - q2) - s * 95 * q2
        arm(d, x + s * 80, 551, a, b, s * (56 if a < 315 else -20))
        paw(d, a, b, angle, p)


def camera(t, hook):
    """Returns a mode and, for the room, a (cx, cy, z) framing in 540x960 design units."""
    if hook == "screen" and t < 0.86:
        return "screen-frankie", None
    if LEO_SCREEN[0] <= t < LEO_SCREEN[1]:
        return "screen-leo", None
    if 1.56 <= t < 2.48:
        return "insert", None
    if t < 1.56:
        cam = 187, 461, 1.33 + 0.31 * ramp(t, 0.8, 1.36)
    elif t < 4.07:
        a = ramp(t, 3.39, 4.1)
        cam = 220 + 108 * a, 423 - 35 * a, 1.49 + 0.01 * a
    elif t < 4.96:
        cam = 356, 375, 1.55 + 0.07 * ramp(t, 4.1, 4.94)
    elif t < 6.08:
        cam = 168, 434, 1.68 + 0.05 * ramp(t, 4.96, 6)
    elif t < 10:
        cam = 270, 480, 1
    elif t < BATTLE[0]:
        a = ramp(t, 10.6, 12.5)
        cam = 270 + 30 * a, 480 - 10 * a, 1 + 0.08 * a
    elif t < 13.4:
        cam = 290, 505, 1.28
    elif t < 14.2:
        cam = 395, 430, 1.62
    elif t < 15.0:
        cam = 192, 455, 1.62
    elif t < 15.9:
        cam = 425, 706, 2.45 + 0.15 * ramp(t, 15.0, 15.9)
    elif t < STARE[0]:
        cam = 340, 560, 1.32
    elif t < 17.7:
        cam = 148, 787, 3.6
    elif t < 20.35:
        a = ramp(t, 17.7, 20.35)
        cam = 290, 500, 1.12 + 0.2 * a
    elif t < 20.85:
        cam = 148, 787, 3.6 + 0.3 * ramp(t, 20.35, 20.85)
    elif t < LOOP_PUSH:
        a = ramp(t, 23.45, 24.0)
        cam = 270 + 15 * a, 480, 1 + 0.15 * a
    else:
        # Push back into the opening framing: the phone (screen hook) or Frankie (POV hook).
        target = (156, 548, 5.2) if hook == "screen" else (187, 461, 1.33)
        a = ease((t - LOOP_PUSH) / (TOTAL - LOOP_PUSH))
        z = m.exp(m.log(1.15) + (m.log(target[2]) - m.log(1.15)) * a)
        cam = 285 + (target[0] - 285) * a, 480 + (target[1] - 480) * a, z
    return "room", cam


class Office:
    def __init__(self, hook="screen"):
        self.hook = hook
        surf = sk.Surface(1080, 1920)
        c = surf.getCanvas()
        c.scale(2, 2)
        office(Pen(c))
        blurred = sk.Surface(1080, 1920)
        blurred.getCanvas().drawImage(
            surf.makeImageSnapshot(), 0, 0, sk.SamplingOptions(),
            sk.Paint(ImageFilter=sk.ImageFilters.Blur(5, 5)),
        )
        self.back = blurred.makeImageSnapshot()
        self.logo = sk.Image.open(str(ROOT / "pilots/wordmark.jpeg"))

    def draw(self, t, fr, le):
        surface = sk.Surface(1080, 1920)
        c = surface.getCanvas()
        c.scale(2, 2)
        d = Pen(c)
        mode, cam = camera(t, self.hook)
        if mode == "screen-frankie":
            screen(d, t, "frankie")
        elif mode == "screen-leo":
            screen(d, t, "leo")
        elif mode == "insert":
            insert(d, t)
        else:
            cx, cy, z = cam
            cx = max(270 / z, min(540 - 270 / z, cx))
            cy = max(480 / z, min(960 - 480 / z, cy))
            with d.at(270 - z * cx, 480 - z * cy, 0, z):
                c.drawImageRect(self.back, sk.Rect.MakeXYWH(-9, -9, 558, 978), sk.SamplingOptions(sk.FilterMode.kLinear))
                frame_actor(d, t, fr, le)
        d.r(0, 0, 540, 960, 0, (0, 0, 0, 960, "62211328", "00211328", "00211328", "23211328"))
        d.r(30, 76, 124, 32, 9, "ffedd0", 1.6)
        c.drawImageRect(self.logo, sk.Rect.MakeXYWH(35, 78, 114, 28), sk.SamplingOptions(sk.FilterMode.kLinear))
        if self.hook == "pov" and t < 2.4:
            fade = min(1, t / 0.15, (2.4 - t) / 0.25)
            with d.at(270, 168, -1.5):
                d.r(-232, -26, 464, 52, 26, f"{int(240 * fade):02x}ffcf73")
                text(d, "POV: your manager walks in at 5:59 PM", 0, 8, 20, f"{int(255 * fade):02x}30191b", align="m")
        return surface.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
