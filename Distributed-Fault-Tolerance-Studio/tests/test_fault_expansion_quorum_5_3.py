import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_quorum_5_3(self):
        r = simulate(**{'nodes': 5, 'ticks': 100, 'failure': 0.15, 'recovery': 0.4, 'partition': 0.2, 'quorum': 3, 'seed': 42})
        self.assertEqual(r['quorum'], 3)
        for row in r['history']:
            self.assertEqual(row['available'], len(row['reachable']) >= 3)
        expected = sum(row['available'] for row in r['history']) / 100
        self.assertEqual(r['availability'], expected)

