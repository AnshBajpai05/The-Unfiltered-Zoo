"""Art direction for picture posts: pick an expression from the words, a pose for it, and a layout,
without repeating how a character looked in recent posts.

Pose library (optional, grows over time): 02_Characters/<Name>/poses/<expression>_<facing>[_n].png
    expression: one of EXPRESSIONS below. facing: L or R (the way the character looks). Transparent PNG.
    Example: 02_Characters/Frankie/poses/panicked_R.png
Until a character has poses, the approved poster is used with varied crops, mirroring and layouts.
History lives in automation/art_history.json so the next day knows what was just used.
"""

import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "automation" / "art_history.json"
REMEMBER = 8  # looks per character that must not repeat

EXPRESSIONS = [
    "smug", "shocked", "panicked", "deadpan", "side_eye", "laughing", "crying", "cringe", "scheming",
    "sleepy", "proud", "confused", "delighted", "wistful", "facepalm", "furious", "melting", "soft_smile",
    "stress_eating",
]
MOOD = {
    "Chaos": ["panicked", "scheming", "laughing"], "Mischief": ["scheming", "smug", "laughing"],
    "Awkward": ["cringe", "panicked", "shocked"], "Vulnerable": ["wistful", "cringe", "crying"],
    "Dry": ["deadpan", "side_eye", "facepalm"], "Wry": ["side_eye", "smug", "deadpan"],
    "Pride": ["proud", "smug", "delighted"], "Proud": ["proud", "delighted", "smug"], "Soft pride": ["soft_smile", "proud"],
    "Tender": ["soft_smile", "crying", "wistful"], "Kindness": ["soft_smile", "delighted"],
    "Relief": ["melting", "delighted", "sleepy"], "Comfort": ["sleepy", "soft_smile", "melting"],
    "Nostalgia": ["wistful", "soft_smile"], "Bittersweet": ["wistful", "crying", "soft_smile"],
    "Courage": ["proud", "panicked"], "Hope": ["soft_smile", "delighted"],
}
CUES = [  # words in the line or caption that call for a specific face
    (r"\b(finally|at last|phew|relief)\b", "melting"),
    (r"\b(what|why|how|wait)\b.*\?|\?\s*$", "confused"),
    (r"!{1,}|\b(omg|no way|seriously)\b", "shocked"),
    (r"\b(sorry|oops|awkward|cringe|accidentally)\b", "cringe"),
    (r"\b(help|panic|deadline|late|what if)\b", "panicked"),
    (r"\b(plan|secret|trust me|nobody tell)\b", "scheming"),
    (r"\b(nap|sleep|tired|bed|lunch|snack)\b", "sleepy"),
    (r"\b(miss|remember|used to|years ago|old)\b", "wistful"),
    (r"\b(actually|obviously|as i said|naturally|you're welcome)\b", "smug"),
    (r"\b(great|lovely|inspired|wonderful)\b\.?$", "deadpan"),
    (r"\b(haha|lol|joke)\b", "laughing"),
]
NEAR = {  # close-enough faces when the exact one hasn't been drawn yet
    "smug": ["proud", "scheming", "side_eye"], "proud": ["smug", "delighted"], "scheming": ["smug", "side_eye"],
    "shocked": ["panicked", "confused"], "panicked": ["shocked", "cringe", "stress_eating"], "stress_eating": ["panicked", "cringe"], "cringe": ["panicked", "confused"],
    "deadpan": ["side_eye", "smug"], "side_eye": ["deadpan", "scheming"], "delighted": ["laughing", "proud"],
    "laughing": ["delighted"], "sleepy": ["melting", "soft_smile"], "melting": ["sleepy", "facepalm"],
    "wistful": ["soft_smile", "crying"], "soft_smile": ["wistful", "delighted"], "crying": ["wistful", "cringe"],
    "confused": ["shocked", "cringe"], "facepalm": ["cringe", "melting"], "furious": ["shocked", "deadpan"],
}
# Poster fallbacks. Text-free crops may be mirrored; Pablo's books carry words, so his wide crop never flips.
CROPS = ["close", "face", "body", "wide"]
NO_FLIP = {("Pablo", "wide"), ("Pablo", "body"), ("Frankie", "wide")}
FITS = {  # which poster crops read well in which layout
    "banner": {"wide", "body"}, "big": {"close", "face"}, "peek": {"close", "face"},
    "side": {"close", "face", "body"}, "bottom": {"close", "face"},
}


def _seed(*parts):
    return int(hashlib.md5("/".join(map(str, parts)).encode()).hexdigest(), 16)


def expressions_for(text, mood=None):
    """Expressions that fit the words first, then the mood, in priority order."""
    found = []
    low = (text or "").lower()
    for pattern, expr in CUES:
        if re.search(pattern, low) and expr not in found:
            found.append(expr)
    for expr in MOOD.get(mood or "", []):
        if expr not in found:
            found.append(expr)
    return found or ["smug", "deadpan", "delighted", "side_eye"]


