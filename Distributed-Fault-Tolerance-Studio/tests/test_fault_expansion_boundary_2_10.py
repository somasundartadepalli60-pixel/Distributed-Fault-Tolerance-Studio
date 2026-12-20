import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_boundary_2_10(self):
        r = simulate(**{'nodes': 2, 'ticks': 10, 'failure': 0, 'recovery': 0, 'quorum': 2})
        self.assertEqual(r['nodes'], 2)
        self.assertEqual(len(r['history']), 10)
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['history'][-1]['online'], 2)

