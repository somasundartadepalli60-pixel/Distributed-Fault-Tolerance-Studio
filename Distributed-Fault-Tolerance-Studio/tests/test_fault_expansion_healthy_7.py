import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_7(self):
        r = simulate(**{'nodes': 7, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 4, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 7)
        self.assertEqual(r['quorum'], 4)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 7)
            self.assertEqual(row['reachable'], list(range(1, 8)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

