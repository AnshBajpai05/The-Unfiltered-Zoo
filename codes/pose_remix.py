"""Free new poses: redraw the face, outfit and props of a drawing we already own.

No AI service, no credits. Each recipe starts from an approved cut-out in 02_Characters/<Name>/poses and draws
new eyes, clothes or objects over it in the house style (flat fill, thick ink line), so the character gets a new
expression and something new to do. Recipes are code, so a new look is a few lines.

    python codes/pose_remix.py            draw every recipe that is missing
    python codes/pose_remix.py all        redraw every recipe

Each result records how much of the picture changed in 02_Characters/remixes.json. The critic counts a remix as a
new drawing only when at least 15% of it changed; below that it is still the old one.
"""

import json
import sys
from pathlib import Path

import numpy as np
import skia
from PIL import Image

import scene_props as sp

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "02_Characters" / "remixes.json"
INK = sp.INK
WHITE = (255, 252, 244)


def path(*pts, close=False):
    """('m'/'l'/'q'/'c', numbers...) steps to a skia path."""
    p = skia.Path()
    for k, *n in pts:
        {"m": p.moveTo, "l": p.lineTo, "q": p.quadTo, "c": p.cubicTo}[k](*n)
    if close:
        p.close()
    return p


def oval(p, cx, cy, rx, ry, rot=0, **k):
    q = skia.Path()
    q.addOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry))
    q.transform(skia.Matrix().preTranslate(cx, cy).preRotate(rot))
    p.shape(q, **k)


def eye(p, cx, cy, r, look=(0, 0), lid=0.0, lid_fill=None, pupil=.42, w=8, shine=True, bags=None):
    """One open eye. lid 0..1 closes it from the top; look shifts the pupil; bags draws a tired crease."""
    p.circle(cx, cy, r, fill=WHITE, width=w)
    px, py, pr = cx + look[0] * r * .5, cy + look[1] * r * .5, r * pupil
    p.c.save()
    clip = skia.Path()
    clip.addCircle(cx, cy, r - w * .4)
    p.c.clipPath(clip, skia.ClipOp.kIntersect, True)
    p.circle(px, py, pr, fill=(30, 18, 12), width=0, line=None)
    if shine:
        p.circle(px - pr * .34, py - pr * .36, pr * .34, fill=WHITE, width=0, line=None)
        p.circle(px + pr * .34, py + pr * .34, pr * .16, fill=WHITE, width=0, line=None)
    if lid:
        y = cy - r + 2 * r * lid
        p.c.drawRect(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, y), skia.Paint(Color=skia.Color(*lid_fill), AntiAlias=True))
        p.shape(path(("m", cx - r, y), ("l", cx + r, y)), width=w)
    p.c.restore()
    p.circle(cx, cy, r, width=w)
    if bags:
        p.shape(path(("m", cx - r * .75, cy + r * 1.22), ("q", cx, cy + r * 1.62, cx + r * .75, cy + r * 1.22)), line=bags, width=w * .75)


def steam(p, x, y, s, w):
    for dx in (-16 * s, 16 * s):
        p.shape(path(("m", x + dx, y), ("c", x + dx - 22 * s, y - 24 * s, x + dx + 22 * s, y - 44 * s, x + dx, y - 70 * s)), width=w * 2.1)
        p.shape(path(("m", x + dx, y), ("c", x + dx - 22 * s, y - 24 * s, x + dx + 22 * s, y - 44 * s, x + dx, y - 70 * s)), line=(250, 240, 222), width=w)


def tech_support(p, w, h):  # Pablo: calm, headset on, has seen this before
    cream = (254, 237, 206)
    oval(p, 432, 420, 112, 64, -8, fill=cream, width=0, line=None)
    oval(p, 745, 340, 92, 56, -8, fill=cream, width=0, line=None)
    eye(p, 425, 400, 84, look=(.72, .2), lid=.42, lid_fill=(44, 37, 35), w=13)
    eye(p, 742, 328, 72, look=(.72, .2), lid=.42, lid_fill=(44, 37, 35), w=13)
    band = path(("m", 130, 400), ("c", 150, 190, 320, 92, 520, 92), ("c", 720, 92, 872, 190, 908, 356))
    p.shape(band, width=58)
    p.shape(band, line=(92, 104, 118), width=32)
    boom = path(("m", 150, 470), ("c", 190, 620, 380, 590, 520, 540))
    p.shape(boom, width=26)
    p.shape(boom, line=(92, 104, 118), width=10)
    oval(p, 540, 532, 36, 25, -18, fill=(60, 52, 50), width=11)
    oval(p, 132, 432, 62, 96, 6, fill=(234, 180, 109), width=14)
    oval(p, 128, 432, 32, 58, 6, fill=(92, 104, 118), width=10)
    for a, b in (((470, 900), (560, 1010)), ((860, 900), (760, 1010))):  # staff badge on a lanyard
        q = path(("m", *a), ("l", *b))
        p.shape(q, width=24)
        p.shape(q, line=(92, 134, 160), width=10)
    p.rrect(536, 1004, 784, 1180, 24, fill=(250, 244, 230), width=13)
    p.rrect(536, 1004, 784, 1060, 24, fill=(92, 134, 160), width=13)
    p.circle(598, 1118, 30, fill=(234, 180, 109), width=9)
    for k in (0, 1, 2):
        p.shape(path(("m", 650, 1092 + k * 27), ("l", 748 - k * 22, 1092 + k * 27)), line=(120, 104, 92), width=10)


def blown_up(p, w, h):  # Leo: the laptop won
    gold = (244, 184, 84)
    oval(p, 381, 300, 46, 40, 0, fill=gold, width=0, line=None)
    oval(p, 477, 286, 40, 36, 0, fill=gold, width=0, line=None)
    eye(p, 372, 292, 56, pupil=.2, w=7, shine=False)
    eye(p, 484, 276, 49, pupil=.2, w=7, shine=False)
    soot = (54, 42, 38)
    for x, y, rx, ry, a in ((300, 372, 44, 26, -20), (430, 222, 42, 20, 8), (545, 372, 26, 34, 10), (250, 520, 66, 36, 24), (560, 520, 54, 32, -30),
                            (180, 330, 50, 30, -40), (330, 700, 42, 28, 10), (500, 780, 30, 44, 0), (620, 300, 36, 26, 30)):
        c = skia.Path()
        c.addOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry))
        c.transform(skia.Matrix().preTranslate(x, y).preRotate(a))
        p.c.drawPath(c, skia.Paint(Color=skia.Color(*soot, 165), AntiAlias=True, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7)))
    for x, y, r in ((200, 96, 30), (238, 46, 40), (178, 18, 26), (398, 70, 26), (430, 24, 34)):
        p.circle(x, y, r, fill=(190, 182, 176), width=6)


