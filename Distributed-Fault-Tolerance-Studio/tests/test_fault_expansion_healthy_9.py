import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_healthy_9(self):
        r = simulate(**{'nodes': 9, 'ticks': 20, 'failure': 0, 'recovery': 0, 'quorum': 5, 'partition': 0})
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['nodes'], 9)
        self.assertEqual(r['quorum'], 5)
        self.assertEqual(len(r['history']), 20)
        for row in r['history']:
            self.assertEqual(row['online'], 9)
            self.assertEqual(row['reachable'], list(range(1, 10)))
            self.assertTrue(row['available'])
            self.assertEqual(row['events'], [])

