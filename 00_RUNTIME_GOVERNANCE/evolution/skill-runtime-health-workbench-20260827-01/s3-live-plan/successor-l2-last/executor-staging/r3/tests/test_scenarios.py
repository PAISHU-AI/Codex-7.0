import unittest
from .scenarios import SCENARIOS
class T(unittest.TestCase):
 def test_all(self):
  for n,f in SCENARIOS.items():
   with self.subTest(n=n):self.assertTrue(f(),n)