def bookworm(p, w, h):  # Coco: reading glasses and a book instead of the burger
    fur = (203, 134, 78)
    oval(p, 215, 220, 50, 32, -22, fill=fur, width=0, line=None)
    oval(p, 405, 158, 38, 22, 16, fill=fur, width=0, line=None)
    eye(p, 214, 218, 33, look=(.45, .5), pupil=.64, w=6)
    eye(p, 408, 160, 28, look=(0, .6), pupil=.64, w=6)
    for x, y, r in ((214, 218, 56), (408, 160, 49)):
        p.circle(x, y, r, width=17)
        p.circle(x, y, r, line=(176, 62, 54), width=8)
    for q in (path(("m", 266, 198), ("q", 306, 128, 360, 152)), path(("m", 160, 234), ("l", 108, 226))):
        p.shape(q, width=17)
        p.shape(q, line=(176, 62, 54), width=8)
    cover = path(("m", 286, 240), ("q", 376, 200, 450, 236), ("q", 520, 188, 612, 214), ("l", 618, 398), ("q", 530, 378, 456, 420), ("q", 384, 386, 296, 414), close=True)
    p.shape(cover, fill=(88, 120, 138), width=10)
    p.shape(path(("m", 450, 236), ("l", 456, 418)), width=8)
    sp.heart(p, 534, 326, 1.7, fill=(236, 206, 150))
    p.shape(path(("m", 334, 300), ("l", 414, 296)), line=(236, 206, 150), width=9)
    p.shape(path(("m", 336, 330), ("l", 398, 328)), line=(236, 206, 150), width=9)
    for x, y, a in ((296, 356, 12), (612, 336, -12)):
        oval(p, x, y, 40, 50, a, fill=fur, width=10)
        for k in (-14, 8):
            p.shape(path(("m", x - 24 if x > 450 else x + 24, y + k), ("l", x - 4 if x > 450 else x + 4, y + k - 2)), width=7)


def heartbroken(p, w, h):  # Frankie: blanket cape, ice cream, full tears
    for x, y, n in ((256, 420, 150), (764, 338, 190)):  # tears that mean it
        t = path(("m", x - 34, y - 8), ("c", x - 46, y + n * .4, x - 34, y + n * .7, x - 40, y + n), ("c", x - 42, y + n + 46, x + 36, y + n + 46, x + 34, y + n),
                 ("c", x + 26, y + n * .7, x + 40, y + n * .4, x + 34, y - 8), close=True)
        p.shape(t, fill=(176, 220, 242), width=9, line=(84, 138, 176))
        p.shape(path(("m", x - 12, y + 30), ("q", x - 18, y + n * .5, x - 12, y + n * .8)), line=(232, 246, 252), width=10)
    rug, dark = (206, 120, 104), (178, 94, 82)
    body = path(("m", 120, 560), ("c", 250, 640, 380, 650, 470, 720), ("c", 560, 650, 660, 620, 770, 540), ("c", 900, 660, 900, 1100, 880, 1392),
                ("q", 450, 1440, 20, 1392), ("c", 0, 1100, 0, 680, 120, 560), close=True)
    p.shape(body, fill=rug, width=14)
    p.c.save()
    p.c.clipPath(body, skia.ClipOp.kIntersect, True)
    for k in range(-6, 14):
        p.shape(path(("m", k * 110, 500), ("l", k * 110 + 260, 1440)), line=dark, width=12)
        p.shape(path(("m", k * 110 + 260, 500), ("l", k * 110, 1440)), line=dark, width=12)
    p.c.restore()
    p.shape(body, width=14)
    p.shape(path(("m", 470, 720), ("c", 476, 960, 450, 1180, 470, 1412)), width=12)
    tub = path(("m", 318, 828), ("l", 640, 828), ("l", 604, 1096), ("l", 354, 1096), close=True)
    for x, r, c in ((390, 70, (250, 214, 220)), (486, 84, (252, 240, 214)), (576, 66, (190, 224, 196))):
        p.circle(x, 818, r, fill=c, width=12)
    spoon = path(("m", 590, 800), ("l", 700, 628))
    p.shape(spoon, width=34)
    p.shape(spoon, line=(206, 206, 210), width=14)
    oval(p, 712, 610, 34, 48, 32, fill=(206, 206, 210), width=12)
    p.shape(tub, fill=(126, 176, 188), width=14)
    p.rrect(296, 806, 662, 858, 20, fill=(248, 236, 212), width=13)
    sp.heart(p, 478, 1000, 2.5, fill=(226, 86, 78))
    p.shape(path(("m", 478, 944), ("l", 462, 972), ("l", 492, 992), ("l", 474, 1026)), line=(255, 244, 226), width=9)
    for x, a in ((316, 16), (642, -16)):
        oval(p, x, 968, 58, 74, a, fill=(183, 205, 84), width=13)
        for k in (-26, 4):
            p.shape(path(("m", x + (36 if x < 478 else -36), 968 + k), ("l", x + (4 if x < 478 else -4), 964 + k)), width=9)


