"""Run from codes with python test_audio.py after installing requirements-daily.txt."""
import unittest
import numpy as np
import zoo_music as music


class MixTests(unittest.TestCase):
    def test_scores(self):
        for mood in music.MOODS:
            with self.subTest(mood=mood):
                a = music.mix({'id':'example', 'music':mood}, 3)
                self.assertEqual(a.shape,(3*music.SR,2))
                self.assertTrue(np.isfinite(a).all())
                self.assertLess(np.max(np.abs(a)),.84)
                self.assertGreater(np.std(a.mean(axis=1)),.015)
                self.assertGreater(np.std(a[:,0]-a[:,1]),.001)

    def test_stops(self):
        spec = {'music':'playful','room_tone':False,'music_breaks':[[.5,1.6]]}
        a = music.mix(spec,2)
        np.testing.assert_array_equal(a,music.mix(spec,2))
        self.assertLess(np.std(a[32000:61000]),np.std(a[:20000])*.1)
        self.assertFalse(music.mix({'music':'none'},1).any())

    def test_foley(self):
        for name in 'pop tick chime ding whoosh marker click snore thud buzz paper keys chair cloth'.split():
            self.assertGreater(np.std(music.effect(name)),.001)
        x = music.mix({'room_tone':False,'beats':[{'start':.5,'sfx':'keys'}]},1)
        self.assertLess(np.max(np.abs(x[:21000])),1e-8)
        self.assertGreater(np.std(x[23000:]),.002)


if __name__=='__main__':
    unittest.main()
