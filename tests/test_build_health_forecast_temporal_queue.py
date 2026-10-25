import sys
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_health_forecast_temporal_queue import (  # noqa: E402
    YEAR_SIGNAL,
    bounded_section,
    match_class,
)


class HealthForecastTemporalQueueTests(unittest.TestCase):
    def test_bounded_section_excludes_governance_tail(self):
        text = (
            "## Core knowledge\n预计2020年\n"
            "## 完整转换文本\n到2019年\n"
            "## Evidence and source mapping\n预测2022年\n"
        )
        section, _ = bounded_section(text)
        self.assertIn("到2019年", section)
        self.assertNotIn("预计2020年", section)
        self.assertNotIn("预测2022年", section)

    def test_explicit_and_range_classes(self):
        cases = {
            "预计到2020年": "explicit_same_line",
            "预计\n到2020年": "explicit_cross_line",
            "2018年至2020年": "range_connector_same_line",
            "到\n2020年": "range_connector_cross_line",
        }
        for content, expected in cases.items():
            with self.subTest(content=content):
                match = YEAR_SIGNAL.search(content)
                self.assertIsNotNone(match)
                self.assertEqual(match_class(match), expected)

    def test_old_dates_are_signals_not_outcomes(self):
        self.assertIsNotNone(YEAR_SIGNAL.search("预测2015年规模"))
        self.assertIsNone(YEAR_SIGNAL.search("规模在2009年达到峰值"))


if __name__ == "__main__":
    unittest.main()
