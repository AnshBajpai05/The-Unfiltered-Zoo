"""The critic gate: caps from facts win over opinions, nothing under the bar passes, and a joke must pass the smile test."""
import json
import tempfile
import unittest
from pathlib import Path

import critic


class CriticTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.auto = Path(tmp.name)
        self.day = self.auto / "days" / "2030-01-01"
        self.day.mkdir(parents=True)
        spec = {"id": "Z1", "caption": "c", "alt": "a", "cast": "Leo", "mood": "Pride",
                "slides": [{"lines": ["short line"], "portrait": "auto", "cast": "Leo"}]}
        (self.day / "post_1.json").write_text(json.dumps(spec))
        (self.day / "art_choices.json").write_text(json.dumps({"posts": {"post_1": {"slides": [
            {"art": "poster:face:n", "layout": "big", "expr": "proud"}], "problems": []}}, "history_before": {}}))

    SMILE = {"guess": "He says he is right", "punchline": "So is a cold", "target": "self-praise",
             "rejected": [f"joke {i}" for i in range(8)], "acting": {},
             "duel": {"against": "Z2", "wins_because": "four words instead of nine, same turn"}}

    def write(self, smile=None, **scores):
        base = dict(humour=9, surprise=9, relatability=9, character=9, visual=9, hook=9, readability=9, freshness=9, share=9)
        base.update(scores)
        reasons = {k: "a concrete, quoted reason" for k in base}
        (self.day / "critique.json").write_text(json.dumps({"post_1": {"mode": "comedy", "scores": base, "reasons": reasons,
                                                                   "smile": self.SMILE if smile is None else smile}}))

    def test_cap_from_poster_art(self):
        self.write()  # claims visual 9, but the art is the plain poster
        self.assertFalse(critic.check("2030-01-01", self.auto, quiet=True))
        self.write(visual=6)
        self.assertTrue(critic.check("2030-01-01", self.auto, quiet=True))

    def test_under_eight_fails(self):
        self.write(humour=6, surprise=6, relatability=7, visual=6)
        self.assertFalse(critic.check("2030-01-01", self.auto, quiet=True))

    def test_missing_caption_blocks(self):
        spec = json.loads((self.day / "post_1.json").read_text())
        spec["caption"] = ""
        (self.day / "post_1.json").write_text(json.dumps(spec))
        self.write(visual=6)
        self.assertFalse(critic.check("2030-01-01", self.auto, quiet=True))

    def test_two_crops_of_the_poster_are_one_drawing(self):
        spec = json.loads((self.day / "post_1.json").read_text())
        spec["slides"].append({"lines": ["another line"], "portrait": "wide", "cast": "Leo"})  # fixed crop: no art choice
        (self.day / "post_1.json").write_text(json.dumps(spec))
        choices = json.loads((self.day / "art_choices.json").read_text())
        choices["posts"]["post_1"]["slides"].append(None)
        (self.day / "art_choices.json").write_text(json.dumps(choices))
        self.write(visual=6)
        self.assertFalse(critic.check("2030-01-01", self.auto, quiet=True))

    def test_comedy_needs_the_smile_test(self):
        self.write(visual=6, smile={})
        self.assertFalse(critic.check("2030-01-01", self.auto, quiet=True))

    def test_a_guessable_punchline_fails(self):
        self.write(visual=6, smile=dict(self.SMILE, guess="So is a cold!"))
        self.assertFalse(critic.check("2030-01-01", self.auto, quiet=True))

    def test_a_long_punchline_caps_surprise(self):
        spec = json.loads((self.day / "post_1.json").read_text())
        spec["slides"][0]["lines"] = ["one two three four five six seven eight"]
        (self.day / "post_1.json").write_text(json.dumps(spec))
        self.assertEqual(critic.facts("2030-01-01", self.auto)["post_1"]["caps"]["surprise"], 7)

    def test_a_story_across_slides_blocks(self):
        spec = json.loads((self.day / "post_1.json").read_text())
        spec["slides"] *= 2
        (self.day / "post_1.json").write_text(json.dumps(spec))
        self.assertTrue(any("one picture" in b for b in critic.facts("2030-01-01", self.auto)["post_1"]["blockers"]))

    def test_a_barely_changed_remix_is_the_old_drawing(self):
        book = {"Leo/smug_F_9.png": {"base": "smug_F.png", "changed": .05}, "Leo/smug_F_8.png": {"base": "smug_F.png", "changed": .4}}
        real, critic.load = critic.load, lambda p, default=None: book
        self.addCleanup(setattr, critic, "load", real)
        self.assertEqual(critic.drawing("Leo", "pose:smug_F_9.png:n"), "pose:smug_F.png")
        self.assertEqual(critic.drawing("Leo", "pose:smug_F_8.png:m"), "pose:smug_F_8.png")

    def test_a_notice_must_speak_to_the_friend(self):
        spec = {"id": "N1", "caption": "c", "alt": "a", "cast": "Leo", "mood": "Dry", "format": "notice",
                "slides": [{"type": "notice", "cast": "Leo", "pose": "smug", "lines": ["I am very pleased.", "Keep this safe."]}]}
        (self.day / "post_1.json").write_text(json.dumps(spec))
        facts = critic.facts("2030-01-01", self.auto)["post_1"]
        self.assertEqual(facts["mode"], "notice")
        self.assertTrue(any("friend who receives it" in b for b in facts["blockers"]))
        spec["slides"][0]["lines"][0] = "I am pleased with you."
        (self.day / "post_1.json").write_text(json.dumps(spec))
        self.assertFalse(any("friend who receives it" in b for b in critic.facts("2030-01-01", self.auto)["post_1"]["blockers"]))

    def test_a_question_asks_one_thing_without_begging(self):
        spec = {"id": "Q1", "caption": "c", "alt": "a", "cast": "Coco", "mood": "Kindness", "format": "question",
                "slides": [{"type": "notice", "cast": "Coco", "pose": "delighted", "send": "Send it to them.", "lines": ["Who always checks", "that you've eaten?"]}]}
        blocks = lambda: (self.day / "post_1.json").write_text(json.dumps(spec)) and critic.facts("2030-01-01", self.auto)["post_1"]["blockers"]
        self.assertEqual(blocks(), [])
        spec["caption"] = "Tag them!"
        self.assertTrue(any("tag someone" in b for b in blocks()))
        spec["caption"], spec["slides"][0]["lines"] = "c", ["Who is it?", "Do you know?"]
        self.assertTrue(any("one question" in b for b in blocks()))
        self.assertEqual(critic.name_test({"name": {}})[0][:9], "name test")

    def test_share_posts_need_a_send_bar_and_logos_move(self):
        spec = {"id": "Q1", "caption": "c", "alt": "a", "cast": "Coco", "mood": "Kindness", "format": "question",
                "slides": [{"type": "notice", "cast": "Coco", "pose": "delighted", "lines": ["Who always checks on you?"]}]}
        for n in (1, 2):
            (self.day / f"post_{n}.json").write_text(json.dumps(spec))
        facts = critic.facts("2030-01-01", self.auto)
        self.assertTrue(any("send bar" in b for b in facts["post_1"]["blockers"]))
        self.assertTrue(any("logo is in the same place" in b for b in facts["post_2"]["blockers"]))


if __name__ == "__main__":
    unittest.main()
