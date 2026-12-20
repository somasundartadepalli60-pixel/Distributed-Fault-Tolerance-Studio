import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_validation_recovery_high(self):
        with self.assertRaises(ValueError):
            simulate(**{'recovery': 1.1})

