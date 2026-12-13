"""Unplugged V5 · 26 seconds, two opening hooks to compare. Offline build; no publishing.

    python codes/unplugged_v5.py              build both cuts in parallel (screen hook and POV hook)
    python codes/unplugged_v5.py --hook pov   build one cut
    python codes/unplugged_v5.py --verify     re-check the existing files without re-rendering
    python codes/unplugged_v5.py --stills     write a quick contact sheet of key moments (no encode)
"""

import argparse
import json
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from studio.score import ROOT
from studio.v5.score import mix, mouth, stems
from studio.v5.timing import ALL_KEYS, FPS, TOTAL, VOICES
from studio.voices import speak
from zoo_music import SR
from zoo_render import ffmpeg_bin

FF = ffmpeg_bin()
DEST = ROOT / "pilots" / "v5"
HOOKS = ("screen", "pov")
SHEET = [0.3, 1.2, 1.9, 3.2, 4.4, 6.8, 8.9, 10.2, 10.9, 11.6, 13.2, 13.8,
         14.6, 15.4, 16.4, 17.2, 18.8, 20.6, 21.4, 22.9, 23.8, 24.6, 25.4, 25.95]


def encode(path, master, hook):
    from studio.v5.office import Office

    scene = Office(hook)
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "mix.wav"
        wavfile.write(wav, SR, np.int16(32767 * master))
        cmd = [
            FF, "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
            "-i", str(wav),
            "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-threads", "3",
            "-af", "loudnorm=I=-16:TP=-2.5:LRA=11,aresample=48000,alimiter=limit=0.70:level=false:latency=1",
            "-ar", "48000", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", str(path),
        ]
        with sp.Popen(cmd, stdin=sp.PIPE) as p:
            for i in range(TOTAL * FPS):
                t = i / FPS
                p.stdin.write(scene.draw(t, mouth(t, "frankie"), mouth(t, "leo")).tobytes())
            p.stdin.close()
            if p.wait():
                raise RuntimeError("Video encoder failed")


def check(path, buses):
    from studio.review import audit, check_performance

    windows = [(n, a, a + len(speak(n)) / SR) for a, n, *_ in VOICES] + [
        ("typing.burst", 1.87, 3.88),
        ("typing.return", 7.91, 9.98),
        ("typing.duet", 11.0, 12.45),
        ("typing.battle", 12.6, 14.9),
        ("ding", 20.4, 21.0),
    ]
    report = audit(path, TOTAL, FPS, FF, reference=mix(buses), windows=windows)
    report.update(check_performance(path, FF, buses, ALL_KEYS, VOICES))
    return report


def build(hook):
    from studio.review import contact_sheet

    DEST.mkdir(exist_ok=True, parents=True)
    path = DEST / f"unplugged_v5_{hook}.mp4"
    buses = stems(FF)
    with tempfile.TemporaryDirectory(dir=DEST) as td:
        tmp = Path(td)
        encode(tmp / path.name, mix(buses), hook)
        report = check(tmp / path.name, buses)
        contact_sheet(tmp / path.name, FF, tmp / f"frames_{hook}.jpg", SHEET, FPS)
        (tmp / f"review_{hook}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        for f in tmp.iterdir():
            f.replace(DEST / f.name)
    print(json.dumps(report, indent=2))


def stills(out):
    from PIL import Image
    from studio.v5.office import Office

    for hook in HOOKS:
        scene = Office(hook)
        sheet = Image.new("RGB", (216 * 6, 384 * 4), "white")
        for i, t in enumerate(SHEET):
            im = Image.fromarray(scene.draw(t, mouth(t, "frankie"), mouth(t, "leo"))[:, :, :3])
            sheet.paste(im.resize((216, 384)), ((i % 6) * 216, (i // 6) * 384))
        sheet.save(Path(out) / f"v5_stills_{hook}.png")
        print("wrote", Path(out) / f"v5_stills_{hook}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--hook", choices=HOOKS + ("both",), default="both")
    parser.add_argument("--verify", action="store_true", help="re-check existing files without rendering")
    parser.add_argument("--stills", metavar="FOLDER", help="write contact sheets of key moments to FOLDER")
    args = parser.parse_args()
    hooks = HOOKS if args.hook == "both" else (args.hook,)
    if args.stills:
        return stills(args.stills)
    if args.verify:
        buses = stems(FF)
        for hook in hooks:
            print(json.dumps(check(DEST / f"unplugged_v5_{hook}.mp4", buses), indent=2))
        return
    if len(hooks) == 1:
        return build(hooks[0])
    procs = [sp.Popen([sys.executable, __file__, "--hook", h]) for h in hooks]
    if any(p.wait() for p in procs):
        raise SystemExit("a cut failed its checks; see the output above")


if __name__ == "__main__":
    main()
