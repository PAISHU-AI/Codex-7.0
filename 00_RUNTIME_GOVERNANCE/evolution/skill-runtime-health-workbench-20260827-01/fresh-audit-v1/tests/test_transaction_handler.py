from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HANDLER_PATH = ROOT / "handler/multi_target_transaction.py"
SPEC = importlib.util.spec_from_file_location("fresh_handler", HANDLER_PATH)
assert SPEC and SPEC.loader
HANDLER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HANDLER)


def digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


class TransactionHandlerTests(unittest.TestCase):
    def make_fixture(self, root: Path, count: int = 3):
        packet = root / "packet"
        project = root / "project"
        packet.mkdir(); project.mkdir()
        targets = []
        for index in range(count):
            target = project / f"f{index}.txt"
            source = packet / f"post{index}.txt"
            target.write_bytes(f"pre-{index}".encode()); source.write_bytes(f"post-{index}".encode())
            targets.append({"target": target.name, "source": source.name, "target_realpath": str(target.resolve()), "pre_sha256": digest(target.read_bytes()), "post_sha256": digest(source.read_bytes()), "mode": "0644"})
        subject = {"schema": HANDLER.PLAN_SCHEMA, "transaction_id": "fault-test", "mutation_authority": False, "approved": False, "apply_performed": False, "targets": targets, "target_set_sha256": digest(HANDLER.canonical(targets))}
        plan = {**subject, "plan_sha256": digest(HANDLER.canonical(subject))}
        plan_path = packet / "plan.json"; plan_path.write_text(json.dumps(plan))
        return packet, project, plan_path, plan

    def test_preflight_rejects_any_target_drift_before_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            packet, project, plan_path, plan = self.make_fixture(Path(tmp))
            (project / "f2.txt").write_text("drift")
            with self.assertRaises(HANDLER.TransactionError):
                HANDLER.preflight(HANDLER.read_plan(plan_path), packet, project)
            self.assertEqual((project / "f0.txt").read_text(), "pre-0")

    def test_authorization_requires_mode_0600_and_exact_binding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            packet, project, plan_path, plan = self.make_fixture(Path(tmp))
            auth = packet / "auth.json"; auth.write_text("{}")
            os.chmod(auth, 0o644)
            with self.assertRaises(HANDLER.TransactionError):
                HANDLER.validate_auth(auth, plan_path, plan, HANDLER_PATH, project, "wrong")

    def test_fault_after_each_commit_rolls_back_every_target_and_leaves_no_residue(self) -> None:
        for fault in range(3):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                packet, project, plan_path, plan = self.make_fixture(Path(tmp))
                prepared = HANDLER.preflight(HANDLER.read_plan(plan_path), packet, project)
                with self.assertRaises(HANDLER.TransactionError):
                    HANDLER.apply_transaction(prepared, "fault-test", inject_after=fault)
                self.assertEqual([p.read_text() for p in sorted(project.glob("f*.txt"))], ["pre-0", "pre-1", "pre-2"])
                self.assertEqual([p.name for p in project.iterdir() if p.name.startswith(".")], [])

    def test_success_changes_all_targets_and_leaves_no_residue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            packet, project, plan_path, plan = self.make_fixture(Path(tmp))
            HANDLER.apply_transaction(HANDLER.preflight(HANDLER.read_plan(plan_path), packet, project), "success")
            self.assertEqual([p.read_text() for p in sorted(project.glob("f*.txt"))], ["post-0", "post-1", "post-2"])
            self.assertEqual([p.name for p in project.iterdir() if p.name.startswith(".")], [])


if __name__ == "__main__":
    unittest.main()
