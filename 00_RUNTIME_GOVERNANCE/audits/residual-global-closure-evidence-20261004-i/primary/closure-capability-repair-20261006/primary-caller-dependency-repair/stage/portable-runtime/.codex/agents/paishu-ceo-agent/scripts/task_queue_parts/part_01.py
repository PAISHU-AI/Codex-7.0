#!/usr/bin/env python3
"""Durable STATUS -> AUDIT -> REMEDIATE control-plane queue.

The engine deliberately exposes no generic command runner.  A catalog may name
only a handler in ``HANDLER_BUILDERS`` and every handler expands to fixed argv.
Queue files contain redacted summaries and hashes, never command output.
"""

from __future__ import annotations

import argparse
import base64
import copy
import contextlib
import datetime as dt
import fcntl
import hashlib
import importlib.util
import json
import os
import plistlib
import re
import secrets
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import tomllib
import zlib
from pathlib import Path
from typing import Any, Callable, Iterator
from urllib.parse import urlsplit


CATALOG_SCHEMA = "paishu-ceo-agent/control-plane-task-catalog-v1"
MANIFEST_EXACT14_RELATIVE_TARGETS = {
    "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-live.json",
    "00_RUNTIME_GOVERNANCE/manifests/custom-agents-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/prompts-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/rules-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/memories-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Engineering/README.md",
    "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group/Content Creative/README.md",
    "00_RUNTIME_GOVERNANCE/README.md",
}
HISTORICAL_PREDECESSOR_PROFILE = {
    "queue_id": "queue-6b1f72a1c5752c433a764046",
    "revision": 111,
    "queue_sha256": "a541a3284b4033cbd794175b37dc1da5c43ffaa13269c540962fc77110fddd5e",
    "queue_relative_path": "00_RUNTIME_GOVERNANCE/queues/queue-20260822-160500-progressive-routing-full-closure-successor.json",
    "catalog_sha256": "021de2a6bab32c20f82152464a8691e6126f0a56e7843659485394633f8d8d32",
    "catalog_archive": "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/catalog-drift-settled-mutation-recovery-v1-20260822/integration-staging/paishu-ceo-agent/contracts/executable-task-catalog.json",
    "registry_sha256": "73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71",
    "registry_archive": "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/catalog-drift-settled-mutation-recovery-v1-20260822/integration-staging/paishu-ceo-agent/contracts/internal-capability-registry.json",
    "engine_sha256": "22a44e0d2d7d8ae7ebdecc57b37d0c8afeb6692f718922e1ce52b69e0c23ecd0",
    "engine_archive": "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/catalog-drift-settled-mutation-recovery-v1-20260822/staging/paishu-ceo-agent/scripts/task_queue.py",
    "audit_id": "audit-20260822-160500",
    "audit_artifact_set_sha256": "de4260d4613bf668e8fade2d71a5b39548ad796046492f853578a9472ad02281",
    "finding_snapshot_sha256": "25b284efa1b0f2926700886f26f91a5450f8871bfcaf34d0627690471ef4a3da",
    "artifact_hashes": {
        "EVIDENCE-INDEX.jsonl": "1639d3d922408b47f333eb50f5f5f899d4ca62e85d0f108e6a5f242163cc2afb",
        "FINDINGS.jsonl": "25b284efa1b0f2926700886f26f91a5450f8871bfcaf34d0627690471ef4a3da",
        "G01-G15-STATUS.json": "ec498d58317684886cfa9f124c3ab1d90129f7160ceb074447292dc8f3a6a9c1",
        "GLOBAL-AUDIT-REPORT.md": "58626a02fe7ed894e7f52fd47a7103835038ab8757f326c229da7b9db6954823",
        "INVENTORY-PARITY.json": "cff5c9ed290f58606d8149f42107d8f04a79ea97bae73f557a5bae5a3ad9b855",
        "REMEDIATION-PLAN.md": "f360a65ce7d48c57976aa116310aa3de0bd31fa71930c97b5233f76bfc24c161",
        "VALIDATION-SUMMARY.md": "0e7ab7e2b7d0c1161c105e28a03e6957eae952abfa69be4dce099835f4f8544b",
    },
    "terminal_predecessor": {
        "revision": 173,
        "queue_sha256": "9dc4effaaac940d454de4f3d5d4d1ac2d82179ddbfda792fb319b6e3dd4862b6",
        "queue_relative_path": "00_RUNTIME_GOVERNANCE/queues/queue-20260822-071658-progressive-routing-g06-successor.json",
        "audit_id": "audit-20260822-071658",
        "audit_artifact_set_sha256": "d822c0645d8004077b5c3a4c165c6c41dcf9971603115fc14408a23e2e9c88d1",
        "finding_snapshot_sha256": "4b24f177d0539cf4efab386bf81e65514dfef7ee72dc8207db47aa73883d9051",
        "artifact_hashes": {
            "EVIDENCE-INDEX.jsonl": "970806facd01830522af42ecc6268d7feb0504756f538d782be8a690058938a0",
            "FINDINGS.jsonl": "4b24f177d0539cf4efab386bf81e65514dfef7ee72dc8207db47aa73883d9051",
            "G01-G15-STATUS.json": "219d7a60805833d0c77f4090aa9805fd9a1e34ee731016609df0e7ca4e0d02fb",
            "GLOBAL-AUDIT-REPORT.md": "a031c168f4bb816cc88b9d3f820a99ed0702be08ae5b8e7b019e0c375d704778",
            "INVENTORY-PARITY.json": "e0d66f55cf6a542b4e3eb9016039dbbf04e9a77837dc6b43ed9e4209228c20fe",
            "REMEDIATION-PLAN.md": "d9c3ea55b496e88f56bb11c6fafe79d339f835e3f2699722d1479c39f217d363",
            "VALIDATION-SUMMARY.md": "15f5ab6dc46c1cb85b95e8786a00e3bb9eb9e14a9083843ceb7a1574a5c0e4e9",
        },
    },
}
QUEUE_SCHEMA = "paishu-ceo-agent/control-plane-queue-v1"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/queue-command-receipt-v1"
ERROR_RECEIPT_SCHEMA = "paishu-ceo-agent/queue-command-error-v1"
APPROVAL_SCHEMA = "paishu-ceo-agent/task-approval-v1"
PLAN_AUTHORIZATION_BUNDLE_SCHEMA = "paishu-ceo-agent/a3-plan-authorization-bundle-v1"
PHASE_SLICE_SCHEMA = "paishu-ceo-agent/phase-slice-binding-v1"
PHASE_SLICE_REQUEST_SCHEMA = "paishu-ceo-agent/phase-slice-request-v1"
ENGINE_RESUME_SCHEMA = "paishu-ceo-agent/queue-engine-resume-authorization-v1"
ENGINE_RESUME_EVENT = "QUEUE_ENGINE_COMPATIBLE_RESUME"
PID_PREHASH_ENGINE_RECOVERY_SCHEMA = "paishu-ceo-agent/pid-prehash-engine-recovery-authorization-v1"
PID_PREHASH_ENGINE_RECOVERY_EVENT = "QUEUE_PID_PREHASH_ENGINE_RECOVERED"
PID_PREHASH_ENGINE_RECOVERY_QUEUE_ID = "queue-d443fa523502d1c2a5f6142e"
PID_PREHASH_ENGINE_RECOVERY_SOURCE_REVISION = 101
PID_PREHASH_ENGINE_RECOVERY_PREDECESSOR_SHA256 = "37b8be6a8210e058b6222fde2b1ecd558b6612a00d814f2cf88d7a1f901f3bbc"
APPROVAL_CONTRACT_LEGACY = 1
APPROVAL_CONTRACT_PHASE_SLICES = 2
APPROVAL_CONTRACT_CURRENT = 3
CONTINUATION_AUTH_SCHEMA = "paishu-ceo-agent/queue-continuation-authorization-v1"
CONTINUATION_MARKER_SCHEMA = "paishu-ceo-agent/queue-continuation-v1"
CONTINUATION_OPERATION = "continue-to-remediate"
CONTINUATION_EVENT = "QUEUE_CONTINUED_TO_REMEDIATE"
TERMINATION_SCHEMA = "paishu-ceo-agent/queue-termination-v1"
SUCCESSOR_LINK_SCHEMA = "paishu-ceo-agent/queue-successor-link-v1"
SUCCESSOR_EVENT = "QUEUE_SUCCESSOR_CREATED"
COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA = "paishu-ceo-agent/queue-complete-audit-successor-link-v1"
COMPLETE_AUDIT_SUCCESSOR_EVENT = "QUEUE_SUCCESSOR_FROM_COMPLETE_AUDIT_CREATED"
PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA = (
    "paishu-ceo-agent/partial-closeout-remediation-successor-link-v1"
)
PARTIAL_CLOSEOUT_SUCCESSOR_EVENT = (
    "QUEUE_REMEDIATION_SUCCESSOR_FROM_PARTIAL_CLOSEOUT_CREATED"
)
REQUIRED_TASK_NOT_APPLICABLE_SCHEMA = (
    "paishu-ceo-agent/required-task-not-applicable-receipt-v1"
)
SUCCESSOR_REPORT_ONLY_SCHEMA = (
    "paishu-ceo-agent/successor-report-only-receipt-v1"
)
SUCCESSOR_PHASE_SLICED_SCHEMA = (
    "paishu-ceo-agent/successor-phase-sliced-receipt-v1"
)
PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID = "G15-CURRENT-PACKAGE-FRESHNESS"
PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID = "G08-DURABLE-MEMORY-PARITY"
PARTIAL_CLOSEOUT_SUCCESSOR_ENGINE_PREDECESSORS = {
    "fa1394056309bd58b738c649c93588adebd0640993030c807acf40fe2901e2d7",
    "9ad3209f4423181a6e250eb42a49d8cc8bc2c75234a472298e86e1932afa06ff",
    "0cd39b58d572f1de92211224d2b9906492f83ffb8391f1997d6cc8d9029d51b2",
}
SUPERSEDE_AUTH_SCHEMA = "paishu-ceo-agent/queue-supersede-authorization-v2"
LEGACY_SUPERSEDE_AUTH_SCHEMA = "paishu-ceo-agent/queue-supersede-authorization-v1"
SUPERSEDE_OPERATION = "supersede"
LEGACY_SUPERSEDE_OPERATION = "supersede-via-canonical-cancel"
SUPERSEDE_EVENT = "QUEUE_SUPERSEDED"
INVALID_LEASE_SUPERSEDE_AUTH_SCHEMA = "paishu-ceo-agent/queue-invalid-lease-supersede-authorization-v1"
INVALID_LEASE_SUPERSEDE_OPERATION = "terminate-invalid-expired-a3-lease"
INVALID_LEASE_SUPERSEDE_CONTRACT = "invalid-running-expired-a3-lease-v1"
INVALID_LEASE_SUPERSEDE_REASON = "invalid-expired-a3-lease"
DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_SCHEMA = (
    "paishu-ceo-agent/double-expired-a3-terminal-supersede-v1"
)
DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION = (
    "double-expired-a3-terminal-supersede-v1"
)
DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT = (
    "double-expired-a3-terminal-supersede-v1"
)
DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_REASON = (
    "double-expired-a3-terminal-supersede"
)
DOUBLE_EXPIRED_A3_TERMINAL_EXCLUSIONS = [
    "ai-candidate-continue",
    "ai-publish",
    "background",
    "cleanup",
    "closeout",
    "content-delete",
    "content-rollback",
    "content-target-continue",
    "current",
    "external-fde-publish",
    "install",
    "live",
    "memory",
    "permission-change",
    "provider",
    "sync",
    "verify",
]
CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA = "paishu-ceo-agent/catalog-drift-successor-termination-authorization-v1"
CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION = "terminate-catalog-drift-successor"
CATALOG_DRIFT_SUCCESSOR_TERMINATION_REASON = "catalog-drift-successor"
STAGES = ("STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT")
TARGETS = ("STATUS", "AUDIT", "REMEDIATE")
DIRECT_STAGE_PATHS = {
    "STATUS": ("STATUS", "CLOSEOUT"),
    "AUDIT": ("STATUS", "AUDIT", "CLOSEOUT"),
    "REMEDIATE": STAGES,
}
PROMOTED_STAGE_PATH = (
    "STATUS", "AUDIT", "CLOSEOUT", "REMEDIATE", "VERIFY", "CLOSEOUT",
)
TASK_STATES = {
    "PENDING", "READY", "RUNNING", "WAITING_APPROVAL", "SUCCEEDED",
    "FAILED", "MANUAL_CHECK", "BLOCKED", "CANCELLED", "SKIPPED",
}
TERMINAL = {"SUCCEEDED", "FAILED", "MANUAL_CHECK", "BLOCKED", "CANCELLED", "SKIPPED"}
DEPENDENCY_SUCCESS = {"SUCCEEDED", "MANUAL_CHECK", "SKIPPED"}
DEPENDENCY_FAILURE = {"FAILED", "BLOCKED", "CANCELLED"}
QUEUE_STATES = {"RUNNING", "WAITING_APPROVAL", "PARTIAL", "BLOCKED", "COMPLETE", "CANCELLED"}
KINDS = {"queue-operation", "command", "agent-inspection", "aggregate", "domain-assessment", "approval-gate", "finding-remediation", "finding-remediation-slice"}
ACTIONS = {"A1", "A2", "A3", "A4"}
FAILURE_POLICIES = {"block_dependents"}
FINDING_ACTIONS = {"auto_fix_safe", "approval_required", "manual_only", "accepted_risk"}
FINDING_STATUSES = {"open", "fixed", "manual_check", "accepted_risk"}
SEVERITIES = {"blocker", "high", "medium", "low"}
DOMAINS = {f"G{i:02d}" for i in range(1, 16)}
PHASE_SLICE_ACTIONS = {"A3", "A4"}
USER_FACING_ACTIONS = {"A1", "A2"}
# Queue ledgers retain these legacy phases indefinitely.  The two-level model is
# deliberately an input/output compatibility boundary, never a replacement for
# the persisted phase, its approval packet, or its platform-permission gate.
USER_FACING_TO_LEGACY_PHASE = {"A1": "A3", "A2": "A4"}
LEGACY_PHASE_TO_USER_FACING = {phase: action for action, phase in USER_FACING_TO_LEGACY_PHASE.items()}
SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
FINDING_ID = re.compile(r"^G(?:0[1-9]|1[0-5])-[A-Z0-9][A-Z0-9-]{1,126}$")
AUDIT_DIR = re.compile(r"^PAISHU-Codex-Global-Audit-\d{8}-\d{6}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
ERROR_CLASS = re.compile(r"^[a-z][a-z0-9-]{0,63}$")
ERROR_CODE = re.compile(r"^[A-Z][A-Z0-9_]{1,127}$")
EVENT_NAME = re.compile(r"^[A-Z][A-Z0-9_]{0,127}$")
EXPECTED_AUDIT_FILES = (
    "GLOBAL-AUDIT-REPORT.md", "G01-G15-STATUS.json", "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl", "INVENTORY-PARITY.json", "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)
FRESH_AUDIT_SUPPLEMENT_SCHEMA = "paishu-ceo-agent/fresh-audit-supplement-v1"
MANUAL_CHECK_SUPPLEMENT_INPUT_SCHEMA = (
    "paishu-ceo-agent/manual-check-supplement-input-v1"
)
MANUAL_CHECK_SUPPLEMENT_SCHEMA = "paishu-ceo-agent/manual-check-supplement-v1"
MANUAL_CHECK_SUPPLEMENT_EVENT = "MANUAL_CHECK_SUPPLEMENT_RECORDED"
MANUAL_CHECK_REGISTRY_TASK = "VERIFY-REGISTRY-DISCOVERY"
MANUAL_CHECK_SETTLEMENT_TASK = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
MANUAL_CHECK_FDE_AGENT = "paishu-fde-agent"
MANUAL_CHECK_FDE_OWNER = "paishu-cto-agent"
MANUAL_CHECK_CALLABLE_STATUS = "handshake_only_read_only"
MANUAL_CHECK_CLASSIFICATIONS = {
    "live-intake-candidate",
    "live-intake-historical-evidence",
    "live-intake-latest-explicit-rule",
}
MANUAL_CHECK_SUPPLEMENT_INPUT_FIELDS = {
    "schema_version", "queue_binding", "registry_discovery",
    "memory_settlement", "authority_boundary",
}
MANUAL_CHECK_QUEUE_BINDING_FIELDS = {
    "queue_id", "run_id", "queue_path", "queue_revision",
    "queue_pre_sha256", "catalog_sha256", "plan_digest",
    "lineage_sha256",
}
MANUAL_CHECK_REGISTRY_FIELDS = {
    "agent_name", "primary_owner", "explicit_only", "callable_status",
    "portable_toml_sha256", "live_toml_sha256",
    "portable_live_toml_parity", "root_host_registry_exposed",
    "fresh_session_evidence_sha256",
}
MANUAL_CHECK_MEMORY_FIELDS = {
    "portable_root", "live_root", "portable_digest", "live_digest",
    "difference_count", "classifications", "union_first_plan_sha256",
}
MANUAL_CHECK_CLASSIFICATION_FIELDS = {
    "relative_path_sha256", "portable_pre_sha256", "live_pre_sha256",
    "portable_mode", "live_mode", "portable_size", "live_size",
    "classification",
}
MANUAL_CHECK_AUTHORITY_BOUNDARY_FIELDS = {
    "runtime_memory_mutation", "durable_memory_union_authorized",
    "live_sync_authorized", "current_rebuild_authorized",
    "provider_action_authorized", "cleanup_authorized",
    "sensitive_data_included", "raw_session_content_included",
}
MANUAL_CHECK_RECEIPT_FIELDS = {
    "schema_version", "receipt_id", "recorded_at", "source_queue_revision",
    "source_queue_pre_sha256", "queue_path", "queue_id", "run_id", "catalog_sha256",
    "lineage_sha256", "plan_digest", "supplement_input_sha256",
    "union_first_plan_sha256", "registry_discovery", "memory_settlement",
    "authority_boundary", "previous_registry_result",
    "previous_registry_result_sha256", "settlement_result_sha256",
}
REQUIRED_TASKS = {
    "QUEUE-INIT", "STATUS-USER-PREFERENCES", "STATUS-RESTORE-READINESS",
    "STATUS-PACKAGE-FRESHNESS", "STATUS-AUTHORITY-DRIFT-FRESHNESS", "STATUS-NEXT-TASK",
    "STATUS-CLOSEOUT", "AUDIT-PREFLIGHT", "AUDIT-SYNTHESIZE",
    "AUDIT-GENERATE-ARTIFACTS", "AUDIT-VALIDATE-ARTIFACTS", "AUDIT-CLOSEOUT",
    "AUDIT-COMMERCIAL-CONTENT", "REMEDIATE-INGEST-FINDINGS", "REMEDIATE-PLAN",
    "REMEDIATE-TARGET-BINDINGS", "REMEDIATE-APPROVAL-GATE", "REMEDIATE-PREHASH-CHECK",
    "REMEDIATE-APPLY-BARRIER", "REMEDIATE-PROJECT-RECORD", "REMEDIATE-RUNTIME-MEMORY-SYNC",
    "REMEDIATE-REFRESH-MANIFESTS", "REMEDIATE-SYNC-LIVE", "REMEDIATE-SAFE-CLEANUP",
    "VERIFY-FINDINGS", "VERIFY-POST-AUDIT-PREFLIGHT", "VERIFY-POST-AUDIT-SYNTHESIZE",
    "VERIFY-POST-AUDIT-GENERATE-ARTIFACTS", "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
    "VERIFY-RUNTIME-PARITY", "VERIFY-REGISTRY-DISCOVERY",
    "VERIFY-POST-FRESH-MEMORY-SETTLEMENT", "VERIFY-BUILD-CURRENT-PACKAGE",
    "VERIFY-RESTORE", "VERIFY-PACKAGE-FRESHNESS", "VERIFY-CHECKSUM",
    "VERIFY-RELEASE", "VERIFY-FINAL-STATUS", "REMEDIATE-CLOSEOUT",
}
CURRENT_PACKAGE_TARGETS = [
    "输出/资产包工作区/Current/PAISHU-Codex-Current.zip",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh.SHA256.txt",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt",
]
CURRENT_CATALOG_VERSION = "1.4.0"
CURRENT_FIXED_TASK_COUNT = 104
CAPABILITY_MATRIX_TASK_ID = "STATUS-CAPABILITY-SURFACES"
CAPABILITY_MATRIX_RECEIPT_SCHEMA = "paishu-ceo-agent/capability-matrix-inspection-receipt-v1"
CAPABILITY_MATRIX_PROTOCOL = {
    "entrypoint": "scripts/validate_capability_matrix.py",
    "stdout_schema": CAPABILITY_MATRIX_RECEIPT_SCHEMA,
    "success_exit_code": 0,
    "controlled_failure_exit_code": 1,
    "empty_stdout_exit_code": 3,
    "empty_stdout_error_code": "CAPABILITY_MATRIX_EMPTY_OUTPUT",
}
PREVIOUS_COMPLETE_CATALOG_VERSION = "1.3.0"
PREVIOUS_COMPLETE_CATALOG_SHA256 = "e19c155cf199619ed7b28570fb0c061ad95bcb5b56523acdc051ad42b3b133f9"
PREVIOUS_QUEUE_ENGINE_SHA256 = "d349bbb3e39818ae811156aa5af39af0883ab9da5206585323511626e7d82209"
LEGACY_COMPLETE_CATALOG_VERSION = "1.2.0"
LEGACY_COMPLETE_CATALOG_SHA256 = "8874382b127ff41549d5837b01ad66b8643d65876945dab10ea6f261b123dd7b"
LEGACY_QUEUE_ENGINE_SHA256 = "0733a4f10914478544c6872e121dee73387961f5dffe14adc306f132de535bf2"
LEGACY_COMPLETE_CATALOGS = {
    PREVIOUS_COMPLETE_CATALOG_SHA256: {
        "catalog_version": PREVIOUS_COMPLETE_CATALOG_VERSION,
        "task_count": 103,
        "engine_sha256": PREVIOUS_QUEUE_ENGINE_SHA256,
        "archive_path": "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/failure-governance-v1-20260720/staging/paishu-ceo-agent/contracts/executable-task-catalog.json",
    },
    LEGACY_COMPLETE_CATALOG_SHA256: {
        "catalog_version": LEGACY_COMPLETE_CATALOG_VERSION,
        "task_count": 103,
        "engine_sha256": LEGACY_QUEUE_ENGINE_SHA256,
        "archive_path": "00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/contracts/executable-task-catalog.json",
    },
}
SEALED_RECONSTRUCTION_CURRENT_SHA256 = (
    "fc769a2166a2aef675688eb067279c4e1bd1698cf241483ef4c45b9bb394f283"
)
SEALED_RECONSTRUCTION_REGISTRY_SHA256 = (
    "sha256:c9c0a57757d731d4399cbad34e233a4d7bfe7843061cb123391d102921376d7c"
)
SEALED_RECONSTRUCTION_PROFILES = {
    PREVIOUS_COMPLETE_CATALOG_SHA256: {
        "catalog_version": PREVIOUS_COMPLETE_CATALOG_VERSION,
        "delta_entry_count": 8,
        "delta_digest": "67c0c295ae3a60829efb36878d68f9128d907515d12d04f2bb6bd68a915de131",
        "task_overrides": {
            "STATUS-CAPABILITY-SURFACES": (
                "16f1f7a31fae7ebc3f572dff34c0fa7583d71c651ab1edb4eb99abf76438be0c",
                "2d60357070734d03ccdf626cbb3b6fcb77e3e0c9dbb4652ce4396a4ded591b8f",
                "c-l>n%}xU$6ovOb1z|n2m@eI6i_Ik3==>~<F%vr6)SFV66lT;I-`xw1MOFvS$GHc-Z&+F!HNR!N?L^nN<yt(6yZWK-Udpy_?!{WRy!ayn1_Kdpz&o=5L+gVw26Vx|s(lg*dL&hlxwug!37;^|;i8q*Os*sw)ui@lFnloz3E=Y_+8-d7%7&UIgW!kY$bG%qjEjC#cTqI*QEqC{N&a@dbwrz<NTD{A)Omt2ptCvGeONe0<UHGeCnzrmd2Zr|(J1dDCaUadn80d3P+six+{<2;^^WS~2HKqz%}v0zs$$V?wfYCV)32CR!Oq5{)1P1an{$o",
            ),
            "VERIFY-BUILD-CURRENT-PACKAGE": (
                "774f2fd643581e647e49b22337d92804cba3af13b74510a05fc858c93c193c38",
                "64ca5d718d8ec934e338194b26fdc8459b01d1d9bef297e6f0926c4eb0527a93",
                "c-n<fO;5r=5dABgJ$Fek;DOs(3N)gUQb^R8W@$%Q+3wcu6pP0H?i7h9jo0@zZ{7#j1t0Nsl*E&JakYx)V-c>BB)Uz-LWb9J8u5UmMgt^EVAE(*Fx&yFodFg$-h)L}Xb(9$e+<||ya<@G1<QAk@9U;y>KVZ^XjP5^mEQs~Ibf=)ygMjE@inR~{Ino|IHRG?(DBhDPokS>9LqG~PXXU++ZBFopaJ13@CvoF<Z*8nJTW;q;Twy(1fl90P;A`+yj3;_lI5yW8*MZmv(xAQ$f+~MXSpGc)N(*r0TtMy&gd+)J5RT`Tc$#;#&IgvavqPVu8>I@Ph^-byW)i_m9}+fnfAMwX@A(^JKD;0&23{$z)v$}G|dYQntji8GA(4hoUKIY3TVZ7cS`vU?!D{kFKRiH7sJaQw%8pnRhub9D68&B|MLq3?XB_",
            ),
        },
    },
    LEGACY_COMPLETE_CATALOG_SHA256: {
        "catalog_version": LEGACY_COMPLETE_CATALOG_VERSION,
        "delta_entry_count": 12,
        "delta_digest": "51c7381d7ecde89a54fb633033b7e27dd870b2c1f6609f06ee590a51a0e82327",
        "task_overrides": {
            "STATUS-CAPABILITY-SURFACES": (
                "16f1f7a31fae7ebc3f572dff34c0fa7583d71c651ab1edb4eb99abf76438be0c",
                "2d60357070734d03ccdf626cbb3b6fcb77e3e0c9dbb4652ce4396a4ded591b8f",
                "c-l>n%}xU$6ovOb1z|n2m@eI6i_Ik3==>~<F%vr6)SFV66lT;I-`xw1MOFvS$GHc-Z&+F!HNR!N?L^nN<yt(6yZWK-Udpy_?!{WRy!ayn1_Kdpz&o=5L+gVw26Vx|s(lg*dL&hlxwug!37;^|;i8q*Os*sw)ui@lFnloz3E=Y_+8-d7%7&UIgW!kY$bG%qjEjC#cTqI*QEqC{N&a@dbwrz<NTD{A)Omt2ptCvGeONe0<UHGeCnzrmd2Zr|(J1dDCaUadn80d3P+six+{<2;^^WS~2HKqz%}v0zs$$V?wfYCV)32CR!Oq5{)1P1an{$o",
            ),
            "VERIFY-RUNTIME-PARITY": (
                "fdfd55f87129b11620d4cf576d4061f5d1b64e6f9524a4b3c45b64804dedddbd",
                "aa381f1d82b99cc46e7eb93954b5fa4f864b09fc5b51333404a1991dcfafa31e",
                "c-l>nK}!QM5QXplim+z`?LiQ4!EPncYT2fRB4vrmv<~hj%Vw$;@xPm<Ytvi?^4`q*W`1s1dIj3zffehrlG6>ZR?kY#OTG}5RGZ@V-$Y0aBp>v+J2Ji7fg!ML;d|0=4KVF2o8c$0{@@5(V4d!fj(J2Ny@wo?1>JQGLa50{^|h$Vc{!0nmBsdA`9PN_jc?l+lzaV`gZ`upsr>wrXB$HAYSZWtPBt;lnuQLW4YhYEceudfWvRGWO{C&$F_V)B!bPRzR6MHX6_WL>Mi)}+(<qK*vD~LJzPs|hN8aYls1Fv2cf-Z_fSiGb?dkxr5Sm21*96!580g~NYxqX0jkk~pM%!fg{R2cXf#?",
            ),
            "VERIFY-RESTORE": (
                "e5cd2bf21ee808f5f9a81e1338db93a4fd38a4b0eafcafef43e006cebe2296d4",
                "c9bb888950d11ac6da74bc5d0ce642e7479fc4dfe073a35409fcfd5f8aceaf96",
                "c-oCo!Ab)$5WV{qA?F4x=*8R8Ze>BK?5+io5@IrL2X~VtnW{znchhw3t~Ya;4DU_my_c^GmJUb5Zy4X?WwCk^WnR_mGUu~jl#p6T1n~HJV6+3~A&~RHj6Vp!w@ft(ZJ+_`z@Q>9Y_azqEU`eb9bb%X1LMjOP<`Jb1W7KU&%Dg<^JS6MIp3ZsZ)lTR?Yd6I>ltt#7JNd$9W@blAXErIqH*uwt+INeL91T9V2gB+C;R^!Q<~6OsoO|7PG$2EGth%IK{}h%4|zVUt6F4_%c2&W?5<cwJ0dIVVwElGYGTZ|?wDa3y`5k28H?q5LfA#S?aAU0zZl}5xH_dG1H?k8lg8#x_)2T&<L5~DM3UMWNINgLiSYdcwQre(",
            ),
            "VERIFY-BUILD-CURRENT-PACKAGE": (
                "774f2fd643581e647e49b22337d92804cba3af13b74510a05fc858c93c193c38",
                "b63deafe0d9d2a974cd87ea04ee2eb0ebd679962813d35cc90d241f0c8e25a5e",
                "c-n<gT~FgM5d15apJSvV;DI-jhGHEbmE$0l6N*f-*BTr<I2$M+{yUpqh3?@__c}8>J3ITqUCU4TZK2iqN}N^daxU^p>*CsorObcGMZq(U4n2@e!^7x&%Wwm1h#puzrUU_5>k>2=(_6;w)G}i>w5-`c^E8Ydv%e4$gRN~)piOH)CXbly`xIZSC;I{I8opByK%93l)EN2cPp*rrVy>hq_<hEoT$lnsk1&FWJtT`R2AYYl0TM9{M3KgTt^;9*0Z^>t3#4E}10-u~Zy%g@_*U;O|Bsw9lYQNI;z%uz2y3B-&<-`NrF8r1mN%slvYIO+Zsnz#Q(PgnQRgx@B@OLmy1F*%s-SMQGOIuEqBJ*pcVQbl>%uU3FJ{xe#q4;(H&m*hP7I^>8Q=9;Q-_b#eEqxE-Oy61@}d%XY+)<*4<eVp!3XcI{})wW$iw541Ki@YytCWdB0|?sOJ<*6NH)17",
            ),
            "VERIFY-RELEASE": (
                "df0640a15821dfbcff3be5c5051a8f262a267e29fbb232982df84cdd49627d7d",
                "036bda935ce170dc91544a3a9cb077467f1f1d21dde43caf01c02f342999f7db",
                "c-mExU2lRg6o&8jD+t$Pp>yu*j$lRN{0N|lSqy2)Q5y>-v~DKL{`(45>9~2xc~0JQ`nErJPWQR2aNiwwjgxr1@e=%jgA}{>SE`ue&^9Ee%25Y!s3>a=3Y_)uVdyl#fk<%nL|4d8L8D706pSb)s@_H_vWI?74@g~e1~OMd(@!_SGdzle47=M~%aK*xih6QM^zRLb?+TihG$#(;UVK4QiN^A#?GicVM9Q`;Ks_s<hN_UcUb3BgJ^pH*#WU<JgCx%MmR2rNoMy?!8^vk3(8d2S%@zr^D$5|81`+ng8cpUnO)VBqa5zm@GwXzfC<&`%w@KuqwmI@2jSP%D85tURHu7TR)yP{X$TwnKka0oA1sNAKv}PZ4q};@~V-?}v<w`wz0D9~LyQH5>(4rXa5^b;D&YME5pvd9OR8B<!-I4sQ^_of$C#6lO(CKSB@ckPt$vG!VL0PL7p|1Y>2R$OO@&",
            ),
        },
    },
}
STRICT_SUCCESS_DEPENDENCIES = {
    ("VERIFY-BUILD-CURRENT-PACKAGE", "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"),
}
FRESH_MEMORY_SETTLEMENT_SCHEMA = "paishu-ceo-agent/fresh-memory-settlement-v1"
FRESH_MEMORY_SETTLEMENT_SCHEMA_V2 = "paishu-ceo-agent/fresh-memory-settlement-v2"
FRESH_MEMORY_INVENTORY_SCHEMA = "paishu-ceo-agent/fresh-memory-inventory-evidence-v1"
FRESH_MEMORY_SETTLEMENT_FIELDS = {
    "schema_version", "agent_runtime_mutation", "host_side_effect_observed",
    "before", "after", "settlement_status", "successor_required",
    "durable_memory_union_authorized", "audit_evidence_refs",
}
FRESH_MEMORY_SNAPSHOT_FIELDS = {
    "portable_digest", "live_digest", "difference_count",
}
FRESH_MEMORY_INVENTORY_ENTRY_FIELDS = {
    "path_sha256", "content_sha256", "mode", "size",
}

PHASE_SLICE_REQUEST_FIELDS = {
    "schema_version", "queue_id", "parent_finding_id", "parent_binding_digest",
    "plan_digest", "target_bindings_digest", "binding_revision", "engine_sha256",
    "creator", "rationale", "issued_at", "remediation_authority",
    "sensitive_data_included", "raw_session_content_included", "slices",
}
PHASE_SLICE_REQUEST_SLICE_FIELDS = {
    "phase", "user_action_class", "target_realpaths", "resource_ids",
}
PHASE_SLICE_REQUEST_SLICE_LEGACY_FIELDS = {"phase", "target_realpaths"}
PHASE_SLICE_REQUEST_SLICE_USER_FACING_FIELDS = {"user_action_class", "target_realpaths"}
PHASE_SLICE_BINDING_LEGACY_FIELDS = {
    "schema_version", "queue_id", "catalog_sha256", "parent_finding_id",
    "parent_task_id", "slice_id", "phase", "target_realpaths",
    "current_pre_hashes", "compensation_scope", "parent_binding_digest",
    "slice_plan_digest", "slice_prehash_digest", "idempotency_key",
    "audit_id", "artifact_set_sha256", "finding_snapshot_sha256",
    "created_at",
}
PHASE_SLICE_BINDING_FIELDS = PHASE_SLICE_BINDING_LEGACY_FIELDS | {"user_action_class"}
PHASE_SLICE_BINDING_TYPED_FIELDS = PHASE_SLICE_BINDING_FIELDS | {"resource_bindings"}
DELEGATED_FIXED_TASK_PREREQUISITE_SCHEMA = "paishu-ceo-agent/delegated-fixed-task-prerequisite-v1"
DELEGATED_FIXED_TASK_PREREQUISITE_FIELDS = {
    "schema_version", "fixed_task_id", "fixed_handler", "queue_id",
    "audit_id", "artifact_set_sha256", "finding_snapshot_sha256",
    "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
    "target_set_digest", "preflight_evidence", "runtime_mutation",
    "finding_closed", "mutation_authority", "settlement_receipt_sha256",
    "poststate_digest",
}
DELEGATED_EXACT14_TASK_ID = "REMEDIATE-REFRESH-MANIFESTS"
DELEGATED_EXACT14_HANDLER = "generate-runtime-governance-manifests"
DELEGATED_CURRENT_BUILD_PREREQUISITE_SCHEMA = "paishu-ceo-agent/delegated-current-build-prerequisite-v1"
DELEGATED_CURRENT_BUILD_PREREQUISITE_FIELDS = {
    "schema_version", "fixed_task_id", "queue_id", "audit_id",
    "artifact_set_sha256", "finding_snapshot_sha256", "plan_digest",
    "target_bindings_digest", "phase_slice_bindings_digest",
    "target_set_digest", "current_pre_hashes_digest", "preflight_evidence",
    "runtime_mutation", "finding_closed", "settlement_state",
    "mutation_authority", "settlement_receipt_sha256", "poststate_digest",
}
CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA = "paishu-ceo-agent/current-build-settlement-receipt-v1"
CURRENT_BUILD_SETTLEMENT_RECEIPT_FIELDS = {
    "schema_version", "task_id", "target_realpaths", "current_pre_hashes",
    "current_post_hashes", "mutation_authority",
}
HEALTHY_CURRENT_ACCEPTANCE_SCHEMA = "paishu-ceo-agent/healthy-current-acceptance-v1"
HEALTHY_CURRENT_ACCEPTANCE_OPERATION = "accept-healthy-current"
HEALTHY_CURRENT_ACCEPTANCE_FIELDS = {
    "schema_version", "operation", "task_id", "queue_id", "run_id",
    "queue_path", "queue_revision", "queue_sha256", "catalog_sha256",
    "audit_id", "audit_artifact_set_sha256", "post_audit_id",
    "post_audit_artifact_set_sha256", "finding_snapshot_sha256",
    "post_finding_snapshot_sha256", "plan_digest", "target_bindings_digest",
    "phase_slice_bindings_digest", "target_realpaths", "current_hashes",
    "current_surface_digest", "profile_binding", "source_selection",
    "package_validation", "checksum_bindings", "evidence_task_ids",
    "issued_at", "expires_on_drift", "build_performed", "runtime_mutation",
    "mutation_authority", "sensitive_data_included",
    "raw_session_content_included",
}
HEALTHY_CURRENT_EVIDENCE_TASKS = [
    "STATUS-PACKAGE-FRESHNESS", "AUDIT-PACKAGE-FRESHNESS",
    "STATUS-RESTORE-READINESS", "AUDIT-RESTORE-DRY-RUN",
    "VERIFY-POST-AUDIT-G01", "VERIFY-POST-AUDIT-G14",
    "VERIFY-POST-AUDIT-G15", "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
    "VERIFY-REGISTRY-DISCOVERY", "VERIFY-POST-FRESH-MEMORY-SETTLEMENT",
]
POST_EXACT14_RECOVERY_SCHEMA = (
    "paishu-ceo-agent/post-exact14-atomic-finalization-recovery-v1"
)
POST_EXACT14_RECOVERY_OPERATION = "recover-post-exact14-finalization"
POST_EXACT14_RECOVERY_FIELDS = {
    "schema_version", "operation", "decision", "queue_id", "run_id",
    "queue_path", "queue_revision", "queue_sha256", "task_id",
    "lease_token_sha256", "lease_expires_at", "engine_sha256",
    "audit_id", "artifact_set_sha256", "finding_snapshot_sha256",
    "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
    "exact14_plan_path", "exact14_plan_sha256", "exact14_authorization_path",
    "exact14_authorization_sha256", "target_set_digest", "poststates",
    "stdout_sha256", "no_generator_rerun", "mutation_authority",
    "target_mutation_authority", "sensitive_data_included",
    "raw_session_content_included",
}
ENGINE_RESUME_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "queue_path", "queue_revision", "queue_pre_sha256",
    "catalog_sha256", "audit_id", "finding_snapshot_sha256", "plan_digest",
    "old_engine_sha256", "new_engine_sha256", "approval_evidence_sha256",
    "authorization_sha256", "excluded_actions", "issued_at", "expires_on_drift",
    "sensitive_data_included", "raw_session_content_included",
}
ENGINE_RESUME_EXCLUSIONS = [
    "cleanup", "current", "external_embedding", "legacy_auto_reclassification",
    "provider_reindex",
]
PID_PREHASH_ENGINE_RECOVERY_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "queue_path", "queue_revision", "queue_pre_sha256",
    "catalog_sha256", "audit_id", "finding_snapshot_sha256", "plan_digest",
    "target_bindings_digest", "phase_slice_bindings_digest",
    "old_engine_sha256", "new_engine_sha256", "prior_transition_sha256",
    "preserved_prefix_sha256", "failed_task_id",
    "expected_launchd_state_sha256", "current_launchd_state_sha256",
    "postgresql_state_sha256", "approval_evidence_sha256",
    "authorization_sha256", "excluded_actions", "issued_at",
    "expires_on_drift", "sensitive_data_included",
    "raw_session_content_included",
}
COMPATIBLE_ENGINE_PREDECESSORS = {
    "5ecb37364e71c9a550032ca2d8aa070d60642c3f2f842801c3873eba373e3798",
    "05ef41148f7cbc287f0a44462a1362f26000b10eb1ba61ae6a966ca744620977",
    "a5bda84596b762ea33f24d5f0e9802fef2b03b7250fe807544399c823c74995a",
    "3c277868f1b715e181c533de92cc61912d81844eec141126b7f725cbd0d650c2",
    "0061389e855d40d36af1d7821e11d9c2bc81c1cc4fe07c6244df63e8d64dff13",
}

