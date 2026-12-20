import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_monotonicity_5_2(self):
        cfg = {'nodes': 5, 'ticks': 100, 'failure': 0.2, 'recovery': 0.4, 'partition': 0.15, 'seed': 2}
        values = [simulate(**dict(cfg, quorum=q))['availability'] for q in range(1, 6)]
        self.assertEqual(values, sorted(values, reverse=True))

