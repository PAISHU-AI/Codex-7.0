#!/usr/bin/env python3
"""Validate <UserName> motion contract JSON without external dependencies."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA_VERSION = "motion-contract/v1"
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{2,96}$")
ALLOWED_CARRIERS = {"html", "pptx", "pdf", "static"}
ALLOWED_PPTX_TIERS = {
    "progressive-reveal",
    "native-transition-optional",
    "embedded-media",
    "static-fallback",
}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def require_object(value: Any, path: str, errors: list[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        fail(errors, f"{path} must be an object")
        return {}
    return value


def require_string(value: Any, path: str, errors: list[str], minimum: int = 1) -> None:
    if not isinstance(value, str) or len(value.strip()) < minimum:
        fail(errors, f"{path} must be a string of length >= {minimum}")


def validate_contract(data: Any) -> list[str]:
    errors: list[str] = []
    root = require_object(data, "$", errors)
    if not root:
        return errors

    expected_keys = {"version", "asset_id", "carriers", "principles", "scenes", "qa"}
    extra = sorted(set(root).difference(expected_keys))
    missing = sorted(expected_keys.difference(root))
    if extra:
        fail(errors, f"unsupported root fields: {extra}")
    if missing:
        fail(errors, f"missing root fields: {missing}")

    if root.get("version") != SCHEMA_VERSION:
        fail(errors, "version must be motion-contract/v1")
    if not isinstance(root.get("asset_id"), str) or not SLUG.fullmatch(root["asset_id"]):
        fail(errors, "asset_id must be a stable slug")

    carriers = root.get("carriers")
    if not isinstance(carriers, list) or not carriers:
        fail(errors, "carriers must be a non-empty list")
        carriers_set: set[str] = set()
    else:
        carriers_set = set()
        for carrier in carriers:
            if carrier not in ALLOWED_CARRIERS:
                fail(errors, f"unsupported carrier: {carrier!r}")
            else:
                carriers_set.add(carrier)
        if len(carriers_set) != len(carriers):
            fail(errors, "carriers must be unique")

    principles = require_object(root.get("principles"), "principles", errors)
    require_string(principles.get("tone"), "principles.tone", errors, 3)
    require_string(principles.get("reduced_motion"), "principles.reduced_motion", errors, 3)
    duration = principles.get("duration_ms_default")
    if not isinstance(duration, int) or isinstance(duration, bool) or not 0 <= duration <= 3000:
        fail(errors, "principles.duration_ms_default must be an integer between 0 and 3000")
    if principles.get("density") not in {"low", "medium", "high"}:
        fail(errors, "principles.density must be low, medium, or high")

    scenes = root.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        fail(errors, "scenes must be a non-empty list")
        scenes = []
    seen_ids: set[str] = set()
    for index, scene_value in enumerate(scenes):
        scene_path = f"scenes[{index}]"
        scene = require_object(scene_value, scene_path, errors)
        scene_id = scene.get("id")
        if not isinstance(scene_id, str) or not SLUG.fullmatch(scene_id):
            fail(errors, f"{scene_path}.id must be a stable slug")
        elif scene_id in seen_ids:
            fail(errors, f"{scene_path}.id is duplicated")
        else:
            seen_ids.add(scene_id)
        require_string(scene.get("intent"), f"{scene_path}.intent", errors, 8)

        html = require_object(scene.get("html"), f"{scene_path}.html", errors)
        require_string(html.get("effect"), f"{scene_path}.html.effect", errors, 2)
        require_string(html.get("implementation"), f"{scene_path}.html.implementation", errors, 2)
        require_string(html.get("trigger"), f"{scene_path}.html.trigger", errors, 2)
        html_duration = html.get("duration_ms")
        if not isinstance(html_duration, int) or isinstance(html_duration, bool) or not 0 <= html_duration <= 5000:
            fail(errors, f"{scene_path}.html.duration_ms must be an integer between 0 and 5000")

        pptx = require_object(scene.get("pptx"), f"{scene_path}.pptx", errors)
        if pptx.get("tier") not in ALLOWED_PPTX_TIERS:
            fail(errors, f"{scene_path}.pptx.tier is invalid")
        require_string(pptx.get("implementation"), f"{scene_path}.pptx.implementation", errors, 3)
        require_string(pptx.get("fallback"), f"{scene_path}.pptx.fallback", errors, 3)
        if pptx.get("tier") == "native-transition-optional" and not pptx.get("validation_path"):
            fail(errors, f"{scene_path}.pptx.validation_path is required for native-transition-optional")

        accessibility = require_object(scene.get("accessibility"), f"{scene_path}.accessibility", errors)
        if accessibility.get("reduced_motion") is not True:
            fail(errors, f"{scene_path}.accessibility.reduced_motion must be true")
        if accessibility.get("reading_safe") is not True:
            fail(errors, f"{scene_path}.accessibility.reading_safe must be true")

    qa = require_object(root.get("qa"), "qa", errors)
    for key in ("html_browser_check", "pptx_static_check", "reduced_motion_check", "fallback_check"):
        if not isinstance(qa.get(key), bool):
            fail(errors, f"qa.{key} must be boolean")
    if "html" in carriers_set and qa.get("html_browser_check") is not True:
        fail(errors, "html_browser_check must be true when html is a target carrier")
    if "pptx" in carriers_set and qa.get("pptx_static_check") is not True:
        fail(errors, "pptx_static_check must be true when pptx is a target carrier")
    if qa.get("reduced_motion_check") is not True:
        fail(errors, "reduced_motion_check must be true")
    if qa.get("fallback_check") is not True:
        fail(errors, "fallback_check must be true")
    return errors


def sample_contract() -> dict[str, Any]:
    return {
        "version": SCHEMA_VERSION,
        "asset_id": "knowledge-base-sharing-deck",
        "carriers": ["html", "pptx"],
        "principles": {
            "tone": "bookish, calm, structured",
            "duration_ms_default": 420,
            "density": "low",
            "reduced_motion": "replace movement with instant reveal and opacity change",
        },
        "scenes": [
            {
                "id": "cover-title-reveal",
                "intent": "introduce the sharing topic without distracting from the title",
                "html": {
                    "effect": "fade-up",
                    "implementation": "css-or-waapi",
                    "trigger": "page-load",
                    "duration_ms": 480,
                },
                "pptx": {
                    "tier": "progressive-reveal",
                    "implementation": "duplicate slide with title state advanced",
                    "fallback": "single static title slide",
                },
                "accessibility": {
                    "reduced_motion": True,
                    "reading_safe": True,
                },
            }
        ],
        "qa": {
            "html_browser_check": True,
            "pptx_static_check": True,
            "reduced_motion_check": True,
            "fallback_check": True,
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contracts", nargs="*", help="JSON files to validate")
    parser.add_argument("--write-sample", help="Write a valid sample contract to this path")
    args = parser.parse_args(argv)

    if args.write_sample:
        target = Path(args.write_sample)
        target.write_text(json.dumps(sample_contract(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"ok": True, "sample": str(target)}, ensure_ascii=False))

    if not args.contracts:
        return 0 if args.write_sample else 2

    results = []
    ok = True
    for item in args.contracts:
        path = Path(item)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors = [f"cannot read JSON: {exc}"]
        else:
            errors = validate_contract(data)
        if errors:
            ok = False
        results.append({"path": str(path), "ok": not errors, "errors": errors})
    print(json.dumps({"ok": ok, "results": results}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
