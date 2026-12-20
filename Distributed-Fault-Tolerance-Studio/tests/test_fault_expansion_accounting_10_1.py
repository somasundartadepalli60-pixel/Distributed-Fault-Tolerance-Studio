import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_accounting_10_1(self):
        r = simulate(**{'nodes': 10, 'ticks': 100, 'failure': 0.3, 'recovery': 0.5, 'partition': 0.1, 'quorum': 1, 'seed': 1})
        online = 10
        for row in r['history']:
            failed = sum(e['event'] == 'failed' for e in row['events'])
            recovered = sum(e['event'] == 'recovered' for e in row['events'])
            online = online - failed + recovered
            self.assertEqual(row['online'], online)
            self.assertTrue(0 <= online <= 10)
            self.assertLessEqual(len(row['reachable']), online)

