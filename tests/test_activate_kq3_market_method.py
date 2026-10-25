from __future__ import annotations

import unittest

from scripts import activate_kq3_market_method as market


class ActivateKQ3MarketMethodTests(unittest.TestCase):
    def test_target_is_stable(self):
        self.assertTrue(market.KNOWLEDGE_ID.startswith("KB-51-ECOMMERCE-OPERATING-METHODOLOGY-01"))
        self.assertIn("source_hash=unknown", market.HISTORICAL_META)


if __name__ == "__main__":
    unittest.main()
