"""The post critic's referee. Measures what can't be argued with, caps the creative scores accordingly,
and refuses delivery until every post clears its bar (comedy 8.5, feeling 8.0) with no blocker. Rubric: automation/CRITIC.md.

    python codes/critic.py facts DATE     write automation/days/DATE/critic_facts.json (run after render)
    python codes/critic.py check DATE     validate critique.json against the facts; exit 1 if any post fails
"""

import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUTO = ROOT / "automation"
PASS = 8.0
PASS_COMEDY = 8.5  # raised 17 Dec 2026: "jokes should be enough to bring a smile"
MAX_WORDS, MAX_PUNCH = 14, 6  # longer than this and the laugh arrives late
NOTICE_WORDS, NOTICE_PUNCH = 20, 8  # a note to a friend may take a little longer
NEW_LOOK = "2026-12-19"  # send bars and moving logos start here
BOOKED = {"P-20261217-19", "P-20261217-20", "P-20261217-21"}  # already on Instagram's schedule in the older look
MIN_REJECTED = 8  # the first idea is the one everybody has
FEELING = {"Tender", "Bittersweet", "Nostalgia", "Vulnerable", "Kindness", "Comfort", "Hope", "Soft pride"}
WEIGHTS = {
    "comedy": {"humour": 30, "surprise": 20, "relatability": 15, "character": 5, "visual": 10, "hook": 5,
               "readability": 5, "freshness": 5, "share": 5},
    "notice": {"humour": 20, "surprise": 10, "relatability": 20, "character": 10, "visual": 10, "hook": 5,
               "readability": 5, "freshness": 5, "share": 15},  # a message to a friend: sends matter most
    "question": {"relatability": 30, "share": 25, "character": 10, "visual": 10, "hook": 10, "restraint": 5,
                 "readability": 5, "freshness": 5},  # one person comes to mind, so it gets sent to them
    "feeling": {"resonance": 25, "specificity": 15, "relatability": 15, "character": 10, "visual": 10, "hook": 5,
                "restraint": 10, "readability": 5, "freshness": 5},
}
COVER_TODO = "WRITE A THEME TITLE"


def load(p, default=None):
    p = Path(p)
    return json.loads(p.read_text(encoding="utf8")) if p.exists() else default


def mode_of(spec):
    if spec.get("format") in ("notice", "question"):
        return spec["format"]
    moods = [sl.get("mood") for sl in spec.get("slides", [])] + [spec.get("mood")]
    moods = [m for m in moods if m]
    feel = sum(m in FEELING for m in moods)
    return "feeling" if moods and feel * 2 >= len(moods) else "comedy"


def spoken(slide):
    """The words on a slide in reading order, one entry per bubble or line."""
    if slide.get("say"):
        return [b[1] for b in slide["say"]]
    if slide.get("type") == "duo":
        return [slide[k]["text"] for k in ("left", "right") if slide.get(k)]
    quote = [slide["quote"]["text"]] if slide.get("quote") else []
    sheet = [" ".join(map(str, r)) for r in (slide.get("sheet") or {}).get("rows", [])]
    return [x for x in [slide.get("title", "")] + quote + sheet + slide.get("lines", []) + [slide.get("top", ""), slide.get("bottom", "")] if x]


def plain(text):
    return re.sub(r"[^a-z0-9 ]", "", str(text).lower()).split()


def smile_test(spec, crit):
    """What a comedy post must show before its scores count. Returns the reasons it fails."""
    why, t = [], crit.get("smile") or {}
    if not t:
        return ["no smile test written (automation/CRITIC.md section 2c)"]
    for k in ("guess", "punchline", "target"):
        if not str(t.get(k, "")).strip():
            why.append(f"smile test: {k} is empty")
    a, b = " ".join(plain(t.get("guess", ""))), " ".join(plain(t.get("punchline", "")))
    if a and b and difflib.SequenceMatcher(None, a, b).ratio() > .6:
        why.append("smile test: a stranger would guess this punchline")
    if len(set(map(str.lower, t.get("rejected", [])))) < MIN_REJECTED:
        why.append(f"smile test: list at least {MIN_REJECTED} rejected jokes or punchlines")
    cast = {u["cast"] for sl in spec.get("slides", []) for u in (sl.get("left") or {}, sl.get("right") or {}) if u.get("cast")}
    cast |= {sl["cast"] for sl in spec.get("slides", []) if sl.get("type") == "notice"}
    for name in sorted(cast):
        if len(str((t.get("acting") or {}).get(name, ""))) < 12:
            why.append(f"smile test: say what {name} is physically doing while the line is said")
    duel = t.get("duel") or {}
    if not duel.get("against") or len(str(duel.get("wins_because", ""))) < 20:
        why.append("smile test: no duel against an earlier post, or no reason for the win")
    return why


MIN_CHANGED = .15  # a remix (codes/pose_remix.py) must redraw this much to count as a new drawing


