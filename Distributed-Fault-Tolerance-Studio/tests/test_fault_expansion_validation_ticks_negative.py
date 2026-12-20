import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_validation_ticks_negative(self):
        with self.assertRaises(ValueError):
            simulate(**{'ticks': -1})

