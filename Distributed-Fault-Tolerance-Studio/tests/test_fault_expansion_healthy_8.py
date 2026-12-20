import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_8(self):
        r = simulate(**{'nodes': 8, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 5, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 8)
        self.assertEqual(r['quorum'], 5)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 8)
            self.assertEqual(row['reachable'], list(range(1, 9)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