PLAN_AUTHORIZATION_BUNDLE_FIELDS = {"schema_version", "plan", "authorization"}
PLAN_AUTHORIZATION_PLAN_FIELDS = {
    "schema_version", "operation", "action_class", "plan_digest",
    "queue_binding", "scope", "targets", "implementation", "verification",
}
PLAN_AUTHORIZATION_QUEUE_BINDING_FIELDS = {
    "queue_id", "queue_path", "queue_revision", "queue_sha256",
    "catalog_sha256", "queue_plan_digest", "queue_target_bindings_digest",
    "phase_slice_bindings_digest",
}
PLAN_AUTHORIZATION_SCOPE_FIELDS = {
    "portable_only", "live", "memory", "current", "delete", "install",
    "sync", "queue_mutation", "remediation_apply", "post_audit_generator",
}
PLAN_AUTHORIZATION_TARGET_FIELDS = {"realpath", "pre_sha256", "pre_mode", "target_parent_directory"}
PLAN_AUTHORIZATION_FIELDS = {
    "status", "decision", "reason", "plan_digest", "authorization_digest",
}
A3_NO_OVERWRITE_LEASE_CLAIM_SCHEMA = "paishu-ceo-agent/a3-no-overwrite-lease-claim-v1"
A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA = "paishu-ceo-agent/a3-no-overwrite-post-hash-receipt-v1"
LEGACY_A3_NO_OVERWRITE_RECLAIM_SCHEMA = "paishu-ceo-agent/legacy-a3-no-overwrite-reclaim-v1"
LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID = "queue-be2bb4d859475f4cd027ad66"
LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID = "REMEDIATE-SLICE-9f807c20544d41b976f8aa9be224b4bf"
LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION = 104
LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256 = (
    "3ed153eb4eb6005b4b8a83b2d32b004fd812e3604af154cd8ac99ed372e82adc"
)
LEGACY_A3_INVALID_TERMINATION_SOURCE_QUEUE_SHA256 = (
    "55994a556773adba40eff0e85f66526da537383665ba76090f254a3f6bad9eaf"
)
LEGACY_A3_INVALID_TERMINATION_AUTHORIZATION_SHA256 = (
    "85be1a87578d9ba9f61eb900228280ecf52f79a0cda09a84731ce60d6a8c773b"
)
LEGACY_A3_INVALID_TERMINATION_ENGINE_SHA256 = (
    "c9124c9015c9fd9f52682c26e81a5810051613ff35aa4af4a8fb32f6b8d10412"
)
LEGACY_A3_INVALID_TERMINATION_REVISION = 105
A3_NO_OVERWRITE_LEASE_CLAIM_FIELDS = {
    "schema_version", "queue_id", "task_id", "approval_bundle_sha256",
    "prehash_digest", "lease_token_sha256", "missing_target_prehashes",
}
A3_NO_OVERWRITE_POST_HASH_RECEIPT_FIELDS = {
    "schema_version", "queue_id", "task_id", "approval_bundle_sha256",
    "prehash_digest", "lease_token_sha256", "post_hashes",
}
LEGACY_A3_NO_OVERWRITE_RECLAIM_FIELDS = {
    "schema_version", "queue_id", "task_id", "binding_revision",
    "approval_bundle_sha256", "prehash_digest", "lease_token_sha256",
    "lease_claimed_at", "lease_expires_at", "lease_queue_revision",
    "expired_lease_recovery", "post_hashes",
}
PARTIAL_REMEDIATION_SCOPE_SCHEMA = (
    "paishu-ceo-agent/partial-remediation-approval-scope-v1"
)
PARTIAL_REMEDIATION_SCOPE_FIELDS = {
    "schema_version", "finding_ids", "phase_slice_task_ids",
}
PREBINDING_SCOPE_SCHEMA = "paishu-ceo-agent/prebinding-finding-scope-v1"
PREBINDING_SCOPE_OPERATION = "bind-prebinding-scope"
EXTERNAL_RECEIPT_ADOPTION_SCHEMA = "paishu-ceo-agent/external-receipt-adoption-v1"
EXTERNAL_RECEIPT_ADOPTION_OPERATION = "adopt-external-receipt"
EXTERNAL_RECEIPT_SCHEMA = "paishu/a2-exact-live-mirror-receipt-v1"
PREBINDING_SCOPE_PACKET_FIELDS = {
    "schema_version", "operation", "decision", "owner_role", "rationale",
    "queue_id", "run_id", "queue_path", "binding_revision",
    "queue_sha256", "catalog_sha256", "engine_sha256", "audit_id",
    "artifact_set_sha256", "finding_snapshot_sha256",
    "selected_finding_ids", "omitted_finding_ids", "issued_at",
    "expires_on_drift", "mutation_authority", "approval_authority",
    "sensitive_data_included", "raw_session_content_included",
}
PREBINDING_SCOPE_LEDGER_FIELDS = {
    "schema_version", "operation", "decision", "owner_role", "selected_finding_ids",
    "omitted_finding_ids", "scope_digest", "packet_sha256", "bound_at",
    "approval_authority", "mutation_authority",
}

