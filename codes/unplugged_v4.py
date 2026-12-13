"""Offline build. No calls to the daily publisher. Run python codes/unplugged_v4.py."""

import argparse
import json
import subprocess as sp
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from studio.score import ROOT, mix, mouth, stems
from studio.timing import FPS, KEYS, TOTAL, VOICES
from studio.voices import speak
from zoo_music import SR
from zoo_render import ffmpeg_bin

FF = ffmpeg_bin()
DEST = ROOT / "pilots" / "v4"


def encode(path, master):
    from studio.office import Office

    scene = Office()
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "mix.wav"
        wavfile.write(wav, SR, np.int16(32767 * master))
        cmd = [
            FF,
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            "1080x1920",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            str(wav),
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-threads",
            "3",
            "-af",
            "loudnorm=I=-16:TP=-2.5:LRA=11,aresample=48000,alimiter=limit=0.70:level=false:latency=1",
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-movflags",
            "+faststart",
            str(path),
        ]
        with sp.Popen(cmd, stdin=sp.PIPE) as p:
            for i in range(TOTAL * FPS):
                t = i / FPS
                p.stdin.write(
                    scene.draw(t, mouth(t, "frankie"), mouth(t, "leo")).tobytes()
                )
            p.stdin.close()
            if p.wait():
                raise RuntimeError("Video encoder failed")


def check(path, buses):
    from studio.review import audit

    report = audit(
        path,
        TOTAL,
        FPS,
        FF,
        reference=mix(buses),
        windows=[(n, a, a + len(speak(n)) / SR) for a, n, *_ in VOICES]
        + [("typing.burst", 1.87, 3.88), ("typing.return", 7.91, 9.98)],
    )
    from studio.review import check_performance

    report.update(check_performance(path, FF, buses, KEYS, VOICES))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Read the existing encoded file without replacing it",
    )
    args = parser.parse_args()
    DEST.mkdir(exist_ok=True, parents=True)
    path = DEST / "unplugged_v4.mp4"
    buses = stems(FF)
    if args.verify:
        print(json.dumps(check(path, buses), indent=2))
        return
    with tempfile.TemporaryDirectory(dir=DEST) as td:
        tmp = Path(td)
        encode(tmp / path.name, mix(buses))
        report = check(tmp / path.name, buses)
        from studio.review import contact_sheet

        contact_sheet(
            tmp / path.name,
            FF,
            tmp / "frames.jpg",
            [0.25, 1.26, 1.94, 2.72, 3.21, 3.86, 4.42, 5.16, 6.12, 6.81, 7.52, 8.85],
            FPS,
        )
        (tmp / "review.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        for f in tmp.iterdir():
            f.replace(DEST / f.name)
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
