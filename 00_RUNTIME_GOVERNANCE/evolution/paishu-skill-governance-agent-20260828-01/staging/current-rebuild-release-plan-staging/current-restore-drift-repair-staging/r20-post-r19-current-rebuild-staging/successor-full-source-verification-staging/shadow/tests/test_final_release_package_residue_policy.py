from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class FinalReleasePackageResiduePolicyTests(unittest.TestCase):
    def test_non_ds_store_residue_is_report_only(self) -> None:
        text = (ROOT / "scripts/final_release_check.sh").read_text(encoding="utf-8")
        self.assertIn("error_code=RESIDUE_NOT_DS_STORE", text)
        self.assertIn("package_non_ds_store_residue_report_only=1", text)
        self.assertIn("cleanup_continuation_requires_fresh_cleaner_scan=1", text)

    def test_real_package_ds_store_errors_still_fail_closed(self) -> None:
        text = (ROOT / "scripts/final_release_check.sh").read_text(encoding="utf-8")
        self.assertIn("--validate-package-excluded-ds-store", text)
        self.assertIn('fail "package-excluded .DS_Store residue gate blocked release"', text)
        self.assertNotIn("error_code=PACKAGE_CONTAINS_DS_STORE$' <<< \"$CLEAN_OUTPUT\"", text)


if __name__ == "__main__":
    unittest.main()
