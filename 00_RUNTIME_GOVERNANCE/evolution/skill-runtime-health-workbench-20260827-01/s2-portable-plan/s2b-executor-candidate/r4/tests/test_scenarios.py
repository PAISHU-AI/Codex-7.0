import unittest
from .scenarios import SCENARIOS
class Tests(unittest.TestCase):
 def test_each_scenario(self):
  for name,fn in SCENARIOS.items():
   with self.subTest(name=name):self.assertTrue(fn(),name)
if __name__=='__main__':unittest.main()
