#!/usr/bin/env python3
"""Deterministic synthetic evaluation for live_exact73_executor.py."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import tempfile
from pathlib import Path
from typing import Any, Callable


HERE = Path(__file__).resolve().parent
EXECUTOR_PATH = HERE / "live_exact73_executor.py"
RELATIVE_PATHS = [f"existing/e{index:02d}.md" for index in range(8)] + [f"absent/a{index:03d}.md" for index in range(65)]


def load_executor():
    spec = importlib.util.spec_from_file_location("live_exact73_executor", EXECUTOR_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("executor_load_failed")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


executor = load_executor()


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def write(path: Path, data: bytes, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    os.chmod(path, mode)


def write_json(path: Path, value: dict[str, Any], mode: int = 0o600) -> None:
    write(path, json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n", mode)


class Bomb:
    def __init__(self) -> None:
        self.fired = False

    def __call__(self) -> None:
        if not self.fired:
            self.fired = True
            raise RuntimeError("injected_fault")


class Environment:
    def __init__(self, root: Path, faults: dict[str, Callable[[], None]] | None = None) -> None:
        self.root = root
        self.control = root / "control"
        self.portable = root / "portable"
        self.candidate = root / "candidate"
        self.control.mkdir(mode=0o700)
        self.portable.mkdir(mode=0o700)
        self.candidate.mkdir(mode=0o700)
        self.pre_bytes: dict[str, bytes] = {}
        self.post_bytes: dict[str, bytes] = {}
        self.rows: list[dict[str, Any]] = []
        for index, relative in enumerate(RELATIVE_PATHS):
            candidate_path = self.candidate / relative
            target_path = self.portable / relative
            post = f"candidate-{index}\n".encode()
            source_mode = 0o644 if index % 5 == 0 else 0o600
            write(candidate_path, post, source_mode)
            self.post_bytes[relative] = post
            if index < 8:
                pre = f"pre-{index}\n".encode()
                pre_mode = 0o644 if index == 4 else 0o600
                write(target_path, pre, pre_mode)
                self.pre_bytes[relative] = pre
                precondition = {"kind": "file", "sha256": sha(pre), "mode": pre_mode}
            else:
                target_path.parent.mkdir(parents=True, exist_ok=True)
                precondition = {"kind": "absent"}
            self.rows.append(
                {
                    "relative_path": relative,
                    "source_path": str(candidate_path),
                    "source_sha256": sha(post),
                    "source_mode": source_mode,
                    "source_size": len(post),
                    "target_path": str(target_path),
                    "target_precondition": precondition,
                    "target_postcondition": {"kind": "file", "sha256": sha(post), "mode": source_mode},
                }
            )
        self.target_binding_digest = sha(canonical(self.rows))
        manifest = [
            {"relative_path": row["relative_path"], "sha256": row["source_sha256"], "size": row["source_size"], "mode": row["source_mode"]}
            for row in self.rows
        ]
        self.tree_digest = sha(canonical(manifest))
        self.mirror_plan_file_sha = sha(b"synthetic-mirror-plan-file")
        self.mirror_plan_sha = sha(b"synthetic-mirror-plan")
        self.portable_inventory_sha = sha(b"synthetic-portable-inventory")
        self.live_inventory_sha = sha(b"synthetic-live-inventory")
        plan = {
            "schema_version": "paishu-skill-health/live-memory-exact73-bindings-v1",
            "mirror_plan_file_sha256": self.mirror_plan_file_sha,
            "mirror_plan_sha256": self.mirror_plan_sha,
            "portable_inventory_sha256": self.portable_inventory_sha,
            "live_inventory_sha256": self.live_inventory_sha,
            "target_count": 73,
            "existing_target_count": 8,
            "absent_target_count": 65,
            "terminal_target_index": 72,
            "terminal_target_precondition": "absent",
            "source_set_digest": self.tree_digest,
            "target_binding_digest": self.target_binding_digest,
            "targets": self.rows,
            "mutation_authority": False,
        }
        self.plan = self.control / "bindings.json"
        write_json(self.plan, plan)
        self.plan_sha = sha(self.plan.read_bytes())
        self.contract = self.control / "apply-contract.json"
        contract_body = {
            "schema_version": executor.CONTRACT_SCHEMA,
            "executor_sha256": executor.executor_sha256(),
            "bindings_sha256": self.plan_sha,
            "mirror_plan_file_sha256": self.mirror_plan_file_sha,
            "mirror_plan_sha256": self.mirror_plan_sha,
            "source_set_digest": self.tree_digest,
            "target_binding_digest": self.target_binding_digest,
            "portable_inventory_sha256": self.portable_inventory_sha,
            "live_inventory_sha256": self.live_inventory_sha,
            "target_count": 73,
            "existing_target_count": 8,
            "absent_target_count": 65,
            "terminal_absent_target_index": 72,
            "precommit_compensation_required": True,
            "post_terminal_commit_rollback_allowed": False,
            "real_target_scope": "live-memory-mirror-exact73",
            "precommit_absent_compensation_removal_required": True,
            "approval_text_binding_required": True,
            "approval_text_mode": "0600",
            "approval_text_contains_frozen_bindings": True,
        }
        self.contract_digest = sha(canonical(contract_body))
        write_json(self.contract, {**contract_body, "contract_digest": self.contract_digest})
        self.contract_sha = sha(self.contract.read_bytes())
        self.approval_text = self.control / "approval-text.txt"
        approval_text = (
            "批准使用 "
            + executor.executor_sha256()
            + " contract "
            + self.contract_sha
            + " digest "
            + self.contract_digest
            + " bindings "
            + self.plan_sha
            + " mirror-plan-file "
            + self.mirror_plan_file_sha
            + " mirror-plan "
            + self.mirror_plan_sha
            + " source-set "
            + self.tree_digest
            + " target-binding "
            + self.target_binding_digest
            + " portable-inventory "
            + self.portable_inventory_sha
            + " live-inventory "
            + self.live_inventory_sha
            + "，由 Canonical Portable 同步到 Live；不授权 Current。\n"
        ).encode("utf-8")
        write(self.approval_text, approval_text, 0o600)
        self.approval_text_sha = sha(approval_text)
        self.authorization = self.control / "authorization.json"
        authorization = {
            "schema_version": executor.AUTH_SCHEMA,
            "approved": True,
            "platform_permission_verified": True,
            "approval_is_identity_authentication": False,
            "executor_sha256": executor.executor_sha256(),
            "apply_contract_sha256": self.contract_sha,
            "apply_contract_digest": self.contract_digest,
            "bindings_sha256": self.plan_sha,
            "mirror_plan_file_sha256": self.mirror_plan_file_sha,
            "mirror_plan_sha256": self.mirror_plan_sha,
            "source_set_digest": self.tree_digest,
            "target_binding_digest": self.target_binding_digest,
            "portable_inventory_sha256": self.portable_inventory_sha,
            "live_inventory_sha256": self.live_inventory_sha,
            "targets": [row["target_path"] for row in self.rows],
            "approval_text_path": str(self.approval_text),
            "approval_text_sha256": self.approval_text_sha,
        }
        write_json(self.authorization, authorization)
        self.receipt = self.control / "receipt.json"
        self.config = {
            "plan_path": str(self.plan),
            "portable_root": str(self.portable),
            "candidate_root": str(self.candidate),
            "control_root": str(self.control),
            "lock_path": str(self.control / "transaction.lock"),
            "expected_plan_sha256": self.plan_sha,
            "expected_plan_digest": self.mirror_plan_sha,
            "expected_candidate_tree_digest": self.tree_digest,
            "expected_target_binding_digest": self.target_binding_digest,
            "expected_mirror_plan_file_sha256": self.mirror_plan_file_sha,
            "expected_portable_inventory_sha256": self.portable_inventory_sha,
            "expected_live_inventory_sha256": self.live_inventory_sha,
            "faults": faults or {},
        }
        executor.configure_for_test(self.config)

    def close(self) -> None:
        executor.reset_test_config()

    def apply(self) -> dict[str, Any]:
        return executor.apply(self.contract, self.authorization, self.receipt)

    def assert_prestate(self) -> None:
        for index, row in enumerate(self.rows):
            path = Path(row["target_path"])
            if index < 8:
                assert path.read_bytes() == self.pre_bytes[row["relative_path"]]
                assert stat.S_IMODE(os.lstat(path).st_mode) == row["target_precondition"]["mode"]
            else:
                assert not path.exists() and not path.is_symlink()
        assert not list(self.portable.rglob("*.exact73-*"))
        assert not list(self.portable.rglob("*.restore-*"))

    def assert_poststate(self) -> None:
        for row in self.rows:
            path = Path(row["target_path"])
            assert path.read_bytes() == self.post_bytes[row["relative_path"]]
            assert stat.S_IMODE(os.lstat(path).st_mode) == row["source_mode"]


def in_environment(case: Callable[[Environment], None], faults: dict[str, Callable[[], None]] | None = None) -> None:
    with tempfile.TemporaryDirectory(prefix="paishu-exact73-eval-") as temp:
        env = Environment(Path(temp).resolve(), faults=faults)
        try:
            case(env)
        finally:
            env.close()


def expect_failure(callable_: Callable[[], Any]) -> None:
    try:
        callable_()
    except Exception:
        return
    raise AssertionError("expected failure")


def case_inspect(env: Environment) -> None:
    result = executor.inspect()
    assert result["ok"] and result["mutation_performed"] is False and result["target_count"] == 73
    env.assert_prestate()


def case_apply(env: Environment) -> None:
    result = env.apply()
    assert result["state"] == "COMMITTED" and result["mutation_count"] == 73
    env.assert_poststate()


def case_verify(env: Environment) -> None:
    env.apply()
    result = executor.verify(env.contract, env.authorization, env.receipt)
    assert result["state"] == "COMMITTED"
    env.assert_poststate()


def case_recover_committed(env: Environment) -> None:
    env.apply()
    result = executor.recover(env.contract, env.authorization, env.receipt)
    assert result["state"] == "COMMITTED"
    env.assert_poststate()


def case_post_modes(env: Environment) -> None:
    env.apply()
    env.assert_poststate()


def case_receipt_integrity(env: Environment) -> None:
    env.apply()
    assert stat.S_IMODE(os.lstat(env.receipt).st_mode) == 0o600
    receipt = executor.load_receipt(env.receipt)
    assert receipt["state"] == "COMMITTED" and receipt["done"] == list(range(73))
    assert receipt["approval_text_path"] == str(env.approval_text)
    assert receipt["approval_text_sha256"] == env.approval_text_sha


def case_plan_drift(env: Environment) -> None:
    env.plan.write_bytes(env.plan.read_bytes() + b" ")
    expect_failure(executor.inspect)
    env.assert_prestate()


def case_candidate_drift(env: Environment) -> None:
    path = Path(env.rows[0]["source_path"])
    write(path, b"drift\n", env.rows[0]["source_mode"])
    expect_failure(executor.inspect)
    env.assert_prestate()


def case_prehash_drift(env: Environment) -> None:
    write(Path(env.rows[0]["target_path"]), b"drift\n", 0o600)
    expect_failure(env.apply)
    assert not env.receipt.exists()


def case_absent_target_exists(env: Environment) -> None:
    write(Path(env.rows[72]["target_path"]), b"unexpected\n", 0o600)
    expect_failure(env.apply)
    assert not env.receipt.exists()


def case_auth_mode(env: Environment) -> None:
    os.chmod(env.authorization, 0o644)
    expect_failure(env.apply)
    env.assert_prestate()


def case_auth_binding(env: Environment) -> None:
    value = json.loads(env.authorization.read_text())
    value["targets"] = value["targets"][:-1]
    write_json(env.authorization, value)
    expect_failure(env.apply)
    env.assert_prestate()


def case_relative_contract_path(env: Environment) -> None:
    expect_failure(lambda: executor.validate_contract(Path("apply-contract.json")))
    env.assert_prestate()


def case_receipt_tamper(env: Environment) -> None:
    env.apply()
    value = json.loads(env.receipt.read_text())
    value["mutation_count"] += 1
    write_json(env.receipt, value)
    expect_failure(lambda: executor.load_receipt(env.receipt))
    env.assert_poststate()


def case_approval_field_missing(env: Environment) -> None:
    value = json.loads(env.authorization.read_text())
    value.pop("approval_text_sha256")
    write_json(env.authorization, value)
    expect_failure(env.apply)
    env.assert_prestate()


def case_approval_hash_mismatch(env: Environment) -> None:
    write(env.approval_text, env.approval_text.read_bytes() + b"drift\n", 0o600)
    expect_failure(env.apply)
    env.assert_prestate()


def case_approval_relative_path(env: Environment) -> None:
    value = json.loads(env.authorization.read_text())
    value["approval_text_path"] = "approval-text.txt"
    write_json(env.authorization, value)
    expect_failure(env.apply)
    env.assert_prestate()


def case_approval_wrong_mode(env: Environment) -> None:
    os.chmod(env.approval_text, 0o644)
    expect_failure(env.apply)
    env.assert_prestate()


def case_approval_missing_binding_literal(env: Environment) -> None:
    incomplete = b"Canonical Portable; no frozen hashes; \xe4\xb8\x8d\xe6\x8e\x88\xe6\x9d\x83Live; Current.\n"
    write(env.approval_text, incomplete, 0o600)
    value = json.loads(env.authorization.read_text())
    value["approval_text_sha256"] = sha(incomplete)
    write_json(env.authorization, value)
    expect_failure(env.apply)
    env.assert_prestate()


def case_approval_symlink(env: Environment) -> None:
    other = env.control / "approval-other.txt"
    write(other, env.approval_text.read_bytes(), 0o600)
    env.approval_text.unlink()
    env.approval_text.symlink_to(other)
    expect_failure(env.apply)
    env.assert_prestate()


def case_approval_hardlink(env: Environment) -> None:
    os.link(env.approval_text, env.control / "approval-hardlink.txt")
    expect_failure(env.apply)
    env.assert_prestate()


def case_candidate_symlink(env: Environment) -> None:
    path = Path(env.rows[0]["source_path"])
    other = path.with_name("other.md")
    write(other, env.post_bytes[env.rows[0]["relative_path"]], 0o600)
    path.unlink()
    path.symlink_to(other)
    expect_failure(executor.inspect)
    env.assert_prestate()


def case_target_parent_symlink(env: Environment) -> None:
    directory = env.portable / "existing"
    moved = env.portable / "existing_real"
    directory.rename(moved)
    directory.symlink_to(moved, target_is_directory=True)
    expect_failure(env.apply)


def fault_case(hook: str, expect_terminal: bool = False) -> Callable[[Environment], None]:
    def run(env: Environment) -> None:
        expect_failure(env.apply)
        receipt = executor.load_receipt(env.receipt)
        if expect_terminal:
            assert receipt["state"] == "SETTLEMENT_REQUIRED"
            env.assert_poststate()
        else:
            assert receipt["state"] == "COMPENSATED"
            env.assert_prestate()
    run.__name__ = hook
    return run


CASES: list[tuple[str, str, Callable[[Environment], None], dict[str, Callable[[], None]] | None]] = [
    ("P01", "positive", case_inspect, None),
    ("P02", "positive", case_apply, None),
    ("P03", "positive", case_verify, None),
    ("P04", "positive", case_recover_committed, None),
    ("P05", "positive", case_post_modes, None),
    ("P06", "positive", case_receipt_integrity, None),
    ("N01", "negative", case_plan_drift, None),
    ("N02", "negative", case_candidate_drift, None),
    ("N03", "negative", case_prehash_drift, None),
    ("N04", "negative", case_absent_target_exists, None),
    ("N05", "negative", case_auth_mode, None),
    ("N06", "negative", case_auth_binding, None),
    ("N07", "negative", case_relative_contract_path, None),
    ("N08", "negative", case_receipt_tamper, None),
    ("N09", "negative", case_approval_field_missing, None),
    ("N10", "negative", case_approval_hash_mismatch, None),
    ("N11", "negative", case_approval_relative_path, None),
    ("N12", "negative", case_approval_wrong_mode, None),
    ("N13", "negative", case_approval_missing_binding_literal, None),
    ("A01", "adversarial", case_candidate_symlink, None),
    ("A02", "adversarial", case_target_parent_symlink, None),
    ("A03", "adversarial", fault_case("after_intent_3"), {"after_intent_3": Bomb()}),
    ("A04", "adversarial", fault_case("after_replace_2"), {"after_replace_2": Bomb()}),
    ("A05", "adversarial", fault_case("after_replace_6"), {"after_replace_6": Bomb()}),
    ("A06", "adversarial", fault_case("after_intent_12"), {"after_intent_12": Bomb()}),
    ("A07", "adversarial", case_approval_symlink, None),
    ("A08", "adversarial", case_approval_hardlink, None),
    ("A09", "adversarial", fault_case("after_replace_12"), {"after_replace_12": Bomb()}),
    ("A10", "adversarial", fault_case("after_replace_71"), {"after_replace_71": Bomb()}),
    ("A11", "adversarial", fault_case("after_replace_72", expect_terminal=True), {"after_replace_72": Bomb()}),
]


def run_evaluation() -> dict[str, Any]:
    results = []
    for case_id, category, case, faults in CASES:
        passed = True
        error_class = None
        try:
            in_environment(case, faults=faults)
        except Exception as exc:
            passed = False
            error_class = type(exc).__name__
            executor.reset_test_config()
        results.append({"id": case_id, "category": category, "passed": passed, "error_class": error_class})
    counts = {
        category: sum(row["category"] == category for row in results)
        for category in ("positive", "negative", "adversarial")
    }
    passed_counts = {
        category: sum(row["category"] == category and row["passed"] for row in results)
        for category in counts
    }
    return {
        "schema_version": "paishu-skill-health/live-memory-exact73-executor-evaluation-v1",
        "executor_sha256": executor.executor_sha256(),
        "case_count": len(results),
        "counts": counts,
        "passed_counts": passed_counts,
        "failed": sum(not row["passed"] for row in results),
        "status": "PASS" if all(row["passed"] for row in results) else "FAIL",
        "real_portable_writes": 0,
        "real_live_writes": 0,
        "real_current_writes": 0,
        "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run_evaluation()
    if args.output.exists() or args.output.is_symlink():
        raise SystemExit("output_exists")
    write_json(args.output, result, 0o600)
    print(json.dumps({key: result[key] for key in ("status", "case_count", "counts", "passed_counts", "failed")}, sort_keys=True))


if __name__ == "__main__":
    main()
