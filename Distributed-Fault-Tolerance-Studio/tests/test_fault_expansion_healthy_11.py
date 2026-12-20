import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_11(self):
        r = simulate(**{'nodes': 11, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 6, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 11)
        self.assertEqual(r['quorum'], 6)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 11)
            self.assertEqual(row['reachable'], list(range(1, 12)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

