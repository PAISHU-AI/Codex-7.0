import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import audit_review658_core_format as audit  # noqa: E402


class CoreFormatAuditTests(unittest.TestCase):
    def test_direct_source_yaml_prefix_is_a_signal_only(self):
        text = "## Core knowledge\n\n---\ntitle: Old report\n---\n\n## Evidence and source mapping\n"
        self.assertEqual(audit.classify(text), "direct_source_yaml_prefix")

    def test_organized_body_does_not_match_direct_prefix(self):
        text = "## Core knowledge\n\n### Historical scope\nA bounded note.\n\n## Evidence and source mapping\n"
        self.assertEqual(audit.classify(text), "not_direct_source_yaml_prefix")

    def test_missing_core_heading_is_explicit(self):
        self.assertEqual(audit.classify("# Only a title\n"), "core_heading_missing")

    def test_current_full_queue_partitions_without_reading_safety_bodies(self):
        report, _ = audit.build("2026-09-28T23:15:00+08:00")
        summary = report["summary"]
        self.assertEqual(summary["review_ids"], 658)
        self.assertEqual(summary["body_not_read_safety_hold"], 59)
        self.assertEqual(summary["safe_bodies_inspected"], 599)
        self.assertEqual(summary["direct_source_yaml_prefix"], 491)
        self.assertEqual(sum(
            1 for record in report["records"]
            if record["semantic_content_review"] == "not_performed_by_this_audit"
        ), 658)


if __name__ == "__main__":
    unittest.main()