CONTINUATION_AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "run_id", "queue_path", "source_target_mode", "target_mode",
    "binding_revision", "catalog_sha256", "capability_registry_sha256",
    "audit_id", "audit_artifact_hashes", "audit_artifact_set_sha256",
    "finding_snapshot_sha256", "queue_prefix_sha256", "task_prefix_sha256",
    "event_prefix_sha256", "stage_prefix_sha256", "post_audit_directory",
    "post_audit_pre_hash", "engine_sha256", "idempotency_key",
    "remediation_authority", "plan_digest", "target_bindings_digest",
    "issued_at", "expires_on_drift", "external_side_effect",
    "data_leaves_device", "sensitive_data_included",
    "raw_session_content_included",
}

CONTINUATION_MARKER_FIELDS = {
    "schema_version", "operation", "source_target_mode", "target_mode",
    "queue_id", "run_id", "queue_path",
    "source_revision", "continuation_revision", "source_task_count",
    "source_event_count", "source_stage_count", "source_updated_at",
    "source_counts", "queue_prefix_sha256", "task_prefix_sha256",
    "event_prefix_sha256", "stage_prefix_sha256", "catalog_sha256",
    "capability_registry_sha256", "audit_id",
    "audit_artifact_set_sha256", "finding_snapshot_sha256",
    "post_audit_directory", "engine_sha256", "authorization_sha256",
    "idempotency_key", "remediation_authority", "continued_at",
}

