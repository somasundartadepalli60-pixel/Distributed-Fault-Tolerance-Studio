import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_validation_failure_high(self):
        with self.assertRaises(ValueError):
            simulate(**{'failure': 1.1})

