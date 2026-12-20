import unittest
from faultlab.model import example
from faultlab.analysis import evaluate_cuts, compare_routing, confidence_interval

class AnalysisTests(unittest.TestCase):
    def test_minimal_quorum_cuts(self):
        report=evaluate_cuts(example())
        self.assertTrue(report['traffic'][0]['baseline_quorum_available'])
        self.assertIn(['central','west'],[x['locations'] for x in report['traffic'][0]['minimal_cuts']])
        self.assertTrue(report['service_failure_domains']['ledger']['survives_any_one_location_loss'])

    def test_same_seed_router_study(self):
        study=compare_routing(example(),[7,8])
        self.assertEqual(len(study['policies']),3)
        for p in study['policies']:
            self.assertEqual([r['seed'] for r in p['runs']],[7,8])
            self.assertTrue(0<=p['availability']['mean']<=1)

    def test_confidence_limits(self):
        self.assertEqual(confidence_interval([1,1])['lower'],1)
        self.assertIsNone(confidence_interval([.5])['upper'])
        with self.assertRaises(ValueError):
            compare_routing(example(),[1,1])
