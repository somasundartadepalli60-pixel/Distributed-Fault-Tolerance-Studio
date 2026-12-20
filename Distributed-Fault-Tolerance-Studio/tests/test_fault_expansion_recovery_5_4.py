import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_recovery_5_4(self):
        r = simulate(**{'nodes': 5, 'ticks': 4, 'failure': 1, 'recovery': 1, 'quorum': 5})
        self.assertEqual([x['online'] for x in r['history']], [0, 5, 0, 5])
        self.assertEqual(r['availability'], 0.5)
        for row in r['history']:
            self.assertEqual(len(row['events']), 5)
            expected = 'failed' if row['tick'] % 2 else 'recovered'
            self.assertTrue(all(e['event'] == expected for e in row['events']))