def no_sleep(p, w, h):  # Ginger: sleep mask up, eye bags, one enormous coffee
    fur, lid = (246, 158, 62), (228, 138, 50)
    oval(p, 248, 268, 78, 46, -6, fill=fur, width=0, line=None)
    oval(p, 424, 226, 72, 44, -8, fill=fur, width=0, line=None)
    eye(p, 246, 262, 52, look=(.1, .4), lid=.5, lid_fill=lid, pupil=.34, w=7, shine=False, bags=(186, 98, 44))
    eye(p, 420, 222, 48, look=(.1, .4), lid=.34, lid_fill=lid, pupil=.34, w=7, shine=False, bags=(186, 98, 44))
    strap = path(("m", 92, 190), ("q", 300, 60, 478, 128))
    p.shape(strap, width=22)
    p.shape(strap, line=(96, 92, 138), width=10)
    mask = path(("m", 168, 146), ("c", 190, 78, 290, 70, 318, 106), ("c", 356, 62, 444, 72, 446, 124), ("c", 446, 176, 372, 178, 330, 146), ("c", 300, 196, 168, 210, 168, 146), close=True)
    p.shape(mask, fill=(120, 116, 168), width=8)
    for x, y in ((236, 138), (388, 122)):
        p.shape(path(("m", x - 28, y), ("q", x, y + 26, x + 28, y - 4)), line=(244, 234, 250), width=7)
    p.rrect(196, 486, 440, 700, 26, fill=(250, 240, 222), width=9)
    p.shape(path(("m", 440, 540), ("c", 520, 530, 520, 660, 440, 650)), width=34)
    p.shape(path(("m", 440, 540), ("c", 520, 530, 520, 660, 440, 650)), line=(250, 240, 222), width=17)
    oval(p, 318, 490, 120, 24, 0, fill=(92, 56, 34), width=9)
    steam(p, 318, 462, .9, 8)
    for x, a in ((206, 14), (428, -14)):
        oval(p, x, 600, 36, 44, a, fill=(255, 246, 224), width=8)
        for k in (-12, 10):
            p.shape(path(("m", x + (20 if x < 318 else -20), 600 + k), ("l", x + (2 if x < 318 else -2), 598 + k)), width=5)


def too_cool(p, w, h):  # Rocky: sunglasses, popcorn, here for the drama
    for q in (path(("m", 300, 170), ("l", 452, 152), ("l", 448, 208), ("q", 440, 262, 382, 266), ("q", 318, 266, 304, 218), close=True),
              path(("m", 474, 148), ("l", 610, 124), ("l", 606, 172), ("q", 596, 224, 544, 230), ("q", 488, 234, 478, 196), close=True)):
        p.shape(q, fill=(28, 24, 30), width=8)
    p.shape(path(("m", 450, 166), ("l", 476, 162)), width=14)
    p.shape(path(("m", 300, 182), ("l", 214, 176)), width=13)
    for x, y in ((334, 190), (504, 162)):
        p.shape(path(("m", x, y), ("l", x + 34, y + 44)), line=(150, 160, 190), width=10)
    for x, y, r in ((424, 432, 27), (468, 414, 31), (516, 418, 29), (556, 436, 25), (446, 394, 24), (498, 384, 25), (594, 340, 20), (410, 350, 17)):
        p.circle(x, y, r, fill=(255, 244, 206), width=6)
        p.circle(x - r * .2, y + r * .1, r * .3, fill=(246, 212, 132), width=0, line=None)
    tub = path(("m", 398, 440), ("l", 586, 440), ("l", 560, 620), ("l", 424, 620), close=True)
    p.shape(tub, fill=(250, 240, 222), width=7)
    p.c.save()
    p.c.clipPath(tub, skia.ClipOp.kIntersect, True)
    for k in range(4):
        x = 412 + k * 48
        p.shape(path(("m", x, 436), ("l", x + 24, 436), ("l", x + 20, 624), ("l", x + 6, 624), close=True), fill=(206, 66, 58), width=0, line=None)
    p.c.restore()
    p.shape(tub, width=7)
    for x, a in ((406, 20), (580, -20)):
        oval(p, x, 530, 27, 36, a, fill=(80, 68, 64), width=6)


def mitts(p, spots, fill, w, knuckle=True):
    """Paws in front of whatever is being held: (x, y, rx, ry, tilt, which way the fingers point)."""
    for x, y, rx, ry, a, d in spots:
        oval(p, x, y, rx, ry, a, fill=fill, width=w)
        if knuckle:
            for k in (-.28, .2):
                p.shape(path(("m", x + d * rx * .62, y + ry * k), ("l", x + d * rx * .06, y + ry * k - 2)), width=w * .7)


def certificate(p, w, h):  # Ginger: reading glasses, one official certificate of tolerance
    gold = (214, 160, 74)
    for x, y, r in ((247, 284, 70), (424, 246, 62)):
        p.circle(x, y, r, width=15)
        p.circle(x, y, r, line=gold, width=7)
    for q in (path(("m", 314, 268), ("q", 340, 238, 366, 252)), path(("m", 178, 290), ("l", 118, 276)), path(("m", 484, 232), ("l", 512, 224))):
        p.shape(q, width=15)
        p.shape(q, line=gold, width=7)
    p.rrect(106, 470, 534, 744, 14, fill=(122, 82, 54), width=9)
    p.rrect(130, 494, 510, 720, 8, fill=(255, 248, 230), width=6)
    p.rrect(144, 508, 496, 706, 4, line=gold, width=4)
    p.text(320, 534, "CERTIFICATE", "bold", 30, (140, 112, 84))
    p.text(320, 580, "TOLERATED", "head", 56, INK)
    for k, x0, x1 in ((652, 178, 340), (678, 178, 300)):
        p.shape(path(("m", x0, k), ("l", x1, k)), line=(176, 156, 132), width=5)
    for dx in (-16, 16):
        p.shape(path(("m", 440 + dx, 670), ("l", 440 + dx * 1.9, 732), ("l", 440 + dx * .9, 718), ("l", 440 + dx * .1, 730), close=True), fill=(190, 62, 54), width=5)
    p.circle(440, 660, 33, fill=(206, 74, 64), width=6)
    p.circle(440, 660, 19, line=(250, 220, 190), width=4)
    mitts(p, ((112, 610, 36, 46, 12, 1), (528, 610, 36, 46, -12, -1)), (255, 246, 224), 8)


