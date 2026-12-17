"""Render Unfiltered Zoo posts (1080x1350 PNG) and Reels (1080x1920 MP4) from JSON specs.

Python 3.10+. Needs Pillow and fonttools, plus ffmpeg on PATH or the imageio-ffmpeg package.
Spec formats are documented in automation/SPECS.md. Music comes from zoo_music.py (generated, original).

    python zoo_render.py post  spec.json  out_dir
    python zoo_render.py reel  spec.json  out_dir
"""
import array, functools, json, math, random, re, shutil, subprocess, sys, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FONTS = HERE / 'fonts'
CAST = ['Leo', 'Frankie', 'Rocky', 'Ginger', 'Pablo', 'Coco']

CREAM = (251, 232, 200)
PAPER = (255, 243, 222)
HONEY = (234, 180, 109)
HONEY_LIGHT = (246, 214, 164)
INK = (56, 32, 15)
OLIVE = (105, 120, 59)
RUST = (185, 77, 53)
NIGHT = (40, 26, 18)
BLACK = (14, 9, 6)

# Character crops as fractions of the approved poster (Original_<Name>.png).
# "wide" keeps desk props; "close" is Studio's circular portrait crop.
WIDE = {name: (0.03, 0.195, 0.97, 0.472) for name in CAST}
CLOSE_X = {'Rocky': .44, 'Leo': .45, 'Coco': .43}
CLOSE_Y = {'Coco': .375, 'Rocky': .34, 'Leo': .34}

EMOJI = re.compile('[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF️‍⬀-⯿]')


# ---------------------------------------------------------------- fonts
FACES = {'head': ('Baloo2.ttf', 'ExtraBold'), 'bold': ('Baloo2.ttf', 'Bold'),
         'semi': ('Baloo2.ttf', 'SemiBold'), 'hand': ('PatrickHand-Regular.ttf', None)}


@functools.lru_cache(maxsize=None)
def coverage(file):
    try:
        from fontTools.ttLib import TTFont
        return frozenset(TTFont(FONTS / file).getBestCmap())
    except Exception:
        return None


