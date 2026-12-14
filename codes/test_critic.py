"""The critic gate: caps from facts win over opinions, and nothing under 8.0 passes."""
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

    def write(self, **scores):
        base = dict(humour=9, surprise=9, relatability=9, character=9, visual=9, hook=9, readability=9, freshness=9, share=9)
        base.update(scores)
        reasons = {k: "a concrete, quoted reason" for k in base}
        (self.day / "critique.json").write_text(json.dumps({"post_1": {"mode": "comedy", "scores": base, "reasons": reasons}}))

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


if __name__ == "__main__":
    unittest.main()
