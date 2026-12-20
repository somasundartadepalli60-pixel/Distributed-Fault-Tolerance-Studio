import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_reachable_11(self):
        r = simulate(**{'nodes': 10, 'ticks': 120, 'failure': 0.2, 'recovery': 0.3, 'partition': 0.35, 'quorum': 6, 'seed': 11})
        online = set(range(1, 11))
        for row in r['history']:
            for event in row['events']:
                if event['event'] == 'failed':
                    self.assertIn(event['node'], online)
                    online.remove(event['node'])
                else:
                    self.assertNotIn(event['node'], online)
                    online.add(event['node'])
            self.assertEqual(len(online), row['online'])
            self.assertTrue(set(row['reachable']).issubset(online))
            self.assertEqual(len(row['reachable']), len(set(row['reachable'])))

