import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_2(self):
        r = simulate(**{'nodes': 2, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 2, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 2)
        self.assertEqual(r['quorum'], 2)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 2)
            self.assertEqual(row['reachable'], list(range(1, 3)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

