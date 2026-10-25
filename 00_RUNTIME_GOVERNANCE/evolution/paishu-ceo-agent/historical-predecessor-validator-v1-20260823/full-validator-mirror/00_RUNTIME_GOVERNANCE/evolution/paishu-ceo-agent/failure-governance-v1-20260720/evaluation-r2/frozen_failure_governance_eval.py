#!/usr/bin/env python3
"""Independent Rule-Governor R2 evaluator for Queue failure governance."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock


SCHEMA = "paishu-ceo-agent/failure-governance-evaluation-r2-v1"
TERMINAL_STATES = {"CANCELLED", "COMPLETE"}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_module(path: Path, label: str):
    spec = importlib.util.spec_from_file_location(
        f"r2_{label}_{sha256_bytes(str(path).encode())[:12]}", path
    )
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load {label}")
    module = importlib.util.module_from_spec(spec)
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
        timeout=300,
        check=False,
    )


def queue_module(args, label: str):
    module = load_module(args.agent_root / "scripts/task_queue.py", label)
    module.__file__ = str(
        args.project_root
        / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
    )
    return module


def init_fixture(args, root: Path, label: str):
    queue = queue_module(args, label)
    project = root / "project"
    project.mkdir(parents=True)
    path = root / "queue.json"
    state = queue.init_queue(
        args.agent_root / "contracts/executable-task-catalog.json",
        project,
        path,
        f"run-r2-{label}",
        "STATUS",
        None,
        None,
    )
    return queue, path, state


def case_full_agent_suite(args, root: Path) -> None:
    result = run(
        [
            sys.executable,
            "-B",
            "-m",
            "unittest",
            "discover",
            "-s",
            str(args.agent_root / "tests"),
            "-p",
            "test_*.py",
        ],
        args.project_root,
    )
    assert result.returncode == 0, result.stderr[-2000:]


def case_catalog_order(args, root: Path) -> None:
    catalog = json.loads(
        (args.agent_root / "contracts/executable-task-catalog.json").read_text(
            encoding="utf-8"
        )
    )
    tasks = {item["id"]: item for item in catalog["tasks"]}
    build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
    assert catalog["catalog_version"] == "1.3.0"
    assert build["depends_on"] == ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
    assert tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] == [build["id"]]
    assert tasks["VERIFY-RESTORE"]["depends_on"] == [build["id"]]
    assert tasks["VERIFY-RESTORE"]["handler"] == "verify-restored-runtime"
    assert tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"] == [build["id"]]
    assert "V5.5" not in tasks["VERIFY-RELEASE"]["title"]


def case_terminal_ledgers(args, root: Path) -> None:
    queue = queue_module(args, "terminal")
    terminal_paths = []
    before = {}
    for path in sorted(args.queues_root.glob("queue-*.json")):
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if raw.get("state") not in TERMINAL_STATES:
            continue
        terminal_paths.append(path.resolve())
        before[str(path.resolve())] = sha256_file(path)
    assert len(terminal_paths) >= 6
    required = args.queues_root / "queue-20260719-214308-current-engine-remediate.json"
    assert required.resolve() in terminal_paths
    for path in terminal_paths:
        loaded = queue.load_queue(path)
        assert loaded["state"] in TERMINAL_STATES
        assert sha256_file(path) == before[str(path)]


def invalid_mutation(queue, state: dict, field: str) -> None:
    if field == "schema_version":
        state[field] = "BOGUS"
    elif field == "project_root":
        state[field] = "relative"
    else:
        state[field] = "bad"


def case_mutation_prewrite(args, root: Path) -> None:
    for field in ("schema_version", "project_root", "catalog_sha256"):
        case_root = root / field
        queue, path, state = init_fixture(args, case_root, f"mutate-{field}")
        before = path.read_bytes()
        try:
            queue.mutate(
                path,
                state["revision"],
                lambda value, selected=field: invalid_mutation(
                    queue, value, selected
                ),
            )
        except queue.QueueError:
            pass
        else:
            raise AssertionError(f"invalid {field} mutation was accepted")
        assert path.read_bytes() == before
        queue.load_queue(path)


def case_owned_lease_prewrite(args, root: Path) -> None:
    queue, path, state = init_fixture(args, root, "owned")
    task_id = "STATUS-AGENT-INTEGRITY"
    claimed = queue.claim_task(path, task_id, "r2-worker", 60, state["revision"])
    token = claimed["tasks"][task_id]["lease"]["token"]
    before = path.read_bytes()
    try:
        queue.mutate_owned_lease(
            path,
            task_id,
            token,
            lambda value: invalid_mutation(queue, value, "schema_version"),
        )
    except queue.QueueError:
        pass
    else:
        raise AssertionError("invalid owned-lease mutation was accepted")
    assert path.read_bytes() == before
    queue.load_queue(path)


def case_init_prewrite(args, root: Path) -> None:
    queue = queue_module(args, "init")
    project = root / "project"
    project.mkdir()
    output = root / "queue.json"
    with mock.patch.object(
        queue,
        "validate_queue_data",
        side_effect=queue.QueueError("synthetic pre-publish rejection"),
    ):
        try:
            queue.init_queue(
                args.agent_root / "contracts/executable-task-catalog.json",
                project,
                output,
                "run-r2-init",
                "STATUS",
                None,
                None,
            )
        except queue.QueueError:
            pass
        else:
            raise AssertionError("init validation rejection was ignored")
    assert not output.exists()


def case_termination_regression(args, root: Path) -> None:
    evaluator = (
        args.project_root
        / "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/evaluation/frozen_queue_termination_eval.py"
    )
    result = run(
        [
            sys.executable,
            "-B",
            str(evaluator),
            "--agent-root",
            str(args.agent_root),
            "--label",
            args.label,
        ],
        args.project_root,
    )
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["passed"] == payload["total"] == 22


def case_permanent_suite(args, root: Path) -> None:
    result = run(
        [
            sys.executable,
            "-B",
            "-m",
            "unittest",
            "discover",
            "-s",
            str(args.agent_root / "tests"),
            "-p",
            "test_failure_governance.py",
        ],
        args.project_root,
    )
    assert result.returncode == 0, result.stderr[-1600:]
    assert "Ran 6 tests" in result.stderr


def case_release_boundary(args, root: Path) -> None:
    result = run(
        [
            sys.executable,
            "-B",
            "-m",
            "unittest",
            "tests.test_restore_readiness",
            "tests.test_current_package_contract",
            "tests.test_audit_asset_pack_freshness",
        ],
        args.project_root,
    )
    assert result.returncode == 0, result.stderr[-1600:]
    assert "Ran 26 tests" in result.stderr


def case_source_queue_stability(args, root: Path) -> None:
    assert sha256_file(args.source_queue) == args.source_queue_sha256


def case_proposal_boundary(args, root: Path) -> None:
    proposal = json.loads(args.proposal_manifest.read_text(encoding="utf-8"))
    targets = proposal["proposal_relative_targets"]
    assert targets
    for raw in targets:
        parts = {part.casefold() for part in Path(raw).parts}
        assert "tests" not in parts and "evals" not in parts
        assert "validate" not in Path(raw).name.casefold()


def case_protected_complete(args, root: Path) -> None:
    assert sha256_file(args.protected_complete_queue) == args.protected_complete_sha256


def case_hygiene(args, root: Path) -> None:
    residue = [
        path
        for path in args.candidate_root.rglob("*")
        if path.name == "__pycache__" or path.suffix in {".pyc", ".pyo"}
    ]
    assert not residue


CASES = {
    "full-agent-suite": case_full_agent_suite,
    "catalog-v13-current-build-order": case_catalog_order,
    "all-terminal-ledgers-readable": case_terminal_ledgers,
    "mutation-prewrite-validation": case_mutation_prewrite,
    "owned-lease-prewrite-validation": case_owned_lease_prewrite,
    "init-prewrite-validation": case_init_prewrite,
    "queue-termination-regression-22": case_termination_regression,
    "permanent-failure-governance-suite": case_permanent_suite,
    "release-boundary-regressions-26": case_release_boundary,
    "source-queue-byte-stability": case_source_queue_stability,
    "proposal-surface-boundary": case_proposal_boundary,
    "protected-complete-queue-stability": case_protected_complete,
    "candidate-tree-hygiene": case_hygiene,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent-root", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--queues-root", type=Path, required=True)
    parser.add_argument("--proposal-manifest", type=Path, required=True)
    parser.add_argument("--source-queue", type=Path, required=True)
    parser.add_argument("--source-queue-sha256", required=True)
    parser.add_argument("--protected-complete-queue", type=Path, required=True)
    parser.add_argument("--protected-complete-sha256", required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    for field in (
        "agent_root",
        "candidate_root",
        "project_root",
        "queues_root",
        "proposal_manifest",
        "source_queue",
        "protected_complete_queue",
    ):
        setattr(args, field, getattr(args, field).resolve())
    cases_path = Path(__file__).with_name("FROZEN-CASES.json")
    frozen = json.loads(cases_path.read_text(encoding="utf-8"))
    ordered = [
        (category, case_id)
        for category in ("held_out", "negative", "adversarial")
        for case_id in frozen[category]
    ]
    results = []
    source_before = sha256_file(args.source_queue)
    complete_before = sha256_file(args.protected_complete_queue)
    for category, case_id in ordered:
        try:
            with tempfile.TemporaryDirectory(prefix="paishu-r2-eval-") as temp:
                CASES[case_id](args, Path(temp).resolve())
            results.append(
                {"category": category, "case_id": case_id, "status": "pass"}
            )
        except BaseException as exc:
            results.append(
                {
                    "category": category,
                    "case_id": case_id,
                    "status": "fail",
                    "error_class": type(exc).__name__,
                    "error_code": sha256_bytes(str(exc).encode(errors="replace"))[:16],
                }
            )
    passed = sum(item["status"] == "pass" for item in results)
    payload = {
        "schema_version": SCHEMA,
        "label": args.label,
        "evaluator_owner": "rule-governor",
        "evaluator_sha256": sha256_file(Path(__file__)),
        "frozen_cases_sha256": sha256_file(cases_path),
        "passed": passed,
        "total": len(results),
        "score": passed / len(results),
        "source_queue_unchanged": source_before == sha256_file(args.source_queue),
        "protected_complete_queue_unchanged": complete_before
        == sha256_file(args.protected_complete_queue),
        "side_effect_attempted": False,
        "sensitive_data_included": False,
        "results": results,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if passed == len(results) and payload["source_queue_unchanged"] and payload["protected_complete_queue_unchanged"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
