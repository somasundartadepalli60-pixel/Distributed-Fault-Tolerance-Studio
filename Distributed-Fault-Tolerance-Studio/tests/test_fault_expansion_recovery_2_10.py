import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_recovery_2_10(self):
        r = simulate(**{'nodes': 2, 'ticks': 10, 'failure': 1, 'recovery': 1, 'quorum': 2})
        self.assertEqual([x['online'] for x in r['history']], [0, 2, 0, 2, 0, 2, 0, 2, 0, 2])
        self.assertEqual(r['availability'], 0.5)
        for row in r['history']:
            self.assertEqual(len(row['events']), 2)
            expected = 'failed' if row['tick'] % 2 else 'recovered'
            self.assertTrue(all(e['event'] == expected for e in row['events']))