def drawing(cast, art):
    """Which drawing this really is: a remix that barely changed its base is still the base."""
    kind, _, rest = art.partition(":")
    name = rest.split(":")[0]
    r = load(ROOT / "02_Characters" / "remixes.json", {}).get(f"{cast}/{name}")
    return f"{kind}:{r['base']}" if r and r["changed"] < MIN_CHANGED else f"{kind}:{name}"


def name_test(crit):
    """A question only works when a real person comes to mind at once."""
    why, t = [], crit.get("name") or {}
    if len(set(map(str.lower, t.get("answers", [])))) < 3:
        why.append("name test: list at least 3 different people it could bring to mind (mum, oldest friend, a teacher)")
    if len(str(t.get("feels", ""))) < 12:
        why.append("name test: say why the person would be glad to receive it")
    if len(set(map(str.lower, t.get("rejected", [])))) < MIN_REJECTED:
        why.append(f"name test: list at least {MIN_REJECTED} rejected questions")
    return why


def facts(date, auto=AUTO):
    folder = Path(auto) / "days" / date
    choices = load(folder / "art_choices.json", {"posts": {}, "history_before": {}})
    before = choices.get("history_before", {})
    out, seen_today, poster_today = {}, {}, {}
    for f in sorted(folder.glob("post_*.json")):
        spec = load(f)
        slides = spec.get("slides", [])
        picked = (choices["posts"].get(f.stem) or {}).get("slides", [])
        block, caps = [], {}
        if not str(spec.get("caption", "")).strip():
            block.append("caption missing")
        if not str(spec.get("alt", "")).strip():
            block.append("alt text missing")
        if (choices["posts"].get(f.stem) or {}).get("problems"):
            block.append("render warnings: " + "; ".join(choices["posts"][f.stem]["problems"]))
        if not picked and f.stem not in choices["posts"]:
            block.append("not rendered since the last edit (run daily.py render)")
        items = len(spec.get("id", "").split("+"))
        if items >= 3 and (not slides or not slides[0].get("title") or slides[0]["title"] == COVER_TODO):
            block.append("cluster needs a real theme title on its cover slide")
        for i, (sl, ch) in enumerate(zip(slides, picked), 1):
            # Every crop of the poster is the same drawing (same hand, same face): one use per character per day.
            fixed = not ch and sl.get("type") != "chat" and sl.get("portrait") in ("close", "wide", "pair")
            if fixed or (ch and ch["art"].startswith("poster")):
                names = sl.get("pair") if sl.get("portrait") == "pair" else [sl.get("cast", spec.get("cast"))]
                for name in names or []:
                    if name in poster_today:
                        block.append(f"slide {i}: {name}'s plain poster drawing is already used on {poster_today[name]}; "
                                     "a different crop is still the same picture")
                    else:
                        poster_today[name] = f"{f.stem} slide {i}"
            if not ch:  # fixed art: the plain poster (close/wide/pair) or group art; chat slides use avatars
                if sl.get("type") == "chat" or sl.get("portrait") in ("close", "wide", "pair", "crew"):
                    caps["visual"] = min(caps.get("visual", 10), 6)
                continue
            if ch.get("duo"):  # two characters in one frame: check each drawing on its own
                for u in ch["duo"]:
                    pose = drawing(u["cast"], u["art"])
                    if any(drawing(u["cast"], r["art"]) == pose for r in before.get(u["cast"], [])[-8:]):
                        block.append(f"slide {i}: {u['cast']} repeats a recent drawing ({u['art']})")
                    if any(drawing(u["cast"], a) == pose for a in seen_today.setdefault(u["cast"], [])):
                        block.append(f"slide {i}: {u['cast']} uses the same pose twice today ({u['art']})")
                    seen_today[u["cast"]].append(u["art"])
                continue
            cast = sl.get("cast", spec.get("cast"))
            recent = before.get(cast, [])[-8:]
            same = lambda a, b: a == b or (a.startswith(("pose:", "scene:")) and drawing(cast, a) == drawing(cast, b))
            if any(same(r["art"], ch["art"]) and (r["layout"] == ch["layout"] or not ch["art"].startswith("poster"))
                   for r in recent):
                block.append(f"slide {i}: {cast} repeats a recent drawing ({ch['art']}, {ch['layout']})")
            seen_today.setdefault(cast, [])
            if ch["art"].startswith("pose:") and any(same(a, ch["art"]) for a in seen_today[cast]):
                block.append(f"slide {i}: {cast} uses the same pose twice today ({ch['art']})")
            seen_today[cast].append(ch["art"])
            if ch["art"].startswith("poster"):
                caps["visual"] = min(caps.get("visual", 10), 6)
            if sl.get("scene") and not ch["art"].startswith("scene"):
                caps["visual"] = min(caps.get("visual", 10), 4)
                caps["hook"] = min(caps.get("hook", 10), 6)
            if recent and recent[-1]["layout"] == ch["layout"]:
                caps["freshness"] = min(caps.get("freshness", 10), 6)
        mode = mode_of(spec)
        if mode in ("comedy", "notice") and slides:
            most, last = (NOTICE_WORDS, NOTICE_PUNCH) if mode == "notice" else (MAX_WORDS, MAX_PUNCH)
            if len(slides) > 1 and not spec.get("creator_ok_carousel"):
                block.append(f"{len(slides)} slides: one picture, one complete joke (creator, 17 Dec 2026)")
            said = [plain(x) for x in spoken(slides[-1])]
            total = sum(map(len, said))
            if total > most:
                caps["humour"] = min(caps.get("humour", 10), 7)
            if said and len(said[-1]) > last:
                caps["surprise"] = min(caps.get("surprise", 10), 7)
            if mode == "notice" and not re.search(r"\byou('?re|r|rs)?\b|\bwe('?re)?\b", " ".join(spoken(slides[-1])).lower()):
                block.append("a notice must speak to the friend who receives it: use 'you' or 'we'")
        if mode == "question" and slides:
            ask = " ".join(spoken(slides[-1]))
            if len(slides) > 1 or ask.count("?") != 1 or not ask.rstrip().endswith("?"):
                block.append("a question post is one picture with one question, ending in a question mark")
            if not re.search(r"\byou('?(re|ve|r|rs))?\b", ask.lower()):
                block.append("a question must be about the reader: use 'you'")
            if len(plain(ask)) > MAX_WORDS:
                caps["hook"] = min(caps.get("hook", 10), 6)
            if re.search(r"\btag\b", (ask + " " + spec.get("caption", "")).lower()):
                block.append("no 'tag someone': the send bar does the asking")
        if mode in ("notice", "question") and slides and date >= NEW_LOOK and spec.get("id") not in BOOKED:
            if "send" not in str(slides[-1].get("send", "")).lower():
                block.append("a share post needs a send bar in the character's voice, such as 'Send it to your accomplice.'")
        first = slides[0] if slides else {}
        words = " ".join(first.get("lines", []) + [first.get("top", ""), first.get("bottom", "")]).strip()
        if len(words) > 110 and not first.get("title"):
            caps["hook"] = min(caps.get("hook", 10), 6)
        out[f.stem] = {"id": spec.get("id"), "mode": mode_of(spec), "blockers": block, "caps": caps}
    spots = {}
    for slot in out if date >= NEW_LOOK else ():
        spot = (load(folder / f"{slot}.json", {}).get("slides") or [{}])[0].get("logo", "top")
        if spot in spots:
            out[slot]["blockers"].append(f"logo is in the same place as {spots[spot]} ({spot}); move one so the day's posts look different")
        spots.setdefault(spot, slot)
    (folder / "critic_facts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf8")
    return out


