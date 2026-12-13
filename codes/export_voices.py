"""Rebuild the wordless cast library. No external voice API or recordings."""

import json
import subprocess as sp
from pathlib import Path

import numpy as np
from studio.voices import LINES, speak
from zoo_music import SR
from zoo_render import ffmpeg_bin


def export(root):
    ff = ffmpeg_bin()
    folder = root / "voices"
    folder.mkdir(exist_ok=True)
    catalog = root / "catalog.json"
    bank = [
        item
        for item in json.loads(catalog.read_text(encoding="utf-8"))
        if not item["file"].startswith("voices/")
    ]
    for name in LINES:
        path = folder / (name + ".mp3")
        x = speak(name)
        sp.run(
            [
                ff,
                "-v",
                "error",
                "-y",
                "-f",
                "f32le",
                "-ar",
                str(SR),
                "-ac",
                "1",
                "-i",
                "-",
                "-b:a",
                "192k",
                str(path),
            ],
            input=x.astype("<f4").tobytes(),
            check=True,
        )
        data = sp.check_output([ff, "-v", "error", "-i", str(path), "-f", "f32le", "-"])
        if (
            abs(len(data) // 4 - len(x)) > 1024
            or not np.std(np.frombuffer(data, "<f4")) > 0.01
        ):
            raise ValueError("broken voice file: " + name)
        bank.append(
            {
                "id": name,
                "file": "voices/" + path.name,
                "seconds": round(len(x) / SR, 3),
                "source": "Zoo original • studio/voices.py",
            }
        )
    bank.sort(key=lambda item: item["file"])
    catalog.write_text(json.dumps(bank, indent=2) + "\n", encoding="utf8")
    index = root / "index.html"
    page = index.read_text(encoding="utf8")
    head = page.split("const sounds=", 1)[0]
    tail = page.split("],player=new Audio()", 1)[1]
    index.write_text(
        head + "const sounds=" + json.dumps(bank) + ",player=new Audio()" + tail,
        encoding="utf8",
    )


if __name__ == "__main__":
    export(Path(__file__).resolve().parents[1] / "sound_store")