def safety_officer(p, w, h):  # Rocky: hard hat, clipboard, no plan
    yellow = (246, 196, 60)
    dome = path(("m", 330, 112), ("c", 336, -6, 560, -36, 590, 78), close=True)
    p.shape(dome, fill=yellow, width=9)
    p.shape(path(("m", 428, 88), ("c", 424, 48, 436, 26, 448, 14)), width=7)
    p.shape(path(("m", 494, 78), ("c", 498, 42, 490, 22, 480, 12)), width=7)
    brim = path(("m", 296, 124), ("c", 400, 84, 520, 66, 622, 74), ("c", 634, 90, 628, 98, 616, 104), ("c", 520, 98, 410, 116, 312, 148), ("c", 298, 144, 292, 134, 296, 124), close=True)
    p.shape(brim, fill=(255, 212, 88), width=8)
    p.c.save()
    p.c.rotate(5, 470, 540)
    p.rrect(322, 384, 618, 716, 18, fill=(150, 102, 64), width=9)
    p.rrect(342, 414, 598, 696, 8, fill=(255, 250, 238), width=6)
    p.rrect(414, 366, 526, 410, 12, fill=(176, 180, 186), width=7)
    p.text(470, 436, "BAD IDEA", "head", 46, (196, 62, 54))
    p.text(470, 488, "No. 47", "bold", 32, INK)
    for k, done in ((548, True), (592, True), (636, False)):
        p.rrect(364, k, 392, k + 28, 5, fill=(255, 255, 255), width=5)
        if done:
            p.shape(path(("m", 368, k + 12), ("l", 377, k + 22), ("l", 396, k - 4)), line=(88, 140, 74), width=8)
        p.shape(path(("m", 410, k + 15), ("l", 570 if done else 520, k + 15)), line=(172, 158, 146), width=7)
    p.c.restore()
    mitts(p, ((322, 560, 32, 44, 14, 1), (612, 590, 32, 44, -10, -1)), (80, 66, 62), 7, knuckle=False)


def still_friends(p, w, h):  # Frankie: enormous eyes, phone in both hands, already typing again
    skin = (183, 205, 84)
    for x, y, r, lid in ((296, 278, 112, 126), (640, 196, 98, 112)):
        p.circle(x, y, lid, fill=skin, width=13)
        eye(p, x, y + 6, r, look=(0, .12), pupil=.72, w=13)
    for x, y, a in ((268, 134, -14), (640, 62, 6)):
        c = skia.Path()
        c.moveTo(-58, 12)
        c.quadTo(0, -24, 58, 12)
        c.transform(skia.Matrix().preTranslate(x, y).preRotate(a))
        p.shape(c, width=15)
    p.rrect(360, 660, 660, 1120, 44, fill=(60, 52, 50), width=13)
    p.rrect(384, 690, 636, 1090, 26, fill=(250, 240, 222), width=0, line=None)
    for k, (a, b) in enumerate(((440, 616), (470, 616), (420, 616))):
        p.rrect(a, 722 + k * 84, b, 786 + k * 84, 26, fill=(150, 178, 106), width=8)
    for k in range(3):
        p.circle(436 + k * 40, 1030, 11, fill=(150, 132, 116), width=0, line=None)
    mitts(p, ((366, 940, 56, 74, 14, 1), (654, 940, 56, 74, -14, -1)), skin, 13)


def good_news(p, w, h):  # Pablo: sparkling eyes, phone out, about to tell someone everything
    cream = (254, 237, 206)
    p.circle(672, 364, 116, fill=cream, width=0, line=None)
    oval(p, 962, 320, 98, 100, 0, fill=cream, width=0, line=None)
    oval(p, 926, 236, 46, 22, -10, fill=cream, width=0, line=None)
    oval(p, 640, 262, 50, 26, -20, fill=cream, width=0, line=None)
    eye(p, 668, 368, 96, look=(.1, -.1), pupil=.7, w=14)
    eye(p, 966, 322, 80, look=(.1, -.1), pupil=.7, w=14)
    beak = path(("m", 778, 400), ("c", 800, 346, 850, 328, 884, 342), ("c", 912, 352, 930, 378, 914, 388), ("c", 880, 398, 820, 426, 778, 400), close=True)
    p.shape(beak, fill=(252, 188, 48), width=13)
    p.shape(path(("m", 806, 432), ("q", 862, 474, 908, 416)), width=13)
    for x, y, a, c in ((420, 130, 20, (234, 180, 109)), (560, 40, -30, (122, 160, 90)), (860, 36, 40, (206, 74, 64)), (1060, 120, -15, (234, 180, 109)),
                       (330, 290, -40, (206, 74, 64)), (1130, 290, 25, (122, 160, 90)), (1150, 470, -30, (112, 160, 190)), (250, 450, 15, (112, 160, 190))):
        p.c.save()
        p.c.rotate(a, x, y)
        p.rrect(x - 24, y - 12, x + 24, y + 12, 7, fill=c, width=8)
        p.c.restore()
    p.c.save()
    p.c.rotate(-4, 800, 920)
    p.rrect(630, 690, 970, 1168, 46, fill=(60, 52, 50), width=15)
    p.rrect(656, 722, 944, 1136, 28, fill=(250, 240, 222), width=0, line=None)
    p.rrect(676, 770, 924, 890, 32, fill=(150, 178, 106), width=10)
    p.text(800, 792, "GUESS", "head", 46, INK)
    p.text(800, 840, "WHAT!!", "head", 46, INK)
    p.rrect(676, 1050, 872, 1106, 26, line=(176, 156, 132), width=7)
    p.circle(908, 1078, 27, fill=(112, 160, 190), width=8)
    p.c.restore()
    mitts(p, ((628, 960, 58, 88, 12, 1), (974, 930, 58, 88, -14, -1)), (56, 46, 42), 14, knuckle=False)


