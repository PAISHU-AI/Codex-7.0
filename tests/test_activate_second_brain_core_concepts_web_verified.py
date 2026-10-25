import unittest

from scripts import activate_second_brain_core_concepts_web_verified as subject


class SecondBrainCoreConceptActivationTests(unittest.TestCase):
    def test_scope_and_prehashes_are_frozen(self):
        self.assertIn("BUILDING-SECOND-BRAIN", subject.KNOWLEDGE_ID)
        self.assertEqual(len(subject.EXPECTED_PREHASHES), 5)
        self.assertEqual(subject.NEW_SOURCE_ID, "SRC-20260921-002")


if __name__ == "__main__":
    unittest.main()
