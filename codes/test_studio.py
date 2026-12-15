"""Offline invariants for scripts, rendered media, voice assets and safe delivery."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import daily
import numpy as np
import zoo_music
import zoo_render
from PIL import Image
from studio.delivery import DIRECTION, creative, ready, seal
from studio.review import QualityError, check_performance, compare
from studio.score import ROOT, mix, stems
from studio.timing import KEYS, VOICES, press
from studio.voices import LINES, speak


class AudioTests(TestCase):
    def test_animal_voices(self):
        bank = json.loads(
            (ROOT / "sound_store/catalog.json").read_text(encoding="utf8")
        )
        self.assertEqual(len(bank), len({c["id"] for c in bank}))
        for cue in bank:
            self.assertTrue((ROOT / "sound_store" / cue["file"]).is_file())
        for name in LINES:
            self.assertIn(name, {c["id"] for c in bank})
            a = speak(name)
            self.assertTrue(np.isfinite(a).all())
            self.assertLess(np.max(abs(a)), 0.8)
            self.assertGreater(np.std(a), 0.05)

    def test_legacy_foley_and_voices_survive_music_break(self):
        args = {
            "music": "none",
            "room_tone": False,
            "music_breaks": [[0, 3]],
            "voices": [{"voice": "leo_sigh", "t": 0.4}],
            "sfx": [{"sfx": "keys", "t": 2}],
        }
        audio = zoo_music.mix(args, 3)
        for lo, hi in [(0.4, 1.4), (2, 2.8)]:
            self.assertGreater(np.std(audio[int(lo * 44100) : int(hi * 44100)]), 0.005)

    def test_bad_cues(self):
        for spec in [
            {"voices": [{"t": 0, "voice": "missing"}]},
            {"voices": [{"t": 0.8, "voice": "leo_sigh"}]},
            {"sfx": [{"t": -0.3, "sfx": "keys"}]},
            {"sfx": [{"sfx": "oops", "t": 0}]},
            {"music_breaks": [[0.6, 0.4]]},
            {"sfx": [{"sfx": "tick", "t": 1}]},
        ]:
            with self.assertRaises(ValueError):
                zoo_music.mix(spec, 1)

    def test_deleted_return_even_with_music(self):
        buses = stems(zoo_render.ffmpeg_bin())
        damaged = {k: v.copy() for k, v in buses.items()}
        damaged["keys"][7 * 44100 :] = 0
        partial = mix(damaged)
        self.assertGreater(np.std(partial[8 * 44100 :]), 0.01)
        with (
            patch("studio.review.audio", return_value=partial),
            self.assertRaisesRegex(QualityError, "keystroke missing"),
        ):
            check_performance(None, None, buses, KEYS, VOICES)
        # The frame nearest each sound must land on the same paw.
        for i, at in enumerate(KEYS):
            self.assertGreater(press(round(at * 30) / 30, 1 if i % 2 else -1), 0.89)

    def test_corrupt_aac_window(self):
        ref = np.random.default_rng(67).normal(size=(44100, 2))
        silent = ref.copy()
        silent[22050:] = 0
        with self.assertRaises(QualityError):
            compare(silent, ref, [("return", 0.7, 0.9)])


class DeliveryChecks(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.date = "2030-01-15"
        self.auto = Path(tmp.name)
        self.folder = self.auto / "days" / self.date
        self.out = self.folder / "out"
        self.out.mkdir(parents=True)
        self.p = self.folder / "post_1.json"
        daily.save(
            self.p,
            {"id": "P1", "caption": "weekend", "alt": "Coco naps", "slides": [{}]},
        )
        self.image = self.out / f"{self.date}_post_1_P1_01.jpg"
        Image.new("RGB", (1080, 1350), "red").save(self.image)

    def test_gate(self):
        with self.assertRaises(SystemExit):
            ready(self.folder, [self.p])
        seal(self.folder, [self.p])
        (self.out / "unused.mp4").write_bytes(b"leftover")
        self.assertEqual(ready(self.folder, [self.p]), [self.image])
        self.p.write_text(self.p.read_text() + " ")
        with self.assertRaises(SystemExit):
            ready(self.folder, [self.p])
        seal(self.folder, [self.p])
        self.image.write_bytes(b"changed")
        with self.assertRaises(SystemExit):
            ready(self.folder, [self.p])

    def test_warning_invalidates_previous_run(self):
        seal(self.folder, [self.p])
        with (
            patch.object(daily, "AUTO", self.auto),
            patch.object(
                zoo_render,
                "render_post",
                return_value=([self.image], ["text overflow"]),
            ),
        ):
            self.assertFalse(daily.render(self.date))
            with patch("subprocess.run") as git:
                for action in (daily.media_branch, daily.media_push):
                    with self.assertRaises(SystemExit):
                        action(self.date)
                git.assert_not_called()

    def test_editorial(self):
        draft = {
            "send_to": "office friend",
            "beats": [{"start": 0, "end": 1}, {"start": 1, "end": 2}],
        }
        with self.assertRaises(QualityError):
            creative(draft)
        draft["direction"] = {k: "tested " + k for k in DIRECTION}
        with self.assertRaises(QualityError):
            creative(draft)
        draft["direction"]["graphic_reason"] = (
            "A simulated group chat where bubbles disappear"
        )
        creative(draft)
        draft["beats"][1].update(end=6, motion="still")
        with self.assertRaises(QualityError):
            creative(draft)


class ReactionTests(TestCase):
    def test_motion_and_rejection(self):
        from studio.reactions import ACTS, expression_frame, validate

        for name, acts in ACTS.items():
            for action in acts:
                beat = {"cast": name, "act": action, "start": 0, "end": 1.3}
                validate(beat)
                start = expression_frame(beat, 0.05, [])
                end = expression_frame(beat, 1.1, [])
                self.assertEqual(end.size, (1080, 1920))
                self.assertNotEqual(start.tobytes(), end.tobytes())
        with self.assertRaises(ValueError):
            validate({"cast": "Ginger", "act": "facepalm", "start": 0, "end": 2})

    def test_example_spec(self):
        path = ROOT / "automation/examples/meeting_reaction.json"
        spec = json.loads(path.read_text(encoding="utf-8"))
        creative(spec)
        zoo_render.validate_reel(spec)

    def test_overwide_word_fails_layout(self):
        with patch.object(zoo_render, "width", return_value=1200):
            self.assertFalse(zoo_render.fit(["wide"], "bold", 880, 180, 40, 40)[-1])


class PictureArtTests(TestCase):
    def test_used_up_poses_fall_back_to_poster(self):
        import post_art
        poses = post_art.library("Rocky")
        self.assertTrue(poses)
        history = {"Rocky": [{"art": f"pose:{Path(p['path']).name}:n", "layout": "side", "expr": p["expr"], "key": "old"}
                             for p in poses]}
        pick = post_art.choose("Rocky", "trust me, it's a plan", "Mischief", "new", history)
        self.assertEqual(pick["kind"], "poster")

    def test_balanced_lines_keep_the_count_and_avoid_a_lone_word(self):
        with patch.object(zoo_render, "width", side_effect=lambda s, face, size: 10 * len(s)):
            greedy = zoo_render.wrap("He told no one", "hand", 88, 100)
            even = zoo_render.balanced("He told no one", "hand", 88, 100)
        self.assertEqual(greedy, ["He told no", "one"])
        self.assertEqual(even, ["He told", "no one"])

    def test_props_fit_and_report_overflow(self):
        slide = {"title": "FRIDAY", "cast": "Ginger", "pose": "deadpan", "lines": ["No."],
                 "quote": {"from": "MANAGER", "text": "Got two minutes?"}}
        _, ok = zoo_render.post_slide({"cast": "Ginger"}, slide, 1, 1, history={})
        self.assertTrue(ok)
        packed = {"cast": "Coco", "pose": "sleepy", "lines": [], "sheet": {"head": "FORM", "rows": [["word " * 30]] * 9}}
        _, ok = zoo_render.post_slide({"cast": "Coco"}, packed, 1, 1, history={})
        self.assertFalse(ok)

    def test_numbered_pose_gets_its_own_file(self):
        import pose_maker
        self.assertEqual(pose_maker.pose_file("Frankie", "panicked_2").name, "panicked_F_2.png")
        self.assertEqual(pose_maker.pose_file("Rocky", "side_eye").name, "side_eye_F.png")

    def test_hashtags_match_the_topic_and_stay_within_the_limit(self):
        work = {"slides": [{"quote": {"from": "MANAGER", "text": "Got two minutes?"}}]}
        exam = {"slides": [{"sheet": {"head": "FINAL EXAM", "rows": []}}]}
        self.assertIn("#OfficeHumor", daily.hashtags_for(work))
        self.assertIn("#ExamMemes", daily.hashtags_for(exam))
        self.assertIn("#RelatableMemes", daily.hashtags_for({"slides": [{"lines": ["The samosa was mine."]}]}))
        for tags in [daily.HASHTAGS] + [t for _, _, t in daily.TOPIC_TAGS]:
            self.assertEqual(len(tags.split()), daily.MAX_HASHTAGS)
