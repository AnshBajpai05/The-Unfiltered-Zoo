"""Grow the pose library from the approved art, so no character is stuck in one drawing.

Uses Qwen-Image-Edit-2511 (Apache-2.0) through a public Hugging Face Space and the free GPU quota.
No paid service, no API key. Each result is cut out locally and saved as
02_Characters/<Name>/poses/<expression>_F.png (F = front/three-quarter; the renderer mirrors it as needed).
Every new pose must still be looked at before it is trusted: off-model results get deleted.

    python codes/pose_maker.py                 make every missing pose (stops politely when the quota runs out)
    python codes/pose_maker.py Frankie 3       make up to 3 missing poses for Frankie
    python codes/pose_maker.py queue           draw automation/pose_queue.json in order into .cache/pose_review/
    python codes/pose_maker.py accept Rocky scheming    move a checked drawing into the library
"""

import base64
import io
import json
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SPACE = "akhaliq/Qwen-Image-Edit-2511-LoRAs-Fast"
ADAPTER = "Studio-DeLight"  # the Space requires an adapter; this one only evens out lighting
CREAM = (251, 236, 210)

LOOK = {
    "Leo": "lion with golden fur, a big layered brown mane, heavy eyelids and a small golden crown doodle above his head",
    "Frankie": "green frog with a cream belly and muzzle, heavy eyelids, wearing an olive green hoodie with white drawstrings",
    "Rocky": "grey-brown raccoon with a dark eye mask, cream chest, striped tail and a smug grin",
    "Ginger": "orange tabby cat with darker stripes, a cream muzzle and chest, and an unimpressed sideways glance",
    "Pablo": "black-and-white penguin with a yellow beak, round white eyes and a long red scarf",
    "Coco": "chubby brown bear with round ears, a cream muzzle and a relaxed sleepy face",
}
# expression -> pose, from 05_Production_Guidelines/Pose_Library_Brief.md
SHOTS = {
    "Leo": {"smug": "arms crossed, chin raised high, crown tilted, smirking", "proud": "one fist on his hip, chest puffed out, beaming",
            "shocked": "mane puffed out wide, jaw dropped, eyes huge", "furious": "mane flared, teeth bared, fists clenched",
            "facepalm": "dragging one paw down his face, eyes closed", "side_eye": "slow sideways glare, arms folded",
            "deadpan": "flat stare straight ahead, arms folded", "laughing": "head thrown back, laughing hard, eyes shut",
            "confused": "one eyebrow raised, scratching his mane", "scheming": "fingertips pressed together, sly grin",
            "melting": "slumped and sliding down, exhausted", "soft_smile": "small warm secret smile, relaxed shoulders"},
    "Frankie": {"panicked": "both hands pressed to his cheeks, mouth open in an O, sweat drops", "cringe": "shoulders up to his ears, teeth clenched, one eye shut",
                "shocked": "eyes popping wide, both hands raised", "confused": "finger on chin, head tilted, question mark above",
                "wistful": "cheek resting on one hand, gazing into the distance", "soft_smile": "tiny shy smile, hands in hoodie pocket",
                "crying": "tears streaming, clutching his hoodie strings", "laughing": "snorting laugh, hand over his mouth",
                "sleepy": "hood pulled up, eyes half shut, yawning", "delighted": "both arms up in joy, drawstrings bouncing",
                "side_eye": "suspicious sideways glance, hands in pockets", "melting": "slumped, sliding down, arms dangling"},
    "Rocky": {"scheming": "rubbing his paws together, sly grin", "laughing": "doubled over laughing, holding his belly",
              "smug": "finger guns and a wink", "panicked": "both paws clutching his cheeks, eyes huge, mouth wide open, sweat drops, empty-handed",
              "shocked": "mask eyes wide, jaw dropped", "delighted": "jumping with joy, arms up",
              "proud": "thumbs up, chest out", "cringe": "grimacing, one eye shut, shoulders up",
              "confused": "head tilted, ears askew, shrugging", "side_eye": "shifty look over his shoulder",
              "furious": "tiny stomping tantrum, fists balled", "deadpan": "unimpressed, paws in pockets"},
    "Ginger": {"deadpan": "flat unimpressed stare, sitting upright", "side_eye": "slow judgemental sideways glance",
               "furious": "fur standing on end, tail puffed up, hissing", "facepalm": "paw over her eyes",
               "smug": "half-lidded smirk, tail curled", "sleepy": "curled up, one eye open",
               "shocked": "ears back, fur spiked, eyes wide", "laughing": "laughing behind her paw",
               "cringe": "ears flat, recoiling", "melting": "melted flat like a puddle, totally relaxed",
               "soft_smile": "small secret smile, eyes closed", "confused": "one ear cocked, head tilted"},
    "Pablo": {"confused": "looking up, question marks above his head", "wistful": "gazing into the distance, scarf blowing",
              "delighted": "flippers raised in joy", "sleepy": "dozing with his head on an open book",
              "shocked": "beak wide open, scarf flying up", "soft_smile": "gentle smile, holding a mug",
              "crying": "a single tear rolling down", "deadpan": "blank stare straight ahead",
              "laughing": "wheezing with laughter", "panicked": "flapping his flippers wildly",
              "proud": "holding a book up proudly", "side_eye": "glancing sideways over the top of a book"},
    "Coco": {"sleepy": "yawning, hugging a pillow", "melting": "sprawled flat on his back, blissful",
             "delighted": "hugging a big sandwich, beaming", "soft_smile": "content, eyes closed, smiling",
             "shocked": "a snack dropping out of his paws, mouth open", "crying": "staring at an empty plate, tears",
             "laughing": "big belly laugh", "smug": "patting his full belly, smug",
             "confused": "holding a fork, puzzled", "deadpan": "chewing slowly, blank stare",
             "proud": "holding up a giant sandwich proudly", "panicked": "searching inside an empty snack bag"},
}
WIDE = {name: (0.03, 0.195, 0.97, 0.472) for name in LOOK}


