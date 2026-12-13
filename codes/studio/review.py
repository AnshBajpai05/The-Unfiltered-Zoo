"""Offline media QA. Check the encoded bytes, not just the script that made them."""

import hashlib
import re
import subprocess

import numpy as np
from scipy.signal import correlate
from zoo_music import SR


class QualityError(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise QualityError(message)


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
        return h.hexdigest()


def run(ff, path, args):
    p = subprocess.run(
        [
            ff,
            "-nostdin",
            "-hide_banner",
            "-nostats",
            "-xerror",
            "-v",
            "info",
            "-i",
            str(path),
            *args,
        ],
        capture_output=True,
        check=False,
    )
    log = p.stderr.decode("utf8", "replace")
    need(p.returncode == 0, "media decode failed: " + log[-500:])
    return p.stdout, log


def audio(path, ff):
    data, log = run(
        ff, path, ["-map", "0:a:0", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    )
    need("Audio: aac" in log, "expected AAC")
    return np.frombuffer(data, "<f4").reshape((-1, 2))


def compare(decoded, expected, windows):
    """Within 10 ms, check cosine similarity over every declared action.
    Short quiet intervals between actions are intentional. Background noise alone cannot pass.
    """
    x = decoded.mean(axis=1).astype(float)
    y = expected.mean(axis=1).astype(float)
    results = {}
    for name, start, end in windows:
        lo, hi = round(SR * start), round(SR * end)
        need(0 <= lo < hi <= len(y), "invalid window " + name)
        target = y[lo:hi]
        chunk = x[max(0, lo - 441) : hi + 441]
        need(len(chunk) >= len(target), "short audio at " + name)
        energy = np.linalg.norm(target)
        need(energy > 0.0001, "empty authored cue " + name)
        cc = correlate(chunk, target, mode="valid")
        i = int(np.argmax(cc))
        candidate = chunk[i : i + len(target)]
        score = float(cc[i] / max(1e-12, energy * np.linalg.norm(candidate)))
        need(score > 0.70, f"{name} at {start:.2f}s failed audio match ({score:.2f})")
        results[name] = round(score, 3)
    return results


def audit(path, total, fps, ff, reference=None, windows=(), allow_silent=False):
    raw, log = run(
        ff,
        path,
        [
            "-map",
            "0:v:0",
            "-vf",
            "scale=72:128:flags=area,format=gray",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-",
        ],
    )
    info = next((v for v in log.splitlines() if "Video:" in v), "")
    need(
        "Video: h264" in info
        and "1080x1920" in info
        and "yuv420p" in info
        and f" {fps} fps" in info,
        "wrong video format " + info,
    )
    frames = np.frombuffer(raw, np.uint8).reshape(-1, 72 * 128)
    count = len(frames)
    need(count == round(total * fps), f"frame count {count} vs {round(total * fps)}")
    need(np.min(np.std(frames, axis=1)) > 2, "blank frame")
    changes = np.mean(np.abs(np.diff(frames.astype("f"), axis=0)), axis=1)
    hold = int(np.diff(np.r_[-1, np.flatnonzero(changes > 0.09), count - 1]).max())
    need(hold <= 4 * fps, "over four seconds without visual movement")
    y = audio(path, ff)
    need(abs(len(y) / SR - total) < 0.075, "A/V duration mismatch")
    need(np.isfinite(y).all(), "nonfinite audio")
    report = {
        "file": path.name,
        "sha256": digest(path),
        "frames": count,
        "fps": fps,
        "audio_seconds": round(len(y) / SR, 3),
        "longest_hold_seconds": round(hold / fps, 3),
    }
    if allow_silent and not y.any():
        need(not windows, "silent file with expected cues")
        return dict(report, silent=True)
    need(y.any(), "empty mix")
    _, stats = run(
        ff,
        path,
        [
            "-map",
            "0:a:0",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
    )
    summary = stats.split("Summary:")[-1]

    def val(label):
        match = re.search(label + r":\s+(-?[0-9.]+)", summary)
        need(match, "no loudness reading for " + label)
        return float(match.group(1))

    db = val("I")
    peak = val("Peak")
    need(-20 <= db <= -13 and peak <= -1, f"out of mix range {db} LUFS, {peak} dBTP")
    report.update(lufs=db, true_peak_dbtp=peak)
    if reference is not None:
        report["encoded_matches"] = compare(y, reference, windows)
    return report


def check_performance(path, ff, buses, keys, voices):
    """An independent test for the V3 bug. Look for each transient through other tracks.
    The stems provide expected shapes, the decoded AAC must contain the actual hits.
    """
    from .voices import speak

    y = audio(path, ff).mean(axis=1)

    def presence(stem, at, dur):
        i = int(at * SR)
        n = int(dur * SR)
        target = stem[i : i + n].mean(axis=1)
        sample = y[i : i + n]
        energy = np.dot(target, target)
        need(energy > 1e-7, "empty stem at " + str(at))
        return float(np.dot(sample, target) / energy)

    levels = [presence(buses["keys"], k, 0.039) for k in keys]
    for k, level in zip(keys, levels):
        need(level > 0.25, f"keystroke missing at {k:.3f}s, projection {level:.2f}")
    for start, name, *_ in voices:
        need(
            presence(buses["voice"], start, len(speak(name)) / SR) > 0.25,
            "missing mumble " + name,
        )
    need(
        presence(buses["music"], 0.04, 0.74) > 0.25
        and presence(buses["music"], 8.9, 0.9) > 0.25,
        "score missing",
    )
    quiet = slice(int(4.88 * SR), int(5.03 * SR))
    need(0.00008 < np.std(y[quiet]) < 0.04, "room tone lost or musical pause obscured")
    return {
        "key_hits": len(levels),
        "voice_cues": len(voices),
        "music_return": True,
        "room_in_pause": True,
    }


def contact_sheet(path, ff, dest, times, fps):
    expr = "+".join("eq(n\\," + str(round(t * fps)) + ")" for t in times)
    run(
        ff,
        path,
        [
            "-y",
            "-vf",
            f"select={expr},scale=270:480,tile=4x{(len(times) + 3) // 4}",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(dest),
        ],
    )
    need(dest.exists(), "missing contact sheet")