SUPERSEDE_AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "run_id", "queue_path", "binding_revision",
    "queue_pre_sha256", "catalog_sha256", "capability_registry_sha256",
    "engine_sha256", "audit_id", "audit_artifact_set_sha256",
    "finding_snapshot_sha256", "plan_digest", "target_bindings_digest",
    "phase_slice_bindings_digest", "preserved_successful_result_hashes",
    "approval_evidence_summary", "approval_evidence_sha256", "issued_at",
    "expires_on_drift", "external_side_effect", "data_leaves_device",
    "sensitive_data_included", "raw_session_content_included",
}

INVALID_LEASE_SUPERSEDE_AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "run_id", "queue_path", "binding_revision",
    "queue_pre_sha256", "catalog_sha256", "invalid_contract",
    "invalid_task_id", "invalid_lease_expires_at", "invalid_lease_token_sha256",
    "source_validation_error_code", "approval_evidence_summary",
    "approval_evidence_sha256", "issued_at", "expires_on_drift",
    "external_side_effect", "data_leaves_device", "sensitive_data_included",
    "raw_session_content_included",
}

DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "run_id", "queue_path", "binding_revision",
    "queue_pre_sha256", "catalog_sha256", "capability_registry_sha256",
    "source_approval_engine_sha256", "recovery_engine_sha256",
    "audit_id", "audit_artifact_set_sha256", "finding_snapshot_sha256",
    "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
    "phase_slices_digest", "invalid_contract", "source_validation_error_code",
    "expired_a3_claims", "current_post_state_groups",
    "ready_a3_stale_parent", "waiting_a4_boundary",
    "successful_result_count", "successful_result_set_digest",
    "approval_evidence_summary", "approval_evidence_sha256", "issued_at",
    "expires_on_drift", "terminal_queue_supersede_authority",
    "successor_required", "excluded_actions", "external_side_effect",
    "data_leaves_device", "sensitive_data_included",
    "raw_session_content_included",
}

