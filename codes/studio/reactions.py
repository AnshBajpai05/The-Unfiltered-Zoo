"""Short reusable acting beats for the daily renderer. No pilot frames are sampled."""

import math
from functools import lru_cache

import numpy as np
import skia as sk
from PIL import Image
from zoo_music import SR

from .actors import arm, frankie, gold, hoodie, leo, paw
from .ink import Pen, ease, pulse
from .voices import speak

# Intervals within the rigs' expression curves, independent of shot length.
ACTS = {
    "Frankie": {
        "startle": (0.65, 1.42),
        "double_take": (4.8, 6.17),
        "smirk": (5.48, 6.62),
    },
    "Leo": {"skeptical": (3.11, 4.48), "facepalm": (7.76, 8.91)},
}


def validate(beat):
    name = beat.get("cast")
    if not isinstance(name, str) or beat["act"] not in ACTS.get(name, {}):
        raise ValueError("choose an act for one supported character")
    if (
        beat.get("card")
        or beat.get("board")
        or beat.get("label")
        or beat.get("bg") == "black"
    ):
        raise ValueError("use a short line or silence with an acting beat")
    if not 0.55 <= beat["end"] - beat["start"] <= 3:
        raise ValueError("acting beats last 0.55 to 3 seconds")


@lru_cache(1)
def background():
    from .office import Office

    return Office().back


def expression_frame(beat, t, voices):
    name = beat["cast"]
    start, end = ACTS[name][beat["act"]]
    u = t / (beat["end"] - beat["start"])
    clock = start + (end - start) * u
    mouth = 0.0
    for cue in voices:
        if cue["voice"].startswith(name.lower() + "_"):
            wave = speak(cue["voice"])
            i = round((beat["start"] + t - cue["t"]) * SR)
            if 0 <= i < len(wave):
                mouth = min(1, 4.4 * np.std(wave[max(0, i - 960) : i + 960]))
    surf = sk.Surface(1080, 1920)
    canvas = surf.getCanvas()
    canvas.scale(3, 3)
    d = Pen(canvas)
    canvas.drawImageRect(
        background(),
        sk.Rect.MakeXYWH(-8, -8, 376, 656),
        sk.SamplingOptions(sk.FilterMode.kLinear),
    )
    if beat.get("bg") == "night":
        d.r(0, 0, 360, 640, 0, "91192141")
    canvas.translate(0, 134)
    bob = math.sin(u * math.pi)
    if name == "Frankie":
        hoodie(d, 180, 312, 0)
        frankie(d, clock, 180, 186 - 13 * bob, 6 - 10 * ease(u), mouth, 0.3 * bob)
    else:
        d.e(182, 352, 114, 116, gold, 4)
        leo(d, 180, 202 + 10 * bob, clock, mouth)
        if beat["act"] == "facepalm":
            rub = pulse(u, 0.09, 0.48, 1, 2)
            x = 358 - 173 * rub
            y = 351 - 144 * rub
            arm(d, 266, 321, x, y, 46, True)
            paw(d, x, y, 133 + 31 * rub, 0, True)
    d.r(-12, 361, 394, 165, 1, (0, 361, 0, 508, "e9a462", "9c4d39"), 4)
    d.r(-10, 406, 390, 100, 1, "633535", 4)
    for j in range(4):
        d.l((j * 57, 373 + j * 8, j * 57 + 109, 375 + j * 8), 1.3, "62a26245")
    return Image.fromarray(
        surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    ).convert("RGB")
