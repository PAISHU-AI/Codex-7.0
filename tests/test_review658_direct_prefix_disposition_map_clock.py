"""Keep archived disposition verification independent of the current day."""

from contextlib import redirect_stdout
from datetime import datetime
import io
import json
import unittest
from unittest.mock import patch
from zoneinfo import ZoneInfo

from scripts import build_review658_direct_prefix_disposition_map as subject


class DirectPrefixDispositionMapClockTests(unittest.TestCase):
    def setUp(self):
        self.next_day = datetime(2026, 9, 30, 0, 5,
                                 tzinfo=ZoneInfo("Asia/Shanghai"))

    def test_archived_verify_succeeds_after_midnight_without_writing(self):
        before_json = subject.OUT_JSON.read_bytes()
        before_md = subject.OUT_MD.read_bytes()
        output = io.StringIO()
        with patch.object(subject, "current_business_time", return_value=self.next_day), \
                patch("sys.argv", ["disposition-map", "--verify"]), \
                redirect_stdout(output):
            self.assertEqual(0, subject.main())
        result = json.loads(output.getvalue())
        self.assertTrue(result["ok"])
        self.assertEqual("verify", result["mode"])
        self.assertEqual(201, result["target_count"])
        self.assertEqual(before_json, subject.OUT_JSON.read_bytes())
        self.assertEqual(before_md, subject.OUT_MD.read_bytes())

    def test_new_build_modes_reject_after_midnight(self):
        before_json = subject.OUT_JSON.read_bytes()
        before_md = subject.OUT_MD.read_bytes()
        for flags in ([], ["--write"]):
            with self.subTest(flags=flags), \
                    patch.object(subject, "current_business_time", return_value=self.next_day), \
                    patch("sys.argv", ["disposition-map", *flags]), \
                    self.assertRaisesRegex(ValueError, "business_date_invalid"):
                subject.main()
        self.assertEqual(before_json, subject.OUT_JSON.read_bytes())
        self.assertEqual(before_md, subject.OUT_MD.read_bytes())

    def test_archived_stamp_must_match_shanghai_business_date(self):
        with self.assertRaisesRegex(ValueError, "business_date_invalid"):
            subject.build("2026-09-29T23:53:36-03:00", True)


if __name__ == "__main__":
    unittest.main()