DOUBLE_EXPIRED_A3_CLAIM_FIELDS = {
    "task_id", "slice_id", "approval_binding_revision",
    "approval_bundle_sha256", "lease_claimed_at", "lease_expires_at",
    "lease_token_sha256", "lease_claim_sha256", "changed_target_count",
}
DOUBLE_EXPIRED_A3_POST_STATE_GROUP_FIELDS = {
    "task_id", "changed_target_prehashes", "current_post_hashes",
    "post_state_digest",
}
DOUBLE_EXPIRED_A3_STALE_PARENT_FIELDS = {
    "task_id", "slice_id", "approval_binding_revision",
    "approval_bundle_sha256", "approval_queue_revision",
    "approval_queue_sha256", "parent_task_id", "parent_status",
    "parent_result_sha256", "current_pre_hashes", "current_state_hashes",
    "target_parent_directory", "target_parent_mode",
    "target_parent_tree_sha256", "parent_global_prehash_stale",
    "post_state_groups_digest",
}
DOUBLE_EXPIRED_A4_BOUNDARY_FIELDS = {
    "task_id", "slice_id", "status", "current_pre_hashes",
    "current_state_hashes",
}
DOUBLE_EXPIRED_A3_TERMINATION_EVIDENCE_FIELDS = {
    "invalid_contract", "source_validation_error_code",
    "source_approval_engine_sha256", "recovery_engine_sha256",
    "expired_a3_claims", "current_post_state_groups",
    "ready_a3_stale_parent", "waiting_a4_boundary",
    "successful_result_count", "successful_result_set_digest",
}

CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_FIELDS = {
    "schema_version", "operation", "decision", "approver", "rationale",
    "queue_id", "run_id", "queue_path", "binding_revision",
    "queue_pre_sha256", "queue_catalog_sha256", "current_catalog_sha256",
    "predecessor_queue_path", "predecessor_queue_sha256", "predecessor_revision",
    "predecessor_termination_marker_sha256", "receipt_hashes",
    "approval_evidence_summary", "approval_evidence_sha256", "issued_at",
    "expires_on_drift", "external_side_effect", "data_leaves_device",
    "sensitive_data_included", "raw_session_content_included",
}

LEGACY_SUPERSEDE_AUTH_FIELDS = {
    "schema_version", "operation", "old_queue_path", "old_queue_id",
    "old_run_id", "expected_revision", "expected_state",
    "old_queue_pre_sha256", "catalog_sha256", "engine_sha256", "audit_id",
    "audit_artifact_set_sha256", "plan_digest", "target_bindings_digest",
    "phase_slice_bindings_digest", "event_count",
    "completed_slice_evidence", "supersede_reason",
    "approval_evidence_summary", "approval_evidence_sha256",
    "queue_cancel_authority", "fresh_queue_init_authority",
    "runtime_mutation_authority", "sensitive_data_included",
    "raw_session_content_included", "issued_at",
}