def was_right(p, w, h):  # Leo: one eye open to check you noticed the trophy
    gold = (248, 190, 90)
    oval(p, 342, 308, 44, 25, -4, fill=gold, width=0, line=None)
    oval(p, 456, 294, 34, 22, -4, fill=gold, width=0, line=None)
    eye(p, 344, 310, 31, look=(.7, .1), lid=.46, lid_fill=(232, 160, 66), w=7)
    eye(p, 455, 296, 26, look=(.7, .1), lid=.46, lid_fill=(232, 160, 66), w=7)
    cup, shade = (252, 206, 84), (226, 168, 56)
    for d in (-1, 1):
        q = path(("m", 474 + d * 92, 660), ("c", 474 + d * 176, 650, 474 + d * 168, 776, 474 + d * 66, 780))
        p.shape(q, width=30)
        p.shape(q, line=cup, width=14)
    p.shape(path(("m", 372, 630), ("l", 576, 630), ("c", 574, 760, 540, 822, 496, 832), ("l", 496, 872), ("l", 452, 872), ("l", 452, 832), ("c", 408, 822, 374, 760, 372, 630), close=True), fill=cup, width=9)
    p.shape(path(("m", 398, 660), ("c", 402, 726, 414, 766, 432, 792)), line=(255, 240, 180), width=11)
    oval(p, 474, 630, 102, 19, 0, fill=shade, width=8)
    p.rrect(356, 866, 592, 968, 10, fill=(122, 82, 54), width=9)
    p.text(474, 882, "WAS RIGHT", "head", 35, (255, 240, 206))
    p.text(474, 926, "AGAIN", "head", 35, (252, 206, 84))
    sp.heart(p, 474, 722, 1.9, fill=(206, 74, 64))


def packed_lunch(p, w, h):  # Coco: a steel tiffin, still warm, for you
    fur = (203, 134, 78)
    oval(p, 215, 220, 50, 32, -22, fill=fur, width=0, line=None)
    oval(p, 392, 156, 50, 27, 12, fill=fur, width=0, line=None)
    eye(p, 212, 218, 33, look=(.2, -.1), pupil=.66, w=7)
    eye(p, 406, 160, 28, look=(.2, -.1), pupil=.66, w=7)
    steel, dark = (214, 220, 224), (176, 186, 194)
    for x in (366, 572):
        p.shape(path(("m", x, 440), ("l", x, 226)), width=20)
        p.shape(path(("m", x, 440), ("l", x, 226)), line=dark, width=8)
    p.rrect(438, 200, 500, 232, 12, fill=dark, width=9)
    for y in (376, 308, 240):
        p.rrect(372, y, 566, y + 66, 12, fill=steel, width=9)
        p.shape(path(("m", 392, y + 18), ("l", 392, y + 46)), line=(246, 250, 250), width=9)
    p.rrect(362, 222, 576, 250, 12, fill=dark, width=9)
    sp.heart(p, 470, 354, 2.1, fill=(206, 74, 64))
    mitts(p, ((356, 352, 40, 48, 10, 1), (584, 336, 40, 48, -10, -1)), fur, 10)
    steam(p, 618, 250, 1.0, 9)


def job_hunt(p, w, h):  # Ginger: eleven portal tabs deep, half-lidded, laptop between her and the world
    cream = (253, 238, 208)
    oval(p, 246, 284, 76, 48, -4, fill=cream, width=0, line=None)
    oval(p, 440, 238, 70, 46, -14, fill=cream, width=0, line=None)
    eye(p, 246, 280, 62, look=(.1, .55), lid=.5, lid_fill=(238, 160, 76), w=11, bags=(170, 110, 70))
    eye(p, 440, 236, 56, look=(.1, .55), lid=.5, lid_fill=(238, 160, 76), w=11, bags=(170, 110, 70))
    steel = (150, 160, 172)
    p.shape(path(("m", 34, 620), ("l", 616, 620), ("l", 640, 760), ("l", 10, 760), close=True), fill=steel, width=11)
    p.rrect(120, 640, 530, 664, 8, fill=(112, 120, 132), width=6)
    p.circle(322, 700, 22, fill=(236, 240, 244), width=7)
    for k, (x, y, c) in enumerate(((78, 666, (236, 118, 98)), (548, 676, (96, 154, 190)), (468, 720, (244, 196, 84)))):
        p.rrect(x - 26, y - 16, x + 26, y + 16, 6, fill=c, width=5)
    for x in (40, 600):
        p.shape(path(("m", x, 700), ("l", x + (-18 if x < 300 else 18), 700)), width=8)
    mitts(p, ((86, 600, 40, 46, 10, 1), (556, 600, 40, 46, -10, -1)), (255, 246, 224), 9)


def caught_out(p, w, h):  # Leo: reading glasses, eyes sliding away from the blame screen, one sweat drop
    gold = (244, 184, 84)
    oval(p, 381, 300, 48, 42, 0, fill=gold, width=0, line=None)
    oval(p, 477, 286, 42, 38, 0, fill=gold, width=0, line=None)
    eye(p, 376, 296, 38, look=(-.8, .25), lid=.3, lid_fill=(232, 160, 66), pupil=.3, w=7)
    eye(p, 480, 281, 33, look=(-.8, .25), lid=.3, lid_fill=(232, 160, 66), pupil=.3, w=7)
    for cx, cy, r in ((376, 296, 56), (480, 281, 50)):
        p.circle(cx, cy, r, fill=None, width=8)
    p.shape(path(("m", 432, 290), ("l", 430, 286)), width=8)
    drop = path(("m", 588, 230), ("c", 566, 268, 560, 292, 588, 296), ("c", 616, 292, 610, 268, 588, 230), close=True)
    p.shape(drop, fill=(150, 214, 240), width=6)
    p.rrect(130, 540, 650, 850, 22, fill=(48, 44, 52), width=9)
    p.rrect(158, 566, 622, 792, 10, fill=(24, 30, 28), width=6)
    for i, (x1, c) in enumerate(((330, (150, 230, 160)), (420, (150, 230, 160)), (380, (150, 230, 160)), (460, (240, 130, 110)), (300, (240, 130, 110)))):
        p.shape(path(("m", 200, 600 + i * 38), ("l", x1 + 100, 600 + i * 38)), line=c, width=14)
    p.rrect(100, 840, 680, 886, 14, fill=(92, 88, 98), width=8)


