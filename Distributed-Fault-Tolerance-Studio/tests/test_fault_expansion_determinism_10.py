import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_determinism_10(self):
        cfg = {'nodes': 7, 'ticks': 100, 'failure': 0.25, 'recovery': 0.4, 'partition': 0.15, 'quorum': 4, 'seed': 10}
        first = simulate(**cfg)
        second = simulate(**cfg)
        self.assertEqual(first, second)
        self.assertEqual(len(first['history']), 100)