def reference(name):
    """The approved poster's character, padded to a square so the result has room for the body."""
    im = Image.open(ROOT / "02_Characters" / name / f"Original_{name}.png").convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = WIDE[name]
    art = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
    side = max(art.size)
    sq = Image.new("RGB", (side, side), CREAM)
    sq.paste(art, ((side - art.width) // 2, (side - art.height) // 2))
    sq = sq.resize((768, 768), Image.LANCZOS)
    buf = io.BytesIO()
    sq.save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()


def prompt(name, pose):
    return (f"Redraw this exact same character, a {LOOK[name]}, in a new pose. Keep the identical cartoon art style, "
            f"colours, markings and thick dark-brown outlines. Remove the desk, mugs, books and any text. "
            f"Pose and expression: {pose}. Exaggerated, readable expression. The whole character visible from head to "
            f"at least the knees, centred with space around it. Plain flat warm cream background, nothing else.")


def cut_out(img):
    """Flood-fill the flat background from the edges (the thick outline stops it), then feather the edge."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    key = (255, 0, 255)
    marked = rgb.copy()
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if marked.getpixel((x, y)) != key:
            ImageDraw.floodfill(marked, (x, y), key, thresh=38)
    mask = Image.new("L", (w, h), 255)
    mp, kp = mask.load(), marked.load()
    for y in range(h):
        for x in range(w):
            if kp[x, y] == key:
                mp[x, y] = 0
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = rgb.convert("RGBA")
    out.putalpha(mask)
    box = mask.point(lambda v: 255 if v > 40 else 0).getbbox()
    if box:
        pad = 24
        out = out.crop((max(0, box[0] - pad), max(0, box[1] - pad), min(w, box[2] + pad), min(h, box[3] + pad)))
    fill = sum(1 for v in out.getchannel("A").getdata() if v > 128) / (out.width * out.height)
    return out, fill


def generate(client, name, expr, shot=None):
    r = client.predict(json.dumps([reference(name)]), prompt(name, shot or SHOTS[name][expr]), ADAPTER, 11, False, 1.0, 4,
                       api_name="/edit_image")
    data = r.get("image") if isinstance(r, dict) else r
    return Image.open(io.BytesIO(base64.b64decode(str(data).split(",", 1)[1])))


def scene(name, note, dest, client=None):
    """Draw one post's scene (its pose note) in the character's approved style. Returns the saved path or None."""
    from gradio_client import Client

    client = client or Client(SPACE, verbose=False)
    text = (f"Redraw this exact same character, a {LOOK[name]}, as a single cartoon scene: {note} "
            f"Keep the identical cartoon art style, colours, markings and thick dark-brown outlines. Show the props the "
            f"scene needs and nothing else. Exaggerated, readable expression. No text, no letters, no logo, no speech "
            f"bubbles. Soft warm cream and honey background with a simple setting.")
    try:
        r = client.predict(json.dumps([reference(name)]), text, ADAPTER, 23, False, 1.0, 4, api_name="/edit_image")
    except Exception as e:
        print(f"scene skipped ({type(e).__name__}: {str(e)[:120]})")
        return None
    data = r.get("image") if isinstance(r, dict) else r
    im = Image.open(io.BytesIO(base64.b64decode(str(data).split(",", 1)[1]))).convert("RGB")
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, quality=90)
    return dest


REVIEW = ROOT / ".cache" / "pose_review"  # drawn but not yet looked at; the renderer never reads this folder


def queued():
    """Poses still wanted: not in the library and not waiting for review."""
    return [(n, e) for n, e, _ in wanted_poses() if not pose_file(n, e).exists() and not (REVIEW / f"{n}_{e}.png").exists()]


def wanted_poses():
    """Queue entries: ["Rocky", "smug"], or with custom acting ["Frankie", "panicked_2", "frozen, holding an exam paper"].
    A number after the expression makes another drawing of the same feeling."""
    rows = json.loads((ROOT / "automation" / "pose_queue.json").read_text(encoding="utf8"))["poses"]
    return [(r[0], r[1], r[2] if len(r) > 2 else None) for r in rows]


def pose_file(name, expr):
    base, _, n = expr.rpartition("_")
    stem = f"{base}_F_{n}" if n.isdigit() else f"{expr}_F"  # panicked_2 -> panicked_F_2.png
    return ROOT / "02_Characters" / name / "poses" / f"{stem}.png"


def draw_queue(client=None):
    left = queued()
    if left and client is None:
        from gradio_client import Client
        client = Client(SPACE, verbose=False)
    made, acting = 0, {(n, e): shot for n, e, shot in wanted_poses()}
    REVIEW.mkdir(parents=True, exist_ok=True)
    for name, expr in left:
        try:
            raw = generate(client, name, expr, acting.get((name, expr)))
        except Exception as e:  # quota or Space hiccup: the next run carries on from here
            print(f"STOPPED at {name}/{expr}: {type(e).__name__}: {str(e)[:160]}")
            break
        cut, fill = cut_out(raw)
        if not 0.12 <= fill <= 0.85:
            raw.save(REVIEW / f"rejected_{name}_{expr}.png")
            print(f"REJECTED {name}/{expr}: cut-out fill {fill:.2f}")
            continue
        cut.save(REVIEW / f"{name}_{expr}.png")
        made += 1
        print(f"drew {name}/{expr} (fill {fill:.2f})")
    print(f"{made} drawn, {len(queued())} still to draw. Look at each one in {REVIEW} before accepting it.")
    return made


def accept(name, expr):
    target = pose_file(name, expr)
    if target.exists():
        raise SystemExit(f"{target.name} already exists for {name}; not overwriting it.")
    target.parent.mkdir(parents=True, exist_ok=True)
    (REVIEW / f"{name}_{expr}.png").replace(target)
    print("accepted", target.relative_to(ROOT))


def main(only=None, limit=None):
    from gradio_client import Client

    client = Client(SPACE, verbose=False)
    made = 0
    for name, shots in SHOTS.items():
        if only and name != only:
            continue
        folder = ROOT / "02_Characters" / name / "poses"
        folder.mkdir(parents=True, exist_ok=True)
        done = 0
        for expr in shots:
            target = folder / f"{expr}_F.png"
            if target.exists() or (limit and done >= limit):
                continue
            t = time.time()
            try:
                raw = generate(client, name, expr)
            except Exception as e:  # quota, queue or Space hiccup: stop now, resume next run
                print(f"STOPPED at {name}/{expr}: {type(e).__name__}: {str(e)[:160]}")
                return made
            cut, fill = cut_out(raw)
            if not 0.12 <= fill <= 0.85:
                (folder / "rejected").mkdir(exist_ok=True)
                raw.save(folder / "rejected" / f"{expr}_raw.png")
                print(f"REJECTED {name}/{expr}: cut-out fill {fill:.2f}")
                continue
            cut.save(target)
            made += 1
            done += 1
            print(f"made {name}/{expr} in {time.time() - t:.0f}s (fill {fill:.2f})")
    return made


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["queue"]:
        draw_queue()
        sys.exit(0)
    if a[:1] == ["accept"]:
        accept(a[1], a[2])
        sys.exit(0)
    n = main(a[0] if a else None, int(a[1]) if len(a) > 1 else None)
    print(f"{n} new pose(s). Look at every one before trusting it; delete any that are off-model.")