def standup_mug(p, w, h):  # Ginger: eyes nearly shut, both paws round a MONDAY mug, nothing to report
    cream = (253, 238, 208)
    oval(p, 246, 284, 76, 48, -4, fill=cream, width=0, line=None)
    oval(p, 440, 238, 70, 46, -14, fill=cream, width=0, line=None)
    eye(p, 246, 282, 62, look=(-.2, .3), lid=.68, lid_fill=(238, 160, 76), w=11, bags=(170, 110, 70), shine=False)
    eye(p, 440, 238, 56, look=(-.2, .3), lid=.62, lid_fill=(238, 160, 76), w=11, bags=(170, 110, 70), shine=False)
    p.rrect(190, 520, 470, 800, 34, fill=(252, 244, 226), width=11)
    p.shape(path(("m", 470, 580), ("c", 570, 566, 570, 730, 470, 720)), width=36)
    p.shape(path(("m", 470, 580), ("c", 570, 566, 570, 730, 470, 720)), line=(252, 244, 226), width=18)
    oval(p, 330, 520, 140, 26, 0, fill=(92, 56, 34), width=11)
    p.text(330, 610, "MONDAY", "head", 52, (196, 62, 54))
    p.text(330, 672, "(loading)", "bold", 28, (140, 112, 84))
    steam(p, 330, 488, 1.0, 9)
    mitts(p, ((176, 650, 38, 50, 10, 1), (484, 650, 38, 50, -10, -1)), (255, 246, 224), 9)


def password_note(p, w, h):  # Rocky: a yellow sticky note with the new password, held up like a trophy
    p.c.save()
    p.c.rotate(-7, 470, 560)
    p.rrect(300, 400, 650, 700, 12, fill=(252, 226, 96), width=11)
    p.rrect(300, 400, 650, 450, 10, fill=(238, 204, 70), width=0, line=None)
    p.text(475, 520, "PASSWORD", "head", 46, INK)
    p.text(475, 600, "Rocky123", "head", 70, (196, 62, 54))
    p.shape(path(("m", 360, 664), ("l", 590, 664)), width=6)
    p.c.restore()
    mitts(p, ((296, 560, 50, 64, 10, 1), (640, 470, 50, 64, -10, -1)), (110, 102, 96), 12)
    for x, y in ((90, 140), (610, 80)):
        p.shape(path(("m", x - 26, y), ("l", x + 26, y)), width=10)
        p.shape(path(("m", x, y - 26), ("l", x, y + 26)), width=10)


def three_am_call(p, w, h):  # Pablo: night cap, a phone showing 3:07 AM and the call button, one star
    cap = (112, 142, 196)
    p.shape(path(("m", 260, 90), ("c", 330, -90, 600, -80, 690, 120), ("l", 700, 150), ("c", 560, 100, 400, 110, 260, 170), close=True), fill=cap, width=13)
    p.shape(path(("m", 690, 120), ("c", 760, 130, 800, 210, 760, 270)), width=13)
    p.circle(760, 285, 34, fill=(250, 240, 222), width=11)
    p.c.save()
    p.c.rotate(-6, 500, 960)
    p.rrect(330, 640, 700, 1240, 52, fill=(48, 44, 54), width=15)
    p.rrect(358, 676, 672, 1204, 32, fill=(26, 32, 52), width=0, line=None)
    p.text(515, 790, "3:07 AM", "head", 72, (250, 240, 222))
    p.text(515, 880, "Calling...", "bold", 40, (170, 190, 230))
    p.circle(515, 1060, 70, fill=(120, 190, 110), width=10)
    p.text(515, 1040, "CALL", "head", 34, (250, 250, 246))
    p.c.restore()
    for x, y, r in ((130, 260, 20), (880, 560, 16), (140, 700, 14)):
        p.circle(x, y, r, fill=(244, 214, 98), width=7)


def rejection_letter(p, w, h):  # Ginger: the rejection letter held at arm's length, a red NOT SELECTED stamp, unmoved
    p.c.save()
    p.c.rotate(4, 310, 650)
    p.rrect(80, 440, 540, 840, 14, fill=(252, 248, 238), width=11)
    p.text(310, 500, "Thank you for", "bold", 34, INK)
    p.text(310, 542, "applying to us.", "bold", 34, INK)
    for k in range(3):
        p.shape(path(("m", 130, 600 + k * 36), ("l", 490 - (k == 2) * 120, 600 + k * 36)), line=(176, 160, 140), width=8)
    p.c.save()
    p.c.rotate(-12, 310, 730)
    p.rrect(130, 680, 490, 790, 12, fill=None, line=(196, 62, 54), width=13)
    p.text(310, 700, "NOT", "head", 52, (196, 62, 54))
    p.text(310, 748, "SELECTED", "head", 44, (196, 62, 54))
    p.c.restore()
    p.c.restore()
    mitts(p, ((70, 600, 44, 56, 10, 1), (556, 660, 44, 56, -10, -1)), (255, 246, 224), 9)


def unread_syllabus(p, w, h):  # Rocky: a closed fat textbook on his belly, a pen behind the ear, a plan that is you
    p.c.save()
    p.c.rotate(-9, 520, 520)
    p.rrect(330, 400, 720, 650, 16, fill=(70, 98, 150), width=11)
    p.rrect(346, 416, 704, 634, 8, fill=(88, 120, 176), width=0, line=None)
    p.shape(path(("m", 330, 650), ("l", 330, 668), ("l", 720, 668), ("l", 720, 650)), fill=(252, 246, 228), width=8)
    p.rrect(440, 450, 690, 560, 10, fill=(252, 244, 220), width=7)
    p.text(565, 478, "SYLLABUS", "head", 40, INK)
    p.text(565, 526, "(unopened)", "bold", 28, (196, 62, 54))
    p.c.restore()
    mitts(p, ((372, 470, 46, 38, 12, 1), (712, 440, 40, 38, -12, -1)), (118, 108, 100), 10)
    for x, y in ((760, 150), (840, 260)):
        p.shape(path(("m", x - 22, y), ("l", x + 22, y)), width=9)
        p.shape(path(("m", x, y - 22), ("l", x, y + 22)), width=9)


