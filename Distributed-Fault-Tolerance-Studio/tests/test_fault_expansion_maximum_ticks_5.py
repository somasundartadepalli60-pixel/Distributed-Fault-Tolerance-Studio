import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_maximum_ticks_5(self):
        r = simulate(**{'nodes': 5, 'ticks': 10000, 'failure': 0, 'recovery': 0, 'quorum': 5})
        self.assertEqual(len(r['history']), 10000)
        self.assertEqual(r['history'][-1]['tick'], 10000)
        self.assertEqual(r['availability'], 1.0)

