from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_reconstruction_manifest.py"
SPEC = importlib.util.spec_from_file_location("validate_reconstruction_manifest", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def manifest() -> dict:
    return {
        "schema_version": "scan-reconstruction-manifest/v1",
        "status": "verified",
        "source": {"reference": "scan.pdf", "sha256": "sha256:example", "page_count": 2, "source_type": "scanned-pdf"},
        "outputs": [{"id": "O1", "reference": "report.docx", "format": "docx"}],
        "pages": [
            {"page_number": 1, "text_confidence": 0.96, "layout_confidence": 0.92, "regions": []},
            {
                "page_number": 2,
                "text_confidence": 0.82,
                "layout_confidence": 0.91,
                "regions": [
                    {"id": "R1", "type": "handwriting", "confidence": 0.55, "status": "reviewed", "source_bbox": [1, 2, 3, 4], "output_ref": "O1"}
                ],
            },
        ],
        "visual_qa": [
            {"page_number": 1, "status": "pass", "evidence": "compared"},
            {"page_number": 2, "status": "pass", "evidence": "compared and reviewed"},
        ],
        "omissions": [],
        "privacy_notes": ["local"],
        "unknowns": [],
    }


class ReconstructionManifestTests(unittest.TestCase):
    def test_valid_verified_manifest(self) -> None:
        self.assertEqual(MODULE.validate(manifest()), [])

    def test_missing_page_blocks_verified(self) -> None:
        data = manifest()
        data["pages"] = data["pages"][:1]
        self.assertIn("verified manifests must contain every source page exactly once", MODULE.validate(data))

    def test_low_confidence_requires_review_region(self) -> None:
        data = manifest()
        data["pages"][1]["regions"] = []
        self.assertIn("pages[1] is low confidence and requires a reviewed or unresolved region", MODULE.validate(data))

    def test_unresolved_region_blocks_verified(self) -> None:
        data = manifest()
        data["pages"][1]["regions"][0]["status"] = "unresolved"
        self.assertIn("verified manifests cannot contain unresolved regions", MODULE.validate(data))


if __name__ == "__main__":
    unittest.main()