@lru_cache(None)
def library(name):
    folder = ROOT / "02_Characters" / name / "poses"
    out = []
    if folder.is_dir():
        for f in sorted(folder.glob("*.png")):
            m = re.match(r"([a-z_]+?)_(L|R|F)(?:_\d+)?$", f.stem)
            if m and m.group(1) in EXPRESSIONS:
                out.append({"expr": m.group(1), "facing": m.group(2), "path": str(f)})
    return out


def load_history(path=HISTORY, skip_prefix=None):
    """Recent looks per character. skip_prefix drops a day's own earlier picks so re-renders stay stable."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf8"))
    except (OSError, ValueError):
        return {}
    if skip_prefix:
        data = {c: [r for r in v if not r.get("key", "").startswith(skip_prefix)] for c, v in data.items()}
    return data


def save_history(history, path=HISTORY):
    Path(path).write_text(json.dumps(history, indent=1) + "\n", encoding="utf8")


def layouts_for(text_len):
    if text_len > 150:
        return ["bottom", "side"]
    if text_len < 60:
        return ["big", "peek", "banner", "side", "bottom"]
    return ["side", "peek", "banner", "bottom"]


def base(art):
    """The picture itself, ignoring mirroring: a flipped copy is still the same drawing."""
    parts = art.split(":")
    return ":".join(parts[:2]) if parts[0] in ("pose", "scene") else art


def choose(cast, text, mood, key, history, previous_layout=None, explicit=None, scene=None):
    """Pick expression, art and layout for one slide. Records the choice in `history`."""
    recent = history.setdefault(cast, [])
    seen = {(r["art"], r["layout"]) for r in recent[-REMEMBER:]}
    seen_layouts = [r["layout"] for r in recent[-2:]]
    wanted = [explicit] if explicit else expressions_for(text, mood)
    for e in list(wanted):  # neighbours rank after every direct match
        wanted += [n for n in NEAR.get(e, []) if n not in wanted]
    options = []
    if scene and not Path(scene).is_absolute():
        scene = str(ROOT / scene)
    if scene and Path(scene).exists():  # per-post scene art drawn for exactly this line: always the first choice
        options.append((0, {"kind": "scene", "expr": wanted[0], "path": scene, "art": f"scene:{Path(scene).name}"}))
    poses = library(cast)
    for rank, expr in enumerate(wanted):
        for p in poses:
            if p["expr"] == expr:
                for flip in ((False, True) if p["facing"] == "F" else (False,)):
                    options.append((rank, {"kind": "pose", "expr": expr, "path": p["path"], "facing": p["facing"],
                                           "flip": flip, "art": f"pose:{Path(p['path']).name}:{'m' if flip else 'n'}"}))
    posters = []
    for c in CROPS:
        for flip in (False, True):
            if flip and (cast, c) in NO_FLIP:
                continue
            posters.append((5, {"kind": "poster", "expr": wanted[0], "crop": c, "flip": flip,
                                "art": f"poster:{c}:{'m' if flip else 'n'}"}))
    layouts = layouts_for(len(text or ""))
    best = _best(options or posters, layouts, seen, seen_layouts, recent, previous_layout, key)
    if best is None:  # every drawing that fits was used recently: the poster, which the critic caps
        best = _best(posters, layouts, seen, seen_layouts, recent, previous_layout, key)
    recent.append({"art": best["art"], "layout": best["layout"], "expr": best["expr"], "key": key})
    history[cast] = recent[-24:]
    return best


def _best(options, layouts, seen, seen_layouts, recent, previous_layout, key):
    """The lowest-scoring (option, layout) pair, never a drawing used in the recent looks; None if all were."""
    best, best_score = None, None
    for rank, opt in options:
        for layout in layouts:
            if opt["kind"] == "poster" and opt["crop"] not in FITS[layout]:
                continue
            if opt["kind"] == "scene" and layout not in ("big", "banner", "side"):
                continue
            score = rank * 10
            score += 50 if (opt["art"], layout) in seen else 0
            score += 15 if any(r["art"] == opt["art"] for r in recent[-REMEMBER:]) else 0
            if opt["kind"] in ("pose", "scene") and any(base(r["art"]) == base(opt["art"]) for r in recent[-REMEMBER:]):
                continue  # same drawing, even mirrored, is a repeat: never reuse it
            score += 12 if layout in seen_layouts else 0
            score += 20 if layout == previous_layout else 0
            score += _seed(key, opt["art"], layout) % 7  # deterministic tie-break, keeps shuffling
            if best_score is None or score < best_score:
                best, best_score = dict(opt, layout=layout), score
    return best
