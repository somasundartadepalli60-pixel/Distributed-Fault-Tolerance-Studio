import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_boundary_50_100(self):
        r = simulate(**{'nodes': 50, 'ticks': 100, 'failure': 0, 'recovery': 0, 'quorum': 50})
        self.assertEqual(r['nodes'], 50)
        self.assertEqual(len(r['history']), 100)
        self.assertEqual(r['availability'], 1.0)
        self.assertEqual(r['history'][-1]['online'], 50)

