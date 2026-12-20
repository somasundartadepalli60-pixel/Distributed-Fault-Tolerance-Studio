import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_1(self):
        r = simulate(**{'nodes': 1, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 1, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 1)
        self.assertEqual(r['quorum'], 1)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 1)
            self.assertEqual(row['reachable'], list(range(1, 2)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

