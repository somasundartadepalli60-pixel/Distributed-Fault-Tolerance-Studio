import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_5(self):
        r = simulate(**{'nodes': 5, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 3, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 5)
        self.assertEqual(r['quorum'], 3)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 5)
            self.assertEqual(row['reachable'], list(range(1, 6)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

