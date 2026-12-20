import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_boundary_1_100(self):
        r = simulate(**{'nodes': 1, 'ticks': 100, 'failure': 0, 'recovery': 0, 'quorum': 1})
        self.assertEqual(r['nodes'], 1)
        self.assertEqual(len(r['history']), 100)
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['history'][-1]['online'], 1)