@functools.lru_cache(maxsize=512)
def font(face, size):
    file, weight = FACES[face]
    f = ImageFont.truetype(str(FONTS / file), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def runs(text, face):
    """Split text into (run, face) pieces, falling back to Baloo 2 for missing glyphs."""
    cov = coverage(FACES[face][0])
    if cov is None:
        return [(text, face)]
    out = []
    for ch in text:
        f = face if (ord(ch) in cov or ch.isspace()) else 'bold'
        if out and out[-1][1] == f:
            out[-1] = (out[-1][0] + ch, f)
        else:
            out.append((ch, f))
    return out


def clean(text):
    """Strip emoji and control characters the fonts cannot draw."""
    return re.sub(r'[ \t]+', ' ', EMOJI.sub('', str(text))).strip()


def width(text, face, size):
    return sum(font(f, size).getlength(r) for r, f in runs(text, face))


@functools.lru_cache(maxsize=None)
def cap(face):
    """Cap height as a fraction of the font size, measured from the font itself."""
    f = font(face, 100)
    return (f.getmetrics()[0] - f.getbbox('H')[1]) / 100


DESC = 0.27  # room for descenders below the baseline, as a fraction of size


def visual(face, size, n, spacing=1.18, gaps=0.0):
    """Height from the top of the first line's capitals to the bottom of the last line's descenders."""
    return (n - 1 + gaps) * size * spacing + (cap(face) + DESC) * size


def draw_line(d, x, y, text, face, size, fill, anchor='l', stroke=0, stroke_fill=None):
    """Draw one line. x is the left edge, centre or right edge (anchor l/m/r). y is the top of the capitals."""
    w = width(text, face, size)
    if anchor == 'm':
        x -= w / 2
    elif anchor == 'r':
        x -= w
    base = y + cap(face) * size
    for r, f in runs(text, face):
        d.text((x, base), r, font=font(f, size), fill=fill, anchor='ls', stroke_width=stroke, stroke_fill=stroke_fill)
        x += font(f, size).getlength(r)


def lines_at(d, lines, face, size, cx, y, fill, spacing=1.18, stroke=0, stroke_fill=None):
    for i, line in enumerate(lines):
        draw_line(d, cx, y + i * size * spacing, line, face, size, fill, 'm', stroke, stroke_fill)


def banner(d, text, face, box_w, max_h, start, low, cx, y, fill=HONEY, ink=INK, pad=30):
    """Wrap text to fit, draw a brush banner sized to it, centre the text inside. Returns (bottom, fits)."""
    size, wrapped, h, ok = fit([text], face, box_w - 2 * pad - 40, max_h, start, low)
    lines = wrapped[0]
    bh = visual(face, size, len(lines)) + 2 * pad
    brush(d, (cx - box_w / 2, y, cx + box_w / 2, y + bh), fill)
    lines_at(d, lines, face, size, cx, y + pad, ink)
    return y + bh, ok


def wrap(text, face, size, max_w):
    lines = []
    for para in str(text).split('\n'):
        words, cur = para.split(' '), ''
        for w in words:
            trial = (cur + ' ' + w).strip()
            if cur and width(trial, face, size) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = trial
        lines.append(cur)
    return lines


def balanced(text, face, size, max_w):
    """wrap(), then even out each paragraph's lines: the narrowest width that keeps the same line count.
    Stops a lone last word ("He told no / one.") without changing how many lines a block takes."""
    out = []
    for para in str(text).split('\n'):
        lines = wrap(para, face, size, max_w)
        if len(lines) > 1:
            lo, hi = max(width(w, face, size) for w in para.split(' ')), max_w
            while hi - lo > 4:
                mid = (lo + hi) / 2
                lo, hi = (lo, mid) if len(wrap(para, face, size, mid)) <= len(lines) else (mid, hi)
            lines = wrap(para, face, size, hi)
        out += lines
    return out


def fit(blocks, face, max_w, max_h, start, low, spacing=1.18, gap=0.55):
    """Find the largest size where every block (a paragraph) wraps inside max_w x max_h."""
    size = start
    while True:
        wrapped = [balanced(b, face, size, max_w) for b in blocks]
        n = sum(len(w) for w in wrapped)
        h = visual(face, size, n, spacing, max(0, len(blocks) - 1) * gap)
        if (h <= max_h and all(width(l, face, size) <= max_w for w in wrapped for l in w)) or size <= low:
            return size, wrapped, h, h <= max_h and all(width(l, face, size) <= max_w for w in wrapped for l in w)
        size -= 2


def text_block(d, blocks, face, box, fill, start, low, align='m', spacing=1.18, gap=0.55, valign='m', stroke=0, stroke_fill=None):
    x0, y0, x1, y1 = box
    size, wrapped, h, ok = fit(blocks, face, x1 - x0, y1 - y0, start, low, spacing, gap)
    lh = size * spacing
    y = y0 + ((y1 - y0 - h) / 2 if valign == 'm' else 0)
    for i, lines in enumerate(wrapped):
        for line in lines:
            x = {'l': x0, 'm': (x0 + x1) / 2, 'r': x1}[align]
            draw_line(d, x, y, line, face, size, fill, align, stroke, stroke_fill)
            y += lh
        y += lh * gap
    return ok


# ---------------------------------------------------------------- art
@functools.lru_cache(maxsize=4)
def paper(w, h, tone=CREAM):
    random.seed(7)
    base = Image.new('RGB', (w, h), tone)
    noise = Image.effect_noise((w // 4, h // 4), 22).resize((w, h), Image.BICUBIC)
    grain = Image.merge('RGB', [noise] * 3)
    return Image.blend(base, grain, 0.05)


@functools.lru_cache(maxsize=None)
def poster(name):
    if name not in CAST:
        raise ValueError(f'Unknown character {name!r}. Use one of {CAST}.')
    return Image.open(ROOT / '02_Characters' / name / f'Original_{name}.png').convert('RGB')


@functools.lru_cache(maxsize=64)
def crop(name, kind='wide'):
    if name == 'crew':  # approved group art: all six
        im = Image.open(ROOT / '01_Brand_Identity' / 'Profile_Picture.png').convert('RGB')
        s = min(im.size)
        return im.crop(((im.width - s) // 2, (im.height - s) // 2, (im.width + s) // 2, (im.height + s) // 2))
    im = poster(name)
    w, h = im.size
    if kind == 'close':
        s = w * .49
        cx, cy = w * CLOSE_X.get(name, .47), h * CLOSE_Y.get(name, .345)
        return im.crop((int(cx - s / 2), int(cy - s / 2), int(cx + s / 2), int(cy + s / 2)))
    cx, cy = w * CLOSE_X.get(name, .47), h * CLOSE_Y.get(name, .345)
    if kind == 'face':  # tight on the face: eyes and mouth do the acting
        s = w * .34
        return im.crop((int(cx - s / 2), int(cy - s * .58), int(cx + s / 2), int(cy + s * .42)))
    if kind == 'avatar':  # a little looser than 'face', nudged towards where each one looks
        s, cx = w * .40, cx + w * {'Leo': .035, 'Ginger': .02}.get(name, 0)
        return im.crop((int(cx - s / 2), int(cy - s * .57), int(cx + s / 2), int(cy + s * .43)))
    if kind == 'body':  # head and shoulders with a little of the desk
        return im.crop((int(cx - w * .36), int(cy - h * .13), int(cx + w * .36), int(cy + h * .135)))
    x0, y0, x1, y1 = WIDE[name]
    return im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))


@functools.lru_cache(maxsize=None)
def logo():
    im = Image.open(ROOT / '01_Brand_Identity' / 'Mandatory_Logo.jpeg').convert('RGB')
    lum = im.convert('L')
    # Ink is dark, paper is ~230. Key the paper out so the official mark sits on any background unchanged.
    alpha = lum.point(lambda v: max(0, min(255, int((215 - v) * 255 / 150))))
    out = im.copy()
    out.putalpha(alpha)
    return out


def put_logo(img, cx, top, w, pill=False):
    lg = logo()
    h = round(lg.height * w / lg.width)
    lg = lg.resize((w, h), Image.LANCZOS)
    x = round(cx - w / 2)
    if pill:
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((x - 26, top - 14, x + w + 26, top + h + 14), radius=(h + 28) // 2, fill=PAPER)
    img.paste(lg, (x, top), lg)
    return top + h


def move_logo(img, spot, pill=False, w=290):
    """The official mark in one of the corners or the middle, unchanged, so a day's posts don't all open the same way.
    Drawn last, so nothing hides it. Returns False when the spot isn't empty."""
    half, h = w / 2, logo().height * w / logo().width
    x = {'left': SAFE + half, 'right': W - SAFE - half}.get(spot.rpartition('_')[2], W / 2)
    top = H - 40 - int(h) if spot.startswith('bottom') else 40
    under = img.crop((int(x - half - 14), int(top - 10), int(x + half + 14), int(top + h + 10))).convert('L').filter(ImageFilter.GaussianBlur(3))
    low, high = under.getextrema()
    put_logo(img, x, top, w, pill=pill)
    return high - low <= 40



def rounded_mask(size, radius):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def card(img, art, box, radius=46, outline=8, zoom=1.0, dim=1.0, circle=False):
    """Paste art into box with a cream ring and chocolate outline. zoom > 1 crops in (push-in)."""
    x0, y0, x1, y1 = [round(v) for v in box]
    bw, bh = x1 - x0, y1 - y0
    aw, ah = art.size
    scale = max(bw / aw, bh / ah) * zoom
    sw, sh = aw * scale, ah * scale
    left, top = (sw - bw) / 2 / scale, (sh - bh) / 2 / scale
    piece = art.crop((round(left), round(top), round(left + bw / scale), round(top + bh / scale))).resize((bw, bh), Image.LANCZOS)
    if dim != 1.0:
        piece = ImageEnhance.Brightness(piece).enhance(dim)
    d = ImageDraw.Draw(img)
    ring = 14
    if circle:
        d.ellipse((x0 - ring - outline, y0 - ring - outline, x1 + ring + outline, y1 + ring + outline), fill=INK)
        d.ellipse((x0 - ring, y0 - ring, x1 + ring, y1 + ring), fill=PAPER)
        m = Image.new('L', (bw, bh), 0)
        ImageDraw.Draw(m).ellipse((0, 0, bw - 1, bh - 1), fill=255)
    else:
        d.rounded_rectangle((x0 - ring - outline, y0 - ring - outline, x1 + ring + outline, y1 + ring + outline), radius=radius + ring + outline, fill=INK)
        d.rounded_rectangle((x0 - ring, y0 - ring, x1 + ring, y1 + ring), radius=radius + ring, fill=PAPER)
        m = rounded_mask((bw, bh), radius)
    img.paste(piece, (x0, y0), m)


def avatar(img, name, box):
    """A chat picture: the face fills a thin-ringed circle, so the character is readable at phone size."""
    x0, y0, x1, y1 = box
    s, k = x1 - x0, 4  # supersample: PIL draws ellipses without anti-aliasing
    face = crop(name, 'avatar').resize((s * k, s * k), Image.LANCZOS).convert('RGB')
    tile = Image.new('RGB', (s * k, s * k), INK)
    inner = Image.new('L', tile.size, 0)
    ring = 5 * k
    ImageDraw.Draw(inner).ellipse((ring, ring, s * k - ring - 1, s * k - ring - 1), fill=255)
    tile.paste(face, (0, 0), inner)
    outer = Image.new('L', tile.size, 0)
    ImageDraw.Draw(outer).ellipse((0, 0, s * k - 1, s * k - 1), fill=255)
    img.paste(tile.resize((s, s), Image.LANCZOS), (x0, y0), outer.resize((s, s), Image.LANCZOS))


def brush(d, box, fill=HONEY):
    """A soft hand-painted banner: rounded bar with ragged ends."""
    x0, y0, x1, y1 = box
    r = (y1 - y0) / 2
    d.rounded_rectangle(box, radius=r, fill=fill)
    rnd = random.Random(int(x0 + y0))
    for i in range(6):
        yy = y0 + (i + .5) * (y1 - y0) / 6
        d.line((x0 - rnd.randint(6, 26), yy, x0 + r, yy), fill=fill, width=int((y1 - y0) / 7))
        d.line((x1 - r, yy, x1 + rnd.randint(6, 26), yy), fill=fill, width=int((y1 - y0) / 7))


# ---------------------------------------------------------------- posts
W, H = 1080, 1350
SAFE = 64  # the 3:4 profile grid trims ~34 px per side; stay well inside


def art_for(cast, choice, toward=None):
    """The picture for a choice: a pose cut-out (RGBA) or a poster crop (RGB), turned to face `toward` (L/R)."""
    if choice['kind'] == 'scene':
        return Image.open(choice['path']).convert('RGB')
    if choice['kind'] == 'pose':
        im = Image.open(choice['path']).convert('RGBA')
        if choice['facing'] == 'F':
            return ImageOps.mirror(im) if choice.get('flip') else im
        if toward and choice['facing'] != toward:
            im = ImageOps.mirror(im)
        return im
    im = crop(cast, choice['crop'])
    return ImageOps.mirror(im) if choice.get('flip') else im


def cut_at_legs(art):
    """True when the drawing itself runs off its bottom edge (no feet), so it can't stand in mid-page."""
    a = art.getchannel('A')
    strip = a.crop((0, a.height - 4, a.width, a.height)).point(lambda v: 255 if v > 128 else 0)
    return strip.getbbox() is not None


def cutout(img, art, box):
    """Paste a transparent pose into box (contain, bottom-aligned) with a soft ground shadow.
    A drawing with no feet goes to the page's bottom edge instead, as if the page frames it."""
    x0, y0, x1, y1 = box
    legless = cut_at_legs(art)
    if legless:
        y1 = img.height + 4
    scale = min((x1 - x0) / art.width, (y1 - y0) / art.height)
    a = art.resize((max(1, int(art.width * scale)), max(1, int(art.height * scale))), Image.LANCZOS)
    x = int((x0 + x1 - a.width) / 2)
    y = int(y1 - a.height)
    if not legless:
        shadow = Image.new('L', img.size, 0)
        ImageDraw.Draw(shadow).ellipse((x + a.width * .15, y1 - 26, x + a.width * .85, y1 + 14), fill=90)
        img.paste(Image.new('RGB', img.size, INK), (0, 0), shadow.filter(ImageFilter.GaussianBlur(14)))
    img.paste(a, (x, y), a)


def place_art(img, cast, choice, layout, title=False, short=False, few=False, prop=False):
    """Draw the art for a layout and return the box left for text. short: few words, so the character gets more room."""
    top = 170
    pose = choice['kind'] == 'pose'
    if pose and layout in ('banner', 'big') and cut_at_legs(art_for(cast, choice)):
        layout = choice['layout'] = 'bottom'
    side = 'L' if (hash_side(choice) == 0) else 'R'
    if layout == 'side':
        toward = 'R' if side == 'L' else 'L'
        art = art_for(cast, choice, toward)
        if side == 'L':
            box, text = (SAFE + 6, 470, 520, 984), (566, top + 20, W - SAFE - 10, 1230)
        else:
            box, text = (W - SAFE - 514, 470, W - SAFE - 6, 984), (SAFE + 10, top + 20, W - SAFE - 514 - 50, 1230)
        cutout(img, art, (box[0] - 20, box[1] - 120, box[2] + 20, box[3] + 160)) if pose else card(img, art, box, radius=44)
        if pose and few:  # lift a short text into the open space beside and above the head
            text = (*text[:3], 960)
        return text, 'l'
    if layout == 'peek':
        art = art_for(cast, choice, 'L')
        if pose and art.width > art.height * 1.1:  # a wide drawing in the corner leaves a hole: let it fill
            cutout(img, art, (330, 700, 1120, 1350))  # the lower right and give the words the full width above it
            return (SAFE + 10, top + 20, W - SAFE - 10, 690), 'l'
        if pose:
            cutout(img, art, (500, 640, 1120, 1350))
        else:
            card(img, art, (575, 790, 1135, 1350), circle=True)
        return (SAFE + 10, top + 20, 700, 760), 'l'
    if layout == 'banner' and not title:
        art = art_for(cast, choice)
        if pose and prop == 'solo':  # the sheet is the whole joke: bigger character, sheet sits lower
            cutout(img, art, (SAFE, top, W - SAFE, 790))
            return (SAFE + 26, 832, W - SAFE - 26, 1262), 'm'
        if pose:
            cutout(img, art, (SAFE, top, W - SAFE, 660))
        else:
            card(img, art, (SAFE + 14, top + 10, W - SAFE - 14, 640), radius=40)
        return (SAFE + 26, 700, W - SAFE - 26, 1245), 'm'
    if layout == 'big' and not title:
        art = art_for(cast, choice)
        if pose:
            cutout(img, art, (120, top, 960, 975))
        else:
            card(img, art, (170, top + 16, 910, 950), radius=60)
        return (SAFE + 26, 1000, W - SAFE - 26, 1262), 'm'
    art = art_for(cast, choice)  # bottom
    if pose and prop:  # a prop and its answer need more height than plain lines
        cutout(img, art, (200, 800, 880, 1325))
        return (SAFE + 26, top, W - SAFE - 26, 790), 'm'
    if pose:
        cutout(img, art, (110, 600, 970, 1325) if short else (170, 720, 910, 1325))
    else:
        card(img, art, (330, 855, 750, 1275), circle=True)
    return (SAFE + 26, top, W - SAFE - 26, (560 if short else 720) if pose else 790), 'm'


def prop(d, slide, box, max_h):
    """A drawn prop that carries half the joke. Returns (bottom, fits).
    quote: {"from": "MANAGER", "text": "Got two minutes?"}            a speech bubble for someone off-screen
    sheet: {"head": "INTERNAL EXAM", "rows": [["Q1. Unit 4.", "40"]]}  an exam paper, form or auto-reply"""
    x0, y0, x1, _ = box
    if slide.get('quote'):
        q = slide['quote']
        label, text = clean(q.get('from', '')).upper(), '\u201c' + clean(q['text']).strip('"\u201c\u201d') + '\u201d'
        top = y0
        if label:
            draw_line(d, x0 + 12, y0, label, 'bold', 40, OLIVE)
            top = y0 + 46
        size, wrapped, h, ok = fit([text], 'semi', x1 - x0 - 72, max_h - (top - y0) - 84, 66, 38, spacing=1.12)
        w = max(width(l, 'semi', size) for l in wrapped[0]) + 72
        bottom = top + h + 52
        d.rounded_rectangle((x0, top, x0 + w, bottom), radius=34, fill=PAPER, outline=INK, width=5)
        d.polygon([(x0 + 52, bottom - 5), (x0 + 108, bottom - 5), (x0 + 60, bottom + 32)], fill=PAPER)
        d.line([(x0 + 52, bottom - 3), (x0 + 60, bottom + 32), (x0 + 108, bottom - 3)], fill=INK, width=5, joint='curve')
        for i, l in enumerate(wrapped[0]):
            draw_line(d, x0 + 36, top + 26 + i * size * 1.12, l, 'semi', size, INK)
        return bottom + 32, ok
    sheet = slide['sheet']
    rows = [r if isinstance(r, list) else [r] for r in sheet['rows']]
    head_h, pad = 78, 34
    for size in range(64, 35, -2):
        right = max([width(clean(r[1]), 'bold', size) for r in rows if len(r) > 1] or [0])
        col = x1 - x0 - 2 * pad - (right + 30 if right else 0)
        cells = [balanced(clean(r[0]), 'hand', size, col) for r in rows]
        gap = size * .5
        h = sum(visual('hand', size, len(c)) for c in cells) + gap * (len(rows) - 1) + 2 * pad
        ok = h + head_h <= max_h and all(width(l, 'hand', size) <= col for c in cells for l in c)
        if ok:
            break
    bottom = y0 + head_h + h
    d.rectangle((x0 + 10, y0 + 12, x1 + 10, bottom + 12), fill=HONEY)
    d.rectangle((x0, y0, x1, bottom), fill=(255, 252, 244), outline=INK, width=5)
    d.rectangle((x0, y0, x1, y0 + head_h), fill=INK)
    hs = fit([clean(sheet['head'])], 'bold', x1 - x0 - 2 * pad, 60, 44, 26)[0]
    draw_line(d, x0 + pad, y0 + (head_h - cap('bold') * hs) / 2, clean(sheet['head']), 'bold', hs, PAPER)
    y = y0 + head_h + pad
    for r, c in zip(rows, cells):
        for i, l in enumerate(c):
            draw_line(d, x0 + pad, y + i * size * 1.18, l, 'hand', size, INK)
        if len(r) > 1:
            draw_line(d, x1 - pad, y, clean(r[1]), 'bold', size, RUST, 'r')
        y += visual('hand', size, len(c)) + gap
    return bottom + 12, ok


def hash_side(choice):
    return sum(map(ord, choice['art'])) % 2


def post_slide(spec, slide, index, total, history=None, key='', prev=None):
    img = paper(W, H).copy()
    d = ImageDraw.Draw(img)
    if not slide.get('logo'):
        put_logo(img, W / 2, 40, 360)
    kind = slide.get('type', 'card')
    cast = slide.get('cast', spec.get('cast'))
    pair = slide.get('pair', spec.get('pair'))
    ok = True
    if kind == 'macro':
        import post_art
        hist = history if history is not None else {}
        ch = post_art.choose(cast, ' '.join([slide.get('top', ''), slide.get('bottom', ''), spec.get('caption', '')]),
                             slide.get('mood', spec.get('mood')), key, hist, previous_layout=prev, explicit=slide.get('pose'))
        if ch['kind'] == 'poster' and ch['crop'] == 'wide':
            ch = dict(ch, crop='close')
        art = art_for(cast, ch)
        cutout(img, art, (175, 360, 905, 1080)) if ch['kind'] == 'pose' else card(img, art, (215, 395, 865, 1045), radius=60)
        slide['_art'] = {k: ch[k] for k in ('layout', 'art', 'expr')}
        ok &= text_block(d, [clean(slide.get('top', '')).upper()], 'head', (SAFE, 160, W - SAFE, 350), INK, 76, 40, spacing=1.08)
        ok &= text_block(d, [clean(slide.get('bottom', '')).upper()], 'head', (SAFE, 1095, W - SAFE, 1290), INK, 76, 40, spacing=1.08)
    elif kind == 'chat':
        ok &= chat(img, d, slide)
    elif kind == 'notice':
        ok &= notice(img, d, slide, cast, history, key)
    elif kind == 'duo':
        ok &= duo(img, d, slide, history, key)
    elif slide.get('portrait', 'auto') == 'auto' and cast in CAST:
        import post_art
        hist = history if history is not None else {}
        lines = [clean(x) for x in slide.get('lines', [])]
        words = ' '.join(lines + [spec.get('caption', '')])
        ch = post_art.choose(cast, words, slide.get('mood', spec.get('mood')), key, hist, previous_layout=prev,
                             explicit=slide.get('pose'), scene=slide.get('scene_art'))
        if slide.get('layout'):  # the post spec can fix a slide's layout (side, peek, banner, big, bottom)
            ch['layout'] = hist[cast][-1]['layout'] = slide['layout']
        y = 170
        if slide.get('title'):
            bottom, fits = banner(d, clean(slide['title']), 'head', W - 2 * SAFE - 20, 170, 64, 38, W / 2, y, pad=24)
            y = bottom + 36
            ok &= fits
            if ch['layout'] in ('banner', 'big'):
                ch['layout'] = 'bottom'
        short = sum(map(len, lines)) <= 32
        has_prop = bool(slide.get('quote') or slide.get('sheet'))
        if has_prop and ch['layout'] not in ('banner', 'bottom'):  # a prop needs the full width
            ch['layout'] = 'bottom' if slide.get('title') else 'banner'
        (x0, ty0, x1, ty1), align = place_art(img, cast, ch, ch['layout'], title=bool(slide.get('title')), prop=has_prop and ('reply' if lines else 'solo'),
                                              short=short and not has_prop, few=sum(map(len, lines)) <= 50)
        align = slide.get('align', align)
        if has_prop:
            top = max(ty0, y)
            room = ty1 - top if not lines else (ty1 - top) * .62
            bottom, fits = prop(d, slide, (SAFE + 10, top, W - SAFE - 20, ty1), room)
            ok &= fits
            y = bottom + 22
        if lines:
            ok &= text_block(d, lines, 'hand', (x0, max(ty0, y), x1, ty1), INK, 112 if short else 88, 40, align=align, gap=0.3 if short else 0.45)
        slide['_art'] = {k: ch[k] for k in ('layout', 'art', 'expr')}
    else:
        portrait = slide.get('portrait', 'close')
        text_bottom = 790 if portrait != 'none' else 1220
        y = 170
        if slide.get('title'):
            bottom, fits = banner(d, clean(slide['title']), 'head', W - 2 * SAFE - 20, 170, 64, 38, W / 2, y, pad=24)
            y = bottom + 36
            ok &= fits
        lines = [clean(x) for x in slide.get('lines', [])]
        align = slide.get('align', 'm')
        box = (SAFE + 26, y, W - SAFE - 26, text_bottom)
        ok &= text_block(d, lines, 'hand', box, INK, 84, 40, align=align, gap=0.45)
        if portrait == 'crew':
            card(img, crop('crew'), (300, 830, 780, 1310), circle=True)
        elif portrait == 'close':
            card(img, crop(cast, 'close'), (330, 855, 750, 1275), circle=True)
        elif portrait == 'wide':
            card(img, crop(cast, 'wide'), (120, 870, 960, 1275), radius=40)
        elif portrait == 'pair' and pair:
            card(img, crop(pair[0], 'close'), (170, 880, 520, 1230), circle=True)
            card(img, crop(pair[1], 'close'), (560, 880, 910, 1230), circle=True)
    if slide.get('logo') and kind != 'notice':
        slide['_logo_clear'] = move_logo(img, slide['logo'], pill=slide.get('scene_set') in ('shared_bed', 'wake_up', 'bed_laptop', 'bedside'))
    if total > 1:
        label = f'{index} / {total}'
        lw = width(label, 'bold', 34)
        right = W - SAFE + 10
        if (slide.get('_art') or {}).get('layout') in ('peek', 'side'):  # the empty corner, never on the character
            patch = [img.crop((x, H - 74, x + lw + 32, H - 22)).convert('L') for x in (W - SAFE - lw - 22, SAFE - 10)]
            busy = [max(p.getdata()) - min(p.getdata()) for p in patch]
            right = SAFE + lw + 22 if busy[1] < busy[0] else right
        d.rounded_rectangle((right - lw - 32, H - 74, right, H - 22), radius=24, fill=PAPER)
        draw_line(d, right - 14, H - 64, label, 'bold', 34, INK, 'r')
    return img, ok


def bubble(d, text, box, tail, start=84, low=44, anchor='l', outline=6):
    """A speech bubble sized to its words, anchored to the left or right edge of box, tail pointing at `tail`."""
    x0, y0, x1, y1 = box
    pad = 34
    size, wrapped, h, ok = fit([clean(text)], 'hand', x1 - x0 - 2 * pad, y1 - y0 - 2 * pad, start, low, spacing=1.1)
    lines = wrapped[0]
    bw = max(width(l, 'hand', size) for l in lines) + 2 * pad
    bh = visual('hand', size, len(lines), 1.1) + 2 * pad
    bx = x0 if anchor == 'l' else x1 - bw
    r = (bx, y0, bx + bw, y0 + bh)
    tx, ty = tail
    ty = min(ty, r[3] + 74)  # a short tail reads cleaner than a long spike
    root = min(max(tx, r[0] + 70), r[2] - 70)
    tx = root + max(-30, min(30, tx - root))
    tri = [(root - 26, r[3] - outline), (root + 26, r[3] - outline), (tx, ty)]
    d.rounded_rectangle(r, radius=42, fill=PAPER, outline=INK, width=outline)
    d.polygon(tri, fill=PAPER)
    d.line([tri[0], tri[2], tri[1]], fill=INK, width=outline, joint='curve')
    lines_at(d, lines, 'hand', size, bx + bw / 2, y0 + pad, INK, spacing=1.1)
    return r[3], ok


def laptop(img, rows, cx, foot, w=300):
    """A small open laptop. rows: up to three short screen lines as [text, 'ok'|'bad'|'plain']."""
    k = 3  # drawn large, then reduced, so the edges are smooth
    h = int(w * .66)
    im = Image.new('RGBA', ((w + 60) * k, (h + 50) * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30 * k, 4 * k, (30 + w) * k, h * k), radius=16 * k, fill=(60, 52, 46), outline=INK, width=6 * k)
    d.rounded_rectangle((46 * k, 20 * k, (14 + w) * k, (h - 14) * k), radius=8 * k, fill=(30, 24, 20))
    d.polygon([(30 * k, h * k), ((30 + w) * k, h * k), ((56 + w) * k, (h + 34) * k), (4 * k, (h + 34) * k)], fill=(178, 166, 150), outline=INK)
    d.line([(30 * k, h * k), ((30 + w) * k, h * k), ((56 + w) * k, (h + 34) * k), (4 * k, (h + 34) * k), (30 * k, h * k)], fill=INK, width=6 * k, joint='curve')
    tone = {'ok': (150, 205, 110), 'bad': (240, 110, 85), 'plain': (246, 225, 190)}
    size = int(min(54, (h - 60) / len(rows) / 1.15))
    while size > 16 and max(width(t, 'bold', size) for t, _ in rows) > w - 56:
        size -= 1
    y = 20 + (h - 34 - visual('bold', size, len(rows))) / 2
    for i, (text, mark) in enumerate(rows):
        draw_line(d, (30 + w / 2) * k, (y + i * size * 1.18) * k, text, 'bold', size * k, tone[mark], 'm')
    im = im.resize((w + 60, h + 50), Image.LANCZOS)
    img.paste(im, (int(cx - im.width / 2), int(foot - h - 36)), im)


def tinted(art, tone):
    """Put a drawing in the room's light: multiply its colours by tone, keep its outline and edges."""
    r, g, b, a = art.split()
    r, g, b = (c.point(lambda v, t=t: int(v * t)) for c, t in zip((r, g, b), tone))
    return Image.merge('RGBA', (r, g, b, a))


ROOMS = {  # wall top, wall bottom, light on the characters
    'night': ((40, 40, 74), (66, 58, 96), (.86, .85, .98)),
    'dawn': ((104, 84, 124), (196, 138, 124), (.97, .93, .95)),
}


def duo_cast(slide):
    """The two drawings a duo uses, loaded and turned the way the scene wants them."""
    import post_art
    out, used = {}, []
    for side in ('left', 'right'):
        who = slide.get(side)
        if not who or not who.get('cast'):
            continue  # the other half of the exchange is an object, such as the laptop
        poses = {Path(p['path']).stem: p for p in post_art.library(who['cast'])}
        pose = poses.get(who['pose']) or next((p for stem, p in poses.items() if stem.startswith(who['pose'] + '_')), None)
        if not pose:
            raise ValueError(f"{who['cast']} has no {who['pose']} pose yet")
        art = Image.open(pose['path']).convert('RGBA')
        out[side] = ImageOps.mirror(art) if who.get('flip') else art
        used.append({'cast': who['cast'], 'art': f"pose:{Path(pose['path']).name}:{'m' if who.get('flip') else 'n'}", 'expr': who['pose']})
    return out, used


def put_art(img, art, x, y, w):
    a = art.resize((int(w), int(art.height * w / art.width)), Image.LANCZOS)
    img.paste(a, (int(x), int(y)), a)


def stage(img, slide, cast):
    """Draw the room, the cast in it and whatever covers them. Scenes: shared_bed, wake_up, flirt."""
    import scene_props as sp
    name = slide['scene_set']
    back, front = sp.Pen(W, H), sp.Pen(W, H)
    clock = None
    if name in ('shared_bed', 'wake_up', 'bed_laptop', 'bedside'):
        top, bottom, light = ROOMS['night' if name in ('shared_bed', 'bed_laptop') else 'dawn']
        img.paste(sp.wall(W, H, top, bottom), (0, 0))
        cast = {k: tinted(v, light) for k, v in cast.items()}
        cloth = tuple(int(v * l) for v, l in zip((252, 243, 226), light))
    if name == 'shared_bed':
        sp.window(back, 812, 150, 996, 310, (34, 38, 72))
        sp.headboard(back, 14, W - 14, 764, H, fill=(112, 76, 60))
        sp.pillow(back, 52, 838, 520, 1080, fill=cloth)
        sp.clock_box(back, 434, 668)
        clock = (539, 720)
        lay = [('left', 62, 792, 470), ('right', 496, 812, 570)]
        sp.duvet(front, -20, W + 20, 1112, H + 20, fill=(98, 112, 92), fold=cloth, bumps=(16, -24, 10, 34, 4, 40, 30))
    elif name == 'wake_up':
        sp.window(back, 812, 168, 1010, 392, (124, 98, 140), moon=False, sun=(255, 176, 120))
        sp.headboard(back, -40, 566, 790, H, fill=(132, 88, 64))
        sp.pillow(back, 34, 846, 506, 1086, fill=cloth)
        sp.clock_box(back, 160, 694)
        clock = (265, 746)
        lay = [('left', 0, 800, 560)]
        sp.duvet(front, -30, 596, 1124, H + 20, fill=(112, 126, 98), fold=cloth, bumps=(10, -20, -26, 4, 20))
    elif name == 'bed_laptop':  # left sits up in bed; a worn-out laptop answers from the right
        sp.window(back, 812, 150, 996, 310, (34, 38, 72))
        sp.headboard(back, 14, W - 14, 740, H, fill=(112, 76, 60))
        sp.pillow(back, 60, 800, 560, 1060, fill=cloth)
        sp.clock_box(back, 440, 644)
        clock = (545, 696)
        lay = [('left', 44, 700, 500)]
        sp.duvet(front, -20, W + 20, 1150, H + 20, fill=(98, 112, 92), fold=cloth, bumps=(10, -14, -10, 26, 20, 24, 20))
        sp.tired_laptop(front, 610, 878, 390)
    elif name == 'bedside':  # left stands beside the bed; right is in it
        sp.window(back, 812, 150, 1010, 340, (124, 98, 140), moon=False, sun=(255, 176, 120))
        sp.headboard(back, 470, W + 40, 770, H, fill=(132, 88, 64))
        sp.clock_box(back, 690, 674)
        clock = (795, 726)
        lay = [('right', 492, 822, 580)]
        sp.duvet(front, 440, W + 30, 1128, H + 20, fill=(112, 126, 98), fold=cloth, bumps=(14, -14, 6, -10, 12))
    elif name == 'sniffle':
        lay = []
        sp.heart(front, 92, 640, 1.15, lean=-14)
        sp.heart(front, 152, 568, .8, lean=10)
        sp.tissues(front, 822, 1178, 200)
    elif name == 'dead_laptop':
        lay = []
        sp.dead_laptop(front, 372, 1072, 320)
    elif name == 'left_on_read':
        lay = []
        sp.phone(front, 424, 928, 214)
    else:  # flirt
        lay = []
        sp.heart(front, 92, 700, 1.15, lean=-14)
        sp.heart(front, 150, 628, .8, lean=10)
        sp.wifi(front, 800, 762, .84)
    b = back.image()
    img.paste(b, (0, 0), b)
    for side, x, y, w in lay:
        put_art(img, cast[side], x, y, w)
    if name == 'flirt':
        cutout(img, cast['left'], (40, 690, 560, 1312))
        sp.rose(front, 556, 872, 1.08, 56)
        cutout(img, cast['right'], (590, 806, 1040, 1312))
    if name == 'sniffle':
        cutout(img, cast['left'], (30, 640, 570, 1312))
        sp.rose(front, 566, 832, 1.1, 56)
        cutout(img, cast['right'], (590, 700, 1060, 1312))
    if name == 'dead_laptop':
        cutout(img, cast['left'], (14, 700, 470, 1312))
        cutout(img, cast['right'], (560, 690, 1076, 1312))
    if name == 'left_on_read':
        cutout(img, cast['left'], (10, 660, 480, 1312))
        cutout(img, cast['right'], (580, 760, 1072, 1312))
    f = front.image()
    if name == 'bedside':
        img.paste(f, (0, 0), f)
        cutout(img, cast['left'], (4, 690, 520, 1322))
    elif name == 'wake_up':
        img.paste(f, (0, 0), f)
        cutout(img, cast['right'], (548, 700, 1076, 1322))
    else:
        img.paste(f, (0, 0), f)
    if clock:
        draw_line(ImageDraw.Draw(img), clock[0], clock[1] - cap('head') * 60 / 2, slide['clock'], 'head', 60, (255, 120, 92), 'm')


def duo(img, d, slide, history=None, key=''):
    """Two characters, one exchange, one frame. Each side: {"cast", "pose", "text", "flip"}; `left` speaks first.
    `scene_set` puts them in a room; `say` overrides the texts with [side, words, top, size] bubbles in reading order."""
    ok = True
    cast, used = duo_cast(slide)
    if slide.get('scene_set'):
        stage(img, slide, cast)
        if slide['scene_set'] in ('shared_bed', 'wake_up', 'bed_laptop', 'bedside'):
            if not slide.get('logo'):
                put_logo(img, W / 2, 40, 330, pill=True)
    else:
        boxes = {'left': (24, 610, 552, 1312), 'right': (520, 720, 1050, 1312)}
        for side in ('left', 'right'):
            cutout(img, cast[side], tuple(slide[side].get('box', boxes[side])))
    if slide.get('screen'):
        laptop(img, slide['screen'], slide.get('screen_x', W / 2), slide.get('screen_foot', 1318), slide.get('screen_w', 300))
    tails = slide.get('tails', [[300, 712], [780, 712]])
    if slide.get('say'):
        for side, words, top, tx, low in slide['say']:
            x = (SAFE, top, W - SAFE - 150, low - 30) if side == 'left' else (SAFE + 150, top, W - SAFE, low - 30)
            _, fits = bubble(d, words, x, (tx, low), anchor='l' if side == 'left' else 'r')
            ok &= fits
    else:
        bottom, fits = bubble(d, slide['left']['text'], (SAFE, 168, W - SAFE - 110, 430), tails[0], anchor='l')
        ok &= fits
        _, fits = bubble(d, slide['right']['text'], (SAFE + 110, max(bottom + 34, 400), W - SAFE, 690), tails[1], anchor='r')
        ok &= fits
    if history is not None:  # so later days know these drawings were used
        for u in used:
            history.setdefault(u['cast'], []).append({'art': u['art'], 'layout': 'duo', 'expr': u['expr'], 'key': key})
    slide['_art'] = {'layout': 'duo', 'art': used[0]['art'], 'expr': used[0]['expr'], 'duo': used, 'logo': slide.get('logo', 'top')}
    return ok


TONES = {'cream': CREAM, 'sage': (226, 229, 198), 'blush': (248, 219, 198), 'honey': (249, 220, 168)}  # soft cuts of the brand palette
LOGO_SPOTS = ('top', 'top_left', 'top_right', 'bar_left', 'bar_right')


def send_bar(img, words, logo=None):
    """The foot of a share post: a chat bar with a send button, so the picture itself suggests the next tap.
    logo 'bar_left' or 'bar_right' puts the official mark beside it."""
    import scene_props as sp
    import skia
    top, x0, x1 = 1190, SAFE - 4, W - SAFE + 4
    p = sp.Pen(W, H)
    p.rrect(-20, top, W + 20, H + 40, 0, fill=PAPER, width=8)
    if logo == 'bar_left':
        x0 += 282
    elif logo == 'bar_right':
        x1 -= 282
    p.rrect(x0, top + 32, x1, top + 130, 49, fill=(255, 255, 250), width=7)
    cx, cy, r = x1 - 49, top + 81, 41
    p.circle(cx, cy, r, fill=OLIVE, width=7)
    plane = skia.Path()
    for i, (a, b) in enumerate(((-19, -18), (25, 0), (-19, 18), (-11, 0))):
        (plane.lineTo if i else plane.moveTo)(cx + a, cy + b)
    plane.close()
    p.shape(plane, fill=PAPER, line=PAPER, width=5)
    q = skia.Path()
    q.moveTo(cx - 11, cy)
    q.lineTo(cx + 8, cy)
    p.shape(q, line=OLIVE, width=5)
    f = p.image()
    img.paste(f, (0, 0), f)
    d, size = ImageDraw.Draw(img), 46
    room = x1 - x0 - 150
    while width(words, 'bold', size) > room and size > 30:
        size -= 1
    draw_line(d, x0 + 42, top + 81 - cap('bold') * size / 2, words, 'bold', size, INK)
    if logo in ('bar_left', 'bar_right'):
        put_logo(img, SAFE + 122 if logo == 'bar_left' else W - SAFE - 122, top + 34, 256)
    return width(words, 'bold', size) <= room


def share_card(img, d, slide, cast, pose):
    """A notice or question with a send bar. `logo` picks one of LOGO_SPOTS and `tone` the paper, so posts don't look alike."""
    logo, left = slide.get('logo', 'top'), slide.get('align') == 'l'
    img.paste(paper(W, H, TONES[slide.get('tone', 'cream')]), (0, 0))
    y = 84
    if logo in ('top', 'top_left', 'top_right'):
        x = {'top': W / 2, 'top_left': SAFE + 145, 'top_right': W - SAFE - 145}[logo]
        y = put_logo(img, x, 40, 300) + 34
    *lead, last = [clean(x) for x in slide['lines']]
    size, wrapped, h, ok = fit(lead + [last], 'hand', W - 2 * SAFE - 50, 400, 98, 54, gap=.3)
    for i, lines in enumerate(wrapped):
        for line in lines:
            w = width(line, 'hand', size)
            x = SAFE + 22 + w / 2 if left else W / 2
            if i == len(wrapped) - 1:
                brush(d, (x - w / 2 - 20, y - size * .2, x + w / 2 + 20, y + size * .93), HONEY if slide.get('tone') == 'honey' else HONEY_LIGHT)
            draw_line(d, x, y, line, 'hand', size, INK, 'm')
            y += size * 1.18
        y += size * 1.18 * .3
    art = Image.open(pose['path']).convert('RGBA')
    x0, x1 = slide.get('span', (110, 970))
    y0, y1 = max(y + 8, 430), slide.get('foot', 1196)
    scale = min((x1 - x0) / art.width, (y1 - y0) / (art.height * slide.get('show', 1)))  # show < 1 tucks the legs behind the bar
    put_art(img, art, (x0 + x1 - art.width * scale) / 2, y1 - art.height * scale * slide.get('show', 1), art.width * scale)
    return ok & send_bar(img, clean(slide['send']), logo)


def notice(img, d, slide, cast, history=None, key=''):
    """A message one friend sends another: a few plain lines, the last one marked, and one character who means it."""
    import post_art
    poses = {Path(p['path']).stem: p for p in post_art.library(cast)}
    pose = poses.get(slide['pose']) or next((p for stem, p in poses.items() if stem.startswith(slide['pose'] + '_')), None)
    if not pose:
        raise ValueError(f"{cast} has no {slide['pose']} pose yet")
    if slide.get('send'):
        ok = share_card(img, d, slide, cast, pose)
    else:
        *lead, last = [clean(x) for x in slide['lines']]
        size, wrapped, h, ok = fit(lead + [last], 'hand', W - 2 * SAFE - 50, 440, 86, 52, gap=.35)
        y = 182
        for i, lines in enumerate(wrapped):
            for line in lines:
                if i == len(wrapped) - 1:  # the turn gets a brush stroke behind it
                    w = width(line, 'hand', size)
                    brush(d, (W / 2 - w / 2 - 20, y - size * .2, W / 2 + w / 2 + 20, y + size * .93), HONEY_LIGHT)
                draw_line(d, W / 2, y, line, 'hand', size, INK, 'm')
                y += size * 1.18
            y += size * 1.18 * .35
        box = (110, int(max(y + 30, 470)), 970, 1318) if slide.get('roomy') else (170, int(max(y + 16, 600)), 910, 1318)
        cutout(img, Image.open(pose['path']).convert('RGBA'), box)
    art = {'art': f"pose:{Path(pose['path']).name}:n", 'layout': 'notice', 'expr': slide['pose'], 'logo': slide.get('logo', 'top')}
    if history is not None:
        history.setdefault(cast, []).append({**art, 'key': key})
    slide['_art'] = art
    return ok


def chat(img, d, slide):
    msgs = slide.get('chat', [])
    header = clean(slide.get('header', 'the zoo (6)'))
    d.rounded_rectangle((SAFE, 150, W - SAFE, 240), radius=28, fill=INK)
    draw_line(d, W / 2, 150 + (90 - cap('bold') * 50) / 2, header, 'bold', 50, PAPER, 'm')
    bottom = H - 70
    for size in range(64, 28, -2):
        av = max(round(size * 1.6), min(132, 800 // max(1, len(msgs))))
        name_h = round(size * 0.6)
        y, layout = 278, []
        for who, text in msgs:
            lines = wrap(clean(text), 'hand', size, W - 2 * SAFE - av - 80)
            bh = visual('hand', size, len(lines), 1.12) + 30
            layout.append((who, lines, bh, max(name_h + 10 + bh, av)))
            y += layout[-1][3] + 22
        y -= 22
        if y <= bottom:
            break
    fits = y <= bottom
    # Share the spare height between messages so the page fills instead of leaving an empty strip.
    gap = 22 + min(44, max(0, bottom - y) / max(1, len(msgs) - 1))
    y = 278
    for who, lines, bh, row in layout:
        avatar(img, who, (SAFE - 12, round(y), SAFE - 12 + av, round(y) + av))
        bx = SAFE + av + 12
        draw_line(d, bx + 6, y, who, 'bold', name_h, OLIVE)
        by = y + name_h + 10
        bw = max(width(l, 'hand', size) for l in lines) + 44
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=26, fill=HONEY_LIGHT, outline=INK, width=3)
        for i, line in enumerate(lines):
            draw_line(d, bx + 22, by + 15 + i * size * 1.12, line, 'hand', size, INK)
        y += row + gap
    return fits


def render_post(spec, out_dir, stem, history=None):
    slides = spec['slides']
    files, problems = [], []
    for i, s in enumerate(slides, 1):
        prev = (slides[i - 2].get('_art') or {}).get('layout') if i > 1 else None
        img, ok = post_slide(spec, s, i, len(slides), history, f'{stem}#{i}', prev)
        f = out_dir / f'{stem}_{i:02}.jpg'  # Instagram's API accepts JPEG only
        img.save(f, quality=93, optimize=True)
        files.append(f)
        if not s.pop('_logo_clear', True):
            problems.append(f"slide {i}: the logo at {s['logo']} covers part of the picture; choose an empty spot")
        if not ok:
            problems.append(f'slide {i}: text did not fit at the minimum size; shorten it')
    return files, problems


# ---------------------------------------------------------------- reels
RW, RH, FPS = 1080, 1920, 30


def ease_out_back(t):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def reel_frame(spec, beat, t, show_hook):
    """t is seconds since the beat started."""
    if 'act' in beat:
        from studio.reactions import expression_frame
        img = expression_frame(beat,t,spec.get('voices', []))
        d = ImageDraw.Draw(img)
        put_logo(img, 178, 150, 245, pill=True)
        ok = True
        # Keep captions in fixed bands as the face moves.
        if show_hook and spec.get('hook'):
            ok &= text_block(d,[clean(spec['hook'])],'bold',(74,241,970,407),PAPER,68,43,stroke=5,stroke_fill=INK)
        if beat.get('line'):
            ok &= text_block(d,[clean(beat['line'])],'bold',(74,1285,948,1450),PAPER,68,43,stroke=5,stroke_fill=INK)
        return img,ok
    dur = beat['end'] - beat['start']
    p = min(1.0, t / dur) if dur else 1.0
    bg = beat.get('bg', 'cream')
    if bg == 'black':
        img = Image.new('RGB', (RW, RH), BLACK)
    elif bg == 'night':
        img = paper(RW, RH, NIGHT).copy()
    else:
        img = paper(RW, RH).copy()
    d = ImageDraw.Draw(img)
    put_logo(img, RW / 2, 150, 330, pill=True)
    light = bg in ('night', 'black')
    ok = True

    if beat.get('card'):
        fill = PAPER if light else INK
        ok &= text_block(d, [clean(x) for x in str(beat['card']).split('\n')], 'head', (90, 420, RW - 90, 1380), fill, 120, 50)
        return img, ok

    y = 300
    if show_hook and spec.get('hook'):
        bottom, fits = banner(d, clean(spec['hook']), 'head', RW - 140, 200, 66, 40, RW / 2, y, pad=26)
        ok &= fits
        y = bottom + 60
    else:
        y = 360

    cast = beat.get('cast')
    shot = beat.get('shot', 'medium')
    motion = beat.get('motion', 'push')
    zoom = {'push': 1.0 + 0.07 * p, 'pull': 1.07 - 0.07 * p}.get(motion, 1.0)
    dx = dy = 0
    if motion == 'shake' and t < 0.35:
        dx, dy = random.Random(int(t * 100)).randint(-10, 10), random.Random(int(t * 100) + 1).randint(-8, 8)
    pop = 0.7 + 0.3 * ease_out_back(min(1.0, t / 0.22)) if motion == 'pop' else 1.0
    dim = 0.55 if bg == 'night' else 1.0
    if cast and bg != 'black':
        names = cast if isinstance(cast, list) else [cast]
        top = max(y, 400)
        # Leave room for text: the more text this beat carries, the smaller the art.
        load_ = bool(beat.get('board')) + bool(beat.get('line')) + bool(show_hook and spec.get('hook'))
        load_ += len(clean(beat.get('board', '')) + clean(beat.get('line', ''))) > 70
        close_s = {0: 760, 1: 700, 2: 560, 3: 470}.get(load_, 420)
        wide_w = {0: 980, 1: 980, 2: 860, 3: 740}.get(load_, 680)
        if len(names) == 1 and shot == 'close':
            s = close_s * pop
            box = (RW / 2 - s / 2 + dx, top + (close_s - s) / 2 + dy, RW / 2 + s / 2 + dx, top + (close_s + s) / 2 + dy)
            card(img, crop(names[0], 'close'), box, radius=60, zoom=zoom, dim=dim)
            bottom = top + close_s
        elif len(names) == 1:
            bw = wide_w * pop
            bh = bw * 0.53
            box = (RW / 2 - bw / 2 + dx, top + dy, RW / 2 + bw / 2 + dx, top + bh + dy)
            card(img, crop(names[0], 'wide'), box, radius=46, zoom=zoom, dim=dim)
            bottom = top + wide_w * 0.53
        else:
            n = min(len(names), 3)
            s = min((950 - (n - 1) * 80) / n, close_s)
            x0 = (RW - (n * s + (n - 1) * 80)) / 2
            for i, name in enumerate(names[:3]):
                x = x0 + i * (s + 80)
                card(img, crop(name, 'close'), (x + dx, top + dy, x + s + dx, top + s + dy), radius=40, zoom=zoom, dim=dim)
            bottom = top + s
        if beat.get('label'):
            lab = clean(beat['label'])
            lw = width(lab, 'bold', 46) + 50
            d.rounded_rectangle((RW - 90 - lw, top - 30, RW - 90, top + 46), radius=38, fill=INK)
            draw_line(d, RW - 90 - lw / 2, top - 30 + (76 - cap('bold') * 46) / 2, lab, 'bold', 46, PAPER, 'm')
        y = bottom + 60
    else:
        y = max(y, 560)

    text_fill = PAPER if light else INK
    if beat.get('board'):
        h_avail = 1440 - y - (250 if beat.get('line') else 0)
        size, lines, h, fits = fit([clean(beat['board'])], 'hand', RW - 240, max(120, h_avail - 40), 86, 44)
        box_h = h + 56
        d.rounded_rectangle((100, y, RW - 100, y + box_h), radius=30, fill=HONEY_LIGHT if not light else NIGHT, outline=HONEY, width=5)
        lines_at(d, lines[0], 'hand', size, RW / 2, y + 28, text_fill)
        y += box_h + 36
        ok &= fits
    if beat.get('line'):
        speaker = clean(beat.get('speaker', '') or '')
        if speaker:
            sw = width(speaker, 'bold', 46) + 52
            d.rounded_rectangle((RW / 2 - sw / 2, y, RW / 2 + sw / 2, y + 68), radius=34, fill=HONEY)
            draw_line(d, RW / 2, y + (68 - cap('bold') * 46) / 2, speaker, 'bold', 46, INK, 'm')
            y += 92
        size, lines, h, fits = fit([clean(beat['line'])], 'bold', RW - 180, max(110, 1450 - y), 80, 44)
        for i, line in enumerate(lines[0]):
            draw_line(d, RW / 2, y + i * size * 1.18, line, 'bold', size, text_fill, 'm')
        ok &= fits and y + h <= 1460
    return img, ok


def cover(spec):
    img = paper(RW, RH).copy()
    d = ImageDraw.Draw(img)
    put_logo(img, RW / 2, 300, 380)
    bottom, ok = banner(d, clean(spec.get('cover_text', spec.get('title', ''))), 'head', RW - 160, 340, 150, 60, RW / 2, 470, pad=40)
    h = bottom - 470 - 50
    cast = spec.get('cover_cast') or sorted({c for b in spec['beats'] for c in ([b['cast']] if isinstance(b.get('cast'), str) else b.get('cast') or [])}, key=CAST.index)
    cast = cast[:3]
    top = 470 + h + 110
    if len(cast) == 1:
        card(img, crop(cast[0], 'close'), (190, top, 890, top + 700), radius=60)
    elif cast:
        n = len(cast)
        s = (960 - (n - 1) * 40) / n
        for i, name in enumerate(cast):
            x = 60 + i * (s + 40)
            card(img, crop(name, 'close'), (x, top, x + s, top + s), radius=40)
    return img, ok


# ---------------------------------------------------------------- audio
SR = 44100


def synth(kind, dur=None):
    import zoo_music
    return zoo_music.effect(kind).tolist()


def mix_audio(spec, total, path):
    import zoo_music
    zoo_music.write(spec, total, path)


def ffmpeg_bin():
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise SystemExit('ffmpeg not found. Install it or run: pip install imageio-ffmpeg')


def validate_reel(spec):
    import zoo_music
    beats = spec['beats']
    if not beats:
        raise ValueError('no beats')
    zoo_music.cues_for(spec, beats[-1]['end'])
    for i, b in enumerate(beats):
        if 'act' in b:
            from studio.reactions import validate
            validate(b)
        if not all(math.isfinite(b[k]) for k in ('start','end')):
            raise ValueError('nonfinite beat time')
        if b['end'] <= b['start']:
            raise ValueError(f'beat {i + 1}: end must be after start')
        if i and abs(b['start'] - beats[i - 1]['end']) > 1e-6:
            raise ValueError(f'beat {i + 1}: starts at {b["start"]} but the previous beat ends at {beats[i - 1]["end"]}')
        for name in ([b['cast']] if isinstance(b.get('cast'), str) else b.get('cast') or []):
            if name not in CAST + ['crew']:
                raise ValueError(f'beat {i + 1}: unknown character {name!r}')
    if beats[0]['start'] != 0:
        raise ValueError('first beat must start at 0')


def render_reel(spec, out_dir, stem):
    validate_reel(spec)
    beats = spec['beats']
    total = beats[-1]['end']
    hook_until = spec.get('hook_until', min(3.0, beats[0]['end']))
    audio = out_dir / f'{stem}.wav'
    mix_audio(spec, total, audio)
    video = out_dir / f'{stem}.mp4'
    cmd = [ffmpeg_bin(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{RW}x{RH}', '-r', str(FPS),
           '-i', '-', '-i', str(audio), '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-af', 'loudnorm=I=-16:TP=-2:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '224k', '-shortest', '-movflags', '+faststart', str(video)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    problems, qc, cache, seen = [], [], {}, set()
    for f in range(int(round(total * FPS))):
        t = f / FPS
        bi = next((i for i, b in enumerate(beats) if b['start'] <= t < b['end']), len(beats) - 1)
        b = beats[bi]
        local = t - b['start']
        hook = t < hook_until
        still = b.get('motion', 'push') in ('still', 'none') or b.get('card') or b.get('bg') == 'black'
        still = still and "act" not in b
        key = (bi, hook)
        if still and key in cache:
            frame = cache[key]
        else:
            img, ok = reel_frame(spec, b, local, hook)
            msg = f'beat {bi + 1}: text did not fit; shorten it or split the beat'
            if not ok and msg not in problems:
                problems.append(msg)
            frame = img.tobytes()
            if still:
                cache[key] = frame
        mid = b['start'] + (b['end'] - b['start']) / 2
        if t >= mid and bi not in seen:
            seen.add(bi)
            qc.append(Image.frombytes('RGB', (RW, RH), frame).resize((270, 480)))
        proc.stdin.write(frame)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit('ffmpeg failed')
    # Compare the final AAC to the pre-encode waveform, including late cues.
    import zoo_music
    import numpy as np
    from studio.review import audit
    with wave.open(str(audio),'rb') as w:
        ref = np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2)/32768
    windows = [(f'cue_{i}', c['t'], min(total,c['t']+.23))
               for i,c in enumerate(zoo_music.cues_for(spec,total))]
    audit(video,total,FPS,ffmpeg_bin(),reference=ref,windows=windows,
          allow_silent=spec.get('music','none')=='none' and not windows)
    audio.unlink()
    cov, ok = cover(spec)
    cov_file = out_dir / f'{stem}_cover.jpg'
    cov.save(cov_file, quality=93, optimize=True)
    if not ok:
        problems.append('cover text did not fit')
    sheet = Image.new('RGB', (270 * min(len(qc), 6), 480 * math.ceil(len(qc) / 6)), PAPER)
    for i, q in enumerate(qc):
        sheet.paste(q, ((i % 6) * 270, (i // 6) * 480))
    qc_file = out_dir / f'{stem}_qc.png'
    sheet.save(qc_file)
    return [video, cov_file], problems, qc_file


def main(argv):
    if len(argv) != 4 or argv[1] not in ('post', 'reel'):
        raise SystemExit(__doc__)
    kind, spec_path, out = argv[1], Path(argv[2]), Path(argv[3])
    out.mkdir(parents=True, exist_ok=True)
    spec = json.loads(spec_path.read_text(encoding='utf8'))
    if kind == 'post':
        files, problems = render_post(spec, out, spec_path.stem)
    else:
        files, problems, qc = render_reel(spec, out, spec_path.stem)
        files.append(qc)
    for f in files:
        print('wrote', f)
    for p in problems:
        print('WARNING', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
