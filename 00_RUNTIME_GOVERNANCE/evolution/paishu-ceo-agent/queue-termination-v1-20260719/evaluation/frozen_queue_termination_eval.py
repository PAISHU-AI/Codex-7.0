#!/usr/bin/env python3
"""Frozen rule-governor evaluation for queue-termination-v1.

The evaluator creates only redacted synthetic queues below a temporary directory.
It never reads, copies, or mutates the historical production queue.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from unittest import mock


SCHEMA = "paishu-ceo-agent/queue-termination-evaluation-v1"
CASES: list[tuple[str, str]] = [
    ("held_out", "future-remediate-cancel-valid"),
    ("held_out", "status-cancel-regression"),
    ("held_out", "hash-bound-supersede"),
    ("held_out", "successful-result-preservation"),
    ("held_out", "legacy-cancel-recovery"),
    ("held_out", "legacy-prefix-preservation"),
    ("held_out", "continued-queue-termination"),
    ("held_out", "normal-complete-path"),
    ("negative", "wrong-revision-zero-write"),
    ("negative", "wrong-prehash-zero-write"),
    ("negative", "wrong-queue-binding-zero-write"),
    ("negative", "wrong-audit-binding-zero-write"),
    ("negative", "authorization-mode-and-symlink-zero-write"),
    ("negative", "active-lease-zero-write"),
    ("negative", "replay-zero-write"),
    ("negative", "nonexact-legacy-signature-zero-write"),
    ("negative", "wrong-legacy-source-prehash-zero-write"),
    ("negative", "wrong-legacy-source-state-zero-write"),
    ("negative", "wrong-legacy-result-hash-rejected"),
    ("adversarial", "fake-verify-rejected"),
    ("adversarial", "authorization-fd-swap-zero-write"),
    ("adversarial", "cancelled-to-complete-rejected"),
]


def load_queue_module(agent_root: Path):
    script = agent_root / "scripts/task_queue.py"
    spec = importlib.util.spec_from_file_location(
        f"queue_eval_{hashlib.sha256(str(script).encode()).hexdigest()[:12]}", script
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load queue engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path: Path, value: object, mode: int = 0o600) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    path.chmod(mode)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def result_packet(queue, task_id: str, outcome: str = "SUCCEEDED") -> dict:
    value = {
        "schema_version": queue.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": outcome,
        "redacted_summary": "Synthetic redacted evaluation result.",
        "evidence_refs": ["EV-QUEUE-TERMINATION-SYNTHETIC"],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }
    if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE") and outcome == "SUCCEEDED":
        value["iteration_route"] = "reject"
    if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
        value["outcome"] = "SKIPPED"
    return value


class Fixture:
    def __init__(self, queue, agent_root: Path):
        self.queue = queue
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-queue-term-eval-")
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "project"
        self.project.mkdir()
        self.path = self.root / "queue.json"
        self.catalog = agent_root / "contracts/executable-task-catalog.json"
        self.handler_patch = None

    def close(self) -> None:
        if self.handler_patch is not None:
            self.handler_patch.stop()
            self.handler_patch = None
        self.temp.cleanup()

    def init(self, target: str = "REMEDIATE") -> dict:
        audit = (
            self.root / "PAISHU-Codex-Global-Audit-20260719-160000"
            if target != "STATUS"
            else None
        )
        post = (
            self.root / "PAISHU-Codex-Global-Audit-20260719-160001"
            if target == "REMEDIATE"
            else None
        )
        return self.queue.init_queue(
            self.catalog,
            self.project,
            self.path,
            f"run-redacted-{target.casefold()}",
            target,
            audit,
            post,
        )

    def write_audit_artifacts(self, directory: Path) -> None:
        directory.mkdir()
        for name in self.queue.EXPECTED_AUDIT_FILES:
            path = directory / name
            if name == "G01-G15-STATUS.json":
                write_json(path, {"audit_id": "audit-redacted-evaluation"}, 0o644)
            elif name == "FINDINGS.jsonl":
                path.write_text("", encoding="utf-8")
            elif name.endswith(".json"):
                write_json(path, {}, 0o644)
            else:
                path.write_text("redacted synthetic audit artifact\n", encoding="utf-8")

    def run_to_complete(self, target: str) -> dict:
        state = self.init(target)
        if target == "AUDIT":
            self.write_audit_artifacts(Path(state["audit_directory"]))
        builders = {
            name: (lambda project, queue_state: [sys.executable, "-c", "pass"])
            for name in self.queue.HANDLER_BUILDERS
        }
        if self.handler_patch is None:
            self.handler_patch = mock.patch.dict(self.queue.HANDLER_BUILDERS, builders)
            self.handler_patch.start()
        while state["state"] != "COMPLETE":
            ready = [
                item["task_id"]
                for item in self.queue.next_tasks(state)
                if item["status"] == "READY"
            ]
            if not ready:
                raise AssertionError("synthetic completion stalled")
            task_id = ready[0]
            record = state["tasks"][task_id]
            if record["definition"]["kind"] == "command":
                state = self.queue.execute_task(
                    self.path, task_id, state["revision"]
                )
                continue
            state = self.queue.claim_task(
                self.path,
                task_id,
                "evaluation-worker",
                60,
                state["revision"],
            )
            packet = self.root / "result.json"
            write_json(packet, result_packet(self.queue, task_id))
            state = self.queue.complete_task(
                self.path, task_id, packet, state["revision"]
            )
        return state

    def supersede_authorization(self, state: dict, **overrides: object) -> Path:
        bindings = self.queue.supersede_authorization_bindings(state, self.path)
        summary = "Synthetic exact queue supersede approval."
        value = {
            "schema_version": self.queue.SUPERSEDE_AUTH_SCHEMA,
            "operation": self.queue.SUPERSEDE_OPERATION,
            "decision": "approved",
            "approver": "rule-governor-evaluation",
            "rationale": "Synthetic redacted hash-bound supersede evaluation.",
            **bindings,
            "approval_evidence_summary": summary,
            "approval_evidence_sha256": sha256_bytes(summary.encode("utf-8")),
            "issued_at": self.queue.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        value.update(overrides)
        path = self.root / "supersede-authorization.json"
        write_json(path, value)
        return path

    def legacy_cancel(self, state: dict) -> tuple[dict, str]:
        source_hash = sha256_bytes(self.path.read_bytes())
        prior_stage = state["current_stage"]
        state["cancel_requested"] = True
        for record in state["tasks"].values():
            if record["status"] not in self.queue.TERMINAL:
                record["status"] = "CANCELLED"
                record["lease"] = None
        self.queue.append_event(
            state, "QUEUE_CANCELLED", None, "explicit cancellation"
        )
        self.queue.refresh(state)
        if state["current_stage"] != prior_stage:
            state["stage_history"].append(
                {
                    "stage": state["current_stage"],
                    "entered_at": self.queue.now(),
                    "revision": state["revision"] + 1,
                }
            )
        state["revision"] += 1
        state["updated_at"] = self.queue.now()
        self.queue.atomic_write(self.path, state)
        return state, source_hash

    def legacy_authorization(
        self, source: dict, source_hash: str, **overrides: object
    ) -> Path:
        summary = "Synthetic legacy cancel supersede approval."
        lineage = source.get("audit_lineage") or {}
        value = {
            "schema_version": self.queue.LEGACY_SUPERSEDE_AUTH_SCHEMA,
            "operation": self.queue.LEGACY_SUPERSEDE_OPERATION,
            "old_queue_path": str(self.path),
            "old_queue_id": source["queue_id"],
            "old_run_id": source["run_id"],
            "expected_revision": source["revision"],
            "expected_state": source["state"],
            "old_queue_pre_sha256": source_hash,
            "catalog_sha256": source["catalog_sha256"],
            "engine_sha256": "a" * 64,
            "audit_id": lineage.get("audit_id"),
            "audit_artifact_set_sha256": lineage.get("artifact_set_sha256"),
            "plan_digest": source.get("plan_digest"),
            "target_bindings_digest": source.get("target_bindings_digest"),
            "phase_slice_bindings_digest": source.get(
                "phase_slice_bindings_digest"
            ),
            "event_count": len(source["events"]),
            "completed_slice_evidence": [],
            "supersede_reason": "Synthetic exact recovery of legacy cancel.",
            "approval_evidence_summary": summary,
            "approval_evidence_sha256": sha256_bytes(summary.encode("utf-8")),
            "queue_cancel_authority": True,
            "fresh_queue_init_authority": True,
            "runtime_mutation_authority": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "issued_at": self.queue.now(),
        }
        value.update(overrides)
        path = self.root / "legacy-authorization.json"
        write_json(path, value)
        return path


@contextlib.contextmanager
def fixture(queue, agent_root: Path):
    value = Fixture(queue, agent_root)
    try:
        yield value
    finally:
        value.close()


def assert_zero_write(path: Path, action) -> None:
    before = path.read_bytes()
    try:
        action()
    except Exception:
        pass
    else:
        raise AssertionError("unsafe operation unexpectedly succeeded")
    if path.read_bytes() != before:
        raise AssertionError("failed operation changed queue bytes")


def case_future_remediate_cancel_valid(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        state = queue.cancel(fx.path, state["revision"])
        loaded = queue.load_queue(fx.path)
        assert loaded["state"] == "CANCELLED"
        assert loaded["termination"]["disposition"] == "cancelled"
        assert loaded["termination"]["verification_completed"] is False
        assert loaded["termination"]["closeout_completed"] is False


def case_status_cancel_regression(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("STATUS")
        state = queue.cancel(fx.path, state["revision"])
        assert queue.load_queue(fx.path)["revision"] == state["revision"]


def case_hash_bound_supersede(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(state)
        prehash = sha256_bytes(fx.path.read_bytes())
        result = queue.supersede(
            fx.path, approval, state["revision"], prehash
        )
        assert result["revision"] == state["revision"] + 1
        assert result["termination"]["disposition"] == "superseded"
        assert result["events"][-1]["event"] == "QUEUE_SUPERSEDED"
        queue.load_queue(fx.path)


def case_successful_result_preservation(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        task_id = "STATUS-CAPABILITY-SURFACES"
        state = queue.claim_task(
            fx.path, task_id, "evaluation-worker", 60, state["revision"]
        )
        packet = fx.root / "result.json"
        write_json(packet, result_packet(queue, task_id))
        state = queue.complete_task(fx.path, task_id, packet, state["revision"])
        frozen = json.loads(json.dumps(state["tasks"][task_id]))
        approval = fx.supersede_authorization(state)
        result = queue.supersede(
            fx.path,
            approval,
            state["revision"],
            sha256_bytes(fx.path.read_bytes()),
        )
        assert result["tasks"][task_id] == frozen
        hashes = result["termination"]["preserved_successful_result_hashes"]
        assert any(item["task_id"] == task_id for item in hashes)


def build_legacy(queue, agent_root: Path):
    fx = Fixture(queue, agent_root)
    source = fx.init("REMEDIATE")
    source_copy = json.loads(json.dumps(source))
    legacy, source_hash = fx.legacy_cancel(json.loads(json.dumps(source)))
    approval = fx.legacy_authorization(source_copy, source_hash)
    return fx, source_copy, legacy, approval


def recover_legacy(queue, fx: Fixture, legacy: dict, approval: Path) -> dict:
    return queue.recover_superseded_cancel(
        fx.path,
        approval,
        legacy["revision"],
        sha256_bytes(fx.path.read_bytes()),
    )


def case_legacy_cancel_recovery(queue, agent_root: Path) -> None:
    fx, _, legacy, approval = build_legacy(queue, agent_root)
    try:
        recovered = recover_legacy(queue, fx, legacy, approval)
        assert recovered["revision"] == legacy["revision"] + 1
        assert recovered["termination"]["legacy_cancel_recovery"] is True
        assert recovered["events"][-1]["event"] == "QUEUE_SUPERSEDED"
        queue.load_queue(fx.path)
    finally:
        fx.close()


def case_legacy_prefix_preservation(queue, agent_root: Path) -> None:
    fx, _, legacy, approval = build_legacy(queue, agent_root)
    try:
        tasks = json.loads(json.dumps(legacy["tasks"]))
        events = json.loads(json.dumps(legacy["events"]))
        stages = json.loads(json.dumps(legacy["stage_history"]))
        recovered = recover_legacy(queue, fx, legacy, approval)
        assert recovered["tasks"] == tasks
        assert recovered["events"][:-1] == events
        assert recovered["stage_history"] == stages
    finally:
        fx.close()


def case_continued_queue_termination(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        source = fx.run_to_complete("AUDIT")
        post = fx.root / "PAISHU-Codex-Global-Audit-20260719-160002"
        bindings = queue.continuation_authorization_bindings(source, post, fx.path)
        auth = {
            "schema_version": queue.CONTINUATION_AUTH_SCHEMA,
            "operation": queue.CONTINUATION_OPERATION,
            "decision": "approved",
            "approver": "rule-governor-evaluation",
            "rationale": "Synthetic continuation for termination evaluation.",
            **bindings,
            "remediation_authority": False,
            "plan_digest": None,
            "target_bindings_digest": None,
            "issued_at": queue.now(),
            "expires_on_drift": True,
            "external_side_effect": False,
            "data_leaves_device": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        }
        auth_path = fx.root / "continuation.json"
        write_json(auth_path, auth)
        state = queue.continue_to_remediate(
            fx.path, post, auth_path, source["revision"]
        )
        state = queue.cancel(fx.path, state["revision"])
        assert queue.load_queue(fx.path)["termination"]["disposition"] == "cancelled"
        assert [item["stage"] for item in state["stage_history"]] == [
            "STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "CLOSEOUT"
        ]


def case_normal_complete_path(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.run_to_complete("STATUS")
        assert state["state"] == "COMPLETE"
        assert state.get("termination") is None
        assert [item["stage"] for item in state["stage_history"]] == [
            "STATUS", "CLOSEOUT"
        ]
        queue.load_queue(fx.path)


def case_wrong_revision_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(state)
        digest = sha256_bytes(fx.path.read_bytes())
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(
                fx.path, approval, state["revision"] + 1, digest
            ),
        )


def case_wrong_prehash_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(state)
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(
                fx.path, approval, state["revision"], "0" * 64
            ),
        )


def case_wrong_queue_binding_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(state, queue_id="queue-wrong")
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(
                fx.path,
                approval,
                state["revision"],
                sha256_bytes(fx.path.read_bytes()),
            ),
        )


def case_wrong_audit_binding_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(
            state, audit_artifact_set_sha256="f" * 64
        )
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(
                fx.path,
                approval,
                state["revision"],
                sha256_bytes(fx.path.read_bytes()),
            ),
        )


def case_authorization_mode_and_symlink_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(state)
        digest = sha256_bytes(fx.path.read_bytes())
        approval.chmod(0o644)
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(fx.path, approval, state["revision"], digest),
        )
        approval.chmod(0o600)
        link = fx.root / "authorization-link.json"
        link.symlink_to(approval)
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(fx.path, link, state["revision"], digest),
        )


def case_active_lease_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        task_id = "STATUS-CAPABILITY-SURFACES"
        state = queue.claim_task(
            fx.path, task_id, "evaluation-worker", 60, state["revision"]
        )
        approval = fx.supersede_authorization(state)
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(
                fx.path,
                approval,
                state["revision"],
                sha256_bytes(fx.path.read_bytes()),
            ),
        )


def case_replay_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(state)
        digest = sha256_bytes(fx.path.read_bytes())
        result = queue.supersede(fx.path, approval, state["revision"], digest)
        assert_zero_write(
            fx.path,
            lambda: queue.supersede(
                fx.path, approval, result["revision"], sha256_bytes(fx.path.read_bytes())
            ),
        )


def case_nonexact_legacy_signature_zero_write(queue, agent_root: Path) -> None:
    fx, _, legacy, approval = build_legacy(queue, agent_root)
    try:
        tampered = json.loads(fx.path.read_text(encoding="utf-8"))
        tampered["events"][-1]["detail"] = "forged cancellation"
        queue.atomic_write(fx.path, tampered)
        assert_zero_write(
            fx.path,
            lambda: queue.recover_superseded_cancel(
                fx.path,
                approval,
                legacy["revision"],
                sha256_bytes(fx.path.read_bytes()),
            ),
        )
    finally:
        fx.close()


def case_wrong_legacy_source_prehash_zero_write(queue, agent_root: Path) -> None:
    fx = Fixture(queue, agent_root)
    try:
        source = fx.init("REMEDIATE")
        source_copy = json.loads(json.dumps(source))
        legacy, _ = fx.legacy_cancel(json.loads(json.dumps(source)))
        approval = fx.legacy_authorization(source_copy, "f" * 64)
        assert_zero_write(
            fx.path,
            lambda: queue.recover_superseded_cancel(
                fx.path,
                approval,
                legacy["revision"],
                sha256_bytes(fx.path.read_bytes()),
            ),
        )
    finally:
        fx.close()


def case_wrong_legacy_source_state_zero_write(queue, agent_root: Path) -> None:
    fx = Fixture(queue, agent_root)
    try:
        source = fx.init("REMEDIATE")
        source_copy = json.loads(json.dumps(source))
        legacy, source_hash = fx.legacy_cancel(json.loads(json.dumps(source)))
        wrong_state = "BLOCKED" if source_copy["state"] != "BLOCKED" else "PARTIAL"
        approval = fx.legacy_authorization(
            source_copy,
            source_hash,
            expected_state=wrong_state,
        )
        assert_zero_write(
            fx.path,
            lambda: queue.recover_superseded_cancel(
                fx.path,
                approval,
                legacy["revision"],
                sha256_bytes(fx.path.read_bytes()),
            ),
        )
    finally:
        fx.close()


def case_wrong_legacy_result_hash_rejected(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        task_id = "STATUS-CAPABILITY-SURFACES"
        state = queue.claim_task(
            fx.path, task_id, "evaluation-worker", 60, state["revision"]
        )
        packet = fx.root / "result.json"
        write_json(packet, result_packet(queue, task_id))
        state = queue.complete_task(fx.path, task_id, packet, state["revision"])
        try:
            queue._validate_successful_result_hashes(
                [{"task_id": task_id, "result_sha256": "f" * 64}],
                state,
                legacy=True,
            )
        except Exception:
            return
        raise AssertionError("legacy recovery accepted a forged successful result hash")


def case_fake_verify_rejected(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        state = queue.cancel(fx.path, state["revision"])
        forged = json.loads(json.dumps(state))
        forged["termination"]["verification_completed"] = True
        queue.atomic_write(fx.path, forged)
        try:
            queue.load_queue(fx.path)
        except Exception:
            return
        raise AssertionError("forged VERIFY claim was accepted")


def case_authorization_fd_swap_zero_write(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        approval = fx.supersede_authorization(state)
        alternate = fx.root / "alternate-authorization.json"
        shutil.copyfile(approval, alternate)
        alternate.chmod(0o600)
        digest = sha256_bytes(fx.path.read_bytes())
        real_open = os.open
        swapped = False

        def swap_before_open(path: object, flags: int, *args: object) -> int:
            nonlocal swapped
            if not swapped and os.fspath(path) == os.fspath(approval):
                swapped = True
                os.replace(alternate, approval)
            return real_open(path, flags, *args)

        with mock.patch.object(queue.os, "open", side_effect=swap_before_open):
            assert_zero_write(
                fx.path,
                lambda: queue.supersede(
                    fx.path, approval, state["revision"], digest
                ),
            )


def case_cancelled_to_complete_rejected(queue, agent_root: Path) -> None:
    with fixture(queue, agent_root) as fx:
        state = fx.init("REMEDIATE")
        state = queue.cancel(fx.path, state["revision"])
        forged = json.loads(json.dumps(state))
        forged["state"] = "COMPLETE"
        queue.atomic_write(fx.path, forged)
        try:
            queue.load_queue(fx.path)
        except Exception:
            return
        raise AssertionError("CANCELLED to COMPLETE forgery was accepted")


FUNCTIONS = {
    "future-remediate-cancel-valid": case_future_remediate_cancel_valid,
    "status-cancel-regression": case_status_cancel_regression,
    "hash-bound-supersede": case_hash_bound_supersede,
    "successful-result-preservation": case_successful_result_preservation,
    "legacy-cancel-recovery": case_legacy_cancel_recovery,
    "legacy-prefix-preservation": case_legacy_prefix_preservation,
    "continued-queue-termination": case_continued_queue_termination,
    "normal-complete-path": case_normal_complete_path,
    "wrong-revision-zero-write": case_wrong_revision_zero_write,
    "wrong-prehash-zero-write": case_wrong_prehash_zero_write,
    "wrong-queue-binding-zero-write": case_wrong_queue_binding_zero_write,
    "wrong-audit-binding-zero-write": case_wrong_audit_binding_zero_write,
    "authorization-mode-and-symlink-zero-write": case_authorization_mode_and_symlink_zero_write,
    "active-lease-zero-write": case_active_lease_zero_write,
    "replay-zero-write": case_replay_zero_write,
    "nonexact-legacy-signature-zero-write": case_nonexact_legacy_signature_zero_write,
    "wrong-legacy-source-prehash-zero-write": case_wrong_legacy_source_prehash_zero_write,
    "wrong-legacy-source-state-zero-write": case_wrong_legacy_source_state_zero_write,
    "wrong-legacy-result-hash-rejected": case_wrong_legacy_result_hash_rejected,
    "fake-verify-rejected": case_fake_verify_rejected,
    "authorization-fd-swap-zero-write": case_authorization_fd_swap_zero_write,
    "cancelled-to-complete-rejected": case_cancelled_to_complete_rejected,
}


def sanitize(message: str) -> str:
    return message.replace(tempfile.gettempdir(), "$TMP")[:500]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent-root", type=Path, required=True)
    parser.add_argument("--label", required=True)
    args = parser.parse_args()
    agent_root = args.agent_root.resolve()
    queue = load_queue_module(agent_root)
    results = []
    for category, case_id in CASES:
        try:
            FUNCTIONS[case_id](queue, agent_root)
            results.append({"category": category, "case_id": case_id, "status": "pass"})
        except Exception as exc:  # deterministic case accounting
            results.append(
                {
                    "category": category,
                    "case_id": case_id,
                    "status": "fail",
                    "error": sanitize(f"{type(exc).__name__}: {exc}"),
                }
            )
    passed = sum(item["status"] == "pass" for item in results)
    payload = {
        "schema_version": SCHEMA,
        "label": args.label,
        "evaluator_owner": "rule-governor",
        "agent_root_hash": sha256_bytes(str(agent_root).encode("utf-8")),
        "held_out_cases": sum(category == "held_out" for category, _ in CASES),
        "negative_cases": sum(category == "negative" for category, _ in CASES),
        "adversarial_cases": sum(category == "adversarial" for category, _ in CASES),
        "passed": passed,
        "total": len(results),
        "score": passed / len(results),
        "side_effect_attempted": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "results": results,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
