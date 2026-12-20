import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_validation_ticks_high(self):
        with self.assertRaises(ValueError):
            simulate(**{'ticks': 10001})

