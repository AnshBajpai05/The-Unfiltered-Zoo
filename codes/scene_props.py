"""Small hand-drawn-style props and rooms for duo posts: beds, night windows, clocks, a rose, a Wi-Fi sign.
Drawn in code with skia (already a daily dependency), so they cost nothing and never repeat a character drawing."""

import math

import numpy as np
import skia
from PIL import Image

INK = (56, 32, 15)


def _c(rgb, a=255):
    return skia.Color(*rgb, a)


class Pen:
    """A transparent page to draw on; call .image() for the PIL result."""

    def __init__(self, w=1080, h=1350):
        self.s = skia.Surface(w, h)
        self.c = self.s.getCanvas()
        self.c.clear(skia.ColorTRANSPARENT)

    def shape(self, path, fill=None, line=INK, width=7):
        if fill is not None:
            self.c.drawPath(path, skia.Paint(Color=_c(fill), AntiAlias=True))
        if line is not None and width:
            self.c.drawPath(path, skia.Paint(Color=_c(line), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width,
                                             StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap))

    def rrect(self, x0, y0, x1, y1, r, **k):
        p = skia.Path()
        p.addRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r)
        self.shape(p, **k)

    def circle(self, x, y, r, **k):
        p = skia.Path()
        p.addCircle(x, y, r)
        self.shape(p, **k)

    def glow(self, x, y, r, rgb, a=90):
        sh = skia.GradientShader.MakeRadial(center=(x, y), radius=r, colors=[_c(rgb, a), _c(rgb, 0)])
        self.c.drawCircle(x, y, r, skia.Paint(Shader=sh, AntiAlias=True))

    def text(self, x, y, words, face, size, rgb):
        """Lettering in the house fonts, centred on x with its capitals starting at y."""
        from PIL import ImageDraw
        import zoo_render as zr
        pad, k = 12, 3
        im = Image.new('RGBA', (int(zr.width(words, face, size * k)) + pad * 2, int(size * k * 1.5)), (0, 0, 0, 0))
        zr.draw_line(ImageDraw.Draw(im), im.width / 2, pad, words, face, size * k, tuple(rgb) + (255,), 'm')
        sk = skia.Image.fromarray(np.asarray(im).copy(), colorType=skia.kRGBA_8888_ColorType)
        self.c.drawImageRect(sk, skia.Rect.MakeXYWH(x - im.width / k / 2, y - pad / k, im.width / k, im.height / k),
                             skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(AntiAlias=True))

    def image(self):
        a = self.s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        return Image.fromarray(np.asarray(a), 'RGBA')


def wall(w, h, top, bottom):
    """A plain room wall: a soft vertical gradient."""
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top)[None, None] * (1 - t) + np.array(bottom)[None, None] * t
    return Image.fromarray(np.repeat(a, w, 1).astype('uint8'), 'RGB')


def window(p, x0, y0, x1, y1, sky, moon=True, sun=None):
    p.rrect(x0, y0, x1, y1, 14, fill=sky, width=0, line=None)
    if moon:
        cx, cy, r = x0 + (x1 - x0) * .64, y0 + (y1 - y0) * .34, (x1 - x0) * .17
        p.glow(cx, cy, r * 2.6, (255, 240, 200), 110)
        p.circle(cx, cy, r, fill=(255, 240, 205), width=0, line=None)
        p.circle(cx - r * .42, cy - r * .18, r * .86, fill=sky, width=0, line=None)
        for fx, fy, s in ((.2, .2, 4), (.33, .62, 3), (.82, .7, 4), (.14, .82, 3)):
            p.circle(x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy, s, fill=(255, 244, 214), width=0, line=None)
    if sun:
        cx = (x0 + x1) / 2
        p.c.save()
        p.c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), skia.ClipOp.kIntersect, True)
        p.glow(cx, y1, (x1 - x0) * .8, sun, 200)
        p.circle(cx, y1 + 10, (x1 - x0) * .2, fill=(255, 205, 130), width=0, line=None)
        p.c.restore()
    for a, b in (((x0 + x1) / 2, None), (None, (y0 + y1) / 2)):
        q = skia.Path()
        (q.moveTo(a, y0), q.lineTo(a, y1)) if a else (q.moveTo(x0, b), q.lineTo(x1, b))
        p.shape(q, line=INK, width=8)
    p.rrect(x0, y0, x1, y1, 14, line=INK, width=11)


def pillow(p, x0, y0, x1, y1, fill=(252, 243, 226)):
    q = skia.Path()
    b = 18
    q.moveTo(x0 + 20, y0 + 14)
    q.quadTo((x0 + x1) / 2, y0 - b, x1 - 20, y0 + 14)
    q.quadTo(x1 + b, (y0 + y1) / 2, x1 - 14, y1 - 10)
    q.quadTo((x0 + x1) / 2, y1 + b, x0 + 14, y1 - 10)
    q.quadTo(x0 - b, (y0 + y1) / 2, x0 + 20, y0 + 14)
    q.close()
    p.shape(q, fill=fill, width=7)


