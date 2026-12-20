import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_complete_failure_13(self):
        r = simulate(**{'nodes': 13, 'ticks': 10, 'failure': 1, 'recovery': 0, 'quorum': 1})
        self.assertEqual(r['availability'], 0.0)
        self.assertEqual(len(r['history'][0]['events']), 13)
        for row in r['history']:
            self.assertEqual(row['online'], 0)
            self.assertEqual(row['reachable'], [])
            self.assertFalse(row['available'])
        for event in r['history'][0]['events']:
            self.assertEqual(event['event'], 'failed')
        for row in r['history'][1:]:
            self.assertEqual(row['events'], [])

