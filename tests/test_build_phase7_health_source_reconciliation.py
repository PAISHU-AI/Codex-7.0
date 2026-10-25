import unittest

from scripts import build_phase7_health_source_reconciliation as subject


class Phase7HealthSourceReconciliationTests(unittest.TestCase):
    def test_pdf_original_uses_pdf_disposition(self):
        extension, disposition, next_action = subject.missing_original_disposition("报告.PDF")
        self.assertEqual(".pdf", extension)
        self.assertEqual("hold_original_pdf_missing", disposition)
        self.assertIn("report_date", next_action)

    def test_non_pdf_originals_are_not_classified_as_pdf(self):
        for filename, extension in (
            ("报告.docx", ".docx"),
            ("报告.doc", ".doc"),
            ("图表.xlsx", ".xlsx"),
            ("封面.jpg", ".jpg"),
            ("封面.png", ".png"),
            ("文章.txt", ".txt"),
        ):
            with self.subTest(filename=filename):
                actual_extension, disposition, next_action = subject.missing_original_disposition(filename)
                self.assertEqual(extension, actual_extension)
                self.assertEqual("hold_original_non_pdf_missing", disposition)
                self.assertIn("format_specific_content", next_action)

    def test_new_schema_marks_corrected_classification(self):
        self.assertEqual("paishu/phase7-health-source-reconciliation-v2", subject.SCHEMA)


if __name__ == "__main__":
    unittest.main()
