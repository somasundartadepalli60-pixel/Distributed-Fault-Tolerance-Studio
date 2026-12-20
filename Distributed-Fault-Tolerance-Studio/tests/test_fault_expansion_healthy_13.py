import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_13(self):
        r = simulate(**{'nodes': 13, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 7, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 13)
        self.assertEqual(r['quorum'], 7)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 13)
            self.assertEqual(row['reachable'], list(range(1, 14)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

