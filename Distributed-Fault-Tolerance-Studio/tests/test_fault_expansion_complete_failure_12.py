import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_complete_failure_12(self):
        r = simulate(**{'nodes': 12, 'ticks': 10, 'failure': 1, 'recovery': 0, 'quorum': 1})
        self.assertEqual(r['availability'], 0.0)
        self.assertEqual(len(r['history'][0]['events']), 12)
        for row in r['history']:
            self.assertEqual(row['online'], 0)
            self.assertEqual(row['reachable'], [])
            self.assertFalse(row['available'])
        for event in r['history'][0]['events']:
            self.assertEqual(event['event'], 'failed')
        for row in r['history'][1:]:
            self.assertEqual(row['events'], [])