def overall(mode, scores):
    w = WEIGHTS[mode]
    return round(sum(scores[k] * v for k, v in w.items()) / sum(w.values()), 2)


def check(date, auto=AUTO, quiet=False):
    folder = Path(auto) / "days" / date
    known = facts(date, auto)
    crit = load(folder / "critique.json", {})
    ok, rows = True, []
    for slot, fx in known.items():
        c = crit.get(slot)
        why = list(fx["blockers"])
        score = None
        if not c:
            why.append("no critique written yet (automation/CRITIC.md)")
        else:
            mode = c.get("mode") or fx["mode"]
            if mode not in WEIGHTS:
                why.append(f"unknown mode {mode!r}")
            else:
                s = c.get("scores", {})
                missing = [k for k in WEIGHTS[mode] if not isinstance(s.get(k), (int, float))]
                if missing:
                    why.append("missing scores: " + ", ".join(missing))
                else:
                    over = [f"{k} {s[k]} > cap {cap}" for k, cap in fx["caps"].items() if s.get(k, 0) > cap]
                    if over:
                        why.append("scores above the facts allow: " + "; ".join(over))
                    reasons = c.get("reasons", {})
                    thin = [k for k in WEIGHTS[mode] if len(str(reasons.get(k, "")).strip()) < 12]
                    if thin:
                        why.append("give a real reason for: " + ", ".join(thin))
                    score = overall(mode, {k: min(s[k], fx["caps"].get(k, 10)) for k in WEIGHTS[mode]})
                    bar = PASS_COMEDY if mode in ("comedy", "notice", "question") else PASS
                    if score < bar:
                        why.append(f"overall {score} < {bar}; weakest: {c.get('weakest', '?')}; fix: {c.get('fix', '?')}")
                    if mode in ("comedy", "notice"):
                        why += smile_test(load(folder / f"{slot}.json", {}), c)
                    if mode == "question":
                        why += name_test(c)
        passed = not why
        ok &= passed
        rows.append((slot, fx["id"], fx["mode"], score, "PASS" if passed else "FAIL", why))
    if not quiet:
        for slot, ident, mode, score, verdict, why in rows:
            print(f"{verdict} {slot} {ident} [{mode}] overall={score}")
            for w in why:
                print("   -", w)
    return ok


if __name__ == "__main__":
    cmd, date = sys.argv[1], sys.argv[2]
    if cmd == "facts":
        print(json.dumps(facts(date), indent=1))
    elif cmd == "check":
        sys.exit(0 if check(date) else 1)