def reached_home(p, w, h):  # Ginger: phone held up showing "Reached home?", unimpressed, already knows the answer
    p.c.save()
    p.c.rotate(-7, 300, 720)
    p.rrect(130, 520, 470, 900, 40, fill=(48, 44, 54), width=13)
    p.rrect(152, 556, 448, 868, 24, fill=(250, 244, 230), width=0, line=None)
    p.rrect(170, 590, 420, 670, 22, fill=(214, 236, 196), width=7)
    p.text(295, 606, "Reached", "bold", 32, INK)
    p.text(295, 640, "home?", "bold", 32, INK)
    p.rrect(190, 700, 430, 760, 20, fill=(228, 224, 214), width=6)
    p.text(310, 718, "typing...", "bold", 28, (140, 128, 112))
    p.rrect(170, 790, 420, 850, 20, fill=(214, 236, 196), width=7)
    p.text(295, 806, "Reached?", "bold", 28, INK)
    p.c.restore()
    mitts(p, ((120, 700, 40, 52, 10, 1), (480, 760, 40, 52, -10, -1)), (255, 246, 224), 9)
    for x, y in ((520, 560), (570, 640)):
        p.circle(x, y, 20, fill=(214, 72, 66), width=7)
        p.text(x, y - 14, "1", "head", 26, (255, 250, 240))


def red_build(p, w, h):  # Leo: Santa hat over the crown, flat unamazed eyes, a laptop glowing red with BUILD FAILED
    gold, red = (244, 184, 84), (206, 62, 56)
    p.c.save()
    p.c.translate(0, 40)
    p.shape(path(("m", 262, 168), ("c", 300, 40, 430, 4, 540, 76), ("c", 560, 120, 560, 150, 556, 178), ("c", 460, 140, 360, 150, 262, 168), close=True), fill=red, width=11)
    p.rrect(244, 148, 580, 206, 28, fill=(252, 246, 232), width=11)
    p.circle(552, 66, 30, fill=(252, 246, 232), width=10)
    p.c.restore()
    oval(p, 254, 334, 58, 44, 0, fill=gold, width=0, line=None)
    oval(p, 442, 344, 58, 44, 0, fill=gold, width=0, line=None)
    eye(p, 254, 334, 40, look=(.8, .1), lid=.42, lid_fill=(232, 160, 66), pupil=.36, w=8, shine=False)
    eye(p, 442, 344, 40, look=(.8, .1), lid=.42, lid_fill=(232, 160, 66), pupil=.36, w=8, shine=False)
    p.shape(path(("m", 196, 292), ("l", 300, 306)), width=9)
    p.shape(path(("m", 388, 310), ("l", 490, 304)), width=9)
    p.rrect(70, 640, 600, 930, 24, fill=(52, 46, 54), width=10)
    p.rrect(98, 668, 572, 880, 10, fill=(214, 70, 62), width=7)
    p.shape(path(("m", 300, 700), ("l", 372, 772)), line=WHITE, width=22)
    p.shape(path(("m", 372, 700), ("l", 300, 772)), line=WHITE, width=22)
    p.text(335, 812, "BUILD FAILED", "head", 50, WHITE)
    p.rrect(40, 920, 630, 960, 12, fill=(92, 88, 98), width=8)
    mitts(p, ((84, 700, 44, 54, 10, 1), (588, 700, 44, 54, -10, -1)), gold, 10)


def emergency_contact(p, w, h):  # Pablo: wide curious eyes, a phone with an SOS button, a real question forming
    cream = (254, 237, 206)
    oval(p, 450, 430, 120, 104, 0, fill=cream, width=0, line=None)
    oval(p, 750, 330, 110, 96, 0, fill=cream, width=0, line=None)
    eye(p, 450, 430, 82, look=(.3, -.7), pupil=.62, w=12)
    eye(p, 750, 330, 72, look=(.3, -.7), pupil=.62, w=12)
    p.shape(path(("m", 680, 236), ("q", 750, 190, 830, 232)), width=13)
    p.c.save()
    p.c.rotate(-5, 680, 800)
    p.rrect(530, 540, 830, 1040, 40, fill=(60, 52, 50), width=13)
    p.rrect(554, 570, 806, 1010, 24, fill=(250, 240, 222), width=0, line=None)
    p.text(680, 612, "EMERGENCY", "head", 40, (196, 62, 54))
    p.text(680, 660, "CONTACT:", "head", 40, INK)
    p.text(680, 712, "YOU", "head", 62, INK)
    p.circle(680, 880, 66, fill=(206, 62, 56), width=10)
    p.text(680, 858, "SOS", "head", 50, WHITE)
    p.c.restore()
    mitts(p, ((530, 860, 50, 74, 12, 1), (838, 840, 50, 74, -12, -1)), (56, 46, 42), 13, knuckle=False)


def shared_roll(p, w, h):  # Coco: eyes open and fixed on you, a foil roll held out, half already offered
    fur = (203, 134, 78)
    oval(p, 231, 238, 62, 54, -10, fill=fur, width=0, line=None)
    oval(p, 388, 156, 56, 46, 10, fill=fur, width=0, line=None)
    eye(p, 231, 238, 40, look=(.2, -.1), pupil=.62, w=8)
    eye(p, 388, 156, 34, look=(.2, -.1), pupil=.62, w=8)
    foil, shade = (222, 228, 232), (178, 188, 196)
    p.c.save()
    p.c.rotate(-25, 460, 310)
    p.rrect(300, 244, 640, 388, 64, fill=foil, width=11)
    for x in (380, 450, 520, 590):
        p.shape(path(("m", x, 262), ("l", x + 10, 370)), line=shade, width=8)
    p.shape(path(("m", 626, 262), ("c", 676, 288, 676, 348, 626, 372)), fill=(240, 184, 96), width=10)
    sp.heart(p, 455, 316, 1.5, fill=(206, 74, 64))
    p.c.restore()
    mitts(p, ((360, 388, 44, 52, 10, 1), (560, 292, 44, 52, -10, -1)), fur, 11)


def chai_cup(p, w, h):  # Coco: eyes shut, a steaming clay cup of chai held in both paws, nothing else matters
    cup = path(("m", 350, 205), ("l", 580, 205), ("l", 552, 410), ("q", 545, 440, 515, 440), ("l", 415, 440), ("q", 385, 440, 378, 410), close=True)
    p.shape(cup, fill=(214, 122, 78), width=11)
    p.rrect(342, 190, 588, 232, 18, fill=(110, 70, 48), width=9)
    p.shape(path(("m", 580, 250), ("c", 650, 250, 650, 360, 560, 372)), width=12)
    for x in (410, 470, 530):
        p.shape(path(("m", x, 160), ("c", x - 30, 120, x + 30, 90, x, 40)), line=(240, 236, 228), width=11)
    p.circle(465, 330, 15, fill=(244, 214, 98), width=0, line=None)
    mitts(p, ((372, 330, 46, 52, 10, 1), (556, 330, 46, 52, -10, -1)), (203, 134, 78), 11)


