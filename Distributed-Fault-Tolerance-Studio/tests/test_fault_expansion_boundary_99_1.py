import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_boundary_99_1(self):
        r = simulate(**{'nodes': 99, 'ticks': 1, 'failure': 0, 'recovery': 0, 'quorum': 99})
        self.assertEqual(r['nodes'], 99)
        self.assertEqual(len(r['history']), 1)
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['history'][-1]['online'], 99)

