"""Offline regression checks. Run python codes/test_delivery.py."""
import datetime as dt
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import daily
import ig_publish as ig


class DeliveryTest(unittest.TestCase):
    date = '2026-12-14'

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        folder = root / 'days' / self.date
        # A frozen copy of the original 14 Dec day (2 Reels, 2 posts), so live schedule changes can't break the tests.
        shutil.copytree(Path(__file__).parent / 'fixtures' / 'days' / self.date, folder, ignore=shutil.ignore_patterns('out'))
        self.root = root
        self.plan = folder / 'publish_plan.json'
        for mod in (ig, daily):
            p = patch.object(mod, 'AUTO', root)
            p.start()
            self.addCleanup(p.stop)
        data = ig.load(self.plan)
        for item in data['items']:
            item.pop('published', None)
        ig.save(self.plan, data)

    def test_caps_and_holds(self):
        before = self.plan.read_bytes()
        with patch.object(ig, 'now_ist', return_value=dt.datetime(2026,12,14,23)), patch.object(ig,'reachable',return_value=True), patch.object(ig,'publish',return_value={}) as send:
            ig.due(True)
            self.assertEqual(send.call_count,2)
            send.reset_mock()
            (self.root/'feedback.md').write_text('HOLD: Z076, Z122')
            ig.due(True)
            self.assertEqual([c.args[0]['slot'] for c in send.call_args_list],['reel_1','post_1'])
            (self.root/'feedback.md').write_text('AUTO-POST: OFF')
            ig.due(True)
            self.assertEqual(send.call_count,2)
        self.assertEqual(before, self.plan.read_bytes())

    def test_retry(self):
        with patch.object(ig,'reachable',side_effect=[False]+[True]*6), patch.object(ig.time,'sleep') as sleep:
            self.assertEqual(ig.verify(self.date),0)
            sleep.assert_called_once_with(5)

    def test_permalink_failure(self):
        with patch.object(ig,'call', side_effect=[{'id':'container'}, {'id':'new'},ig.IGError('delayed')]), patch.object(ig,'wait_ready'):
            self.assertEqual(ig.publish(ig.load(self.plan)['items'][0])['media_id'],'new')

    def test_redelivery(self):
        data = ig.load(self.plan)
        data['items'][0]['published']={'media_id':'old'}
        ig.save(self.plan,data)
        with patch.object(daily,'media_push') as push, self.assertRaises(SystemExit):
            daily.deliver(self.date)
        push.assert_not_called()

if __name__=='__main__':
    unittest.main()