def duvet(p, x0, x1, y, bottom, fill=(122, 141, 84), fold=(252, 243, 226), bumps=(0, -26, 6, -20, 4)):
    """A duvet from x0 to x1 whose top edge rises over whoever is under it."""
    n = len(bumps) - 1
    pts = [(x0 + (x1 - x0) * i / n, y + b) for i, b in enumerate(bumps)]

    def edge(q, dy, rev=False):
        seq = [(a, b + dy) for a, b in pts]
        seq = seq[::-1] if rev else seq
        for (ax, ay), (bx, by) in zip(seq, seq[1:]):
            q.cubicTo((ax + bx) / 2, ay, (ax + bx) / 2, by, bx, by)

    body = skia.Path()
    body.moveTo(*pts[0])
    edge(body, 0)
    body.lineTo(x1, bottom)
    body.lineTo(x0, bottom)
    body.close()
    p.shape(body, fill=fill, width=8)
    p.c.save()
    p.c.clipPath(body, skia.ClipOp.kIntersect, True)
    dark = tuple(int(v * .86) for v in fill)
    for k in range(-2, 14):  # a quilted pattern
        for s in (1, -1):
            q = skia.Path()
            q.moveTo(x0 + k * 120, y - 60)
            q.lineTo(x0 + k * 120 + s * 480, y + 420)
            p.shape(q, line=dark, width=6)
    p.c.restore()
    f = skia.Path()
    f.moveTo(*pts[0])
    edge(f, 0)
    f.lineTo(pts[-1][0], pts[-1][1] + 64)
    edge(f, 64, rev=True)
    f.close()
    p.shape(f, fill=fold, width=8)


def headboard(p, x0, x1, y, bottom, fill=(140, 92, 58)):
    p.rrect(x0, y, x1, bottom, 44, fill=fill, width=9)
    p.rrect(x0 + 34, y + 34, x1 - 34, bottom, 28, fill=tuple(int(v * 1.12) for v in fill), line=tuple(int(v * .7) for v in fill), width=5)


def rose(p, x, y, s=1.0, lean=0.0):
    p.c.save()
    p.c.translate(x, y)
    p.c.rotate(lean)
    p.c.scale(s, s)
    q = skia.Path()
    q.moveTo(0, 0)
    q.quadTo(6, 70, -2, 150)
    p.shape(q, line=INK, width=17)
    p.shape(q, line=(96, 136, 70), width=8)
    leaf = skia.Path()
    leaf.moveTo(2, 70)
    leaf.quadTo(44, 40, 60, 66)
    leaf.quadTo(36, 96, 2, 70)
    leaf.close()
    p.shape(leaf, fill=(116, 158, 84), width=6)
    for dx, dy, r, c in ((-22, -18, 30, (196, 52, 50)), (22, -18, 30, (196, 52, 50)), (0, -2, 31, (212, 66, 60)), (0, -34, 31, (222, 84, 74))):
        p.circle(dx, dy, r, fill=c, width=6)
    sw = skia.Path()
    sw.moveTo(-12, -34)
    sw.cubicTo(-12, -56, 18, -54, 14, -34)
    sw.cubicTo(10, -20, -6, -24, -2, -36)
    p.shape(sw, line=INK, width=5)
    p.c.restore()


def heart(p, x, y, s, fill=(214, 72, 66), lean=0):
    p.c.save()
    p.c.translate(x, y)
    p.c.rotate(lean)
    p.c.scale(s, s)
    q = skia.Path()
    q.moveTo(0, 14)
    q.cubicTo(-34, -10, -18, -36, 0, -18)
    q.cubicTo(18, -36, 34, -10, 0, 14)
    q.close()
    p.shape(q, fill=fill, width=5)
    p.c.restore()


def wifi(p, x, y, s=1.0, live=(105, 120, 59), bad=(200, 70, 54)):
    """A full-strength Wi-Fi sign with a red warning badge: connected, no internet."""
    for i, r in enumerate((104, 70, 36)):
        q = skia.Path()
        q.addArc(skia.Rect.MakeLTRB(x - r * s, y - r * s, x + r * s, y + r * s), 225, 90)
        p.shape(q, line=INK, width=24 * s)
        p.shape(q, line=live, width=13 * s)
    p.circle(x, y, 13 * s, fill=live, width=6 * s)
    bx, by, r = x + 62 * s, y - 2 * s, 33 * s
    p.circle(bx, by, r, fill=bad, width=7 * s)
    q = skia.Path()
    q.moveTo(bx, by - 17 * s)
    q.lineTo(bx, by + 3 * s)
    p.shape(q, line=(255, 246, 228), width=9 * s)
    p.circle(bx, by + 17 * s, 5 * s, fill=(255, 246, 228), width=0, line=None)


def clock_box(p, x, y, w=210, h=104):
    p.rrect(x, y, x + w, y + h, 24, fill=(72, 60, 56), width=8)
    p.rrect(x + 16, y + 16, x + w - 16, y + h - 16, 12, fill=(26, 20, 20), width=0, line=None)


