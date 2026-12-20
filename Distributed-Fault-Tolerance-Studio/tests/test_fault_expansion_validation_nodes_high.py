import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_validation_nodes_high(self):
        with self.assertRaises(ValueError):
            simulate(**{'nodes': 101})

