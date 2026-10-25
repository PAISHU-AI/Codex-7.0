from __future__ import annotations

import importlib.util
import inspect
import json
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "candidate" / "paishu-srt-whiteboard-animation"


def load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


parse_srt = load("whiteboard_parse_srt", "parse_srt.py")
validate_annotation = load("whiteboard_validate_annotation", "validate_annotation.py")
renderer_adapter = load("whiteboard_renderer_adapter", "renderer_adapter.py")


class CandidateTests(unittest.TestCase):
    def test_srt_parsing_and_grouping(self):
        cues = parse_srt.parse_srt(
            "1\n00:00:00,000 --> 00:00:15,000\nFirst\n\n"
            "2\n00:00:15,000 --> 00:00:30,000\nSecond\n"
        )
        scenes = parse_srt.group_scenes(cues, 30000, 25000, 35000)
        self.assertEqual(len(cues), 2)
        self.assertEqual(scenes[0]["sceneDurationMs"], 30000)

    def test_rejects_reversed_srt_timeline(self):
        with self.assertRaises(ValueError):
            parse_srt.parse_srt("1\n00:00:02,000 --> 00:00:01,000\nBad\n")

    def test_valid_annotation(self):
        data = {
            "canvas": {"width": 100, "height": 100},
            "sceneDurationMs": 2000,
            "elements": [{
                "id": "subject", "sequence": 1,
                "narrativeRole": "subject", "subtitle": "source",
                "region": {"x": 0, "y": 0, "width": 50, "height": 50},
                "reveal": {"startMs": 0, "durationMs": 1000, "protectedRegions": []},
            }],
        }
        self.assertEqual(validate_annotation.validate(data), [])

    def test_rejects_overlap_and_out_of_bounds(self):
        data = {
            "canvas": {"width": 100, "height": 100},
            "sceneDurationMs": 1800,
            "elements": [
                {"id": "a", "sequence": 1, "narrativeRole": "a", "subtitle": "a",
                 "region": {"x": 0, "y": 0, "width": 50, "height": 50},
                 "reveal": {"startMs": 0, "durationMs": 1000, "protectedRegions": []}},
                {"id": "b", "sequence": 2, "narrativeRole": "b", "subtitle": "b",
                 "region": {"x": 90, "y": 0, "width": 20, "height": 50},
                 "reveal": {"startMs": 900, "durationMs": 500, "protectedRegions": []}},
            ],
        }
        errors = validate_annotation.validate(data)
        self.assertTrue(any("overlaps" in error for error in errors))
        self.assertTrue(any("exceeds canvas" in error for error in errors))

    def test_representative_fixtures(self):
        fixture_root = Path(__file__).resolve().parents[1] / "fixtures"
        cues = parse_srt.parse_srt((fixture_root / "representative.srt").read_text())
        annotation = json.loads((fixture_root / "representative.annotation.json").read_text())
        self.assertEqual(len(cues), 2)
        self.assertEqual(validate_annotation.validate(annotation), [])

    def test_renderer_source_lock(self):
        self.assertEqual(
            renderer_adapter.SOURCE_FILES["scripts/render_stream_whiteboard.py"],
            "a476483d5fcd149f685e61963573f081e11e6aff0517f916c44929504534079e",
        )
        self.assertEqual(
            renderer_adapter.SOURCE_FILES["scripts/stream_render.py"],
            "6544d58593642eb9e7056170212dc22ed88b652f5fb7666830b58c8114c5fad0",
        )

    def test_adapter_refuses_existing_paths(self):
        fixture_root = Path(__file__).resolve().parents[1] / "fixtures"
        errors = renderer_adapter.require_new_paths(
            fixture_root / "representative.srt",
            fixture_root,
        )
        self.assertIn("output already exists", errors)
        self.assertIn("work directory already exists", errors)

    def test_render_controls_are_bounded(self):
        fixture_root = Path(__file__).resolve().parents[1] / "fixtures"
        errors, duration, cap = renderer_adapter.validate_render_controls(
            fixture_root / "representative.annotation.json", None, None
        )
        self.assertEqual(errors, [])
        self.assertEqual(duration, 28000)
        self.assertEqual(cap, 1080)
        errors, _, _ = renderer_adapter.validate_render_controls(
            fixture_root / "representative.annotation.json", 500000, 10000
        )
        self.assertTrue(any("120000" in error for error in errors))
        self.assertTrue(any("2160" in error for error in errors))

    def test_safe_transcode_has_no_overwrite_or_delete(self):
        source = inspect.getsource(renderer_adapter.safe_transcode)
        self.assertIn('"-n"', source)
        self.assertNotIn("unlink", source)
        self.assertNotIn('"-y"', source)

    def test_dependency_lock_is_platform_complete(self):
        lock_path = ROOT / "runtime" / "dependency-lock.json"
        lock = json.loads(lock_path.read_text())
        self.assertTrue(lock["complete"])
        self.assertEqual(lock["lock_id"], renderer_adapter.LOCK_ID)
        self.assertTrue(all(item["wheel_sha256"] for item in lock["packages"]))

    def test_missing_and_stale_receipt_fail_closed(self):
        errors = renderer_adapter.validate_receipt({}, ROOT)
        self.assertIn("runtime receipt schema mismatch", errors)
        self.assertIn("runtime receipt is not complete", errors)
        stale = {
            "schema": "paishu-whiteboard-runtime-receipt/v1",
            "lock_id": renderer_adapter.LOCK_ID,
            "status": "complete",
            "source_files": {"scripts/render_stream_whiteboard.py": "stale"},
        }
        errors = renderer_adapter.validate_receipt(stale, ROOT)
        self.assertIn("runtime receipt source hashes mismatch", errors)

    def test_symlink_component_is_rejected(self):
        with mock.patch.object(Path, "is_symlink", return_value=True):
            found = renderer_adapter.symlink_components(Path("fixtures/input.png"))
        self.assertTrue(found)

    def test_source_drift_fails_closed(self):
        fixture_root = Path(__file__).resolve().parents[1] / "fixtures"
        errors = renderer_adapter.verify_source(fixture_root)
        self.assertTrue(any("missing source" in error for error in errors))

    def test_execute_requires_timeout_and_termination_contract(self):
        skill = (ROOT / "SKILL.md").read_text()
        contract = (ROOT / "references" / "runtime-contract.md").read_text()
        step_six = skill.split("6. Before any `--execute`", 1)[1].split("7. QA", 1)[0]
        self.assertIn("references/runtime-contract.md", step_six)
        self.assertIn("caller-selected bounded", step_six)
        required = [
            "bounded wall-clock timeout",
            "terminate the entire adapter process",
            "must not produce or receive a success receipt",
            "partial output as invalid evidence",
            "Never resume",
            "new output path and a new work-directory path",
            "revalidate the renderer source, runtime receipt, dependency, FFmpeg, image",
            "interruption during the exclusive copy",
        ]
        for statement in required:
            self.assertIn(statement, contract)


if __name__ == "__main__":
    unittest.main()
