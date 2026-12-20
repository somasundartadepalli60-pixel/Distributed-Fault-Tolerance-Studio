import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_partition_9(self):
        r = simulate(**{'nodes': 9, 'ticks': 15, 'failure': 0, 'recovery': 1, 'partition': 1, 'quorum': 1})
        self.assertEqual(r['availability'], 0.0)
        for row in r['history']:
            self.assertEqual(row['online'], 9)
            self.assertEqual(row['reachable'], [])
            self.assertFalse(row['available'])
            self.assertEqual(row['events'], [])

