import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_single_node_10(self):
        r = simulate(**{'nodes': 1, 'ticks': 100, 'failure': 0.3, 'recovery': 0.5, 'partition': 0.2, 'quorum': 1, 'seed': 10})
        for row in r['history']:
            self.assertIn(row['online'], [0, 1])
            self.assertIn(row['reachable'], [[], [1]])
            self.assertEqual(row['available'], bool(row['reachable']))
            self.assertLessEqual(len(row['events']), 1)

