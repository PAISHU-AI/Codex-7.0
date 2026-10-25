from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest


HANDLER_PATH = Path(__file__).resolve().parents[1] / "promotion_handler.py"
SPEC = importlib.util.spec_from_file_location("promotion_handler", HANDLER_PATH)
assert SPEC and SPEC.loader
HANDLER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HANDLER)


def write(path: Path, text: str, file_mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(file_mode)


class Fixture:
    def __init__(self, base: Path):
        self.project = base / "project"
        self.plan_root = self.project / "plan"
        self.project.mkdir()
        self.plan_root.mkdir()
        self.bound_handler = self.plan_root / "handler" / "promotion_handler.py"
        self.bound_auth_schema = self.plan_root / "handler" / "authorization.schema.json"
        write(self.bound_handler, HANDLER_PATH.read_text(encoding="utf-8"))
        write(self.bound_auth_schema, (HANDLER_PATH.parent / "authorization.schema.json").read_text(encoding="utf-8"))
        self.live = self.project / "Live-sentinel"
        self.current = self.project / "Current-sentinel"
        write(self.live, "live-unchanged\n")
        write(self.current, "current-unchanged\n")

        self.white_source = self.plan_root / "candidates" / "white"
        self.dist_source = self.plan_root / "candidates" / "dist"
        write(self.white_source / "SKILL.md", "---\nname: white\ndescription: test\n---\n")
        write(self.white_source / "scripts" / "tool.py", "print('white')\n")
        write(self.dist_source / "SKILL.md", "---\nname: dist\ndescription: new\n---\n")
        write(self.dist_source / "references" / "method.md", "new method\n")

        self.white_target = self.project / "portable" / "white"
        self.dist_target = self.project / "portable" / "dist"
        write(self.dist_target / "SKILL.md", "---\nname: dist\ndescription: old\n---\n")

        self.derived_sources = []
        self.derived_targets = []
        for index in range(2):
            source = self.plan_root / "derived" / f"manifest-{index}.json"
            target = self.project / "governance" / f"manifest-{index}.json"
            write(source, json.dumps({"value": f"new-{index}"}) + "\n")
            write(target, json.dumps({"value": f"old-{index}"}) + "\n")
            self.derived_sources.append(source)
            self.derived_targets.append(target)

        self.preimages_root = self.plan_root / "preimages"
        self.dist_preimage = self.preimages_root / self.dist_target.relative_to(self.project)
        shutil.copytree(self.dist_target, self.dist_preimage)
        self.derived_preimages = []
        for target in self.derived_targets:
            frozen = self.preimages_root / target.relative_to(self.project)
            frozen.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, frozen)
            frozen.chmod(0o644)
            self.derived_preimages.append(frozen)

        self.cqo_white = self.project / "evidence" / "white.md"
        self.cqo_dist = self.project / "evidence" / "dist.md"
        write(self.cqo_white, "white pass\n")
        write(self.cqo_dist, "dist pass\n")
        self.pass_postgate = self.project / "scripts" / "pass_postgate.py"
        self.fail_postgate = self.project / "scripts" / "fail_postgate.py"
        write(self.pass_postgate, "raise SystemExit(0)\n")
        write(self.fail_postgate, "raise SystemExit(7)\n")

        targets = [
            {
                "kind": "skill-tree",
                "name": "paishu-srt-whiteboard-animation",
                "source": self.white_source.relative_to(self.plan_root).as_posix(),
                "target": self.white_target.relative_to(self.project).as_posix(),
                "operation": "create-exact-tree",
                "precondition": "absent",
                "pre_tree_sha256": None,
                "post_tree_sha256": HANDLER.normalized_tree_hash(self.white_source),
                "post_inventory": HANDLER.tree_inventory(self.white_source),
                "preimage": None,
                "mutation_authority": False,
            },
            {
                "kind": "skill-tree",
                "name": "skill-distillation-pro",
                "source": self.dist_source.relative_to(self.plan_root).as_posix(),
                "target": self.dist_target.relative_to(self.project).as_posix(),
                "operation": "replace-exact-tree",
                "pre_tree_sha256": HANDLER.normalized_tree_hash(self.dist_target),
                "post_tree_sha256": HANDLER.normalized_tree_hash(self.dist_source),
                "pre_inventory": HANDLER.tree_inventory(self.dist_target),
                "post_inventory": HANDLER.tree_inventory(self.dist_source),
                "preimage": self.dist_preimage.relative_to(self.plan_root).as_posix(),
                "preimage_tree_sha256": HANDLER.normalized_tree_hash(self.dist_preimage),
                "mutation_authority": False,
            },
        ]
        for source, target, frozen in zip(self.derived_sources, self.derived_targets, self.derived_preimages):
            targets.append({
                "kind": "derived-file",
                "source": source.relative_to(self.plan_root).as_posix(),
                "target": target.relative_to(self.project).as_posix(),
                "operation": "atomic-replace",
                "pre_sha256": HANDLER.sha_file(target),
                "post_sha256": HANDLER.sha_file(source),
                "bytes": source.stat().st_size,
                "mode": "0o644",
                "preimage": frozen.relative_to(self.plan_root).as_posix(),
                "preimage_sha256": HANDLER.sha_file(frozen),
                "mutation_authority": False,
            })
        preimage_records = [
            {
                "kind": "tree",
                "target": self.dist_target.relative_to(self.project).as_posix(),
                "preimage": self.dist_preimage.relative_to(self.plan_root).as_posix(),
                "tree_sha256": HANDLER.normalized_tree_hash(self.dist_preimage),
                "files": HANDLER.tree_inventory(self.dist_preimage),
            },
            *[
                {
                    "kind": "file",
                    "target": target.relative_to(self.project).as_posix(),
                    "preimage": frozen.relative_to(self.plan_root).as_posix(),
                    "sha256": HANDLER.sha_file(frozen),
                    "bytes": frozen.stat().st_size,
                    "mode": "0o644",
                }
                for target, frozen in zip(self.derived_targets, self.derived_preimages)
            ],
            {"kind": "absent", "target": self.white_target.relative_to(self.project).as_posix(), "preimage": None},
        ]
        self.preimage_manifest = self.preimages_root / "preimages-manifest.json"
        write(self.preimage_manifest, json.dumps({
            "schema": "paishu-promotion-preimages/v1",
            "mutation_authority": False,
            "record_count": len(preimage_records),
            "records": preimage_records,
        }, indent=2) + "\n")
        target_set_sha256 = HANDLER.sha_bytes(HANDLER.canonical(targets))
        self.plan = {
            "schema": "fixture-plan/v1",
            "plan_id": "fixture-plan",
            "mutation_authority": False,
            "authorized_now": False,
            "apply_performed": False,
            "handler": {
                "path": self.bound_handler.relative_to(self.plan_root).as_posix(),
                "sha256": HANDLER.sha_file(self.bound_handler),
                "authorization_schema": self.bound_auth_schema.relative_to(self.plan_root).as_posix(),
                "authorization_schema_sha256": HANDLER.sha_file(self.bound_auth_schema),
                "mutation_authority": False,
            },
            "preimages": {
                "manifest": self.preimage_manifest.relative_to(self.plan_root).as_posix(),
                "manifest_sha256": HANDLER.sha_file(self.preimage_manifest),
                "record_count": len(preimage_records),
                "mutation_authority": False,
            },
            "logical_target_count": len(targets),
            "target_set_sha256": target_set_sha256,
            "targets": targets,
            "source_evidence": {
                "white": {"cqo_pass_evidence": self.cqo_white.relative_to(self.project).as_posix(), "cqo_pass_sha256": HANDLER.sha_file(self.cqo_white)},
                "dist": {"cqo_pass_evidence": self.cqo_dist.relative_to(self.project).as_posix(), "cqo_pass_sha256": HANDLER.sha_file(self.cqo_dist)},
            },
            "validation_assets": [
                {"path": self.pass_postgate.relative_to(self.project).as_posix(), "path_scope": "project", "sha256": HANDLER.sha_file(self.pass_postgate)},
                {"path": self.fail_postgate.relative_to(self.project).as_posix(), "path_scope": "project", "sha256": HANDLER.sha_file(self.fail_postgate)}
            ],
            "check_argv": [
                [sys.executable, self.pass_postgate.relative_to(self.project).as_posix()],
                [sys.executable, "-m", "unittest", "discover", "-p", "test_*.py"]
            ],
            "postgate_argv": [{"argv": [sys.executable, self.pass_postgate.relative_to(self.project).as_posix()], "timeout_seconds": 5}],
        }
        self.plan["plan_sha256"] = HANDLER.sha_bytes(HANDLER.canonical(self.plan))
        self.plan_path = self.plan_root / "promotion-plan.json"
        write(self.plan_path, json.dumps(self.plan, ensure_ascii=False, indent=2) + "\n")
        self.plan_file_sha256 = HANDLER.sha_file(self.plan_path)

    def load(self):
        plan = HANDLER.load_bound_plan(self.plan_path)
        HANDLER.validate_handler_binding(plan, self.bound_handler, self.plan_root)
        return plan

    def snapshot(self):
        return {
            "white": HANDLER.normalized_tree_hash(self.white_target),
            "dist": HANDLER.normalized_tree_hash(self.dist_target),
            "derived": [HANDLER.sha_file(path) for path in self.derived_targets],
            "live": HANDLER.sha_file(self.live),
            "current": HANDLER.sha_file(self.current),
        }

    def authorization(self, handler_sha256: str | None = None):
        path = self.project / "auth.json"
        auth = {
            "schema": HANDLER.AUTH_SCHEMA,
            "approved": True,
            "apply": True,
            "plan_id": self.plan["plan_id"],
            "plan_file_sha256": self.plan_file_sha256,
            "plan_sha256": self.plan["plan_sha256"],
            "target_set_sha256": self.plan["target_set_sha256"],
            "handler_sha256": handler_sha256 or HANDLER.sha_file(self.bound_handler),
            "project_root": str(self.project.resolve()),
            "authorization_flag": HANDLER.confirmation_token(self.plan["plan_sha256"]),
        }
        write(path, json.dumps(auth), 0o600)
        return path


class HandlerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.fixture = Fixture(Path(self.temp.name))

    def tearDown(self):
        self.temp.cleanup()

    def test_check_is_no_write(self):
        before = self.fixture.snapshot()
        result = HANDLER.preflight(self.fixture.load(), self.fixture.plan_root, self.fixture.project)
        after = self.fixture.snapshot()
        self.assertEqual(result["status"], "ready")
        self.assertEqual(before, after)
        self.assertFalse(any(path.name.startswith(".paishu-promotion-") for path in self.fixture.project.iterdir()))

    def test_plan_authorization_and_handler_drift_rejected(self):
        drifted = dict(self.fixture.plan)
        drifted["status"] = "changed-without-new-digest"
        write(self.fixture.plan_path, json.dumps(drifted) + "\n")
        with self.assertRaisesRegex(HANDLER.HandlerError, "embedded plan digest drift"):
            HANDLER.load_bound_plan(self.fixture.plan_path)
        write(self.fixture.plan_path, json.dumps(self.fixture.plan, ensure_ascii=False, indent=2) + "\n")
        self.fixture.plan_file_sha256 = HANDLER.sha_file(self.fixture.plan_path)
        bad_handler_plan = dict(self.fixture.plan)
        bad_handler_plan["handler"] = dict(self.fixture.plan["handler"])
        bad_handler_plan["handler"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(HANDLER.HandlerError, "plan handler drift"):
            HANDLER.validate_handler_binding(bad_handler_plan, self.fixture.bound_handler, self.fixture.plan_root)
        bad_auth = self.fixture.authorization("0" * 64)
        with self.assertRaisesRegex(HANDLER.HandlerError, "authorization artifact binding mismatch"):
            HANDLER.validate_authorization(bad_auth, self.fixture.plan_path, self.fixture.plan, self.fixture.project.resolve(), self.fixture.bound_handler, HANDLER.confirmation_token(self.fixture.plan["plan_sha256"]))
        good_auth = self.fixture.authorization()
        with self.assertRaisesRegex(HANDLER.HandlerError, "authorization flag mismatch"):
            HANDLER.validate_authorization(good_auth, self.fixture.plan_path, self.fixture.plan, self.fixture.project.resolve(), self.fixture.bound_handler, "wrong")
        with self.assertRaisesRegex(HANDLER.HandlerError, "missing"):
            HANDLER.validate_authorization(self.fixture.project / "missing-auth.json", self.fixture.plan_path, self.fixture.plan, self.fixture.project.resolve(), self.fixture.bound_handler, HANDLER.confirmation_token(self.fixture.plan["plan_sha256"]))
        with self.assertRaisesRegex(HANDLER.HandlerError, "validated authorization"):
            HANDLER.apply_transaction(self.fixture.load(), self.fixture.plan_root, self.fixture.project)

    def test_preflight_rejects_mode_hash_and_symlink_drift(self):
        self.fixture.derived_targets[0].chmod(0o600)
        with self.assertRaisesRegex(HANDLER.HandlerError, "mode drift"):
            HANDLER.preflight(self.fixture.load(), self.fixture.plan_root, self.fixture.project)
        self.fixture.derived_targets[0].chmod(0o644)
        write(self.fixture.derived_targets[0], "drift\n")
        with self.assertRaisesRegex(HANDLER.HandlerError, "preimage drift"):
            HANDLER.preflight(self.fixture.load(), self.fixture.plan_root, self.fixture.project)
        self.fixture.derived_targets[0].unlink()
        self.fixture.derived_targets[0].symlink_to(self.fixture.derived_targets[1])
        with self.assertRaisesRegex(HANDLER.HandlerError, "symlink"):
            HANDLER.preflight(self.fixture.load(), self.fixture.plan_root, self.fixture.project)

    def test_apply_success_is_one_bounded_transaction(self):
        auth = self.fixture.authorization()
        HANDLER.validate_authorization(auth, self.fixture.plan_path, self.fixture.plan, self.fixture.project.resolve(), self.fixture.bound_handler, HANDLER.confirmation_token(self.fixture.plan["plan_sha256"]))
        before = self.fixture.snapshot()
        result = HANDLER.apply_transaction(self.fixture.load(), self.fixture.plan_root, self.fixture.project, authorization_validated=True)
        self.assertEqual(result["status"], "applied")
        self.assertEqual(HANDLER.normalized_tree_hash(self.fixture.white_target), self.fixture.plan["targets"][0]["post_tree_sha256"])
        self.assertEqual(HANDLER.normalized_tree_hash(self.fixture.dist_target), self.fixture.plan["targets"][1]["post_tree_sha256"])
        self.assertEqual([HANDLER.sha_file(path) for path in self.fixture.derived_targets], [item["post_sha256"] for item in self.fixture.plan["targets"][2:]])
        self.assertEqual(HANDLER.sha_file(self.fixture.live), before["live"])
        self.assertEqual(HANDLER.sha_file(self.fixture.current), before["current"])

    def test_injected_commit_failure_restores_exact_preimages(self):
        before = self.fixture.snapshot()
        with self.assertRaisesRegex(HANDLER.HandlerError, "injected commit failure"):
            HANDLER.apply_transaction(self.fixture.load(), self.fixture.plan_root, self.fixture.project, authorization_validated=True, test_fail_after=4)
        self.assertEqual(self.fixture.snapshot(), before)
        self.assertFalse(self.fixture.white_target.exists())

    def test_postgate_failure_restores_exact_preimages(self):
        before = self.fixture.snapshot()
        plan = self.fixture.load()
        plan["postgate_argv"] = [{"argv": [sys.executable, self.fixture.fail_postgate.relative_to(self.fixture.project).as_posix()], "timeout_seconds": 5}]
        with self.assertRaisesRegex(HANDLER.HandlerError, "postgate failed"):
            HANDLER.apply_transaction(plan, self.fixture.plan_root, self.fixture.project, authorization_validated=True)
        self.assertEqual(self.fixture.snapshot(), before)
        self.assertFalse(self.fixture.white_target.exists())

    def test_frozen_preimage_drift_is_rejected(self):
        write(self.fixture.derived_preimages[0], "frozen drift\n")
        with self.assertRaisesRegex(HANDLER.HandlerError, "frozen file preimage"):
            HANDLER.preflight(self.fixture.load(), self.fixture.plan_root, self.fixture.project)

    def test_validation_asset_drift_is_rejected(self):
        write(self.fixture.pass_postgate, "raise SystemExit(9)\n")
        with self.assertRaisesRegex(HANDLER.HandlerError, "validation asset"):
            HANDLER.preflight(self.fixture.load(), self.fixture.plan_root, self.fixture.project)


if __name__ == "__main__":
    unittest.main()
