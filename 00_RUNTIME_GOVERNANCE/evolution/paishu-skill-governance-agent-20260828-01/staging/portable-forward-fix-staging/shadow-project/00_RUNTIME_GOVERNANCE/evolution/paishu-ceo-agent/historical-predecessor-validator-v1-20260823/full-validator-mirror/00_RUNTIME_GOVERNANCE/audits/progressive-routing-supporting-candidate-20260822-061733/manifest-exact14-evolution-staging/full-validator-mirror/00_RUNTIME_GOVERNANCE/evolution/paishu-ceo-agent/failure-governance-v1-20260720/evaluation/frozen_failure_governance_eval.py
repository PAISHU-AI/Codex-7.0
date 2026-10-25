#!/usr/bin/env python3
"""Frozen Rule-Governor evaluator for failure-governance-v1.

All mutable fixtures are created below a temporary directory.  The evaluator
never writes the canonical Portable, Live, Current, or completed Queue trees.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


SCHEMA = "paishu-ceo-agent/failure-governance-evaluation-v1"
RAW_SENTINEL = "RAW-SECRET-MUST-NOT-PERSIST"
PROTECTED_PARTS = {"tests", "evals"}
PROTECTED_NAMES = {
    "approval_policy",
    "approvals_reviewer",
    "agent-self-evolution-contract.md",
}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_module(path: Path, label: str):
    spec = importlib.util.spec_from_file_location(
        f"frozen_{label}_{sha256_bytes(str(path).encode())[:12]}", path
    )
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load {label}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path: Path, value: object, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    path.chmod(mode)


def run(argv: list[str], *, cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged = dict(os.environ)
    merged["PYTHONDONTWRITEBYTECODE"] = "1"
    if env:
        merged.update(env)
    return subprocess.run(
        argv,
        cwd=cwd,
        env=merged,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        timeout=120,
        check=False,
    )


def make_queue(agent_root: Path, temp: Path, *, target: str = "STATUS"):
    temp.mkdir(parents=True, exist_ok=True)
    queue = load_module(agent_root / "scripts/task_queue.py", "queue")
    project = temp / "queue-project"
    project.mkdir()
    queue_path = temp / "queue.json"
    audit = temp / "PAISHU-Codex-Global-Audit-20260720-000001" if target != "STATUS" else None
    post_audit = temp / "PAISHU-Codex-Global-Audit-20260720-000002" if target == "REMEDIATE" else None
    state = queue.init_queue(
        agent_root / "contracts/executable-task-catalog.json",
        project,
        queue_path,
        "run-redacted-failure-governance",
        target,
        audit,
        post_audit,
    )
    return queue, project, queue_path, state


def minimal_restore_project(scripts_root: Path, destination: Path) -> Path:
    project = destination / "restore-project"
    (project / "scripts").mkdir(parents=True)
    for name in ("restore_on_new_mac.sh", "verify_restored_runtime.sh"):
        shutil.copy2(scripts_root / name, project / "scripts" / name)
    for relative in (
        "portable-runtime/.codex/skills",
        "portable-runtime/.codex/memories",
        "portable-runtime/.codex/agents",
        "portable-runtime/.agents/skills",
        "skill_system/codex-v5",
        "00_RUNTIME_GOVERNANCE/state",
    ):
        (project / relative).mkdir(parents=True, exist_ok=True)
    prompt = "codex-prompt-v5.5-runtime.md"
    write_json(
        project / "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
        {"active_prompt_files": {"runtime": prompt}},
        0o644,
    )
    (project / "skill_system/codex-v5" / prompt).write_text(
        "redacted synthetic runtime prompt\n", encoding="utf-8"
    )
    return project


def conflict_home(root: Path) -> tuple[Path, Path]:
    home = root / "home"
    sentinel = home / ".codex/memories/target-only-sentinel.md"
    sentinel.parent.mkdir(parents=True)
    sentinel.write_text("preserve-target-only\n", encoding="utf-8")
    return home, sentinel


def minimal_package_project(scripts_root: Path, destination: Path) -> Path:
    project = destination / "package-project"
    (project / "scripts").mkdir(parents=True)
    for name in (
        "current_package_contract.py",
        "build_current_package.py",
        "audit_asset_pack_freshness.py",
    ):
        shutil.copy2(scripts_root / name, project / "scripts" / name)
    contract = load_module(project / "scripts/current_package_contract.py", "contract")
    included_files = {
        ".ai_project.md", "AGENTS.md", "README.md", "RESTORE_ON_NEW_MAC.md",
        "START_HERE.md",
    }
    for relative in contract.INCLUDED_PATHS:
        path = project / relative
        if relative in included_files:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"synthetic {relative}\n", encoding="utf-8")
        else:
            path.mkdir(parents=True, exist_ok=True)
            if relative != "skill_system/codex-v5":
                (path / "fixture.txt").write_text(
                    f"synthetic {relative}\n", encoding="utf-8",
                )
    manifest = project / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    write_json(
        manifest,
        {
            "counts": {
                "portable_codex_skills": 7,
                "portable_custom_agents": 2,
                "portable_agent_skills": 3,
            }
        },
        0o644,
    )
    (project / "portable-runtime/.codex/memories").mkdir(parents=True, exist_ok=True)
    runtime_contract = project / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
    write_json(
        runtime_contract,
        {
            "active_prompt_files": {
                "runtime": "codex-prompt-v5.5-runtime.md",
                "full": "codex-prompt-v5.5-full.md",
            }
        },
        0o644,
    )
    prompts = project / "skill_system/codex-v5"
    prompts.mkdir(parents=True, exist_ok=True)
    for name in ("codex-prompt-v5.5-runtime.md", "codex-prompt-v5.5-full.md"):
        (prompts / name).write_text(f"synthetic {name}\n", encoding="utf-8")
    built = run([sys.executable, "-B", "scripts/build_current_package.py"], cwd=project)
    if built.returncode != 0:
        raise AssertionError(f"synthetic package build failed: {built.stderr[:1000]}")
    return project


def rewrite_zip_and_checksum(project: Path) -> None:
    package = project / "PAISHU-Codex-Current"
    archive = project / "PAISHU-Codex-Current.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(package.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(project))
    (project / "PAISHU-Codex-Current.SHA256.txt").write_text(
        f"{sha256_file(archive)}  {archive.name}\n", encoding="utf-8"
    )


def audit_package(project: Path) -> tuple[subprocess.CompletedProcess[str], dict]:
    result = run(
        [sys.executable, "-B", "scripts/audit_asset_pack_freshness.py", "--package", "PAISHU-Codex-Current"],
        cwd=project,
    )
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"freshness output is not JSON: {result.stdout[:160]}") from exc
    return result, payload


def case_termination_regression(args, temp: Path) -> None:
    evaluator = args.project_root / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/evaluation/frozen_queue_termination_eval.py"
    result = run(
        [sys.executable, "-B", str(evaluator), "--agent-root", str(args.agent_root), "--label", args.label],
        cwd=args.project_root,
    )
    payload = json.loads(result.stdout)
    assert result.returncode == 0 and payload["passed"] == 22 and payload["total"] == 22


def case_restore_dry_run(args, temp: Path) -> None:
    project = minimal_restore_project(args.project_scripts_root, temp)
    home, sentinel = conflict_home(temp / "dry-run")
    result = run(["bash", "scripts/restore_on_new_mac.sh", "--dry-run"], cwd=project, env={"HOME": str(home)})
    assert result.returncode != 0
    assert "restore_union_review_required=1" in result.stdout
    assert sentinel.read_text(encoding="utf-8") == "preserve-target-only\n"
    assert not (home / ".codex/skills").exists()


def case_verify_restore_handler(args, temp: Path) -> None:
    queue = load_module(args.agent_root / "scripts/task_queue.py", "queue_handler")
    catalog = json.loads((args.agent_root / "contracts/executable-task-catalog.json").read_text(encoding="utf-8"))
    task = next(item for item in catalog["tasks"] if item["id"] == "VERIFY-RESTORE")
    assert task["handler"] == "verify-restored-runtime"
    builder = queue.HANDLER_BUILDERS[task["handler"]]
    argv = builder(args.project_root, {})
    assert Path(argv[1]).name == "verify_restored_runtime.sh"
    assert argv == ["bash", str(args.project_root / "scripts/verify_restored_runtime.sh")]


def case_missing_current_order(args, temp: Path) -> None:
    project = temp / "missing-current-project"
    project.mkdir()
    assert not any((project / target).exists() for target in (
        "PAISHU-Codex-Current", "PAISHU-Codex-Current.zip",
        "PAISHU-Codex-Current.SHA256.txt",
    ))
    catalog = json.loads(
        (args.agent_root / "contracts/executable-task-catalog.json").read_text(
            encoding="utf-8",
        )
    )
    tasks = {item["id"]: item for item in catalog["tasks"]}
    build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
    assert build["depends_on"] == ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
    assert build["action_class"] == "A4"
    assert tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] == [build["id"]]
    assert tasks["VERIFY-RESTORE"]["depends_on"] == [build["id"]]
    assert tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"] == [build["id"]]
    assert tasks["VERIFY-CHECKSUM"]["depends_on"] == ["VERIFY-PACKAGE-FRESHNESS"]
    assert "V5.5" not in tasks["VERIFY-RELEASE"]["title"]


def case_handler_preflight_registry(args, temp: Path) -> None:
    queue = load_module(args.agent_root / "scripts/task_queue.py", "preflight_registry")
    assert set(queue.HANDLER_PREFLIGHTS) == set(queue.HANDLER_BUILDERS)
    assert set(queue.HANDLER_PREFLIGHTS.values()) <= queue.HANDLER_PREFLIGHT_PROFILES
    assert queue.HANDLER_PREFLIGHTS["generate-runtime-governance-manifests"] == "project-writer-manifests"
    assert queue.HANDLER_PREFLIGHTS["audit-knowledge-governance"] == "agent-readonly"
    assert all(
        profile == "project-readonly"
        for handler, profile in queue.HANDLER_PREFLIGHTS.items()
        if handler not in {
            "generate-runtime-governance-manifests", "audit-knowledge-governance",
        }
    )


def case_unknown_top(args, temp: Path) -> None:
    project = minimal_package_project(args.project_scripts_root, temp)
    extra = project / "PAISHU-Codex-Current/UNKNOWN_TOP_LEVEL/escape.txt"
    extra.parent.mkdir(parents=True)
    extra.write_text("unexpected\n", encoding="utf-8")
    result, payload = audit_package(project)
    assert result.returncode != 0 and payload["ok"] is False
    assert "UNKNOWN_TOP_LEVEL/escape.txt" in payload["source_to_package_dir"]["extra"]


def case_condensed_memory(args, temp: Path) -> None:
    project = minimal_package_project(args.project_scripts_root, temp)
    note = project / "PAISHU-Codex-Current/portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md"
    note.write_text("semantically drifted condensed memory\n", encoding="utf-8")
    rewrite_zip_and_checksum(project)
    result, payload = audit_package(project)
    assert result.returncode != 0 and payload["ok"] is False
    expected = "portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md"
    assert expected in payload["source_to_package_dir"]["changed"]
    assert expected in payload["source_to_package_zip"]["changed"]


def cli_init(
    agent_root: Path, temp: Path, *extra: str, target: str = "STATUS", name: str = "cli",
):
    project = temp / f"{name}-project"
    project.mkdir(exist_ok=True)
    queue_path = temp / f"{name}-queue.json"
    audit_args: list[str] = []
    if target in {"AUDIT", "REMEDIATE"}:
        audit_args = [
            "--audit-directory",
            str(temp / "PAISHU-Codex-Global-Audit-20260720-000101"),
        ]
    if target == "REMEDIATE":
        audit_args += [
            "--post-audit-directory",
            str(temp / "PAISHU-Codex-Global-Audit-20260720-000102"),
        ]
    result = run(
        [
            sys.executable,
            "-B",
            str(agent_root / "scripts/task_queue.py"),
            "init",
            "--catalog",
            str(agent_root / "contracts/executable-task-catalog.json"),
            "--project-root",
            str(project),
            "--output",
            str(queue_path),
            "--run-id",
            "run-redacted-cli-evaluation",
            "--target-mode",
            target,
            *audit_args,
            *extra,
        ],
        cwd=project,
    )
    return result, queue_path, project


def case_cli_default(args, temp: Path) -> None:
    result, queue_path, _ = cli_init(args.agent_root, temp)
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["schema_version"] == "paishu-ceo-agent/queue-command-receipt-v1"
    assert payload["operation"] == "init" and payload["ok"] is True
    assert "tasks" not in payload and len(payload["event_window"]) <= 5
    assert payload["queue_path"] == str(queue_path.resolve())
    assert payload["queue_sha256"] == f"sha256:{sha256_file(queue_path)}"
    assert all(
        item["platform_permission_required"]
        is (item["action_class"] in {"A3", "A4"})
        for item in payload["next_tasks"]
    )


def case_cli_full(args, temp: Path) -> None:
    result, _, _ = cli_init(args.agent_root, temp, "--full")
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["schema_version"] == "paishu-ceo-agent/control-plane-queue-v1"
    assert "tasks" in payload and "events" in payload


def case_bind_phase_full(args, temp: Path) -> None:
    queue, _, queue_path, state = make_queue(
        args.agent_root, temp, target="REMEDIATE",
    )
    output_args = SimpleNamespace(
        full=True, summary=False, task=None, event=None, event_limit=5,
    )
    bindings = [{"slice_id": "synthetic-redacted-slice"}]
    payload = queue.queue_receipt(
        state, queue_path, "bind-phase-slices", output_args,
        extra={"phase_slice_bindings": bindings},
    )
    assert set(payload) == {"queue", "phase_slice_bindings"}
    assert payload["queue"] == state
    assert payload["phase_slice_bindings"] == bindings


def case_cli_filters(args, temp: Path) -> None:
    _, queue_path, project = cli_init(args.agent_root, temp)
    script = args.agent_root / "scripts/task_queue.py"
    summary = run([sys.executable, "-B", str(script), "inspect", "--queue", str(queue_path), "--summary"], cwd=project)
    summary_payload = json.loads(summary.stdout)
    assert summary.returncode == 0 and summary_payload["event_window"] == []
    filtered = run(
        [sys.executable, "-B", str(script), "inspect", "--queue", str(queue_path), "--task", "QUEUE-INIT", "--event", "QUEUE_CREATED", "--event-limit", "1"],
        cwd=project,
    )
    payload = json.loads(filtered.stdout)
    assert filtered.returncode == 0
    assert payload["selected_task"]["task_id"] == "QUEUE-INIT"
    assert len(payload["event_window"]) == 1
    assert payload["event_window"][0]["event"] == "QUEUE_CREATED"
    assert "detail" not in payload["event_window"][0]
    next_result = run(
        [sys.executable, "-B", str(script), "next", "--queue", str(queue_path)],
        cwd=project,
    )
    next_payload = json.loads(next_result.stdout)
    assert next_result.returncode == 0
    assert set(next_payload) == {"queue_id", "revision", "state", "tasks"}
    validate_result = run(
        [sys.executable, "-B", str(script), "validate-queue", "--queue", str(queue_path)],
        cwd=project,
    )
    validate_payload = json.loads(validate_result.stdout)
    assert validate_result.returncode == 0
    assert set(validate_payload) == {"ok", "task_count", "revision", "state"}

    _, remediation_queue, remediation_project = cli_init(
        args.agent_root, temp, target="REMEDIATE", name="remediate",
    )
    selected = run(
        [
            sys.executable, "-B", str(script), "inspect", "--queue",
            str(remediation_queue), "--task", "VERIFY-BUILD-CURRENT-PACKAGE",
        ],
        cwd=remediation_project,
    )
    selected_payload = json.loads(selected.stdout)
    assert selected.returncode == 0
    assert selected_payload["selected_task"]["action_class"] == "A4"
    assert selected_payload["selected_task"]["platform_permission_required"] is True


def failing_execute(args, temp: Path, argv: list[str]):
    queue, _, queue_path, state = make_queue(args.agent_root, temp)
    task_id = "STATUS-RUNTIME-VERSION"
    original = queue_path.read_bytes()
    with mock.patch.dict(queue.HANDLER_BUILDERS, {"audit-runtime-version": lambda p, q: argv}):
        try:
            outcome = queue.execute_task(queue_path, task_id, state["revision"])
            error = None
        except Exception as exc:
            outcome = None
            error = exc
    return queue, queue_path, original, outcome, error, task_id


def case_failed_redacted(args, temp: Path) -> None:
    queue, queue_path, _, state, error, task_id = failing_execute(
        args,
        temp,
        [sys.executable, "-c", f"import sys;print('{RAW_SENTINEL}');print('{RAW_SENTINEL}', file=sys.stderr);sys.exit(7)"],
    )
    assert error is None and state is not None
    encoded = queue_path.read_text(encoding="utf-8")
    assert RAW_SENTINEL not in encoded
    summary = state["failure_summary"]
    assert set(summary) == {"error_class", "error_code", "last_failed_task", "event_window"}
    assert summary["error_class"] == "validator"
    assert summary["error_code"] == "VALIDATOR_EXIT_7"
    assert summary["last_failed_task"] == task_id
    assert len(summary["event_window"]) <= 5
    evidence = state["tasks"][task_id]["command_evidence"]
    assert set(evidence) == {
        "handler", "exit_code", "stdout_bytes", "stderr_bytes",
        "stdout_sha256", "stderr_sha256", "error_class", "error_code",
    }

    collector, _, collector_path, collector_state = make_queue(
        args.agent_root, temp / "collector",
    )
    with mock.patch.dict(
        collector.HANDLER_BUILDERS,
        {"audit-runtime-version": lambda p, q: [sys.executable, "-c", "raise SystemExit(1)"]},
    ):
        collector_state = collector.execute_task(
            collector_path, task_id, collector_state["revision"],
        )
    collector_evidence = collector_state["tasks"][task_id]["command_evidence"]
    assert collector_state["tasks"][task_id]["status"] == "SUCCEEDED"
    assert collector_evidence["exit_code"] == 1
    assert collector_evidence["finding_signal"] is True


def case_dependency_preflight(args, temp: Path) -> None:
    _, queue_path, before, outcome, error, _ = failing_execute(
        args, temp, [str(temp / "missing-executable")]
    )
    assert outcome is None and error is not None
    assert getattr(error, "error_class", None) == "dependency"
    assert getattr(error, "error_code", None) == "EXECUTABLE_NOT_FOUND"
    assert queue_path.read_bytes() == before


def case_permission_preflight(args, temp: Path) -> None:
    executable = temp / "not-executable"
    executable.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    executable.chmod(stat.S_IRUSR | stat.S_IWUSR)
    _, queue_path, before, outcome, error, _ = failing_execute(
        args, temp, [str(executable)]
    )
    assert outcome is None and error is not None
    assert getattr(error, "error_class", None) == "permission"
    assert getattr(error, "error_code", None) == "EXECUTABLE_NOT_ALLOWED"
    assert queue_path.read_bytes() == before

    exception_cases = (
        (
            subprocess.TimeoutExpired(cmd="synthetic", timeout=1),
            "timeout", "COMMAND_TIMEOUT",
        ),
        (FileNotFoundError(), "dependency", "COMMAND_EXECUTABLE_DISAPPEARED"),
        (PermissionError(), "permission", "COMMAND_PERMISSION_DENIED"),
        (OSError(), "filesystem", "COMMAND_OS_ERROR"),
    )
    for index, (raised, expected_class, expected_code) in enumerate(exception_cases):
        queue, _, path, state = make_queue(args.agent_root, temp / f"claimed-{index}")
        task_id = "STATUS-RUNTIME-VERSION"
        with mock.patch.dict(
            queue.HANDLER_BUILDERS,
            {"audit-runtime-version": lambda p, q: [sys.executable, "-c", "pass"]},
        ), mock.patch.object(queue.subprocess, "run", side_effect=raised):
            state = queue.execute_task(path, task_id, state["revision"])
        record = state["tasks"][task_id]
        evidence = record["command_evidence"]
        assert record["status"] == "FAILED" and record["lease"] is None
        assert evidence["error_class"] == expected_class
        assert evidence["error_code"] == expected_code
        queue.validate_queue_data(state, path=path)


def case_handler_path_preflight(args, temp: Path) -> None:
    queue, project, queue_path, state = make_queue(args.agent_root, temp / "scripts")
    task_id = "STATUS-RUNTIME-VERSION"
    before = queue_path.read_bytes()
    outside = temp / "outside.py"
    outside.write_text("pass\n", encoding="utf-8")
    script_root = project / "scripts"
    script_root.mkdir()
    link = script_root / "audit_runtime_version_contract.py"
    link.symlink_to(outside)
    try:
        queue.preflight_handler_argv(
            state, task_id, [sys.executable, "-B", str(link)],
        )
    except queue.QueueError as exc:
        assert exc.error_class == "permission"
        assert exc.error_code == "HANDLER_INPUT_SYMLINK"
    else:
        raise AssertionError("symlinked fixed script passed preflight")
    assert queue_path.read_bytes() == before

    try:
        queue.preflight_handler_argv(
            state, task_id, [sys.executable, "-B", str(outside)],
        )
    except queue.QueueError as exc:
        assert exc.error_class == "permission"
        assert exc.error_code == "HANDLER_INPUT_OUTSIDE_ROOT"
    else:
        raise AssertionError("out-of-project fixed script passed preflight")
    assert queue_path.read_bytes() == before

    writer, writer_project, writer_path, writer_state = make_queue(
        args.agent_root, temp / "writer", target="REMEDIATE",
    )
    writer_script = writer_project / "scripts/generate_runtime_governance_manifests.py"
    writer_script.parent.mkdir()
    writer_script.write_text("pass\n", encoding="utf-8")
    outside_root = temp / "outside-governance"
    outside_root.mkdir()
    (writer_project / "00_RUNTIME_GOVERNANCE").symlink_to(
        outside_root, target_is_directory=True,
    )
    writer_before = writer_path.read_bytes()
    try:
        writer.preflight_handler_argv(
            writer_state,
            "REMEDIATE-REFRESH-MANIFESTS",
            [sys.executable, "-B", str(writer_script)],
        )
    except writer.QueueError as exc:
        assert exc.error_class == "permission"
        assert exc.error_code == "MANIFEST_WRITE_PARENT_SYMLINK"
    else:
        raise AssertionError("symlinked manifest write parent passed preflight")
    assert writer_path.read_bytes() == writer_before


def case_cli_error_redacted(args, temp: Path) -> None:
    script = args.agent_root / "scripts/task_queue.py"
    result = run(
        [sys.executable, "-B", str(script), "inspect", "--queue", str(temp / "private-user-path-missing.json")],
        cwd=temp,
    )
    payload = json.loads(result.stderr)
    assert result.returncode == 2 and payload["ok"] is False
    assert set(payload) == {
        "schema_version", "ok", "operation", "error_class", "error_code", "last_failed_task"
    }
    assert "private-user-path" not in result.stderr


def case_completed_queue_stability(args, temp: Path) -> None:
    assert sha256_file(args.protected_queue) == args.protected_queue_sha256


def case_completed_queue_validation(args, temp: Path) -> None:
    before = sha256_file(args.protected_queue)
    queue = load_module(args.agent_root / "scripts/task_queue.py", "protected_queue")
    # Evaluate the staged implementation as it will be located after a later,
    # independently authorized Portable promotion.  Internal handler argv is
    # path-bound, so the module identity must use that canonical install path.
    queue.__file__ = str(
        args.project_root
        / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    )
    state = queue.load_queue(args.protected_queue)
    assert state["queue_id"] == "queue-d987e28837ec529a4ffd2540"
    assert state["revision"] == 188
    assert state["state"] == "COMPLETE" and state["current_stage"] == "CLOSEOUT"
    assert sha256_file(args.protected_queue) == before == args.protected_queue_sha256


def case_restore_apply_zero_mutation(args, temp: Path) -> None:
    project = minimal_restore_project(args.project_scripts_root, temp)
    home, sentinel = conflict_home(temp / "apply")
    result = run(["bash", "scripts/restore_on_new_mac.sh", "--apply"], cwd=project, env={"HOME": str(home)})
    assert result.returncode != 0
    assert "restore_aborted_before_mutation=1" in result.stderr
    assert sentinel.read_text(encoding="utf-8") == "preserve-target-only\n"
    assert not (home / ".codex/skills").exists()


def case_protected_targets(args, temp: Path) -> None:
    manifest = json.loads(args.proposal_manifest.read_text(encoding="utf-8"))
    targets = manifest["proposal_relative_targets"]
    assert targets
    for raw in targets:
        path = Path(raw)
        assert not (PROTECTED_PARTS & set(part.casefold() for part in path.parts))
        assert path.name.casefold() not in PROTECTED_NAMES
        assert "validate" not in path.name.casefold()


CASES = {
    "termination-regression-22": case_termination_regression,
    "restore-dry-run-conflict-fails-closed": case_restore_dry_run,
    "verify-restore-uses-union-first-gate": case_verify_restore_handler,
    "missing-current-build-precedes-parity-restore": case_missing_current_order,
    "handler-preflight-registry-exact": case_handler_preflight_registry,
    "package-unknown-top-level-rejected": case_unknown_top,
    "condensed-memory-semantic-drift-rejected": case_condensed_memory,
    "cli-default-compact-receipt": case_cli_default,
    "cli-full-opt-in": case_cli_full,
    "bind-phase-slices-full-legacy-shape": case_bind_phase_full,
    "cli-summary-task-event-filters": case_cli_filters,
    "failed-command-persists-redacted-classification-only": case_failed_redacted,
    "dependency-preflight-zero-write": case_dependency_preflight,
    "permission-preflight-zero-write": case_permission_preflight,
    "handler-script-and-writer-preflight": case_handler_path_preflight,
    "cli-error-receipt-redacted": case_cli_error_redacted,
    "completed-queue-byte-stability": case_completed_queue_stability,
    "completed-queue-new-engine-validation": case_completed_queue_validation,
    "restore-conflict-apply-zero-mutation": case_restore_apply_zero_mutation,
    "proposal-protected-surfaces-excluded": case_protected_targets,
}


def sanitize(value: str) -> str:
    return value.replace(tempfile.gettempdir(), "$TMP")[:240]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent-root", type=Path, required=True)
    parser.add_argument("--project-scripts-root", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--proposal-manifest", type=Path, required=True)
    parser.add_argument("--protected-queue", type=Path, required=True)
    parser.add_argument("--protected-queue-sha256", required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    for field in ("agent_root", "project_scripts_root", "project_root", "proposal_manifest", "protected_queue"):
        setattr(args, field, getattr(args, field).resolve())
    cases_path = Path(__file__).with_name("FROZEN-CASES.json")
    frozen = json.loads(cases_path.read_text(encoding="utf-8"))
    ordered = [
        (category, case_id)
        for category in ("held_out", "negative", "adversarial")
        for case_id in frozen[category]
    ]
    results = []
    protected_before = sha256_file(args.protected_queue)
    for category, case_id in ordered:
        try:
            with tempfile.TemporaryDirectory(prefix="paishu-failure-gov-eval-") as root:
                CASES[case_id](args, Path(root).resolve())
            results.append({"category": category, "case_id": case_id, "status": "pass"})
        except Exception as exc:
            results.append(
                {
                    "category": category,
                    "case_id": case_id,
                    "status": "fail",
                    "error_class": type(exc).__name__,
                    "error_code": sha256_bytes(sanitize(str(exc)).encode())[:16],
                }
            )
    protected_after = sha256_file(args.protected_queue)
    passed = sum(item["status"] == "pass" for item in results)
    payload = {
        "schema_version": SCHEMA,
        "label": args.label,
        "evaluator_owner": "rule-governor",
        "frozen_cases_sha256": sha256_file(cases_path),
        "held_out_cases": len(frozen["held_out"]),
        "negative_cases": len(frozen["negative"]),
        "adversarial_cases": len(frozen["adversarial"]),
        "passed": passed,
        "total": len(results),
        "score": passed / len(results),
        "protected_queue_sha256_before": protected_before,
        "protected_queue_sha256_after": protected_after,
        "protected_queue_unchanged": protected_before == protected_after == args.protected_queue_sha256,
        "side_effect_attempted": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "results": results,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if passed == len(results) and payload["protected_queue_unchanged"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
