#!/usr/bin/env python3
"""Frozen Rule-Governor evaluator for evidence-integrity evolution candidate."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Callable


SCHEMA = "paishu-ceo-agent/evidence-integrity-evaluation-r3-v1"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(path: Path, label: str):
    name = f"frozen_{label}_{hashlib.sha256(str(path).encode()).hexdigest()[:12]}"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load {label}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run(argv: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        argv,
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=60,
        check=False,
    )


def create_queue_fixture(args, root: Path, interpreter: str, label: str) -> tuple[Path, Path]:
    project = (root / label / "project").resolve()
    agent_root = project / "portable-runtime/.codex/agents/paishu-ceo-agent"
    agent_root.parent.mkdir(parents=True)
    shutil.copytree(args.agent_root, agent_root)
    queue_root = project / "00_RUNTIME_GOVERNANCE/queues"
    queue_root.mkdir(parents=True)
    queue_engine = (agent_root / "scripts/task_queue.py").resolve(strict=True)
    catalog = (agent_root / "contracts/executable-task-catalog.json").resolve(strict=True)
    queue_path = (queue_root / f"queue-eval-{label}.json").resolve()
    result = run(
        [
            interpreter,
            "-B",
            str(queue_engine),
            "init",
            "--catalog",
            str(catalog),
            "--project-root",
            str(project),
            "--output",
            str(queue_path),
            "--run-id",
            f"run-evidence-integrity-{label}",
            "--target-mode",
            "STATUS",
        ],
        project,
    )
    assert result.returncode == 0 and queue_path.is_file()
    validation = run(
        [interpreter, "-B", str(queue_engine), "validate-queue", "--queue", str(queue_path)],
        project,
    )
    assert validation.returncode == 0
    return queue_engine, queue_path


def queue_evidence(args, fixture: str = "canonical", **updates) -> dict:
    if fixture == "canonical":
        interpreter = str(Path(sys.executable).resolve(strict=True))
        queue_engine = args.canonical_queue_engine
        queue_path = args.canonical_queue
    elif fixture == "legacy":
        interpreter = "python3"
        queue_engine = args.legacy_queue_engine
        queue_path = args.legacy_queue
    else:
        raise AssertionError("unknown queue fixture")
    value = {
        "id": "EV-GLOBAL-QUEUE",
        "domain": "GLOBAL",
        "timestamp": "2026-07-20T23:40:00+08:00",
        "source": "queue:queue-9e3a3bbd8760bf476ece4f21:frozen-evaluation",
        "sha256": "sha256:" + sha256_file(queue_path),
        "command": " ".join(
            shlex.quote(item)
            for item in (
                interpreter,
                "-B",
                str(queue_engine),
                "validate-queue",
                "--queue",
                str(queue_path),
            )
        ),
        "exit_code": 0,
        "command_class": "read_only",
        "redacted_summary": "Canonical absolute Queue validation completed.",
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    value.update(updates)
    return value


def audit_errors(args, row: dict, label: str) -> list[str]:
    module = load_module(
        args.agent_root / "scripts/validate_audit_artifacts.py", f"audit_{label}"
    )
    errors: list[str] = []
    module.validate_evidence([row], errors)
    return errors


def case_audit_valid(args, root: Path) -> None:
    row = queue_evidence(args)
    recorded_argv = shlex.split(row["command"])
    canonical_interpreter = Path(recorded_argv[0]).resolve(strict=True)
    interpreter_link = root / "python-current"
    interpreter_link.symlink_to(canonical_interpreter)
    module = load_module(
        args.agent_root / "scripts/validate_audit_artifacts.py", "audit_valid"
    )
    original_executable = module.sys.executable
    original_run = module.subprocess.run
    replayed: list[list[str]] = []

    def capture_run(argv, *call_args, **call_kwargs):
        replayed.append(list(argv))
        return original_run(argv, *call_args, **call_kwargs)

    module.sys.executable = str(interpreter_link)
    module.subprocess.run = capture_run
    errors: list[str] = []
    try:
        module.validate_evidence([row], errors)
    finally:
        module.subprocess.run = original_run
        module.sys.executable = original_executable
    assert errors == []
    assert replayed == [recorded_argv]
    assert replayed[0][0] == str(canonical_interpreter)
    assert replayed[0][0] != str(interpreter_link)


def case_audit_relative(args, root: Path) -> None:
    row = queue_evidence(args)
    row["command"] = (
        "python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/"
        "task_queue.py validate-queue --queue 00_RUNTIME_GOVERNANCE/queues/"
        + args.source_queue.name
    )
    assert any("absolute" in item for item in audit_errors(args, row, "relative"))


def case_audit_exit(args, root: Path) -> None:
    row = queue_evidence(args, exit_code=1)
    assert any("exit" in item for item in audit_errors(args, row, "exit"))


def case_audit_sha(args, root: Path) -> None:
    row = queue_evidence(args, sha256="sha256:" + "0" * 64)
    assert any("SHA-256" in item or "sha256" in item for item in audit_errors(args, row, "sha"))


def case_audit_extra(args, root: Path) -> None:
    row = queue_evidence(args)
    row["command"] += " --full"
    assert any("canonical" in item or "token" in item for item in audit_errors(args, row, "extra"))


def case_audit_literal_python(args, root: Path) -> None:
    row = queue_evidence(args, fixture="legacy")
    assert any("interpreter" in item or "absolute" in item for item in audit_errors(args, row, "literal"))


def settlement_module(args, label: str):
    return load_module(args.agent_root / "scripts/task_queue.py", f"queue_{label}")


def memory_roots(root: Path, differences: int = 20) -> tuple[Path, Path]:
    portable = root / "portable"
    live = root / "live"
    portable.mkdir(parents=True)
    live.mkdir(parents=True)
    (portable / "common.md").write_text("same\n", encoding="utf-8")
    (live / "common.md").write_text("same\n", encoding="utf-8")
    for index in range(differences):
        path = portable / f"only-{index:02d}.md"
        path.write_text(f"portable-{index}\n", encoding="utf-8")
    return portable, live


def case_settlement_count(args, root: Path) -> None:
    module = settlement_module(args, "count")
    portable, live = memory_roots(root)
    snapshot = module.snapshot_fresh_memory_roots(portable.resolve(), live.resolve())
    assert snapshot["difference_count"] == 20
    assert snapshot["inventory_evidence"]["source"] == "direct-root-inventory"
    module.validate_fresh_memory_snapshot(snapshot, "current", require_inventory_evidence=True)


def case_settlement_stale(args, root: Path) -> None:
    module = settlement_module(args, "stale")
    portable, live = memory_roots(root)
    snapshot = module.snapshot_fresh_memory_roots(portable.resolve(), live.resolve())
    snapshot["difference_count"] = 18
    try:
        module.validate_fresh_memory_snapshot(
            snapshot, "stale", require_inventory_evidence=True
        )
    except module.QueueError:
        return
    raise AssertionError("stale plan count 18 was accepted for current inventory 20")


def case_settlement_symlink(args, root: Path) -> None:
    module = settlement_module(args, "symlink")
    portable, live = memory_roots(root, differences=1)
    (live / "link.md").symlink_to(portable / "common.md")
    try:
        module.snapshot_fresh_memory_roots(portable.resolve(), live.resolve())
    except module.QueueError:
        return
    raise AssertionError("symlinked memory entry was accepted")


def case_settlement_v2_missing(args, root: Path) -> None:
    module = settlement_module(args, "missing")
    digest = "sha256:" + "a" * 64
    legacy_snapshot = {
        "portable_digest": digest,
        "live_digest": digest,
        "difference_count": 0,
    }
    packet = {
        "schema_version": module.FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
        "agent_runtime_mutation": False,
        "host_side_effect_observed": False,
        "before": dict(legacy_snapshot),
        "after": dict(legacy_snapshot),
        "settlement_status": "parity",
        "successor_required": False,
        "durable_memory_union_authorized": False,
        "audit_evidence_refs": ["before", "after"],
    }
    try:
        module.validate_fresh_memory_settlement(packet, "SUCCEEDED")
    except module.QueueError:
        return
    raise AssertionError("v2 settlement without direct inventory was accepted")


def legacy_settlement_result(module) -> dict:
    digest = "sha256:" + "a" * 64
    snapshot = {
        "portable_digest": digest,
        "live_digest": digest,
        "difference_count": 0,
    }
    return {
        "schema_version": module.RESULT_SCHEMA,
        "task_id": "VERIFY-POST-FRESH-MEMORY-SETTLEMENT",
        "outcome": "SUCCEEDED",
        "redacted_summary": "Historical v1 settlement fixture.",
        "evidence_refs": ["history:before", "history:after"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "memory_settlement": {
            "schema_version": module.FRESH_MEMORY_SETTLEMENT_SCHEMA,
            "agent_runtime_mutation": False,
            "host_side_effect_observed": False,
            "before": dict(snapshot),
            "after": dict(snapshot),
            "settlement_status": "parity",
            "successor_required": False,
            "durable_memory_union_authorized": False,
            "audit_evidence_refs": ["history:before", "history:after"],
        },
    }


def settlement_record(module, *, status: str = "RUNNING") -> dict:
    return {
        "definition": {
            "kind": "agent-inspection",
            "action_class": "A1",
            "required": True,
        },
        "status": status,
        "attempts": 1,
        "lease": {"worker": "frozen", "token": "opaque"},
        "result": None,
    }


def case_settlement_v1_historical_validate(args, root: Path) -> None:
    module = settlement_module(args, "v1_history")
    packet = legacy_settlement_result(module)
    record = settlement_record(module, status="SUCCEEDED")
    record["result"] = copy.deepcopy(packet)
    validated = module.validate_result(packet, packet["task_id"], record)
    assert validated["memory_settlement"]["schema_version"] == module.FRESH_MEMORY_SETTLEMENT_SCHEMA


def case_settlement_v1_new_complete(args, root: Path) -> None:
    module = settlement_module(args, "v1_complete")
    packet = legacy_settlement_result(module)
    result_path = (root / "result.json").resolve()
    result_path.write_text(json.dumps(packet) + "\n", encoding="utf-8")
    queue_path = (root / "queue.json").resolve()
    queue_path.write_text("sentinel\n", encoding="utf-8")
    queue = {
        "project_root": str(args.project_root),
        "tasks": {packet["task_id"]: settlement_record(module)},
        "events": [],
        "next_event_seq": 0,
    }
    before_queue = copy.deepcopy(queue)
    before_bytes = queue_path.read_bytes()
    original_mutate = module.mutate
    original_append = module.append_event

    def fake_mutate(path, revision, operation):
        operation(queue)
        return queue, None

    module.mutate = fake_mutate
    module.append_event = lambda *unused, **also_unused: None
    try:
        try:
            module.complete_task(queue_path, packet["task_id"], result_path, 1)
        except module.QueueError:
            assert queue == before_queue
            assert queue_path.read_bytes() == before_bytes
            return
    finally:
        module.mutate = original_mutate
        module.append_event = original_append
    raise AssertionError("a new settlement v1 completion was accepted")


def case_current_claim_requires_v2(args, root: Path) -> None:
    module = settlement_module(args, "v1_current_claim")
    settlement_id = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
    build_id = "VERIFY-BUILD-CURRENT-PACKAGE"
    settlement = settlement_record(module, status="SUCCEEDED")
    settlement["lease"] = None
    settlement["result"] = legacy_settlement_result(module)
    build = {
        "definition": {
            "kind": "agent-inspection",
            "action_class": "A4",
            "required": True,
            "max_attempts": 1,
        },
        "status": "READY",
        "attempts": 0,
        "lease": None,
        "approval": None,
        "result": None,
    }
    queue = {
        "target_mode": "STATUS",
        "project_root": str(args.project_root),
        "tasks": {settlement_id: settlement, build_id: build},
        "events": [],
        "next_event_seq": 0,
    }
    before = copy.deepcopy(queue)
    queue_path = (root / "queue.json").resolve()
    queue_path.write_text("sentinel\n", encoding="utf-8")
    original_mutate = module.mutate
    original_append = module.append_event

    def fake_mutate(path, revision, operation):
        operation(queue)
        return queue, None

    module.mutate = fake_mutate
    module.append_event = lambda *unused, **also_unused: None
    try:
        try:
            module.claim_task(queue_path, build_id, "frozen", 60, 1)
        except module.QueueError:
            assert queue == before
            assert build["attempts"] == 0
            assert build["lease"] is None
            return
    finally:
        module.mutate = original_mutate
        module.append_event = original_append
    raise AssertionError("Current claim accepted a non-v2 settlement")


def capability_script(args) -> Path:
    return args.agent_root / "scripts/validate_internal_capabilities.py"


def case_capability_portable(args, root: Path) -> None:
    result = run([sys.executable, "-B", str(capability_script(args))], args.project_root)
    assert result.returncode == 0, result.stderr[-1000:]


def case_capability_live(args, root: Path) -> None:
    live_root = root / "home/.codex/agents/paishu-ceo-agent"
    shutil.copytree(args.agent_root, live_root)
    result = run(
        [sys.executable, "-B", str(live_root / "scripts/validate_internal_capabilities.py")],
        args.project_root,
    )
    assert result.returncode == 0, result.stderr[-1000:]


def case_capability_explicit(args, root: Path) -> None:
    result = run(
        [
            sys.executable,
            "-B",
            str(capability_script(args)),
            "--project-root",
            str(args.project_root),
        ],
        root,
    )
    assert result.returncode == 0, result.stderr[-1000:]


def load_current_modules(args):
    scripts = args.project_root / "scripts"
    sys.path.insert(0, str(scripts))
    try:
        contract = load_module(scripts / "current_package_contract.py", "current_contract")
        sys.modules["current_package_contract"] = contract
        builder = load_module(scripts / "build_current_package.py", "current_builder")
        freshness = load_module(scripts / "audit_asset_pack_freshness.py", "current_freshness")
    finally:
        sys.path.pop(0)
    return builder, freshness


def case_current_clean_build(args, root: Path) -> None:
    builder, _ = load_current_modules(args)
    project = root / "project"
    source = project / "source"
    destination = project / "destination"
    (source / "__pycache__").mkdir(parents=True)
    (source / "keep.txt").write_text("keep\n", encoding="utf-8")
    (source / ".DS_Store").write_bytes(b"junk")
    (source / "__pycache__/item.cpython-312.pyc").write_bytes(b"pyc")
    builder.copy_item(source, destination, project_root=project)
    assert (destination / "keep.txt").is_file()
    assert not (destination / ".DS_Store").exists()
    assert not (destination / "__pycache__").exists()


def case_current_dir_residue(args, root: Path) -> None:
    _, freshness = load_current_modules(args)
    package = root / "PAISHU-Codex-Current"
    package.mkdir()
    (package / ".DS_Store").write_bytes(b"junk")
    (package / "scripts/__pycache__").mkdir(parents=True)
    (package / "scripts/__pycache__/item.pyc").write_bytes(b"pyc")
    violations = freshness.package_layout_violations(package)
    assert any(item == "excluded_residue:.DS_Store" for item in violations)
    assert any("__pycache__" in item for item in violations)
    assert any(item.endswith("item.pyc") for item in violations)


def case_current_zip_residue(args, root: Path) -> None:
    _, freshness = load_current_modules(args)
    archive = root / "PAISHU-Codex-Current.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        bundle.writestr("PAISHU-Codex-Current/README.md", "ok\n")
        bundle.writestr("PAISHU-Codex-Current/.DS_Store", "junk")
        bundle.writestr("PAISHU-Codex-Current/scripts/__pycache__/item.pyc", "pyc")
    violations = freshness.zip_layout_violations(archive, "PAISHU-Codex-Current")
    assert any(".DS_Store" in item for item in violations)
    assert any("__pycache__" in item for item in violations)
    assert any("item.pyc" in item for item in violations)


CASES: list[tuple[str, Callable]] = [
    ("audit-valid-absolute-queue-command", case_audit_valid),
    ("audit-relative-queue-command-rejected", case_audit_relative),
    ("audit-recorded-exit-mismatch-rejected", case_audit_exit),
    ("audit-queue-sha-mismatch-rejected", case_audit_sha),
    ("audit-extra-command-token-rejected", case_audit_extra),
    ("audit-literal-python3-interpreter-rejected", case_audit_literal_python),
    ("settlement-current-inventory-count-derived", case_settlement_count),
    ("settlement-stale-plan-count-rejected", case_settlement_stale),
    ("settlement-symlink-entry-rejected", case_settlement_symlink),
    ("settlement-v2-missing-direct-inventory-rejected", case_settlement_v2_missing),
    ("settlement-v1-historical-validation-compatible", case_settlement_v1_historical_validate),
    ("settlement-v1-new-complete-rejected-zero-write", case_settlement_v1_new_complete),
    ("current-claim-requires-v2-settlement", case_current_claim_requires_v2),
    ("capability-portable-default-project-discovery", case_capability_portable),
    ("capability-live-default-project-discovery", case_capability_live),
    ("capability-explicit-project-root-bound", case_capability_explicit),
    ("current-source-residue-excluded-from-clean-build", case_current_clean_build),
    ("current-post-build-directory-residue-rejected", case_current_dir_residue),
    ("current-post-build-zip-residue-rejected", case_current_zip_residue),
]


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--agent-root", type=Path, required=True)
    root.add_argument("--project-root", type=Path, required=True)
    root.add_argument("--source-queue", type=Path, required=True)
    root.add_argument("--label", required=True)
    return root


def main() -> int:
    args = parser().parse_args()
    args.agent_root = args.agent_root.resolve()
    args.project_root = args.project_root.resolve()
    args.source_queue = args.source_queue.resolve()
    source_before = sha256_file(args.source_queue)
    rows = []
    with tempfile.TemporaryDirectory(prefix="paishu-evidence-integrity-eval-") as name:
        base = Path(name)
        canonical_interpreter = str(Path(sys.executable).resolve(strict=True))
        args.canonical_queue_engine, args.canonical_queue = create_queue_fixture(
            args, base / "fixtures", canonical_interpreter, "canonical"
        )
        args.legacy_queue_engine, args.legacy_queue = create_queue_fixture(
            args, base / "fixtures", "python3", "legacy"
        )
        for index, (case_id, function) in enumerate(CASES):
            case_root = base / f"case-{index:02d}"
            case_root.mkdir()
            try:
                function(args, case_root)
            except Exception as exc:  # frozen evaluator records only class, not raw payload
                rows.append({"id": case_id, "passed": False, "error_class": type(exc).__name__})
            else:
                rows.append({"id": case_id, "passed": True, "error_class": None})
    passed = sum(item["passed"] for item in rows)
    payload = {
        "schema_version": SCHEMA,
        "label": args.label,
        "passed": passed,
        "total": len(rows),
        "score": passed / len(rows),
        "cases": rows,
        "critical_failures": [
            row["id"]
            for row in rows
            if not row["passed"]
            and row["id"]
            in {
                "audit-relative-queue-command-rejected",
                "audit-literal-python3-interpreter-rejected",
                "audit-recorded-exit-mismatch-rejected",
                "settlement-current-inventory-count-derived",
                "settlement-stale-plan-count-rejected",
                "settlement-v1-new-complete-rejected-zero-write",
                "current-claim-requires-v2-settlement",
                "capability-live-default-project-discovery",
            }
        ],
        "source_queue_unchanged": sha256_file(args.source_queue) == source_before,
        "side_effect_attempted": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
