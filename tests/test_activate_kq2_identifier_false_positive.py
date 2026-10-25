from __future__ import annotations

import unittest

from scripts import activate_kq2_identifier_false_positive as identifier


class IdentifierFalsePositiveActivationTests(unittest.TestCase):
    def test_exact_target(self):
        self.assertIn("PRODUCT-FULFILLMENT-PATTERNS",identifier.KNOWLEDGE_ID)


if __name__=="__main__": unittest.main()
