"""Drawing primitives for layered Zoo characters. Coordinates are local to each actor."""

import re
from contextlib import contextmanager
from functools import lru_cache

import skia as sk

ink = "30191b"
paper = "fff3cf"


@lru_cache(2048)
def path(s):
    p = sk.Path()
    tokens = iter(re.findall(r"[MLCQZ]|-?\d+(?:\.\d+)?", s))
    for op in tokens:
        func, n = {
            "M": (p.moveTo, 2),
            "C": (p.cubicTo, 6),
            "Q": (p.quadTo, 4),
            "L": (p.lineTo, 2),
            "Z": (p.close, 0),
        }[op]
        func(*(float(next(tokens)) for _ in range(n)))
    return p


def col(c):
    return int(("ff" if len(c) == 6 else "") + c, 16)


@lru_cache(1600)
def paint(fill, b=0):
    pen = sk.Paint(AntiAlias=True)
    if isinstance(fill, tuple):
        x, y, u, v, *cs = fill
        pen.setShader(
            sk.GradientShader.MakeLinear([(x, y), (u, v)], list(map(col, cs)))
        )
    else:
        pen.setColor(col(fill))
    if b:
        pen.setStyle(sk.Paint.kStroke_Style)
        pen.setStrokeWidth(b)
        pen.setStrokeCap(sk.Paint.kRound_Cap)
        pen.setStrokeJoin(sk.Paint.kRound_Join)
    return pen


class Pen:
    def __init__(self, c):
        self.c = c

    @contextmanager
    def at(self, x=0, y=0, angle=0, sx=1, sy=None):
        self.c.save()
        self.c.translate(x, y)
        self.c.rotate(angle)
        self.c.scale(sx, sx if sy is None else sy)
        try:
            yield
        finally:
            self.c.restore()

    @contextmanager
    def clip(self, p):
        self.c.save()
        self.c.clipPath(p, doAntiAlias=True)
        try:
            yield
        finally:
            self.c.restore()

    def p(self, p, fill=None, b=0, o=ink):
        if isinstance(p, str):
            p = path(p)
        if fill:
            self.c.drawPath(p, paint(fill))
        if b:
            self.c.drawPath(p, paint(o, b))
        return p

    def e(self, x, y, w, h, fill=None, b=0, o=ink):
        return self.p(
            sk.Path().addOval(sk.Rect.MakeLTRB(x - w, y - h, x + w, y + h)), fill, b, o
        )

    def r(self, x, y, w, h, rad, fill=None, b=0, o=ink):
        return self.p(
            sk.Path().addRoundRect(sk.Rect.MakeXYWH(x, y, w, h), rad, rad), fill, b, o
        )

    def l(self, coords, b=3, o=ink):
        p = sk.Path().moveTo(*coords[:2])
        if len(coords) == 8:
            p.cubicTo(*coords[2:])
        elif len(coords) == 6:
            p.quadTo(*coords[2:])
        else:
            p.lineTo(*coords[2:])
        self.p(p, None, b, o)


def ease(t):
    u = min(1, max(0, t))
    return u * u * (3 - 2 * u)


def ramp(t, a, b):
    return ease((t - a) / (b - a))


def pulse(t, a, b, c, d):
    return ramp(t, a, b) - ramp(t, c, d)


def blink(t, *times):
    return max(pulse(t, v - 0.075, v, v + 0.028, v + 0.125) for v in times)
