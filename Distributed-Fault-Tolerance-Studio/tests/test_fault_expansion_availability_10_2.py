import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_availability_10_2(self):
        r = simulate(**{'nodes': 5, 'ticks': 10, 'failure': 0.2, 'recovery': 0.5, 'partition': 0.1, 'quorum': 3, 'seed': 2})
        self.assertEqual(len(r['history']), 10)
        available = sum(x['available'] for x in r['history'])
        self.assertEqual(r['availability'], available / 10)
        self.assertTrue(0 <= r['availability'] <= 1)

