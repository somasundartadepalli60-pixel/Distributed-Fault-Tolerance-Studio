import unittest
from engine import simulate

class Benchmark(unittest.TestCase):
    def test_scenario_0850(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0,
            'partition': 1,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0851(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0,
            'partition': 1,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0852(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0,
            'partition': 1,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0853(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0,
            'partition': 1,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0854(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0,
            'partition': 1,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0855(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0856(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0857(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0858(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0859(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0860(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0.2,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0861(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0.2,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0862(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0.2,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0863(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0.2,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0864(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 0.2,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0865(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 1,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0866(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 1,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0867(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 1,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0868(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 1,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0869(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.1,
            'partition': 1,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0870(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0871(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0872(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0873(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0874(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0875(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0.2,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0876(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0.2,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0877(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0.2,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0878(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0.2,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0879(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 0.2,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0880(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 1,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0881(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 1,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0882(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 1,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0883(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 1,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0884(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 0.5,
            'partition': 1,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0885(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0886(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0887(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0888(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0889(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0890(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0.2,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0891(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0.2,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0892(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0.2,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0893(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0.2,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0894(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 0.2,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0895(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 1,
            'seed': 0,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0896(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 1,
            'seed': 1,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0897(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 1,
            'seed': 2,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0898(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 1,
            'seed': 3,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

    def test_scenario_0899(self):
        config = {
            'nodes': 5,
            'ticks': 12,
            'failure': 1,
            'recovery': 1,
            'partition': 1,
            'seed': 4,
            'quorum': 3,
        }
        result = simulate(**config)
        history = result["history"]
        self.assertEqual(len(history), config["ticks"])
        self.assertEqual(result["nodes"], config["nodes"])
        self.assertEqual(result["quorum"], config["quorum"])
        self.assertGreaterEqual(result["availability"], 0)
        self.assertLessEqual(result["availability"], 1)
        available = 0
        for index, row in enumerate(history, 1):
            self.assertEqual(row["tick"], index)
            self.assertGreaterEqual(row["online"], 0)
            self.assertLessEqual(row["online"], config["nodes"])
            reachable = row["reachable"]
            self.assertEqual(len(reachable), len(set(reachable)))
            self.assertLessEqual(len(reachable), row["online"])
            self.assertTrue(all(1 <= node <= config["nodes"] for node in reachable))
            expected = len(reachable) >= config["quorum"]
            self.assertEqual(row["available"], expected)
            available += expected
            if config["partition"] == 1:
                self.assertEqual(reachable, [])
        self.assertAlmostEqual(result["availability"], available / len(history))
        self.assertEqual(result, simulate(**config))

