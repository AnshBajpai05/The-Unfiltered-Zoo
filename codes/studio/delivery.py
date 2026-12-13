"""Preflight for new batches. Nothing in this module uploads media."""

import json
import re

from PIL import Image

from .review import digest, need

DIRECTION = (
    "private_thought",
    "opening_action",
    "evidence",
    "reaction",
    "last_image",
    "sound_choice",
)


def creative(spec):
    """Explicit decisions before automating. The review still needs an actual viewer."""
    plan = spec.get("direction")
    need(isinstance(plan, dict), "missing Reel direction (see automation/SPECS.md)")
    for k in DIRECTION:
        v = plan.get(k)
        need(
            isinstance(v, str) and len(v.strip()) >= 6 and "TODO" not in v.upper(),
            f"incomplete direction.{k}",
        )
    need(
        len({plan[k].strip().casefold() for k in DIRECTION}) == len(DIRECTION),
        "duplicate direction fields",
    )
    need(bool(str(spec.get("send_to") or "").strip()), "missing send_to")
    if not any("act" in b for b in spec["beats"]):
        why = plan.get("graphic_reason")
        need(
            isinstance(why, str)
            and len(why.strip()) >= 15
            and "TODO" not in why.upper(),
            "use an acting beat or explain the visual format in direction.graphic_reason",
        )
    for b in spec["beats"]:
        words = " ".join(str(b.get(k, "")) for k in ("board", "card", "line")).split()
        need(len(words) <= 4.5 * (b["end"] - b["start"]) + 1, "too much text for beat")
        need(
            b.get("motion") not in ("still", "none") or b["end"] - b["start"] <= 3,
            "long static pose",
        )
    need(len(spec["beats"]) >= 2, "give the audience a visible change")


def outputs(folder, paths):
    """Exact allowlist for both delivery routes. Exclude stale takes and scratch files."""
    out = folder / "out"
    files = []
    for path in paths:
        spec = json.loads(path.read_text(encoding="utf-8"))
        stem = f"{folder.name}_{path.stem}_{re.sub(r'[^A-Za-z0-9_-]+', '_', str(spec['id']))}"
        suffixes = (
            [".mp4", "_cover.jpg"]
            if path.stem.startswith("reel")
            else [f"_{i:02}.jpg" for i in range(1, len(spec["slides"]) + 1)]
        )
        need(bool(suffixes), "no outputs for " + path.name)
        for suffix in suffixes:
            f = out / (stem + suffix)
            need(
                f.parent == out
                and f.is_file()
                and not f.is_symlink()
                and f.stat().st_size > 0,
                "missing or invalid " + f.name,
            )
            files.append(f)
    return files


def snapshot(folder, paths):
    files = outputs(folder, paths)
    return {
        "inputs": {p.name: digest(p) for p in paths},
        "outputs": {p.name: digest(p) for p in files},
    }


def seal(folder, paths):
    data = snapshot(folder, paths)
    for name in data["outputs"]:
        if name.endswith(".jpg"):
            with Image.open(folder / "out" / name) as img:
                img.load()
                need(
                    img.format == "JPEG"
                    and img.size
                    == (1080, 1920 if name.endswith("_cover.jpg") else 1350),
                    "invalid JPEG " + name,
                )
    (folder / "render_check.json").write_text(
        json.dumps(data, indent=2) + "\n", encoding="utf-8"
    )


def ready(folder, paths):
    receipt = folder / "render_check.json"
    try:
        need(receipt.is_file(), "no successful render")
        need(
            json.loads(receipt.read_text(encoding="utf8")) == snapshot(folder, paths),
            "spec or media changed after render",
        )
        return outputs(folder, paths)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        raise SystemExit(f"Delivery blocked. {exc}. Check and render again.") from exc
