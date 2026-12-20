import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_timeline_10(self):
        r = simulate(**{'nodes': 8, 'ticks': 150, 'failure': 0.2, 'recovery': 0.4, 'partition': 0.2, 'quorum': 5, 'seed': 10})
        self.assertEqual([x['tick'] for x in r['history']], list(range(1, 151)))
        for row in r['history']:
            self.assertIsInstance(row['available'], bool)
            self.assertIsInstance(row['events'], list)
            self.assertEqual(row['reachable'], sorted(row['reachable']))
            ids = [e['node'] for e in row['events']]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertTrue(all(1 <= i <= 8 for i in ids))

