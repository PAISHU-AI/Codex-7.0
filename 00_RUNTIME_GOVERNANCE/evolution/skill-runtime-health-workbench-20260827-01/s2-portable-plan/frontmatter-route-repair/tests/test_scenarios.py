import unittest
from .scenarios import SCENARIOS

class ExecutorScenarios(unittest.TestCase):
    def test_all_frozen_scenarios(self):
        for name, fn in SCENARIOS.items():
            with self.subTest(name=name): self.assertTrue(fn(), name)

if __name__ == "__main__": unittest.main()
