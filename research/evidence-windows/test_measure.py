import json
import unittest
from measure import BASE, windows, retained


class Replay(unittest.TestCase):
    rows = json.loads((BASE / 'positions.json').read_text(encoding='utf-8'))

    def test_manifest(self):
        self.assertEqual(len({d['url'] for d in self.rows}), 11)
        self.assertEqual(sum(bool(d['evidence']) for d in self.rows), 6)
        for d in self.rows:
            for a, b in d['evidence']:
                self.assertTrue(0 <= a < b <= d['words'])
                for key in ('remote', 'india'):
                    self.assertTrue(any(a <= i < b for i in d[key]))

    def test_no_labels_used_for_selection(self):
        for d in self.rows:
            for size in (32, 64, 128, 256, 512, 2000):
                info = {k:d[k] for k in ('remote','india','words')}
                for name, (start,end) in windows(info, size):
                    self.assertEqual(end-start,min(size,d['words']))
                    self.assertTrue(0 <= start <= end <= d['words'])

    def test_boundary(self):
        self.assertTrue(retained((0,8), [(0,8)]))
        self.assertFalse(retained((1,8), [(0,8)]))
        self.assertFalse(retained((0,7), [(0,8)]))
        self.assertFalse(retained((0,8), []))
        self.assertTrue(retained((5,8), [(0,1),(5,8)]))

    def test_snapshot(self):
        def score(size, method):
            return sum(retained(dict(windows(d,size))[method], d['evidence'])
                       for d in self.rows)
        self.assertEqual(score(128,'Opening'), 0)
        self.assertEqual(score(64,'First India'), 4)
        self.assertEqual(score(64,'First remote'), 6)
        self.assertEqual(score(64,'Closest pair'), 6)
        self.assertEqual(score(32,'First remote'), 4)
        self.assertEqual(score(32,'Closest pair'), 5)


if __name__ == '__main__':
    unittest.main()