LEGACY_TERMINATION_MARKER_FIELDS = {
    "schema_version", "operation", "disposition", "reason_code",
    "queue_id", "run_id", "queue_path", "source_revision",
    "termination_revision", "source_queue_pre_sha256", "source_updated_at",
    "source_state", "source_current_stage", "source_counts",
    "source_cancel_requested", "source_task_count", "source_event_count",
    "source_event_prefix_sha256", "source_stage_count",
    "source_stage_prefix_sha256", "cancelled_task_statuses",
    "catalog_sha256", "capability_registry_sha256", "engine_sha256",
    "authorization_sha256", "approval_evidence_sha256", "audit_id",
    "audit_artifact_set_sha256", "finding_snapshot_sha256", "plan_digest",
    "target_bindings_digest", "phase_slice_bindings_digest",
    "preserved_successful_result_hashes", "cancel_revision",
    "cancel_event_seq", "legacy_authorized_source_revision",
    "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
    "verification_completed", "closeout_completed", "successor_required",
    "legacy_cancel_recovery", "invalid_termination_contract",
    "invalid_termination_task_id", "invalid_termination_lease_expires_at",
    "invalid_termination_lease_token_sha256",
    "invalid_termination_validation_error_code", "created_at",
}
TERMINATION_MARKER_FIELDS = LEGACY_TERMINATION_MARKER_FIELDS | {
    "double_expired_a3_terminal_evidence",
}

