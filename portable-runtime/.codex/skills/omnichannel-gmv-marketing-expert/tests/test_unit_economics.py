import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from unit_economics import calculate  # noqa: E402


class UnitEconomicsTests(unittest.TestCase):
    def test_positive_case(self):
        result = calculate({
            "gross_revenue_per_order": 100,
            "refund_rate": 0.10,
            "seller_discount_per_order": 5,
            "cogs_per_order": 30,
            "platform_fee_rate": 0.05,
            "payment_fee_rate": 0.01,
            "affiliate_commission_rate": 0.10,
            "shipping_per_order": 6,
            "fulfillment_per_order": 3,
            "other_variable_cost_per_order": 1,
            "target_profit_per_order": 5
        })
        self.assertAlmostEqual(result["expected_net_revenue_per_order"], 85.0)
        self.assertAlmostEqual(result["rate_based_cost_per_order"], 13.6)
        self.assertAlmostEqual(result["pre_ad_contribution_per_order"], 31.4)
        self.assertAlmostEqual(result["break_even_cpa_cpo"], 31.4)
        self.assertAlmostEqual(result["allowed_cpa_for_target_profit"], 26.4)
        self.assertTrue(result["profitability_possible_before_ads"])

    def test_negative_pre_ad_contribution(self):
        result = calculate({
            "gross_revenue_per_order": 50,
            "refund_rate": 0.20,
            "seller_discount_per_order": 10,
            "cogs_per_order": 35,
            "platform_fee_rate": 0.10,
            "payment_fee_rate": 0.02,
            "affiliate_commission_rate": 0.20,
            "shipping_per_order": 8,
            "fulfillment_per_order": 3,
            "other_variable_cost_per_order": 2
        })
        self.assertFalse(result["profitability_possible_before_ads"])
        self.assertEqual(result["break_even_cpa_cpo"], 0.0)
        self.assertIsNone(result["break_even_roas_on_gross_revenue"])

    def test_rate_validation(self):
        with self.assertRaises(ValueError):
            calculate({
                "gross_revenue_per_order": 100,
                "refund_rate": 1.2,
                "seller_discount_per_order": 0,
                "cogs_per_order": 10,
                "platform_fee_rate": 0,
                "payment_fee_rate": 0,
                "affiliate_commission_rate": 0,
                "shipping_per_order": 0,
                "fulfillment_per_order": 0,
                "other_variable_cost_per_order": 0
            })


if __name__ == "__main__":
    unittest.main()
