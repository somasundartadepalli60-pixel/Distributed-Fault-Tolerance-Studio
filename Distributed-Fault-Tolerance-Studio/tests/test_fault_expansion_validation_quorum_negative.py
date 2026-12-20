import unittest
from engine import simulate


class FaultToleranceRegression(unittest.TestCase):
    def test_validation_quorum_negative(self):
        with self.assertRaises(ValueError):
            simulate(**{'quorum': -1})

