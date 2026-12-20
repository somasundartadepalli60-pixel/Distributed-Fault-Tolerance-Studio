import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_availability_5_5(self):
        r = simulate(**{'nodes': 5, 'ticks': 5, 'failure': 0.2, 'recovery': 0.5, 'partition': 0.1, 'quorum': 3, 'seed': 5})
        self.assertEqual(len(r['history']), 5)
        available = sum(x['available'] for x in r['history'])
        self.assertEqual(r['availability'], available / 5)
        self.assertTrue(0 <= r['availability'] <= 1)