def tired_laptop(p, x, y, w=400, label=None):
    """An open laptop with an exhausted face on its screen: the machine as a character. Returns the label's centre."""
    h = w * .68
    p.glow(x + w / 2, y + h / 2, w * .95, (150, 200, 235), 95)
    p.rrect(x, y, x + w, y + h, 24, fill=(70, 62, 66), width=9)
    p.rrect(x + 20, y + 20, x + w - 20, y + h - 18, 12, fill=(176, 212, 226), width=5)
    cy = y + h * .44
    for side in (-1, 1):
        cx, r = x + w / 2 + side * w * .16, w * .098
        p.circle(cx, cy, r, fill=(255, 250, 238), width=7)
        p.circle(cx - r * .28, cy + r * .42, r * .36, fill=INK, width=0, line=None)
        lid = skia.Path()  # heavy upper lid
        lid.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), 180, 180)
        lid.lineTo(cx - r, cy + r * .12)
        lid.lineTo(cx + r, cy + r * .12)
        lid.close()
        p.shape(lid, fill=(138, 178, 198), width=7)
        bag = skia.Path()
        bag.moveTo(cx - r * .7, cy + r * 1.36)
        bag.quadTo(cx, cy + r * 1.72, cx + r * .7, cy + r * 1.36)
        p.shape(bag, line=(92, 128, 150), width=6)
    m = skia.Path()
    m.moveTo(x + w * .42, y + h * .77)
    m.quadTo(x + w * .5, y + h * .715, x + w * .58, y + h * .77)
    p.shape(m, line=INK, width=8)
    q = skia.Path()
    q.moveTo(x - 4, y + h)
    q.lineTo(x + w + 4, y + h)
    q.lineTo(x + w + 34, y + h + 36)
    q.lineTo(x - 34, y + h + 36)
    q.close()
    p.shape(q, fill=(186, 176, 168), width=9)


def dead_laptop(p, x, y, w=330):
    """A laptop that will not be coming back: black screen, smoke."""
    h = w * .66
    for dx, r, up in ((.3, 24, 60), (.42, 34, 112), (.3, 26, 168), (.62, 20, 70), (.72, 28, 124)):
        p.circle(x + w * dx, y - up, r, fill=(196, 188, 180), width=6)
    p.rrect(x, y, x + w, y + h, 20, fill=(70, 62, 60), width=8)
    p.rrect(x + 17, y + 17, x + w - 17, y + h - 15, 10, fill=(22, 17, 16), width=0, line=None)
    for side in (-1, 1):
        cx, cy, r = x + w / 2 + side * w * .14, y + h * .42, w * .05
        for a, b in (((-r, -r), (r, r)), ((-r, r), (r, -r))):
            q = skia.Path()
            q.moveTo(cx + a[0], cy + a[1])
            q.lineTo(cx + b[0], cy + b[1])
            p.shape(q, line=(236, 112, 86), width=8)
    m = skia.Path()
    m.moveTo(x + w * .4, y + h * .72)
    m.quadTo(x + w * .5, y + h * .62, x + w * .6, y + h * .72)
    p.shape(m, line=(236, 112, 86), width=8)
    q = skia.Path()
    q.moveTo(x - 4, y + h)
    q.lineTo(x + w + 4, y + h)
    q.lineTo(x + w + 30, y + h + 32)
    q.lineTo(x - 30, y + h + 32)
    q.close()
    p.shape(q, fill=(178, 166, 150), width=8)


def tissues(p, x, y, w=210):
    h = w * .56
    t = skia.Path()
    t.moveTo(x + w * .34, y + 10)
    t.cubicTo(x + w * .2, y - 50, x + w * .44, y - 46, x + w * .46, y - 78)
    t.cubicTo(x + w * .6, y - 40, x + w * .84, y - 66, x + w * .68, y + 10)
    t.close()
    p.shape(t, fill=(255, 252, 244), width=7)
    p.rrect(x, y, x + w, y + h, 18, fill=(140, 176, 190), width=8)
    p.rrect(x + w * .26, y + 12, x + w * .74, y + 30, 9, fill=(60, 44, 34), width=0, line=None)
    heart(p, x + w / 2, y + h * .72, 1.0, fill=(236, 240, 238))


def phone(p, x, y, w=220, lean=-6):
    """A phone showing one sent message and nothing back."""
    h = w * 1.78
    p.c.save()
    p.c.translate(x + w / 2, y + h / 2)
    p.c.rotate(lean)
    p.c.translate(-w / 2, -h / 2)
    p.rrect(0, 0, w, h, 34, fill=(60, 52, 50), width=9)
    p.rrect(14, 16, w - 14, h - 16, 22, fill=(250, 240, 222), width=0, line=None)
    p.circle(w / 2, 62, 24, fill=(234, 180, 109), width=5)
    p.rrect(62, 118, w - 28, 182, 22, fill=(150, 178, 106), width=5)
    p.rrect(40, 204, w - 28, 268, 22, fill=(150, 178, 106), width=5)
    for k in range(2):  # blue "seen" ticks
        q = skia.Path()
        bx = w - 78 + k * 16
        q.moveTo(bx, 296)
        q.lineTo(bx + 9, 306)
        q.lineTo(bx + 27, 284)
        p.shape(q, line=(64, 146, 206), width=7)
    p.c.restore()
