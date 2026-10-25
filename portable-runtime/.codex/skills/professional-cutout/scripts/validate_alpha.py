#!/usr/bin/env python3
"""Read-only PNG/alpha contract validation. This is NOT a matting engine.

Checks file readability, real transparency, empty results, dimensions and optional
RGBA/clear-background requirements. It cannot judge subject selection, hair,
fringes, refraction, shadows, identity or commercial fitness.

Exit codes: 0 structural contract met; 1 contract failed; 2 operational/unsupported
input error. Argument parsing errors use argparse's normal stderr/exit-2 behavior.
Dependencies: Python 3.10+ and Pillow. No network access or image modifications.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any
import warnings

try:
    import PIL
    from PIL import Image
except ImportError:
    sys.stderr.write("Missing dependency: install Pillow in the approved Python environment.\n")
    raise SystemExit(2)

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
DEFAULT_MAX_PIXELS = 40_000_000


def new_report(path: Path) -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "scope": "file_and_alpha_only",
        "file": str(path),
        "structural_status": "error",
        "visual_quality": "not_assessed",
        "pillow_version": PIL.__version__,
        "image": {},
        "alpha": {},
        "errors": [],
        "warnings": [],
        "limitation": "Structural success does not establish correct cutout or visual quality.",
    }


def fail(report: dict[str, Any], code: str, *, operational: bool = False) -> dict[str, Any]:
    report["errors"].append(code)
    report["structural_status"] = "error" if operational else "failed"
    return report


def inspect_png(
    path: Path,
    *,
    expect_size: tuple[int, int] | None = None,
    require_rgba: bool = False,
    require_clear: bool = False,
    max_pixels: int = DEFAULT_MAX_PIXELS,
) -> dict[str, Any]:
    """Inspect encoded pixels without changing the source, orientation or profile.

    16-bit PNG is intentionally refused: common Pillow conversions can reduce
    precision, so this utility must not silently claim a native-precision check.
    Palette and color-key transparency are recognized as real transparency.
    """
    report = new_report(path)
    if max_pixels <= 0:
        return fail(report, "invalid_pixel_limit", operational=True)
    if not path.is_file():
        return fail(report, "input_not_found", operational=True)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(path) as probe:
                if probe.format != "PNG":
                    return fail(report, "not_png")
                width, height = probe.size
                with path.open("rb") as handle:
                    header = handle.read(33)
                if len(header) < 33 or header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
                    return fail(report, "invalid_png_header", operational=True)
                bit_depth, color_type = header[24], header[25]
                report["image"] = {
                    "format": "PNG", "width": width, "height": height,
                    "bit_depth": bit_depth, "color_type": color_type,
                    "mode": probe.mode,
                }
                if width * height > max_pixels:
                    return fail(report, "pixel_limit_exceeded", operational=True)
                if bit_depth > 8:
                    return fail(report, "unsupported_bit_depth", operational=True)
                frames = getattr(probe, "n_frames", 1)
                report["image"]["frames"] = frames
                if frames != 1:
                    return fail(report, "animated_png_not_supported", operational=True)
                probe.verify()
            # Pillow requires reopening after verify(). Keep all checks read-only.
            with Image.open(path) as image:
                image.load()
                has_alpha = "A" in image.getbands() or "transparency" in image.info
                report["image"]["has_alpha_information"] = has_alpha
                rgba_export = image.mode == "RGBA" and color_type == 6 and bit_depth == 8
                alpha = image.convert("RGBA").getchannel("A")
                histogram = alpha.histogram()
                minimum, maximum = alpha.getextrema()
                bbox = alpha.getbbox()
                touches = bool(bbox and (
                    bbox[0] == 0 or bbox[1] == 0 or bbox[2] == width or bbox[3] == height
                ))
                report["alpha"] = {
                    "min": minimum, "max": maximum,
                    "zero_pixels": histogram[0],
                    "semi_transparent_pixels": sum(histogram[1:255]),
                    "opaque_pixels": histogram[255],
                    "nonzero_bbox": list(bbox) if bbox else None,
                    "bbox_convention": "left_top_inclusive_right_bottom_exclusive",
                    "canvas_edge_contact": touches,
                }
                if not has_alpha:
                    report["errors"].append("missing_alpha_information")
                if minimum == 255:
                    report["errors"].append("no_effective_transparency")
                if maximum == 0:
                    report["errors"].append("empty_foreground")
                if require_clear and histogram[0] == 0:
                    report["errors"].append("no_clear_background")
                if require_rgba and not rgba_export:
                    report["errors"].append("rgba_required")
                if expect_size is not None and image.size != expect_size:
                    report["errors"].append("size_mismatch")
                if not rgba_export:
                    report["warnings"].append("not_rgba_export")
                if sum(histogram[1:255]) == 0:
                    report["warnings"].append("binary_alpha_only")
                if maximum > 0 and histogram[255] == 0:
                    report["warnings"].append("no_fully_opaque_pixels")
                if touches:
                    report["warnings"].append("visible_pixels_touch_canvas")
                if image.getexif().get(274, 1) != 1:
                    report["warnings"].append("orientation_metadata_present")
    except (Image.DecompressionBombWarning, Image.DecompressionBombError):
        return fail(report, "pillow_decompression_limit", operational=True)
    except MemoryError:
        return fail(report, "insufficient_memory", operational=True)
    except (OSError, ValueError, SyntaxError) as exc:
        report["detail"] = str(exc)
        return fail(report, "unreadable_image", operational=True)
    report["structural_status"] = "failed" if report["errors"] else "passed"
    return report


def positive_int(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="Exported static PNG to inspect (read-only)")
    parser.add_argument("--expect-size", type=positive_int, nargs=2, metavar=("WIDTH", "HEIGHT"))
    parser.add_argument("--require-rgba", action="store_true", help="Require an 8-bit RGBA PNG export")
    parser.add_argument("--require-clear", action="store_true", help="Require at least one alpha=0 pixel")
    parser.add_argument("--max-pixels", type=positive_int, default=DEFAULT_MAX_PIXELS)
    parser.add_argument("--output", type=Path, help="Write JSON to a new file; never overwrite existing files")
    args = parser.parse_args(argv)
    output: Path | None = args.output
    report = new_report(args.image)
    if output is not None and output.resolve() == args.image.resolve():
        fail(report, "output_conflicts_with_input", operational=True)
    elif output is not None and output.exists():
        fail(report, "output_exists", operational=True)
    else:
        report = inspect_png(
            args.image,
            expect_size=tuple(args.expect_size) if args.expect_size else None,
            require_rgba=args.require_rgba,
            require_clear=args.require_clear,
            max_pixels=args.max_pixels,
        )
        if output is not None:
            try:
                output.parent.mkdir(parents=True, exist_ok=True)
                # Exclusive creation also prevents a race from overwriting a file.
                with output.open("x", encoding="utf-8") as handle:
                    json.dump(report, handle, ensure_ascii=False, indent=2, allow_nan=False)
                    handle.write("\n")
            except FileExistsError:
                fail(report, "output_exists", operational=True)
            except OSError as exc:
                report["detail"] = str(exc)
                fail(report, "report_write_failed", operational=True)
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    return {"passed": 0, "failed": 1, "error": 2}[report["structural_status"]]


if __name__ == "__main__":
    raise SystemExit(main())