SUCCESSOR_LINK_FIELDS = {
    "schema_version", "predecessor_queue_path", "predecessor_queue_sha256",
    "predecessor_revision", "termination_marker",
}
COMPLETE_AUDIT_SUCCESSOR_LINK_FIELDS = {
    "schema_version", "predecessor_queue_path", "predecessor_queue_sha256",
    "predecessor_revision", "predecessor_queue_id", "predecessor_run_id",
    "predecessor_catalog_sha256", "predecessor_capability_registry_sha256",
    "successor_engine_sha256", "predecessor_audit_lineage",
    "predecessor_audit_lineage_sha256", "predecessor_finding_snapshot_sha256",
    "predecessor_state", "predecessor_current_stage",
}
PARTIAL_CLOSEOUT_SUCCESSOR_LINK_FIELDS = {
    "schema_version", "predecessor_queue_path", "predecessor_queue_sha256",
    "predecessor_revision", "predecessor_queue_id", "predecessor_run_id",
    "predecessor_catalog_sha256", "predecessor_capability_registry_sha256",
    "successor_engine_sha256", "predecessor_audit_artifact_set_sha256",
    "predecessor_finding_snapshot_sha256", "predecessor_plan_digest",
    "predecessor_target_bindings_digest",
    "predecessor_phase_slice_bindings_digest", "predecessor_state",
    "predecessor_current_stage", "active_finding_ids",
    "report_only_finding_ids", "scope_algorithm",
}
REQUIRED_TASK_NOT_APPLICABLE_FIELDS = {
    "schema_version", "task_id", "reason_code", "dependency_disposition",
    "successor_schema", "engine_generated", "runtime_mutation",
}


class QueueError(ValueError):
    """Fail-closed input, state, authority, dependency, or permission error."""

    def __init__(
        self,
        message: str,
        *,
        error_class: str = "validation",
        error_code: str = "QUEUE_INVALID",
    ) -> None:
        super().__init__(message)
        self.error_class = error_class
        self.error_code = error_code


def _reject_constant(value: str) -> None:
    raise QueueError(f"non-finite JSON constant is forbidden: {value}")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise QueueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def strict_json_text(text: str, label: str) -> Any:
    try:
        value = json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except (json.JSONDecodeError, QueueError) as exc:
        raise QueueError(f"invalid JSON in {label}: {exc}") from exc
    return value


def read_json(path: Path, *, require_absolute: bool = True) -> Any:
    if require_absolute and not path.is_absolute():
        raise QueueError(f"path must be absolute: {path}")
    if path.is_symlink() or not path.is_file():
        raise QueueError(f"regular non-symlink file required: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError(
            "JSON input is not valid UTF-8",
            error_class="input",
            error_code="JSON_UTF8_INVALID",
        ) from exc
    return strict_json_text(text, str(path))


def read_private_json_with_sha(path: Path) -> tuple[Any, str]:
    """Read and hash one mode-0600 JSON file through the checked descriptor."""
    if not path.is_absolute():
        raise QueueError(f"path must be absolute: {path}")
    try:
        if path.resolve(strict=True) != path:
            raise QueueError(f"path must be canonical: {path}")
        before = os.lstat(path)
    except (FileNotFoundError, OSError) as exc:
        raise QueueError(f"private authorization file is unavailable: {path}") from exc
    if not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode) != 0o600:
        raise QueueError("private authorization must be a mode-0600 regular file")
    flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise QueueError(f"private authorization cannot be opened safely: {path}") from exc
    try:
        opened = os.fstat(descriptor)
        if (
            not stat.S_ISREG(opened.st_mode)
            or stat.S_IMODE(opened.st_mode) != 0o600
            or (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino)
        ):
            raise QueueError("private authorization identity or mode changed before open")
        chunks: list[bytes] = []
        while True:
            block = os.read(descriptor, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
        after = os.fstat(descriptor)
        current = os.lstat(path)
        stable_fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        if (
            path.resolve(strict=True) != path
            or any(getattr(opened, field) != getattr(after, field) for field in stable_fields)
            or any(getattr(after, field) != getattr(current, field) for field in stable_fields)
            or not stat.S_ISREG(current.st_mode)
            or stat.S_IMODE(current.st_mode) != 0o600
        ):
            raise QueueError("private authorization changed while it was being read")
    except OSError as exc:
        raise QueueError(f"private authorization changed or became unavailable: {path}") from exc
    finally:
        os.close(descriptor)
    try:
        text = b"".join(chunks).decode("utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError(f"invalid UTF-8 in private authorization: {path}") from exc
    payload = b"".join(chunks)
    return strict_json_text(text, str(path)), sha256_bytes(payload)


def read_private_json(path: Path) -> Any:
    """Read one mode-0600 JSON file through the descriptor that was checked."""
    return read_private_json_with_sha(path)[0]
