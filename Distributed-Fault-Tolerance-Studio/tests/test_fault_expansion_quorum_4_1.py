import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_quorum_4_1(self):
        r = simulate(**{'nodes': 4, 'ticks': 100, 'failure': 0.15, 'recovery': 0.4, 'partition': 0.2, 'quorum': 1, 'seed': 42})
        self.assertEqual(r['quorum'], 1)
        for row in r['history']:
            self.assertEqual(row['available'], len(row['reachable']) >= 1)
        expected = sum(row['available'] for row in r['history']) / 100
        self.assertEqual(r['availability'], expected)