def approved_form(p, w, h, head=("APPLICATION", "TO BE FRIENDS")):  # Leo: a form with a thick red APPROVED stamp
    gold = (214, 160, 74)
    p.rrect(250, 540, 600, 860, 14, fill=(255, 248, 230), width=9)
    p.text(425, 566, head[0], "bold", 30, (140, 112, 84))
    p.text(425, 606, head[1], "bold", 30, (140, 112, 84))
    for k, x0, x1 in ((668, 292, 560), (700, 292, 500), (732, 292, 540)):
        p.shape(path(("m", x0, k), ("l", x1, k)), line=(176, 156, 132), width=5)
    p.c.save()
    p.c.rotate(-12, 440, 800)
    p.rrect(306, 764, 580, 842, 10, line=(200, 52, 46), width=9)
    p.text(443, 777, "APPROVED", "head", 52, (200, 52, 46))
    p.c.restore()
    p.circle(260, 560, 12, fill=gold, width=5)
    mitts(p, ((246, 760, 42, 54, 10, 1), (606, 760, 42, 54, -10, -1)), (252, 214, 140), 10)


def study_plan(p, w, h):  # Leo: the 2027 study plan form, stamped APPROVED
    approved_form(p, w, h, ("2027 STUDY PLAN", "PANIC REVISION"))


RECIPES = {  # new file: (character, base drawing, recipe)
    "Pablo/deadpan_F": ("soft_smile_F", tech_support),
    "Leo/shocked_F_2": ("shocked_F", blown_up),
    "Coco/soft_smile_F": ("delighted_F", bookworm),
    "Frankie/crying_F_2": ("crying_F", heartbroken),
    "Ginger/sleepy_F": ("side_eye_F", no_sleep),
    "Rocky/smug_F": ("laughing_F", too_cool),
    "Ginger/deadpan_F_2": ("deadpan_F", certificate),
    "Rocky/scheming_F_2": ("scheming_F", safety_officer),
    "Frankie/soft_smile_F_2": ("soft_smile_F", still_friends),
    "Pablo/delighted_F": ("wistful_F", good_news),
    "Leo/smug_F_2": ("smug_F", was_right),
    "Coco/delighted_F_2": ("delighted_F", packed_lunch),
    "Ginger/deadpan_F_3": ("deadpan_F", job_hunt),
    "Leo/shocked_F_3": ("shocked_F", caught_out),
    "Ginger/sleepy_F_2": ("deadpan_F", standup_mug),
    "Rocky/scheming_F_3": ("scheming_F", password_note),
    "Pablo/soft_smile_F_2": ("soft_smile_F", three_am_call),
    "Ginger/side_eye_F_2": ("side_eye_F", rejection_letter),
    "Coco/sleepy_F_2": ("sleepy_F", packed_lunch),
    "Rocky/laughing_F_2": ("laughing_F", unread_syllabus),
    "Ginger/side_eye_F_3": ("side_eye_F", reached_home),
    "Leo/smug_F_3": ("smug_F", red_build),
    "Pablo/soft_smile_F_3": ("soft_smile_F", emergency_contact),
    "Coco/delighted_F_3": ("delighted_F", shared_roll),
    "Coco/delighted_F_4": ("delighted_F", chai_cup),
    "Leo/proud_F_2": ("proud_F", approved_form),
    "Rocky/smug_F_2": ("scheming_F", too_cool),
    "Coco/sleepy_F_3": ("sleepy_F", chai_cup),
    "Pablo/wistful_F_2": ("wistful_F", emergency_contact),
    "Rocky/laughing_F_3": ("laughing_F", safety_officer),
    "Leo/smug_F_4": ("smug_F", study_plan),
    "Pablo/soft_smile_F_4": ("soft_smile_F", good_news),
    "Rocky/laughing_F_4": ("laughing_F", password_note),
    "Coco/sleepy_F_4": ("sleepy_F", bookworm),
    "Leo/shocked_F_4": ("proud_F", blown_up),
    "Ginger/side_eye_F_4": ("side_eye_F", job_hunt),
    "Rocky/scheming_F_4": ("scheming_F", unread_syllabus),
    "Frankie/side_eye_F_2": ("side_eye_F", still_friends),
}


def make(key):
    name, stem = key.split("/")
    base, recipe = RECIPES[key]
    folder = ROOT / "02_Characters" / name / "poses"
    src = Image.open(folder / f"{base}.png").convert("RGBA")
    pad = 70  # room for hats, smoke and headsets above the drawing
    page = Image.new("RGBA", (src.width + 2 * pad, src.height + pad), (0, 0, 0, 0))
    page.paste(src, (pad, pad))
    pen = sp.Pen(page.width, page.height)
    pen.c.translate(pad, pad)
    recipe(pen, src.width, src.height)
    out = Image.alpha_composite(page, pen.image())
    a, b = (np.asarray(x.convert("RGBA")).astype(int) for x in (page, out))
    body = (a[..., 3] > 128) | (b[..., 3] > 128)
    changed = float(((np.abs(a - b).sum(-1) > 60) & body).sum() / body.sum())
    box = out.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    bottom = box[3] if out.getchannel("A").crop((0, out.height - 4, out.width, out.height)).getbbox() is None else out.height
    out.crop((box[0], box[1], box[2], bottom)).save(folder / f"{stem}.png")
    return {"base": f"{base}.png", "changed": round(changed, 3)}


def main(force=False):
    book = json.loads(BOOK.read_text()) if BOOK.exists() else {}
    for key in RECIPES:
        name, stem = key.split("/")
        if force or not (ROOT / "02_Characters" / name / "poses" / f"{stem}.png").exists():
            book[f"{key}.png"] = make(key)
            print(key, book[f"{key}.png"])
    BOOK.write_text(json.dumps(book, indent=1) + "\n")


if __name__ == "__main__":
    main("all" in sys.argv[1:])
