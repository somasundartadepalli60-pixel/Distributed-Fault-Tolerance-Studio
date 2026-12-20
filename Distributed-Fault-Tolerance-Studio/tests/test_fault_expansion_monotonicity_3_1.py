import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_monotonicity_3_1(self):
        cfg = {'nodes': 3, 'ticks': 100, 'failure': 0.2, 'recovery': 0.4, 'partition': 0.15, 'seed': 1}
        values = [simulate(**dict(cfg, quorum=q))['availability'] for q in range(1, 4)]
        self.assertEqual(values, sorted(values, reverse=True))

