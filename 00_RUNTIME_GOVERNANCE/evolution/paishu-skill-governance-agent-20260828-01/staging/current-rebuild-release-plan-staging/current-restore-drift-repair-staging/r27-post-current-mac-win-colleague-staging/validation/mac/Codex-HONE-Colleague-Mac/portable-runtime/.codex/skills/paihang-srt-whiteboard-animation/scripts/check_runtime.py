#!/usr/bin/env python3
"""Read-only dependency probe; never creates environments or installs packages."""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil

IMPORTS = {"cv2": "opencv-python-headless", "numpy": "numpy"}


def probe() -> dict:
    modules = {
        name: {"package": package, "available": importlib.util.find_spec(name) is not None}
        for name, package in IMPORTS.items()
    }
    required_ready = modules["cv2"]["available"] and modules["numpy"]["available"]
    codec_ready = shutil.which("ffmpeg") is not None
    return {
        "schema": "paihang-whiteboard-runtime-check/v1",
        "mutation_authority": False,
        "modules": modules,
        "executables": {"ffmpeg": {"available": shutil.which("ffmpeg") is not None}},
        "capabilities": {
            "renderer_imports_ready": required_ready,
            "h264_codec_path_ready": codec_ready,
        },
        "ready": required_ready and codec_ready,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = probe()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for name, state in result["modules"].items():
            print(f"{name}: {'ok' if state['available'] else 'missing'}")
        print(f"ffmpeg: {'ok' if result['executables']['ffmpeg']['available'] else 'missing'}")
    return 0 if result["ready"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
