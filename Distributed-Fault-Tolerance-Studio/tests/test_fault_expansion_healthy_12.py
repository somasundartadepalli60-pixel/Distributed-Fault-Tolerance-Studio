import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_12(self):
        r = simulate(**{'nodes': 12, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 7, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 12)
        self.assertEqual(r['quorum'], 7)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 12)
            self.assertEqual(row['reachable'], list(range(1, 13)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

