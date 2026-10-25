"""Synthetic file-contract tests; these do not evaluate matting quality."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_alpha.py"


class AlphaValidationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(SCRIPT.is_file(), "尚未实现 scripts/validate_alpha.py")
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def save(self, image: Image.Image, name: str = "image.png", **kwargs) -> Path:
        path = self.root / name
        image.save(path, **kwargs)
        return path

    def soft(self) -> Path:
        image = Image.new("RGBA", (4, 4), (40, 80, 120, 0))
        image.putpixel((1, 1), (40, 80, 120, 255))
        image.putpixel((2, 1), (40, 80, 120, 128))
        return self.save(image)

    def run_check(self, path: Path, *args: object) -> tuple[int, dict]:
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), str(path), *map(str, args)],
            capture_output=True, text=True, timeout=15,
        )
        self.assertTrue(completed.stdout.strip(), completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual(report["visual_quality"], "not_assessed")
        self.assertEqual(report["scope"], "file_and_alpha_only")
        return completed.returncode, report

    def test_rgba_soft_alpha_counts_and_bbox(self):
        code, report = self.run_check(self.soft(), "--require-rgba", "--require-clear")
        self.assertEqual(code, 0)
        self.assertEqual(report["structural_status"], "passed")
        self.assertEqual(report["alpha"]["zero_pixels"], 14)
        self.assertEqual(report["alpha"]["semi_transparent_pixels"], 1)
        self.assertEqual(report["alpha"]["opaque_pixels"], 1)
        self.assertEqual(report["alpha"]["nonzero_bbox"], [1, 1, 3, 2])

    def test_binary_alpha_is_not_automatically_a_failure(self):
        im = Image.new("RGBA", (4, 4), (1, 2, 3, 0))
        im.putpixel((1, 1), (1, 2, 3, 255))
        code, report = self.run_check(self.save(im))
        self.assertEqual(code, 0)
        self.assertIn("binary_alpha_only", report["warnings"])

    def test_opaque_rgba_fails_transparent_cutout_contract(self):
        code, report = self.run_check(self.save(Image.new("RGBA", (4, 4), (1, 2, 3, 255))))
        self.assertEqual(code, 1)
        self.assertIn("no_effective_transparency", report["errors"])

    def test_rgb_checkerboard_is_not_transparency(self):
        im = Image.new("RGB", (4, 4), "white")
        im.putpixel((1, 1), (120, 120, 120))
        code, report = self.run_check(self.save(im))
        self.assertEqual(code, 1)
        self.assertIn("missing_alpha_information", report["errors"])

    def test_empty_foreground_fails(self):
        code, report = self.run_check(self.save(Image.new("RGBA", (4, 4), (0, 0, 0, 0))))
        self.assertEqual(code, 1)
        self.assertIn("empty_foreground", report["errors"])

    def test_all_semitransparent_can_be_valid(self):
        code, report = self.run_check(self.save(Image.new("RGBA", (4, 4), (100, 100, 100, 128))))
        self.assertEqual(code, 0)
        self.assertIn("no_fully_opaque_pixels", report["warnings"])

    def test_require_clear_is_separate_contract(self):
        path = self.save(Image.new("RGBA", (4, 4), (100, 100, 100, 128)))
        code, report = self.run_check(path, "--require-clear")
        self.assertEqual(code, 1)
        self.assertIn("no_clear_background", report["errors"])

    def test_expected_size_mismatch(self):
        code, report = self.run_check(self.soft(), "--expect-size", 8, 8)
        self.assertEqual(code, 1)
        self.assertIn("size_mismatch", report["errors"])

    def test_expected_size_matches(self):
        code, _ = self.run_check(self.soft(), "--expect-size", 4, 4)
        self.assertEqual(code, 0)

    def test_palette_trns_is_real_transparency(self):
        im = Image.new("P", (4, 4), 0)
        im.putpalette([0, 0, 0, 255, 255, 255] + [0] * 762)
        im.putpixel((1, 1), 1)
        code, report = self.run_check(self.save(im, transparency=0))
        self.assertEqual(code, 0)
        self.assertTrue(report["image"]["has_alpha_information"])
        self.assertIn("not_rgba_export", report["warnings"])

    def test_palette_fails_optional_rgba_contract(self):
        im = Image.new("P", (4, 4), 0)
        im.putpalette([0, 0, 0, 255, 255, 255] + [0] * 762)
        im.putpixel((1, 1), 1)
        code, report = self.run_check(self.save(im, transparency=0), "--require-rgba")
        self.assertEqual(code, 1)
        self.assertIn("rgba_required", report["errors"])

    def test_gray_alpha_is_real_transparency(self):
        im = Image.new("LA", (4, 4), (80, 0))
        im.putpixel((1, 1), (80, 255))
        code, _ = self.run_check(self.save(im))
        self.assertEqual(code, 0)

    def test_rgb_color_key_trns_is_real_transparency(self):
        im = Image.new("RGB", (4, 4), "white")
        im.putpixel((1, 1), (0, 0, 0))
        code, _ = self.run_check(self.save(im, transparency=(255, 255, 255)))
        self.assertEqual(code, 0)

    def test_subject_touching_canvas_is_warning_not_failure(self):
        im = Image.new("RGBA", (4, 4), (1, 2, 3, 0))
        im.putpixel((0, 0), (1, 2, 3, 255))
        code, report = self.run_check(self.save(im))
        self.assertEqual(code, 0)
        self.assertTrue(report["alpha"]["canvas_edge_contact"])
        self.assertIn("visible_pixels_touch_canvas", report["warnings"])

    def test_jpeg_renamed_png_fails(self):
        path = self.save(Image.new("RGB", (4, 4), "white"), format="JPEG")
        code, report = self.run_check(path)
        self.assertEqual(code, 1)
        self.assertIn("not_png", report["errors"])

    def test_corrupt_input_returns_error(self):
        path = self.root / "broken.png"
        path.write_bytes(b"not an image")
        code, report = self.run_check(path)
        self.assertEqual(code, 2)
        self.assertEqual(report["structural_status"], "error")

    def test_missing_input_returns_error(self):
        code, report = self.run_check(self.root / "missing.png")
        self.assertEqual(code, 2)
        self.assertIn("input_not_found", report["errors"])

    def test_animated_png_is_not_silently_reduced_to_one_frame(self):
        first = Image.new("RGBA", (4, 4), (1, 2, 3, 0))
        second = Image.new("RGBA", (4, 4), (1, 2, 3, 255))
        path = self.save(first, save_all=True, append_images=[second], duration=100, loop=0)
        code, report = self.run_check(path)
        self.assertEqual(code, 2)
        self.assertIn("animated_png_not_supported", report["errors"])

    def test_16_bit_precision_is_not_silently_downcast(self):
        path = self.save(Image.new("I;16", (4, 4), 32768))
        code, report = self.run_check(path)
        self.assertEqual(code, 2)
        self.assertIn("unsupported_bit_depth", report["errors"])

    def test_pixel_limit_checked(self):
        code, report = self.run_check(self.soft(), "--max-pixels", 8)
        self.assertEqual(code, 2)
        self.assertIn("pixel_limit_exceeded", report["errors"])

    def test_json_report_written(self):
        report_path = self.root / "reports" / "qa.json"
        code, report = self.run_check(self.soft(), "--output", report_path)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(report_path.read_text(encoding="utf-8")), report)

    def test_output_cannot_overwrite_input(self):
        path = self.soft()
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        code, report = self.run_check(path, "--output", path)
        self.assertEqual(code, 2)
        self.assertIn("output_conflicts_with_input", report["errors"])
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)

    def test_existing_report_is_not_overwritten(self):
        path = self.root / "qa.json"
        path.write_text("KEEP", encoding="utf-8")
        code, report = self.run_check(self.soft(), "--output", path)
        self.assertEqual(code, 2)
        self.assertIn("output_exists", report["errors"])
        self.assertEqual(path.read_text(encoding="utf-8"), "KEEP")


if __name__ == "__main__":
    unittest.main()
