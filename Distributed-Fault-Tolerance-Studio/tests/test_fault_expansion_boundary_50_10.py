import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_boundary_50_10(self):
        r = simulate(**{'nodes': 50, 'ticks': 10, 'failure': 0, 'recovery': 0, 'quorum': 50})
        self.assertEqual(r['nodes'], 50)
        self.assertEqual(len(r['history']), 10)
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['history'][-1]['online'], 50)

