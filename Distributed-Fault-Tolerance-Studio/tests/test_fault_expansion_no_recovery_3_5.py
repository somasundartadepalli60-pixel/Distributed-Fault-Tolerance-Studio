import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_no_recovery_3_5(self):
        r = simulate(**{'nodes': 3, 'ticks': 100, 'failure': 0.25, 'recovery': 0, 'partition': 0, 'quorum': 1, 'seed': 5})
        counts = [row['online'] for row in r['history']]
        self.assertEqual(counts, sorted(counts, reverse=True))
        for row in r['history']:
            self.assertTrue(all(e['event'] == 'failed' for e in row['events']))
            self.assertEqual(len(row['reachable']), row['online'])

