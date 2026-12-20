import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_6(self):
        r = simulate(**{'nodes': 6, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 4, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 6)
        self.assertEqual(r['quorum'], 4)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 6)
            self.assertEqual(row['reachable'], list(range(1, 7)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

