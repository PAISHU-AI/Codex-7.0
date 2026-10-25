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


def approval_requires_persisted_plan_bundle(
    queue: dict[str, Any], definition: dict[str, Any],
) -> bool:
    """Require durable A3 plan evidence only for tasks that bind A3 write authority."""
    return (
        queue.get("approval_contract_version") == APPROVAL_CONTRACT_CURRENT
        and queue.get("target_mode") == "REMEDIATE"
        and definition.get("action_class") == "A3"
        and definition.get("kind") in {
            "approval-gate",
            "finding-remediation",
            "finding-remediation-slice",
        }
    )


def validate_persisted_plan_bundle(
    bundle_path: Path, expected_sha256: str, queue: dict[str, Any], queue_path: Path,
    *, require_current_queue_binding: bool = True,
    require_current_target_state: bool = True,
    allow_claimed_a3_target_parent_directory: bool = False,
) -> dict[str, str]:
    """Prove a mode-0600 A3 source plan is still exact before Queue mutation."""
    if not isinstance(expected_sha256, str) or not SHA256.fullmatch(expected_sha256):
        raise QueueError("approval bundle SHA-256 is invalid")
    try:
        canonical_bundle_path = bundle_path.resolve(strict=True)
    except OSError as exc:
        raise QueueError("approval bundle is unavailable") from exc
    if not bundle_path.is_absolute() or canonical_bundle_path != bundle_path:
        raise QueueError("approval bundle path must be absolute and canonical")
    value, actual_sha256 = read_private_json_with_sha(bundle_path)
    if actual_sha256 != expected_sha256:
        raise QueueError("approval bundle SHA-256 drifted")
    if not isinstance(value, dict) or set(value) != PLAN_AUTHORIZATION_BUNDLE_FIELDS:
        raise QueueError("approval bundle fields mismatch")
    if value.get("schema_version") != PLAN_AUTHORIZATION_BUNDLE_SCHEMA:
        raise QueueError("approval bundle schema mismatch")
    plan = value.get("plan")
    authorization = value.get("authorization")
    if not isinstance(plan, dict) or set(plan) != PLAN_AUTHORIZATION_PLAN_FIELDS:
        raise QueueError("approval bundle plan fields mismatch")
    if not isinstance(authorization, dict) or set(authorization) != PLAN_AUTHORIZATION_FIELDS:
        raise QueueError("approval bundle authorization fields mismatch")
    if (
        plan.get("schema_version") != PLAN_AUTHORIZATION_BUNDLE_SCHEMA
        or plan.get("action_class") != "A3"
        or not isinstance(plan.get("operation"), str)
        or not plan["operation"]
        or not isinstance(plan.get("plan_digest"), str)
        or not SHA256.fullmatch(plan["plan_digest"])
        or authorization.get("plan_digest") != plan["plan_digest"]
        or authorization.get("status") not in {"waiting_approval", "approved"}
        or authorization.get("decision") not in {None, "approved"}
        or not isinstance(authorization.get("reason"), str)
        or not isinstance(authorization.get("authorization_digest"), str)
        or not SHA256.fullmatch(authorization["authorization_digest"])
    ):
        raise QueueError("approval bundle plan or authorization is invalid")
    binding = plan.get("queue_binding")
    if not isinstance(binding, dict) or set(binding) != PLAN_AUTHORIZATION_QUEUE_BINDING_FIELDS:
        raise QueueError("approval bundle queue binding fields mismatch")
    expected_binding = {
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_revision": queue["revision"],
        "queue_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        "queue_plan_digest": queue.get("plan_digest"),
        "queue_target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
    }
    if require_current_queue_binding and binding != expected_binding:
        raise QueueError("approval bundle queue binding drifted")
    scope = plan.get("scope")
    if not isinstance(scope, dict) or set(scope) != PLAN_AUTHORIZATION_SCOPE_FIELDS:
        raise QueueError("approval bundle scope fields mismatch")
    if scope.get("portable_only") is not True or any(
        scope.get(field) is not False for field in PLAN_AUTHORIZATION_SCOPE_FIELDS - {"portable_only"}
    ):
        raise QueueError("approval bundle scope is not Portable-only A3")
    targets = plan.get("targets")
    if not isinstance(targets, list) or not targets:
        raise QueueError("approval bundle targets are missing")
    seen: set[str] = set()
    target_prehashes: dict[str, str] = {}
    for target in targets:
        if not isinstance(target, dict) or set(target) != PLAN_AUTHORIZATION_TARGET_FIELDS:
            raise QueueError("approval bundle target fields mismatch")
        realpath = target.get("realpath")
        target_path = Path(realpath) if isinstance(realpath, str) else None
        pre_sha256 = target.get("pre_sha256")
        missing_target = pre_sha256 == "missing"
        parent_directory = target.get("target_parent_directory")
        if missing_target:
            expected_parent = target_path.parent if target_path is not None else None
            if parent_directory is None:
                try:
                    target_canonical = expected_parent.resolve(strict=True) / target_path.name
                except OSError as exc:
                    raise QueueError("approval bundle target parent is unavailable") from exc
            else:
                parent_path = Path(parent_directory) if isinstance(parent_directory, str) else None
                parent_exists = (
                    parent_path is not None
                    and (parent_path.exists() or parent_path.is_symlink())
                )
                if (
                    parent_path is None or not parent_path.is_absolute()
                    or expected_parent is None or parent_path != expected_parent
                    or parent_path.is_symlink()
                    or not parent_path.parent.is_dir() or parent_path.parent.is_symlink()
                    or (
                        parent_exists
                        and (
                            not allow_claimed_a3_target_parent_directory
                            or not parent_path.is_dir()
                            or stat.S_IMODE(parent_path.stat().st_mode) != 0o755
                        )
                    )
                ):
                    raise QueueError("approval bundle target parent is invalid")
                target_canonical = parent_path.parent.resolve(strict=True) / parent_path.name / target_path.name
        elif require_current_target_state:
            try:
                target_canonical = (
                    target_path.resolve(strict=True)
                    if target_path is not None else None
                )
            except OSError as exc:
                raise QueueError("approval bundle target is unavailable") from exc
        else:
            target_canonical = (
                target_path.resolve(strict=False)
                if target_path is not None else None
            )
        if (
            not isinstance(realpath, str)
            or target_path is None
            or not target_path.is_absolute()
            or target_canonical != target_path
            or realpath in seen
            or (
                missing_target
                and target.get("pre_mode") is not None
            )
            or (not missing_target and parent_directory is not None)
            or (
                not missing_target
                and (
                    not isinstance(target.get("pre_mode"), int)
                    or not isinstance(pre_sha256, str)
                    or not SHA256.fullmatch(pre_sha256)
                )
            )
        ):
            raise QueueError("approval bundle target is invalid")
        if require_current_target_state:
            if missing_target:
                try:
                    target_path.lstat()
                except FileNotFoundError:
                    pass
                except OSError as exc:
                    raise QueueError("approval bundle target is unavailable") from exc
                else:
                    raise QueueError("approval bundle target pre-hash or mode drifted")
            elif (
                stat.S_IMODE(target_path.stat().st_mode) != target["pre_mode"]
                or sha256_file(target_path) != pre_sha256
            ):
                raise QueueError("approval bundle target pre-hash or mode drifted")
        seen.add(realpath)
        target_prehashes[realpath] = pre_sha256
    if not isinstance(plan.get("implementation"), list) or not isinstance(plan.get("verification"), list):
        raise QueueError("approval bundle plan narrative fields are invalid")
    return target_prehashes


def a3_no_overwrite_missing_targets(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
    *, require_current_target_state: bool,
    allow_claimed_a3_target_parent_directory: bool = False,
) -> tuple[str, dict[str, str]]:
    """Return the frozen missing targets for one persisted A3 approval."""
    bundle_sha256, prehashes = a3_bound_target_prehashes(
        queue, task_id, record, queue_path,
        require_current_target_state=require_current_target_state,
        allow_claimed_a3_target_parent_directory=(
            allow_claimed_a3_target_parent_directory
        ),
    )
    return bundle_sha256, {
        target: expected for target, expected in prehashes.items()
        if expected == "missing"
    }


def a3_bound_target_prehashes(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
    *, require_current_target_state: bool,
    allow_claimed_a3_target_parent_directory: bool = False,
) -> tuple[str, dict[str, str]]:
    """Return every frozen target pre-hash for one persisted A3 approval."""
    definition = record["definition"]
    if not approval_requires_persisted_plan_bundle(queue, definition):
        return "", {}
    approval = record.get("approval")
    if not isinstance(approval, dict):
        raise QueueError("A3 task lacks its persisted approval")
    bundle_path = approval.get("plan_authorization_bundle_path")
    bundle_sha256 = approval.get("plan_authorization_bundle_sha256")
    if not isinstance(bundle_path, str):
        raise QueueError("stored approval bundle path is invalid")
    prehashes = validate_persisted_plan_bundle(
        Path(bundle_path), bundle_sha256, queue, queue_path,
        require_current_queue_binding=False,
        require_current_target_state=require_current_target_state,
        allow_claimed_a3_target_parent_directory=(
            allow_claimed_a3_target_parent_directory
        ),
    )
    return bundle_sha256, prehashes


def a3_changed_bound_targets(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> tuple[str, dict[str, str]]:
    """Return bound A3 targets whose current state differs from the frozen pre-hash."""
    bundle_sha256, prehashes = a3_bound_target_prehashes(
        queue, task_id, record, queue_path,
        require_current_target_state=False,
        allow_claimed_a3_target_parent_directory=True,
    )
    changed = {
        target: expected for target, expected in prehashes.items()
        if sha256_path(Path(target)) != expected
    }
    return bundle_sha256, changed


def a3_no_overwrite_lease_claim(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
    lease_token: str, *, require_current_target_state: bool,
) -> dict[str, Any] | None:
    """Bind a claimed A3 no-overwrite operation to its exact missing targets."""
    bundle_sha256, bound_targets = a3_bound_target_prehashes(
        queue, task_id, record, queue_path,
        require_current_target_state=require_current_target_state,
        allow_claimed_a3_target_parent_directory=True,
    )
    if not bound_targets:
        return None
    return {
        "schema_version": A3_NO_OVERWRITE_LEASE_CLAIM_SCHEMA,
        "queue_id": queue["queue_id"],
        "task_id": task_id,
        "approval_bundle_sha256": bundle_sha256,
        "prehash_digest": sha256_bytes(canonical_json(bound_targets)),
        "lease_token_sha256": sha256_bytes(lease_token.encode("utf-8")),
        "missing_target_prehashes": bound_targets,
    }


def validate_a3_no_overwrite_active_lease(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> dict[str, Any] | None:
    """Allow only the claimant that consumed a missing pre-hash to proceed."""
    if record.get("status") != "RUNNING":
        return None
    lease = record.get("lease")
    if not isinstance(lease, dict) or not isinstance(lease.get("token"), str):
        return None
    expected = a3_no_overwrite_lease_claim(
        queue, task_id, record, queue_path, lease["token"],
        require_current_target_state=False,
    )
    if expected is None:
        return None
    claim = lease.get("a3_no_overwrite_claim")
    if not isinstance(claim, dict) or set(claim) != A3_NO_OVERWRITE_LEASE_CLAIM_FIELDS:
        raise QueueError("A3 no-overwrite lease claim is invalid")
    if claim != expected:
        raise QueueError("A3 no-overwrite lease claim drifted")
    return claim


def validate_a3_no_overwrite_post_hash_receipt(
    queue: dict[str, Any], task_id: str, record: dict[str, Any],
    result: dict[str, Any], queue_path: Path, *, require_active_lease: bool,
) -> bool:
    """Settle an applied missing target against the exact claim and post-hash."""
    bundle_sha256, changed = a3_changed_bound_targets(
        queue, task_id, record, queue_path,
    )
    if not changed:
        return False
    receipt = result.get("a3_no_overwrite_post_hash_receipt")
    if not isinstance(receipt, dict) or set(receipt) != A3_NO_OVERWRITE_POST_HASH_RECEIPT_FIELDS:
        raise QueueError("A3 no-overwrite completion lacks a post-hash receipt")
    expected_prehash_digest = sha256_bytes(canonical_json(changed))
    if (
        receipt.get("schema_version") != A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA
        or receipt.get("queue_id") != queue["queue_id"]
        or receipt.get("task_id") != task_id
        or receipt.get("approval_bundle_sha256") != bundle_sha256
        or receipt.get("prehash_digest") != expected_prehash_digest
        or not isinstance(receipt.get("lease_token_sha256"), str)
        or not SHA256.fullmatch(receipt["lease_token_sha256"])
    ):
        raise QueueError("A3 no-overwrite post-hash receipt binding drifted")
    post_hashes = receipt.get("post_hashes")
    if (
        not isinstance(post_hashes, dict)
        or set(post_hashes) != set(changed)
        or any(not isinstance(value, str) or not SHA256.fullmatch(value) for value in post_hashes.values())
    ):
        raise QueueError("A3 no-overwrite post-hashes are invalid")
    for target, expected in post_hashes.items():
        if sha256_path(Path(target)) != expected:
            raise QueueError(f"A3 no-overwrite post-hash drift: {target}")
    if require_active_lease:
        claim = validate_a3_no_overwrite_active_lease(
            queue, task_id, record, queue_path,
        )
        if claim is None or receipt["lease_token_sha256"] != claim["lease_token_sha256"]:
            raise QueueError("A3 no-overwrite completion lease binding drifted")
    return True


def legacy_a3_no_overwrite_reclaim_context(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> tuple[str, dict[str, str], int] | None:
    """Return the one historical no-overwrite binding that may be reclaimed."""
    if (
        queue.get("queue_id") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID
        or task_id != LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
    ):
        return None
    definition = record.get("definition")
    approval = record.get("approval")
    if (
        not isinstance(definition, dict)
        or definition.get("action_class") != "A3"
        or queue.get("target_mode") != "REMEDIATE"
        or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
        or not isinstance(approval, dict)
        or approval.get("task_id") != task_id
        or approval.get("queue_id") != queue["queue_id"]
        or approval.get("phase") != "A3"
        or not isinstance(approval.get("binding_revision"), int)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim binding is invalid")
    bundle_sha256, missing = a3_no_overwrite_missing_targets(
        queue, task_id, record, queue_path,
        require_current_target_state=False,
        allow_claimed_a3_target_parent_directory=True,
    )
    if not missing or approval.get("current_pre_hashes") != missing:
        raise QueueError("legacy A3 no-overwrite reclaim targets are invalid")
    bundle_path = approval.get("plan_authorization_bundle_path")
    bundle = read_json(Path(bundle_path).resolve())
    bundle_binding = bundle["plan"]["queue_binding"]
    if (
        bundle_binding.get("queue_id") != queue["queue_id"]
        or bundle_binding.get("queue_revision") != approval["binding_revision"]
        or approval.get("target_realpaths") != list(missing)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim revision or task drifted")
    return bundle_sha256, missing, approval["binding_revision"]


def legacy_a3_no_overwrite_reclaim_record(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> dict[str, Any] | None:
    """Create the one-shot record for the known legacy claimant without a claim."""
    context = legacy_a3_no_overwrite_reclaim_context(queue, task_id, record, queue_path)
    if context is None:
        return None
    if record.get("status") != "RUNNING" or record.get("result") is not None:
        raise QueueError("legacy A3 no-overwrite reclaim task is not uniquely RUNNING")
    lease = record.get("lease")
    if isinstance(lease, dict) and "a3_no_overwrite_claim" in lease:
        return None
    required_lease_fields = {"worker", "token", "claimed_at", "expires_at"}
    if (
        not isinstance(lease, dict)
        or set(lease) != required_lease_fields
        or not isinstance(lease.get("token"), str)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim lease is invalid")
    lease_claimed_at = parse_time(lease.get("claimed_at"), "legacy reclaim lease claimed_at")
    lease_expires_at = parse_time(lease.get("expires_at"), "legacy reclaim lease expiry")
    if lease_expires_at > dt.datetime.now(dt.timezone.utc):
        raise QueueError("legacy A3 no-overwrite reclaim requires an expired lease")
    lease_token_sha256 = sha256_bytes(lease["token"].encode("utf-8"))
    if lease_token_sha256 != LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256:
        raise QueueError("legacy A3 no-overwrite reclaim lease token is not allowlisted")
    bundle_sha256, missing, binding_revision = context
    post_hashes = {target: sha256_path(Path(target)) for target in missing}
    if any(value == "missing" for value in post_hashes.values()):
        raise QueueError("legacy A3 no-overwrite reclaim target post-hash is missing")
    return {
        "schema_version": LEGACY_A3_NO_OVERWRITE_RECLAIM_SCHEMA,
        "queue_id": queue["queue_id"],
        "task_id": task_id,
        "binding_revision": binding_revision,
        "approval_bundle_sha256": bundle_sha256,
        "prehash_digest": sha256_bytes(canonical_json(missing)),
        "lease_token_sha256": lease_token_sha256,
        "lease_claimed_at": lease["claimed_at"],
        "lease_expires_at": lease["expires_at"],
        "lease_queue_revision": LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION,
        "expired_lease_recovery": True,
        "post_hashes": post_hashes,
    }


def legacy_a3_no_overwrite_reclaim_pre_mutation_allowed(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], queue_path: Path,
) -> bool:
    """Admit one exact legacy claimant through pre-mutation ledger validation."""
    if (
        queue.get("queue_id") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID
        or queue.get("revision") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION
        or task_id != LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
        or record.get("status") != "RUNNING"
        or record.get("result") is not None
    ):
        return False
    try:
        return legacy_a3_no_overwrite_reclaim_record(
            queue, task_id, record, queue_path,
        ) is not None
    except QueueError:
        return False


def validate_legacy_a3_no_overwrite_reclaim(
    queue: dict[str, Any], task_id: str, record: dict[str, Any], result: dict[str, Any],
    queue_path: Path, *, require_active_lease: bool,
) -> bool:
    """Validate the narrowly allowlisted legacy settlement after claim metadata loss."""
    reclaim = result.get("legacy_a3_no_overwrite_reclaim")
    if reclaim is None:
        return False
    if not isinstance(reclaim, dict) or set(reclaim) != LEGACY_A3_NO_OVERWRITE_RECLAIM_FIELDS:
        raise QueueError("legacy A3 no-overwrite reclaim record is invalid")
    context = legacy_a3_no_overwrite_reclaim_context(queue, task_id, record, queue_path)
    if context is None:
        raise QueueError("legacy A3 no-overwrite reclaim is not allowlisted")
    bundle_sha256, missing, binding_revision = context
    if (
        reclaim.get("schema_version") != LEGACY_A3_NO_OVERWRITE_RECLAIM_SCHEMA
        or reclaim.get("queue_id") != queue["queue_id"]
        or reclaim.get("task_id") != task_id
        or reclaim.get("binding_revision") != binding_revision
        or reclaim.get("approval_bundle_sha256") != bundle_sha256
        or reclaim.get("prehash_digest") != sha256_bytes(canonical_json(missing))
        or reclaim.get("lease_token_sha256")
        != LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256
        or not isinstance(reclaim.get("lease_claimed_at"), str)
        or not isinstance(reclaim.get("lease_expires_at"), str)
        or reclaim.get("lease_queue_revision") != LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION
        or reclaim.get("expired_lease_recovery") is not True
    ):
        raise QueueError("legacy A3 no-overwrite reclaim record drifted")
    parse_time(reclaim["lease_claimed_at"], "legacy reclaim record claimed_at")
    if (
        parse_time(reclaim["lease_expires_at"], "legacy reclaim record expires_at")
        > dt.datetime.now(dt.timezone.utc)
    ):
        raise QueueError("legacy A3 no-overwrite reclaim record requires an expired lease")
    post_hashes = reclaim.get("post_hashes")
    if (
        not isinstance(post_hashes, dict)
        or set(post_hashes) != set(missing)
        or any(not isinstance(value, str) or not SHA256.fullmatch(value) for value in post_hashes.values())
    ):
        raise QueueError("legacy A3 no-overwrite reclaim post-hashes are invalid")
    for target, expected in post_hashes.items():
        if sha256_path(Path(target)) != expected:
            raise QueueError(f"legacy A3 no-overwrite reclaim post-hash drift: {target}")
    if require_active_lease:
        lease = record.get("lease")
        if (
            record.get("status") != "RUNNING"
            or not isinstance(lease, dict)
            or set(lease) != {"worker", "token", "claimed_at", "expires_at"}
            or parse_time(lease.get("expires_at"), "legacy reclaim active lease expiry")
            > dt.datetime.now(dt.timezone.utc)
            or reclaim["lease_token_sha256"] != sha256_bytes(lease["token"].encode("utf-8"))
            or reclaim["lease_claimed_at"] != lease["claimed_at"]
            or reclaim["lease_expires_at"] != lease["expires_at"]
        ):
            raise QueueError("legacy A3 no-overwrite reclaim lease binding drifted")
    return True


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    """Hash one exact file or directory target without following symlinks."""
    if not path.exists():
        return "missing"
    if path.is_symlink():
        raise QueueError(f"exact target may not be a symlink: {path}")
    if path.is_file():
        return sha256_file(path)
    if not path.is_dir():
        raise QueueError(f"exact target must be a file or directory: {path}")
    rows: list[list[str]] = []
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise QueueError(f"exact target tree may not contain symlinks: {item}")
        if item.is_file():
            rows.append([item.relative_to(path).as_posix(), sha256_file(item)])
    return sha256_bytes(canonical_json(rows))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def parse_time(value: Any, label: str) -> dt.datetime:
    if not isinstance(value, str):
        raise QueueError(f"{label} must be an ISO timestamp")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise QueueError(f"{label} must be an ISO timestamp") from exc
    if parsed.tzinfo is None:
        raise QueueError(f"{label} must include an offset")
    return parsed


def _fixed(project: Path, *argv: str) -> list[str]:
    resolved: list[str] = []
    for item in argv:
        if item.startswith("@/"):
            resolved.append(str(project / item[2:]))
        else:
            resolved.append(item)
    return resolved


def _python(script: str, *args: str) -> Callable[[Path, dict[str, Any]], list[str]]:
    return lambda project, queue: _fixed(project, sys.executable, "-B", f"@/{script}", *args)


def _bound_agent_root(queue: dict[str, Any]) -> Path:
    """Resolve the Agent root that owns the Queue-bound catalog."""
    catalog_path = Path(queue["catalog_path"])
    return catalog_path.parent.parent


def _bound_agent_script(queue: dict[str, Any], script: str) -> str:
    """Resolve an Agent-owned handler from the Queue-bound catalog authority.

    This keeps persisted argv evidence stable when the candidate engine audits a
    ledger created by the canonical Portable Agent, while new candidate queues
    still execute only their own staged Agent script.
    """
    return str(_bound_agent_root(queue) / "scripts" / script)


def _exact14_manifest_paths(project: Path, queue: dict[str, Any]) -> tuple[Path, Path]:
    root = project / "00_RUNTIME_GOVERNANCE/queues/authorizations"
    stem = f"{queue['queue_id']}-REMEDIATE-REFRESH-MANIFESTS"
    return root / f"{stem}-plan.json", root / f"{stem}-authorization.json"


def _exact14_manifest_argv(project: Path, queue: dict[str, Any]) -> list[str]:
    plan, authorization = _exact14_manifest_paths(project, queue)
    return [
        sys.executable, "-B", _bound_agent_script(queue, "exact_manifest_transaction.py"),
        "apply", "--plan", str(plan), "--authorization", str(authorization),
    ]


HANDLER_BUILDERS: dict[str, Callable[[Path, dict[str, Any]], list[str]]] = {
    "validate-ceo-agent": _python("scripts/validate_paishu_ceo_agent.py"),
    "audit-runtime-version": _python("scripts/audit_runtime_version_contract.py"),
    "audit-portable-runtime": _python("scripts/audit_portable_runtime.py"),
    "audit-role-activation": _python("scripts/audit_role_activation_contract.py"),
    "audit-skill-lifecycle": _python("scripts/audit_skill_lifecycle.py"),
    "audit-project-memory-evidence": _python("scripts/audit_project_memory_evidence.py"),
    "audit-project-agents": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs"),
    "audit-project-memory": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs"),
    "audit-memory-system": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs"),
    "audit-skill-execution-tiers": _python("scripts/audit_skill_execution_tiers.py"),
    "audit-skill-frontmatter": _python("scripts/audit_skill_frontmatter_yaml.py"),
    "verify-skill-routes": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs"),
    "check-skill-source-review": _python("scripts/generate_skill_source_review.py", "--check"),
    "audit-knowledge-governance": lambda p, q: [
        sys.executable,
        "-B",
        _bound_agent_script(q, "knowledge_governance.py"),
        "audit",
        "--project-root",
        str(p),
        "--service-mode",
        "auto",
    ],
    "audit-commercial-content": _python("scripts/audit_commercial_pack_content.py"),
    "restore-dry-run": lambda p, q: _fixed(p, "bash", "@/scripts/restore_on_new_mac.sh", "--dry-run"),
    "verify-restored-runtime": lambda p, q: _fixed(
        p, "bash", "@/scripts/verify_restored_runtime.sh",
    ),
    "audit-current-package-freshness": _python("scripts/audit_asset_pack_freshness.py", "--package", "PAISHU-Codex-Current"),
    "generate-runtime-governance-manifests": _exact14_manifest_argv,
    "validate-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["audit_directory"],
    ),
    "validate-post-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["post_audit_directory"],
    ),
    "verify-current-checksum": lambda p, q: _fixed(p, "bash", "@/scripts/verify_colleague_pack_checksum.sh", "PAISHU-Codex-Current.SHA256.txt"),
    "final-release-check": lambda p, q: _fixed(p, "bash", "@/scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"),
}


HANDLER_PREFLIGHTS: dict[str, str] = {
    "validate-ceo-agent": "project-readonly",
    "audit-runtime-version": "project-readonly",
    "audit-portable-runtime": "project-readonly",
    "audit-role-activation": "project-readonly",
    "audit-skill-lifecycle": "project-readonly",
    "audit-project-memory-evidence": "project-readonly",
    "audit-project-agents": "project-readonly",
    "audit-project-memory": "project-readonly",
    "audit-memory-system": "project-readonly",
    "audit-skill-execution-tiers": "project-readonly",
    "audit-skill-frontmatter": "project-readonly",
    "verify-skill-routes": "project-readonly",
    "check-skill-source-review": "project-readonly",
    "audit-knowledge-governance": "agent-readonly",
    "audit-commercial-content": "project-readonly",
    "restore-dry-run": "project-readonly",
    "verify-restored-runtime": "project-readonly",
    "audit-current-package-freshness": "project-readonly",
    "generate-runtime-governance-manifests": "project-writer-manifests",
    "validate-audit-artifacts": "project-readonly",
    "validate-post-audit-artifacts": "project-readonly",
    "verify-current-checksum": "project-readonly",
    "final-release-check": "project-readonly",
}
HANDLER_PREFLIGHT_PROFILES = {
    "project-readonly", "agent-readonly", "project-writer-manifests",
}


VALIDATOR_HANDLERS = {
    name
    for name in HANDLER_BUILDERS
    if name.startswith(("audit-", "validate-", "verify-", "check-", "final-"))
}


def _fixed_script_preflight(path: Path, allowed_root: Path) -> None:
    """Require a readable fixed script whose resolved identity stays in scope."""
    try:
        metadata = os.lstat(path)
    except FileNotFoundError as exc:
        raise QueueError(
            "fixed handler input is unavailable",
            error_class="dependency",
            error_code="HANDLER_INPUT_NOT_FOUND",
        ) from exc
    except PermissionError as exc:
        raise QueueError(
            "fixed handler input cannot be inspected",
            error_class="permission",
            error_code="HANDLER_INPUT_NOT_READABLE",
        ) from exc
    if stat.S_ISLNK(metadata.st_mode):
        raise QueueError(
            "fixed handler input cannot be a symlink",
            error_class="permission",
            error_code="HANDLER_INPUT_SYMLINK",
        )
    if not stat.S_ISREG(metadata.st_mode):
        raise QueueError(
            "fixed handler input must be a regular file",
            error_class="dependency",
            error_code="HANDLER_INPUT_NOT_REGULAR",
        )
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(allowed_root.resolve(strict=True))
    except (FileNotFoundError, ValueError) as exc:
        raise QueueError(
            "fixed handler input resolves outside its allowlisted root",
            error_class="permission",
            error_code="HANDLER_INPUT_OUTSIDE_ROOT",
        ) from exc
    if not os.access(resolved, os.R_OK):
        raise QueueError(
            "fixed handler input is not readable",
            error_class="permission",
            error_code="HANDLER_INPUT_NOT_READABLE",
        )


def _manifest_writer_preflight(project: Path) -> None:
    """Validate the exact manifest write root without creating any path."""
    governance = project / "00_RUNTIME_GOVERNANCE"
    manifest_root = governance / "manifests"
    for candidate, missing_code in (
        (project, "PROJECT_ROOT_NOT_FOUND"),
        (governance, "MANIFEST_WRITE_PARENT_NOT_FOUND"),
    ):
        try:
            metadata = os.lstat(candidate)
        except FileNotFoundError as exc:
            raise QueueError(
                "manifest write parent is unavailable",
                error_class="dependency",
                error_code=missing_code,
            ) from exc
        if stat.S_ISLNK(metadata.st_mode):
            raise QueueError(
                "manifest write parent cannot be a symlink",
                error_class="permission",
                error_code="MANIFEST_WRITE_PARENT_SYMLINK",
            )
        if not stat.S_ISDIR(metadata.st_mode):
            raise QueueError(
                "manifest write parent must be a directory",
                error_class="dependency",
                error_code="MANIFEST_WRITE_PARENT_NOT_DIRECTORY",
            )
        if not os.access(candidate, os.W_OK | os.X_OK):
            raise QueueError(
                "manifest write parent is not writable",
                error_class="permission",
                error_code="MANIFEST_WRITE_PARENT_NOT_WRITABLE",
            )
    if manifest_root.exists() or manifest_root.is_symlink():
        metadata = os.lstat(manifest_root)
        if stat.S_ISLNK(metadata.st_mode):
            raise QueueError(
                "manifest write root cannot be a symlink",
                error_class="permission",
                error_code="MANIFEST_WRITE_ROOT_SYMLINK",
            )
        if not stat.S_ISDIR(metadata.st_mode):
            raise QueueError(
                "manifest write root must be a directory",
                error_class="dependency",
                error_code="MANIFEST_WRITE_ROOT_NOT_DIRECTORY",
            )
        if not os.access(manifest_root, os.W_OK | os.X_OK):
            raise QueueError(
                "manifest write root is not writable",
                error_class="permission",
                error_code="MANIFEST_WRITE_ROOT_NOT_WRITABLE",
            )


def _exact14_manifest_preflight(
    project: Path, queue: dict[str, Any], queue_path: Path,
) -> None:
    _manifest_writer_preflight(project)
    plan_path, authorization_path = _exact14_manifest_paths(project, queue)
    plan, plan_sha = read_private_json_with_sha(plan_path.resolve())
    authorization, _ = read_private_json_with_sha(authorization_path.resolve())
    binding = plan.get("queue_binding") if isinstance(plan, dict) else None
    expected = {
        "queue_id": queue["queue_id"], "queue_path": str(queue_path),
        "binding_revision": queue["revision"], "queue_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"], "engine_sha256": engine_sha256(),
        "audit_id": queue["audit_lineage"]["audit_id"],
        "artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
        "task_id": "REMEDIATE-REFRESH-MANIFESTS",
        "target_set_digest": sha256_bytes(canonical_json(plan.get("targets"))),
    }
    if binding != expected:
        raise QueueError("exact14 Queue binding drift", error_class="validation", error_code="MANIFEST14_QUEUE_BINDING_DRIFT")
    expected_authorization = {
        "schema_version": "paishu-ceo-agent/exact14-manifest-authorization-v1",
        "approved": True, "plan_id": plan.get("plan_id"),
        "plan_sha256": plan_sha, "queue_binding": binding,
        "target_realpaths": [str(project / row["relative_path"]) for row in plan.get("targets", [])],
    }
    if authorization != expected_authorization:
        raise QueueError("exact14 authorization drift", error_class="validation", error_code="MANIFEST14_AUTHORIZATION_DRIFT")
    wrapper_path = _bound_agent_root(queue) / "scripts/exact_manifest_transaction.py"
    spec = importlib.util.spec_from_file_location("exact14_manifest_preflight", wrapper_path)
    if spec is None or spec.loader is None:
        raise QueueError("exact14 wrapper unavailable", error_class="dependency", error_code="MANIFEST14_WRAPPER_UNAVAILABLE")
    wrapper = importlib.util.module_from_spec(spec); spec.loader.exec_module(wrapper)
    if wrapper.validate_plan(plan) != "ready":
        raise QueueError("exact14 plan drift", error_class="validation", error_code="MANIFEST14_PLAN_DRIFT")


def preflight_handler_argv(
    queue: dict[str, Any], task_id: str, argv: list[str], queue_path: Path | None = None,
) -> None:
    """Fail before claiming when execution authority is unavailable.

    The preflight records no filesystem contents.  It distinguishes a missing
    dependency from a denied executable or unreadable fixed input so a failed
    launch cannot strand a durable Queue lease.
    """
    project = Path(queue["project_root"])
    if not project.is_dir():
        raise QueueError(
            "project root is unavailable",
            error_class="dependency",
            error_code="PROJECT_ROOT_NOT_FOUND",
        )
    if not os.access(project, os.R_OK | os.X_OK):
        raise QueueError(
            "project root is not readable",
            error_class="permission",
            error_code="PROJECT_ROOT_NOT_READABLE",
        )
    executable = Path(argv[0]) if Path(argv[0]).is_absolute() else None
    resolved = str(executable) if executable is not None else shutil.which(argv[0])
    if resolved is None or not Path(resolved).is_file():
        raise QueueError(
            "allowlisted executable is unavailable",
            error_class="dependency",
            error_code="EXECUTABLE_NOT_FOUND",
        )
    if not os.access(resolved, os.X_OK):
        raise QueueError(
            "allowlisted executable is not executable",
            error_class="permission",
            error_code="EXECUTABLE_NOT_ALLOWED",
        )
    record = queue["tasks"][task_id]
    handler = record["definition"].get("handler")
    profile = HANDLER_PREFLIGHTS.get(handler)
    if profile not in HANDLER_PREFLIGHT_PROFILES:
        raise QueueError(
            "allowlisted handler has no fixed preflight profile",
            error_class="dependency",
            error_code="HANDLER_PREFLIGHT_PROFILE_MISSING",
        )
    exact14_handler = handler == "generate-runtime-governance-manifests"
    allowed_script_root = (
        _bound_agent_root(queue)
        if profile == "agent-readonly" or exact14_handler
        else project.resolve(strict=True)
    )
    for item in argv[1:]:
        candidate = Path(item)
        if not candidate.is_absolute():
            continue
        if candidate.suffix in {".py", ".sh", ".mjs"}:
            _fixed_script_preflight(candidate, allowed_script_root)
    if profile == "project-writer-manifests" and not exact14_handler:
        _manifest_writer_preflight(project)
    if exact14_handler:
        if queue_path is None:
            raise QueueError("exact14 Queue path unavailable", error_class="validation", error_code="MANIFEST14_QUEUE_PATH_MISSING")
        _exact14_manifest_preflight(project, queue, queue_path.resolve())


def capability_matrix_argv(queue: dict[str, Any], task_id: str) -> list[str]:
    """Build the only allowlisted argv for the capability inspection task."""
    record = queue["tasks"].get(task_id)
    definition = record.get("definition") if isinstance(record, dict) else None
    if (
        task_id != CAPABILITY_MATRIX_TASK_ID
        or not isinstance(definition, dict)
        or definition.get("kind") != "agent-inspection"
        or definition.get("inspection_protocol") != CAPABILITY_MATRIX_PROTOCOL
    ):
        raise QueueError("task is not the bound capability inspection")
    return [
        sys.executable,
        "-B",
        _bound_agent_script(queue, "validate_capability_matrix.py"),
        "--project-root",
        queue["project_root"],
    ]


def preflight_capability_matrix_argv(
    queue: dict[str, Any], task_id: str, argv: list[str],
) -> None:
    """Validate the fixed inspection executable before acquiring a Queue lease."""
    project = Path(queue["project_root"])
    if not project.is_dir():
        raise QueueError(
            "project root is unavailable",
            error_class="dependency",
            error_code="PROJECT_ROOT_NOT_FOUND",
        )
    if not os.access(project, os.R_OK | os.X_OK):
        raise QueueError(
            "project root is not readable",
            error_class="permission",
            error_code="PROJECT_ROOT_NOT_READABLE",
        )
    expected = capability_matrix_argv(queue, task_id)
    if argv != expected:
        raise QueueError(
            "capability inspection argv drifted",
            error_class="validation",
            error_code="CAPABILITY_MATRIX_ARGV_DRIFT",
        )
    executable = Path(argv[0])
    if not executable.is_file():
        raise QueueError(
            "inspection executable is unavailable",
            error_class="dependency",
            error_code="EXECUTABLE_NOT_FOUND",
        )
    if not os.access(executable, os.X_OK):
        raise QueueError(
            "inspection executable is not executable",
            error_class="permission",
            error_code="EXECUTABLE_NOT_ALLOWED",
        )
    _fixed_script_preflight(Path(argv[2]), _bound_agent_root(queue))


def validate_capability_matrix_output(
    return_code: int, stdout: bytes,
) -> tuple[dict[str, Any] | None, tuple[str, str] | None, int]:
    """Accept only the validator's declared stdout/exit-code receipt contract."""
    if not stdout.strip():
        return None, (
            "protocol", CAPABILITY_MATRIX_PROTOCOL["empty_stdout_error_code"],
        ), CAPABILITY_MATRIX_PROTOCOL["empty_stdout_exit_code"]
    try:
        receipt = json.loads(stdout.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, ("protocol", "CAPABILITY_MATRIX_STDOUT_INVALID"), 125
    if (
        not isinstance(receipt, dict)
        or receipt.get("schema_version") != CAPABILITY_MATRIX_RECEIPT_SCHEMA
        or receipt.get("task_id") != CAPABILITY_MATRIX_TASK_ID
        or not isinstance(receipt.get("ok"), bool)
        or receipt.get("sensitive_data_included") is not False
        or receipt.get("raw_session_content_included") is not False
        or receipt.get("runtime_mutation") is not False
    ):
        return None, ("protocol", "CAPABILITY_MATRIX_STDOUT_SCHEMA_INVALID"), 125
    expected_exit = (
        CAPABILITY_MATRIX_PROTOCOL["success_exit_code"]
        if receipt["ok"]
        else CAPABILITY_MATRIX_PROTOCOL["controlled_failure_exit_code"]
    )
    if return_code != expected_exit:
        return None, ("protocol", "CAPABILITY_MATRIX_EXIT_CODE_DRIFT"), 125
    if receipt["ok"]:
        return receipt, None, return_code
    error_class = receipt.get("error_class")
    error_code = receipt.get("error_code")
    if not isinstance(error_class, str) or not isinstance(error_code, str):
        return None, ("protocol", "CAPABILITY_MATRIX_FAILURE_RECEIPT_INVALID"), 125
    return receipt, (error_class, error_code), return_code


def run_capability_matrix_process(
    argv: list[str], *, cwd: str, timeout: int,
) -> subprocess.CompletedProcess[bytes]:
    """Run the inspection in its own process group and reap it on timeout."""
    process = subprocess.Popen(
        argv,
        cwd=cwd,
        shell=False,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
    )
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            stdout, stderr = process.communicate(timeout=1)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            stdout, stderr = process.communicate()
        raise subprocess.TimeoutExpired(
            argv, timeout, output=stdout, stderr=stderr,
        ) from exc
    return subprocess.CompletedProcess(argv, process.returncode, stdout, stderr)


def classify_command_failure(
    handler: str, return_code: int, *, timed_out: bool = False,
) -> tuple[str, str]:
    """Return one stable redacted class/code pair without command output."""
    if timed_out:
        return "timeout", "COMMAND_TIMEOUT"
    if return_code == 126:
        return "permission", "COMMAND_PERMISSION_DENIED"
    if return_code == 127:
        return "dependency", "COMMAND_DEPENDENCY_MISSING"
    if handler in {"restore-dry-run", "verify-restored-runtime"}:
        return "restore", f"RESTORE_EXIT_{return_code}"
    if handler == "audit-current-package-freshness":
        return "freshness", f"FRESHNESS_EXIT_{return_code}"
    if handler in VALIDATOR_HANDLERS:
        return "validator", f"VALIDATOR_EXIT_{return_code}"
    return "command", f"COMMAND_EXIT_{return_code}"


def classify_launch_exception(exc: BaseException) -> tuple[int, str, str]:
    """Classify one post-claim launch failure without persisting exception text."""
    if isinstance(exc, (KeyboardInterrupt, SystemExit)):
        return 130, "interrupted", "COMMAND_INTERRUPTED"
    if isinstance(exc, subprocess.TimeoutExpired):
        return 124, "timeout", "COMMAND_TIMEOUT"
    if isinstance(exc, QueueError):
        return 125, "validator", "COMMAND_FINALIZATION_INVALID"
    if isinstance(exc, FileNotFoundError):
        return 127, "dependency", "COMMAND_EXECUTABLE_DISAPPEARED"
    if isinstance(exc, PermissionError):
        return 126, "permission", "COMMAND_PERMISSION_DENIED"
    if isinstance(exc, OSError):
        return 125, "filesystem", "COMMAND_OS_ERROR"
    if isinstance(exc, subprocess.SubprocessError):
        return 125, "execution", "COMMAND_SUBPROCESS_ERROR"
    return 125, "internal", "COMMAND_INTERNAL_ERROR"


def _exception_stream(value: Any) -> bytes:
    """Normalize TimeoutExpired streams for hashing without retaining content."""
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        return value.encode("utf-8", errors="replace")
    return b""


def _string(value: Any, label: str, *, pattern: re.Pattern[str] | None = None, limit: int = 2000) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise QueueError(f"{label} must be a non-empty string up to {limit} characters")
    if pattern and not pattern.fullmatch(value):
        raise QueueError(f"{label} has invalid format")
    return value


def _bool(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise QueueError(f"{label} must be boolean")
    return value


def _int(value: Any, label: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise QueueError(f"{label} must be an integer in {low}..{high}")
    return value


def _str_list(value: Any, label: str, *, nonempty: bool = False) -> list[str]:
    if not isinstance(value, list) or (nonempty and not value):
        raise QueueError(f"{label} must be {'a non-empty' if nonempty else 'an'} array")
    result = []
    for index, item in enumerate(value):
        result.append(_string(item, f"{label}[{index}]", limit=1000))
    if len(result) != len(set(result)):
        raise QueueError(f"{label} contains duplicates")
    return result


def remediation_binding(definition: dict[str, Any]) -> Any:
    """Return the exact executable binding for a remediation task."""
    if "phase_slice_binding" in definition:
        return definition["phase_slice_binding"]
    return definition.get("finding_binding")


def phase_slice_task_id(finding_id: str, slice_id: str) -> str:
    """Use a bounded deterministic ID even when a Finding ID is long."""
    token = sha256_bytes(canonical_json([finding_id, slice_id]))[:32]
    return f"REMEDIATE-SLICE-{token}"


def validate_bound_targets(
    targets: list[str], hashes: Any, *, label: str,
) -> dict[str, str]:
    for target in targets:
        if not Path(target).is_absolute() or os.path.realpath(target) != target:
            raise QueueError(f"{label} must use absolute resolved realpaths: {target}")
    if (
        not isinstance(hashes, dict)
        or set(hashes) != set(targets)
        or any(
            item != "missing"
            and not (isinstance(item, str) and SHA256.fullmatch(item))
            for item in hashes.values()
        )
    ):
        raise QueueError(f"{label} pre-hashes are invalid")
    return hashes


class TypedResourceStateError(ValueError):
    """Stable failure class for fixed PostgreSQL and launchd probes."""


def _typed_sha(value: Any) -> str:
    return hashlib.sha256(canonical_json(value)).hexdigest()


def _typed_strict_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise TypedResourceStateError("duplicate JSON field")
        value[key] = item
    return value


def _typed_safe_file(value: str, label: str) -> Path:
    path = Path(value)
    if not path.is_absolute() or os.path.realpath(path) != str(path):
        raise TypedResourceStateError(f"{label} must be an absolute resolved realpath")
    try:
        mode = path.stat(follow_symlinks=False).st_mode
    except OSError as exc:
        raise TypedResourceStateError(f"{label} is unavailable") from exc
    if not stat.S_ISREG(mode) or path.is_symlink():
        raise TypedResourceStateError(f"{label} must be a regular non-symlink file")
    return path


def _typed_runtime_python(identity: dict[str, Any], *, trusted_home: Path | None = None) -> Path:
    path = Path(identity["runtime_python_path"])
    expected = (trusted_home or Path.home()) / "Library/Application Support/PAISHU/knowledge-service/venv/bin/python"
    if path != expected or not path.is_absolute():
        raise TypedResourceStateError("PostgreSQL probe runtime path is not allowlisted")
    try:
        mode = path.lstat().st_mode
        resolved = path.resolve(strict=True)
        resolved_mode = resolved.stat().st_mode
    except OSError as exc:
        raise TypedResourceStateError("PostgreSQL probe runtime is unavailable") from exc
    if not stat.S_ISLNK(mode) or not stat.S_ISREG(resolved_mode) or not os.access(resolved, os.X_OK):
        raise TypedResourceStateError("PostgreSQL probe runtime identity is invalid")
    if str(resolved) != identity["runtime_python_resolved_realpath"]:
        raise TypedResourceStateError("PostgreSQL probe runtime target drifted")
    if hashlib.sha256(resolved.read_bytes()).hexdigest() != identity["runtime_python_target_sha256"]:
        raise TypedResourceStateError("PostgreSQL probe runtime target hash drifted")
    # Execute through the exact venv symlink, not the resolved interpreter, so
    # the venv's psycopg dependency remains available.
    return path


class _TypedResourceState:
    SCHEMA = "paishu-ceo-agent/typed-resource-binding-v1"
    RECEIPT_SCHEMA = "paishu-ceo-agent/typed-resource-state-v1"
    LAUNCHD_PID_MAX = 99999
    ResourceStateError = TypedResourceStateError
    _POSTGRES_FIELDS = {
        "config_realpath", "runtime_python_path", "runtime_python_resolved_realpath",
        "runtime_python_target_sha256", "database_name", "schema_name",
        "migration_table", "migration_source_realpath", "migration_source_sha256",
        "tracked_tables", "tracked_indexes", "expected_document_count",
        "expected_enabled_document_count", "expected_active_chunk_count",
    }
    _LAUNCHD_FIELDS = {
        "domain", "label", "plist_realpath", "expected_plist_sha256",
        "expected_program_arguments_sha256",
    }

    @classmethod
    def validate_binding(
        cls, value: Any, *, require_hash: bool = True,
        trusted_home: Path | None = None,
    ) -> dict[str, Any]:
        if not isinstance(value, dict) or set(value) != {
            "schema_version", "resource_id", "resource_type", "identity", "current_state_hash",
        }:
            raise TypedResourceStateError("typed resource binding fields mismatch")
        if value.get("schema_version") != cls.SCHEMA:
            raise TypedResourceStateError("typed resource binding schema mismatch")
        resource_id = value.get("resource_id")
        resource_type = value.get("resource_type")
        identity = value.get("identity")
        if not isinstance(resource_id, str) or not SLUG.fullmatch(resource_id):
            raise TypedResourceStateError("typed resource id is invalid")
        if resource_type not in {"postgresql_schema", "launchd_service"} or not isinstance(identity, dict):
            raise TypedResourceStateError("typed resource type or identity is invalid")
        fields = cls._POSTGRES_FIELDS if resource_type == "postgresql_schema" else cls._LAUNCHD_FIELDS
        if set(identity) != fields:
            raise TypedResourceStateError("typed resource identity fields mismatch")
        if resource_type == "postgresql_schema":
            _typed_safe_file(identity["config_realpath"], "PostgreSQL config")
            _typed_runtime_python(identity, trusted_home=trusted_home)
            migration = _typed_safe_file(identity["migration_source_realpath"], "PostgreSQL migration source")
            if hashlib.sha256(migration.read_bytes()).hexdigest() != identity["migration_source_sha256"]:
                raise TypedResourceStateError("PostgreSQL migration source hash drifted")
            for field in ("database_name", "schema_name", "migration_table"):
                if not isinstance(identity[field], str) or not SLUG.fullmatch(identity[field]):
                    raise TypedResourceStateError(f"PostgreSQL {field} is invalid")
            for field in ("tracked_tables", "tracked_indexes"):
                values = identity[field]
                if (
                    not isinstance(values, list) or not values or values != sorted(values)
                    or len(values) != len(set(values))
                    or any(not isinstance(item, str) or not SLUG.fullmatch(item) for item in values)
                ):
                    raise TypedResourceStateError(f"PostgreSQL {field} is invalid")
            if identity["migration_table"] not in identity["tracked_tables"]:
                raise TypedResourceStateError("PostgreSQL migration table is not tracked")
            for field in (
                "expected_document_count", "expected_enabled_document_count",
                "expected_active_chunk_count",
            ):
                if isinstance(identity[field], bool) or not isinstance(identity[field], int) or identity[field] < 0:
                    raise TypedResourceStateError(f"PostgreSQL {field} is invalid")
        else:
            if identity.get("domain") != f"gui/{os.getuid()}":
                raise TypedResourceStateError("launchd domain is not the current user domain")
            if identity.get("label") != "com.paishu.vector-knowledge-service":
                raise TypedResourceStateError("launchd label is not allowlisted")
            plist = _typed_safe_file(identity["plist_realpath"], "launchd plist")
            if plist != (trusted_home or Path.home()) / "Library/LaunchAgents/com.paishu.vector-knowledge-service.plist":
                raise TypedResourceStateError("launchd plist path is not allowlisted")
            try:
                with plist.open("rb") as handle:
                    plist_value = plistlib.load(handle)
            except (OSError, plistlib.InvalidFileException) as exc:
                raise TypedResourceStateError("launchd plist cannot be parsed") from exc
            args = plist_value.get("ProgramArguments") if isinstance(plist_value, dict) else None
            if (
                not isinstance(args, list) or not args
                or any(not isinstance(item, str) for item in args)
                or hashlib.sha256(plist.read_bytes()).hexdigest() != identity["expected_plist_sha256"]
                or _typed_sha(args) != identity["expected_program_arguments_sha256"]
            ):
                raise TypedResourceStateError("launchd plist or program identity drifted")
        state_hash = value.get("current_state_hash")
        if require_hash and (not isinstance(state_hash, str) or not SHA256.fullmatch(state_hash)):
            raise TypedResourceStateError("typed resource state hash is invalid")
        if not require_hash and state_hash not in {None, ""} and (
            not isinstance(state_hash, str) or not SHA256.fullmatch(state_hash)
        ):
            raise TypedResourceStateError("typed resource state hash is invalid")
        return value

    @staticmethod
    def _load_env(path: Path) -> dict[str, str]:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            raise TypedResourceStateError("PostgreSQL config cannot be read") from exc
        values: dict[str, str] = {}
        for line in lines:
            if not line or line.lstrip().startswith("#") or "=" not in line:
                continue
            key, raw = line.split("=", 1)
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
                values[key] = raw
        return values

    @classmethod
    def postgres_child(cls, identity: dict[str, Any]) -> dict[str, Any]:
        cls.validate_binding({
            "schema_version": cls.SCHEMA, "resource_id": "postgres-probe",
            "resource_type": "postgresql_schema", "identity": identity,
            "current_state_hash": "0" * 64,
        })
        database_url = cls._load_env(_typed_safe_file(identity["config_realpath"], "PostgreSQL config")).get("DATABASE_URL")
        if not database_url:
            raise TypedResourceStateError("PostgreSQL DATABASE_URL is unavailable")
        parsed = urlsplit(database_url)
        if parsed.scheme not in {"postgres", "postgresql"} or parsed.hostname not in {"127.0.0.1", "localhost"}:
            raise TypedResourceStateError("PostgreSQL resource is not loopback-only")
        if parsed.path.lstrip("/") != identity["database_name"]:
            raise TypedResourceStateError("PostgreSQL database identity mismatch")
        try:
            import psycopg  # type: ignore
            from psycopg.rows import dict_row  # type: ignore
        except ImportError as exc:
            raise TypedResourceStateError("PostgreSQL probe dependency is unavailable") from exc
        schema = identity["schema_name"]
        tables = identity["tracked_tables"]
        indexes = identity["tracked_indexes"]
        try:
            with psycopg.connect(database_url, row_factory=dict_row, connect_timeout=5) as conn:
                migrations = [row["version"] for row in conn.execute(
                    f'SELECT version FROM "{schema}"."{identity["migration_table"]}" ORDER BY version'
                ).fetchall()]
                columns = conn.execute(
                    "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns "
                    "WHERE table_schema=%s AND table_name=ANY(%s) ORDER BY table_name, ordinal_position",
                    (schema, tables),
                ).fetchall()
                index_rows = conn.execute(
                    "SELECT indexname, indexdef FROM pg_indexes WHERE schemaname=%s "
                    "AND indexname=ANY(%s) ORDER BY indexname", (schema, indexes),
                ).fetchall()
                documents = conn.execute(f'SELECT count(*) AS n FROM "{schema}"."kb_documents"').fetchone()["n"]
                enabled = conn.execute(f'SELECT count(*) AS n FROM "{schema}"."kb_documents" WHERE enabled=TRUE').fetchone()["n"]
                chunks = conn.execute(f'SELECT count(*) AS n FROM "{schema}"."kb_chunks" WHERE active=TRUE').fetchone()["n"]
        except Exception as exc:
            raise TypedResourceStateError("PostgreSQL state probe failed") from exc
        return {
            "database_name": identity["database_name"], "schema_name": schema,
            "migrations": migrations, "columns": [dict(row) for row in columns],
            "indexes": [{"name": row["indexname"], "definition_sha256": hashlib.sha256(row["indexdef"].encode()).hexdigest()} for row in index_rows],
            "document_count": documents, "enabled_document_count": enabled,
            "active_chunk_count": chunks,
        }

    @classmethod
    def _postgres_state(cls, identity: dict[str, Any]) -> dict[str, Any]:
        runtime = _typed_runtime_python(identity)
        request = json.dumps(identity, sort_keys=True, separators=(",", ":"))
        try:
            completed = subprocess.run(
                [str(runtime), "-B", str(Path(__file__).resolve()), "_typed-postgres-probe", "--identity-json", request],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=12, check=False, text=True,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise TypedResourceStateError("PostgreSQL probe launch failed") from exc
        if completed.returncode != 0 or not completed.stdout or len(completed.stdout) > 65536:
            raise TypedResourceStateError("PostgreSQL probe failed")
        try:
            value = json.loads(completed.stdout, object_pairs_hook=_typed_strict_object)
        except (json.JSONDecodeError, TypedResourceStateError) as exc:
            raise TypedResourceStateError("PostgreSQL probe returned invalid normalized state") from exc
        required = {
            "database_name", "schema_name", "migrations", "columns", "indexes",
            "document_count", "enabled_document_count", "active_chunk_count",
        }
        if not isinstance(value, dict) or set(value) != required:
            raise TypedResourceStateError("PostgreSQL normalized state fields mismatch")
        return value

    @staticmethod
    def _launchd_state(identity: dict[str, Any]) -> dict[str, Any]:
        plist_path = _typed_safe_file(identity["plist_realpath"], "launchd plist")
        try:
            with plist_path.open("rb") as handle:
                plist = plistlib.load(handle)
        except (OSError, plistlib.InvalidFileException) as exc:
            raise TypedResourceStateError("launchd plist cannot be parsed") from exc
        args = plist.get("ProgramArguments") if isinstance(plist, dict) else None
        if not isinstance(plist, dict) or plist.get("Label") != identity["label"]:
            raise TypedResourceStateError("launchd plist label mismatch")
        if not isinstance(args, list) or not args or any(not isinstance(item, str) for item in args):
            raise TypedResourceStateError("launchd ProgramArguments are invalid")
        try:
            completed = subprocess.run(
                ["/bin/launchctl", "print", f'{identity["domain"]}/{identity["label"]}'],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=8, check=False, text=True,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise TypedResourceStateError("launchd probe launch failed") from exc
        if completed.returncode != 0 or len(completed.stdout) > 262144:
            raise TypedResourceStateError("launchd service is unavailable")
        values: dict[str, str] = {}
        for line in completed.stdout.splitlines():
            match = re.match(r"^\s*(state|pid|path|program)\s*=\s*(.*?)\s*$", line)
            if match and match.group(1) not in values:
                values[match.group(1)] = match.group(2)
        if values.get("state") not in {"running", "waiting", "spawned"}:
            raise TypedResourceStateError("launchd service state is not supported")
        pid = values.get("pid")
        if pid is not None and not pid.isdigit():
            raise TypedResourceStateError("launchd pid is invalid")
        return {
            "domain": identity["domain"], "label": identity["label"],
            "state": values.get("state"), "pid": int(pid) if pid else None,
            "plist_sha256": hashlib.sha256(plist_path.read_bytes()).hexdigest(),
            "program_arguments_sha256": _typed_sha(args),
            "launchctl_path_sha256": hashlib.sha256(values.get("path", "").encode()).hexdigest(),
            "launchctl_program_sha256": hashlib.sha256(values.get("program", "").encode()).hexdigest(),
        }

    def sample_binding(self, binding: dict[str, Any]) -> dict[str, Any]:
        self.validate_binding(binding)
        identity = binding["identity"]
        state = self._postgres_state(identity) if binding["resource_type"] == "postgresql_schema" else self._launchd_state(identity)
        identity_hash = _typed_sha(identity)
        normalized = {
            "resource_id": binding["resource_id"], "resource_type": binding["resource_type"],
            "identity_sha256": identity_hash, "state": state,
        }
        return {
            "schema_version": self.RECEIPT_SCHEMA, "resource_id": binding["resource_id"],
            "resource_type": binding["resource_type"], "identity_sha256": identity_hash,
            "state_hash": _typed_sha(normalized), "state_summary": state,
            "sensitive_data_included": False, "raw_output_included": False,
        }

    @classmethod
    def _launchd_pid_only_prehash_match(
        cls, binding: dict[str, Any], receipt: dict[str, Any],
    ) -> bool:
        """Prove that the frozen launchd hash differs only by one bounded PID."""
        if binding["resource_type"] != "launchd_service":
            return False
        identity = binding["identity"]
        state = receipt.get("state_summary")
        if not isinstance(state, dict) or set(state) != {
            "domain", "label", "state", "pid", "plist_sha256",
            "program_arguments_sha256", "launchctl_path_sha256",
            "launchctl_program_sha256",
        }:
            return False
        current_pid = state.get("pid")
        if (
            not isinstance(current_pid, int) or isinstance(current_pid, bool)
            or not 1 <= current_pid <= cls.LAUNCHD_PID_MAX
            or state.get("domain") != identity["domain"]
            or state.get("label") != identity["label"]
            or state.get("state") not in {"running", "waiting", "spawned"}
            or state.get("plist_sha256") != identity["expected_plist_sha256"]
            or state.get("program_arguments_sha256")
            != identity["expected_program_arguments_sha256"]
            or any(
                not isinstance(state.get(field), str)
                or not SHA256.fullmatch(state[field])
                for field in ("launchctl_path_sha256", "launchctl_program_sha256")
            )
        ):
            return False
        normalized = {
            "resource_id": binding["resource_id"],
            "resource_type": binding["resource_type"],
            "identity_sha256": receipt.get("identity_sha256"),
            "state": dict(state),
        }
        encoded = canonical_json(normalized)
        marker = b'"pid":' + str(current_pid).encode("ascii")
        if encoded.count(marker) != 1:
            return False
        prefix, suffix = encoded.split(marker, 1)
        expected = binding["current_state_hash"]
        LAUNCHD_PID_MAX = cls.LAUNCHD_PID_MAX
        for candidate_pid in range(LAUNCHD_PID_MAX + 1):
            if candidate_pid in {0, current_pid}:
                continue
            candidate = prefix + b'"pid":' + str(candidate_pid).encode("ascii") + suffix
            if hashlib.sha256(candidate).hexdigest() == expected:
                return True
        return False

    def validate_bindings(self, values: Any, *, sample_current: bool) -> list[dict[str, Any]]:
        if not isinstance(values, list):
            raise TypedResourceStateError("resource_bindings must be an array")
        result: list[dict[str, Any]] = []
        seen: set[str] = set()
        for binding in values:
            self.validate_binding(binding)
            if binding["resource_id"] in seen:
                raise TypedResourceStateError("duplicate typed resource id")
            seen.add(binding["resource_id"])
            if sample_current:
                receipt = self.sample_binding(binding)
                if (
                    receipt["state_hash"] != binding["current_state_hash"]
                    and not self._launchd_pid_only_prehash_match(binding, receipt)
                ):
                    raise TypedResourceStateError("typed resource state drift")
            result.append(binding)
        if [row["resource_id"] for row in result] != sorted(seen):
            raise TypedResourceStateError("typed resource bindings must use canonical id order")
        return result


_TYPED_RESOURCE_STATE = _TypedResourceState()


def _typed_resource_module() -> Any:
    """Return the fixed in-engine probe; it exposes no arbitrary command surface."""
    return _TYPED_RESOURCE_STATE


def validate_resource_bindings(values: Any, *, sample_current: bool) -> list[dict[str, Any]]:
    try:
        return _typed_resource_module().validate_bindings(
            values if values is not None else [], sample_current=sample_current,
        )
    except Exception as exc:
        raise QueueError("typed resource binding or state is invalid") from exc


def binding_resource_hashes(binding: dict[str, Any]) -> dict[str, str]:
    values = validate_resource_bindings(binding.get("resource_bindings", []), sample_current=False)
    return {row["resource_id"]: row["current_state_hash"] for row in values}


def finding_plan_payload(binding: dict[str, Any]) -> dict[str, Any]:
    value = {
        "recommended_fix": binding.get("recommended_fix"),
        "verification": binding.get("verification"),
        "target_realpaths": binding.get("target_realpaths"),
        "compensation_scope": binding.get("compensation_scope"),
    }
    if "resource_bindings" in binding:
        value["resource_bindings"] = binding.get("resource_bindings")
    return value


def binding_prehash_payload(binding: dict[str, Any]) -> dict[str, Any]:
    if "resource_bindings" not in binding:
        return binding.get("current_pre_hashes", {})
    return {
        "filesystem": binding.get("current_pre_hashes", {}),
        "resources": binding_resource_hashes(binding),
    }


def validate_resource_postconditions(
    bindings: Any, receipts: Any,
) -> list[dict[str, Any]]:
    """Validate intended post-state; never compare mutable state to its pre-hash."""
    frozen = validate_resource_bindings(bindings, sample_current=False)
    if not isinstance(receipts, list) or len(receipts) != len(frozen):
        raise QueueError("typed resource postcondition receipts are incomplete")
    module = _typed_resource_module()
    result: list[dict[str, Any]] = []
    for binding, supplied in zip(frozen, receipts):
        if not isinstance(supplied, dict):
            raise QueueError("typed resource postcondition receipt is invalid")
        current = module.sample_binding(binding)
        if supplied != current:
            raise QueueError("typed resource postcondition receipt drifted")
        state = current["state_summary"]
        if binding["resource_type"] == "postgresql_schema":
            required_indexes = set(binding["identity"]["tracked_indexes"])
            actual_indexes = {row.get("name") for row in state.get("indexes", [])}
            if (
                "003_knowledge_os_2.sql" not in state.get("migrations", [])
                or not required_indexes.issubset(actual_indexes)
                or state.get("document_count") != binding["identity"]["expected_document_count"]
                or state.get("enabled_document_count") != binding["identity"]["expected_enabled_document_count"]
                or state.get("active_chunk_count") != binding["identity"]["expected_active_chunk_count"]
            ):
                raise QueueError("PostgreSQL Knowledge OS 2 postcondition failed")
        elif (
            state.get("state") not in {"running", "waiting", "spawned"}
            or state.get("label") != binding["identity"]["label"]
            or state.get("plist_sha256") != binding["identity"]["expected_plist_sha256"]
            or state.get("program_arguments_sha256")
            != binding["identity"]["expected_program_arguments_sha256"]
        ):
            raise QueueError("launchd postcondition failed")
        result.append(current)
    return result


def validate_a3_project_target(project_root: Path, target: str) -> None:
    """A3 slices may change canonical project state, never Live or Current."""
    path = Path(target)
    live_root = Path("/Users/hinchamtsang/.codex")
    if path == live_root or live_root in path.parents:
        raise QueueError(f"A3 phase slice cannot include Live target: {target}")
    if any(part.startswith("PAISHU-Codex-Current") for part in path.parts):
        raise QueueError(f"A3 phase slice cannot include Current delivery target: {target}")
    try:
        relative = path.relative_to(project_root.resolve())
    except ValueError as exc:
        raise QueueError(f"A3 phase slice target is outside the project root: {target}") from exc
    if not relative.parts or relative.parts[0] in set(CURRENT_PACKAGE_TARGETS):
        raise QueueError(f"A3 phase slice cannot include Current delivery target: {target}")


def user_facing_action_for_legacy_phase(
    phase: Any, user_action_class: Any = None, *, label: str = "phase slice",
) -> str:
    """Validate/derive the two-level action label without changing ledger phase."""
    if phase not in PHASE_SLICE_ACTIONS:
        raise QueueError(f"{label} legacy phase is invalid")
    expected = LEGACY_PHASE_TO_USER_FACING[phase]
    if user_action_class is None:
        # Historical persisted A3/A4 bindings did not carry a user-facing label.
        # Derivation keeps them readable without broadening their authority.
        return expected
    if user_action_class not in USER_FACING_ACTIONS:
        raise QueueError(f"{label} user-facing action class is invalid")
    if user_action_class != expected:
        raise QueueError(f"{label} user-facing action class conflicts with legacy phase")
    return user_action_class


def legacy_phase_for_user_facing_action(user_action_class: Any, *, label: str = "phase slice") -> str:
    if user_action_class not in USER_FACING_ACTIONS:
        raise QueueError(f"{label} user-facing action class is invalid")
    return USER_FACING_TO_LEGACY_PHASE[user_action_class]


def normalize_phase_slice_request_action(raw_slice: Any, *, label: str) -> tuple[str, str]:
    """Accept legacy, user-facing, or agreeing mixed request syntax fail-closed."""
    if not isinstance(raw_slice, dict):
        raise QueueError(f"{label} must be an object")
    fields = set(raw_slice)
    allowed = {
        frozenset(PHASE_SLICE_REQUEST_SLICE_LEGACY_FIELDS),
        frozenset(PHASE_SLICE_REQUEST_SLICE_USER_FACING_FIELDS),
        frozenset(PHASE_SLICE_REQUEST_SLICE_FIELDS - {"resource_ids"}),
        frozenset(PHASE_SLICE_REQUEST_SLICE_FIELDS),
    }
    if frozenset(fields) not in allowed:
        raise QueueError(f"{label} fields mismatch")
    phase = raw_slice.get("phase")
    user_action_class = raw_slice.get("user_action_class")
    if phase is None:
        phase = legacy_phase_for_user_facing_action(user_action_class, label=label)
    user_action_class = user_facing_action_for_legacy_phase(
        phase, user_action_class, label=label,
    )
    return phase, user_action_class


def phase_slice_digest(queue: dict[str, Any]) -> str | None:
    """Digest every immutable parent-to-slice partition in a queue."""
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        bindings = queue.get("phase_slice_bindings", [])
        return sha256_bytes(canonical_json(bindings)) if bindings else None
    parents: list[dict[str, Any]] = []
    for record in queue["tasks"].values():
        binding = record["definition"].get("finding_binding")
        if not isinstance(binding, dict) or binding.get("phase_sliced") is not True:
            continue
        parents.append({
            "finding_id": binding.get("finding_id"),
            "finding_plan_digest": binding.get("finding_plan_digest"),
            "slices": sorted(binding.get("phase_slices", []), key=lambda item: item.get("slice_id", "")),
        })
    if not parents:
        return None
    return sha256_bytes(canonical_json(sorted(parents, key=lambda item: item["finding_id"])))


def parent_finding_binding_digest(binding: dict[str, Any]) -> str:
    """Hash only immutable parent Finding authority, targets, and pre-hashes."""
    fields = (
        "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "finding_id",
        "domain", "severity", "owner", "root_cause", "recommended_fix",
        "finding_action", "verification", "target_realpaths", "current_pre_hashes",
        "compensation_scope", "finding_plan_digest", "prehash_digest", "idempotency_key",
    )
    value = {field: binding.get(field) for field in fields}
    if "resource_bindings" in binding:
        value["resource_bindings"] = binding.get("resource_bindings")
    return sha256_bytes(canonical_json(value))


def stable_phase_slice_id(
    parent_finding_id: str, parent_digest: str, phase: str, targets: list[str],
    resource_ids: list[str] | None = None,
) -> str:
    value = {
        "parent_finding_id": parent_finding_id,
        "parent_binding_digest": parent_digest,
        "phase": phase,
        "target_realpaths": targets,
    }
    if resource_ids is not None:
        value["resource_ids"] = resource_ids
    token = sha256_bytes(canonical_json(value))[:32]
    return f"slice-{token}"


def phase_slice_plan_digest(binding: dict[str, Any]) -> str:
    value = {
        "schema_version": binding.get("schema_version"),
        "parent_finding_id": binding.get("parent_finding_id"),
        "slice_id": binding.get("slice_id"),
        "phase": binding.get("phase"),
        "parent_binding_digest": binding.get("parent_binding_digest"),
        "target_realpaths": binding.get("target_realpaths"),
        "compensation_scope": binding.get("compensation_scope"),
    }
    if "user_action_class" in binding:
        value["user_action_class"] = binding.get("user_action_class")
    if "resource_bindings" in binding:
        value["resource_bindings"] = binding.get("resource_bindings")
    return sha256_bytes(canonical_json(value))


def phase_slice_idempotency_key(binding: dict[str, Any]) -> str:
    value = [
        binding.get("queue_id"), binding.get("parent_finding_id"),
        binding.get("slice_id"), binding.get("phase"), binding.get("catalog_sha256"),
        binding.get("parent_binding_digest"), binding.get("slice_plan_digest"),
        binding.get("slice_prehash_digest"),
    ]
    if "user_action_class" in binding:
        value.append(binding.get("user_action_class"))
    if "resource_bindings" in binding:
        value.append(binding_resource_hashes(binding))
    return sha256_bytes(canonical_json(value))


def effective_task(task: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    result = dict(task)
    for field in ("required", "timeout_seconds", "max_attempts", "failure_policy", "output_contract"):
        result.setdefault(field, policy[field])
    if result.get("kind") == "command":
        result.setdefault("command_semantics", "gate")
        result.setdefault("accepted_exit_codes", [0])
    return result


def validate_catalog_data(
    catalog: Any, *, expected_version: str = CURRENT_CATALOG_VERSION,
    validate_release_ordering: bool = True,
) -> dict[str, Any]:
    if not isinstance(catalog, dict) or catalog.get("schema_version") != CATALOG_SCHEMA:
        raise QueueError("catalog schema_version mismatch")
    if (
        set(HANDLER_PREFLIGHTS) != set(HANDLER_BUILDERS)
        or any(
            profile not in HANDLER_PREFLIGHT_PROFILES
            for profile in HANDLER_PREFLIGHTS.values()
        )
    ):
        raise QueueError("handler preflight registry does not exactly cover builders")
    _string(catalog.get("catalog_version"), "catalog_version", pattern=re.compile(r"^\d+\.\d+\.\d+$"))
    if catalog.get("stage_order") != list(STAGES) or catalog.get("target_modes") != list(TARGETS):
        raise QueueError("catalog stage_order or target_modes mismatch")
    capability_registry = catalog.get("capability_registry")
    if (
        not isinstance(capability_registry, dict)
        or capability_registry.get("path") != "contracts/internal-capability-registry.json"
        or not isinstance(capability_registry.get("sha256"), str)
        or re.fullmatch(r"sha256:[0-9a-f]{64}", capability_registry["sha256"]) is None
    ):
        raise QueueError("catalog capability registry binding is invalid")
    policy = catalog.get("default_task_policy")
    if not isinstance(policy, dict):
        raise QueueError("default_task_policy must be an object")
    _bool(policy.get("required"), "default_task_policy.required")
    _int(policy.get("timeout_seconds"), "default timeout", 1, 86400)
    _int(policy.get("max_attempts"), "default max_attempts", 1, 20)
    if policy.get("failure_policy") not in FAILURE_POLICIES or policy.get("output_contract") != "redacted-evidence-v1":
        raise QueueError("unsafe default task policy")
    raw_tasks = catalog.get("tasks")
    if not isinstance(raw_tasks, list) or not raw_tasks:
        raise QueueError("catalog tasks must be a non-empty array")
    tasks: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_tasks):
        if not isinstance(raw, dict):
            raise QueueError(f"tasks[{index}] must be an object")
        task = effective_task(raw, policy)
        task_id = _string(task.get("id"), f"tasks[{index}].id", pattern=SLUG)
        if task_id in tasks:
            raise QueueError(f"duplicate task id: {task_id}")
        _string(task.get("title"), f"{task_id}.title")
        if task.get("stage") not in STAGES or task.get("kind") not in KINDS or task.get("action_class") not in ACTIONS:
            raise QueueError(f"{task_id} has invalid stage, kind, or action_class")
        applies = _str_list(task.get("applies_to"), f"{task_id}.applies_to", nonempty=True)
        if any(mode not in TARGETS for mode in applies):
            raise QueueError(f"{task_id} has invalid applies_to")
        _string(task.get("owner"), f"{task_id}.owner", pattern=SLUG)
        _str_list(task.get("depends_on"), f"{task_id}.depends_on")
        domains = _str_list(task.get("domains"), f"{task_id}.domains")
        if any(domain not in DOMAINS for domain in domains):
            raise QueueError(f"{task_id} has invalid domains")
        _bool(task.get("required"), f"{task_id}.required")
        _int(task.get("timeout_seconds"), f"{task_id}.timeout_seconds", 1, 86400)
        _int(task.get("max_attempts"), f"{task_id}.max_attempts", 1, 20)
        if task.get("failure_policy") not in FAILURE_POLICIES or task.get("output_contract") != "redacted-evidence-v1":
            raise QueueError(f"{task_id} has invalid execution policy")
        handler = task.get("handler")
        if task["kind"] == "command":
            if handler not in HANDLER_BUILDERS:
                raise QueueError(f"{task_id} uses unknown handler: {handler}")
            if task["action_class"] in {"A3", "A4"}:
                raise QueueError(f"{task_id} cannot auto-execute an A3/A4 command")
            semantics = task.get("command_semantics")
            codes = task.get("accepted_exit_codes")
            if semantics not in {"collector", "gate"} or not isinstance(codes, list) or not codes or any(isinstance(code, bool) or not isinstance(code, int) for code in codes) or len(codes) != len(set(codes)):
                raise QueueError(f"{task_id} has invalid command semantics")
            if semantics == "gate" and codes != [0]:
                raise QueueError(f"{task_id} gate must accept only Exit Code 0")
            if semantics == "collector" and codes not in ([0], [0, 1]):
                raise QueueError(f"{task_id} collector may accept only [0] or [0,1]")
        elif handler is not None:
            raise QueueError(f"{task_id} non-command task cannot declare a handler")
        tasks[task_id] = task
    required_tasks = (
        REQUIRED_TASKS
        if expected_version == CURRENT_CATALOG_VERSION
        else REQUIRED_TASKS - {"VERIFY-POST-FRESH-MEMORY-SETTLEMENT"}
    )
    missing = required_tasks - tasks.keys()
    if missing:
        raise QueueError(f"catalog missing required tasks: {sorted(missing)}")
    legacy_counts = {
        profile["catalog_version"]: profile["task_count"]
        for profile in LEGACY_COMPLETE_CATALOGS.values()
    }
    expected_task_count = (
        CURRENT_FIXED_TASK_COUNT
        if expected_version == CURRENT_CATALOG_VERSION
        else legacy_counts.get(expected_version)
    )
    if (
        expected_task_count is None
        or catalog.get("catalog_version") != expected_version
        or len(tasks) != expected_task_count
    ):
        raise QueueError(
            f"canonical queue catalog must be version {expected_version} "
            f"with exactly {expected_task_count} fixed tasks"
        )
    for task in tasks.values():
        if task["kind"] == "command" and task["stage"] in {"STATUS", "AUDIT"}:
            strict_validator = task["id"] == "AUDIT-VALIDATE-ARTIFACTS"
            expected = ("gate", [0]) if strict_validator else ("collector", [0, 1])
            if (task.get("command_semantics"), task.get("accepted_exit_codes")) != expected:
                raise QueueError(f"{task['id']} has invalid STATUS/AUDIT collector semantics")
    capability_surfaces = tasks["STATUS-CAPABILITY-SURFACES"]
    if expected_version == CURRENT_CATALOG_VERSION and (
        capability_surfaces.get("kind") != "agent-inspection"
        or capability_surfaces.get("domains") != ["G11", "G12"]
        or capability_surfaces.get("inspection_protocol") != CAPABILITY_MATRIX_PROTOCOL
    ):
        raise QueueError("STATUS-CAPABILITY-SURFACES inspection protocol is invalid")
    if tasks["AUDIT-PRIVACY"].get("handler") == "audit-commercial-content" or tasks["AUDIT-COMMERCIAL-CONTENT"].get("handler") != "audit-commercial-content":
        raise QueueError("G13 privacy and G15 commercial-content evidence handlers must remain separate")
    if tasks["REMEDIATE-APPROVAL-GATE"]["depends_on"] != ["REMEDIATE-TARGET-BINDINGS"]:
        raise QueueError("remediation approval must follow exact target binding")
    post_domains = {task["domains"][0] for task in tasks.values() if task["id"].startswith("VERIFY-POST-AUDIT-G") and task["id"][-2:].isdigit() and len(task["domains"]) == 1}
    if post_domains != DOMAINS or tasks["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"].get("handler") != "validate-post-audit-artifacts":
        raise QueueError("post-remediation audit must contain G01-G15 and the distinct strict validator")
    build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
    settlement = tasks.get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT")
    common_build_invalid = (
        build.get("action_class") != "A4"
        or build.get("kind") == "command"
        or build.get("handler") is not None
        or build.get("exact_project_targets") != CURRENT_PACKAGE_TARGETS
        or tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"] != [build["id"]]
    )
    current_order_invalid = expected_version == CURRENT_CATALOG_VERSION and (
        not isinstance(settlement, dict)
        or settlement.get("kind") != "agent-inspection"
        or settlement.get("action_class") != "A1"
        or settlement.get("handler") is not None
        or settlement.get("required") is not True
        or settlement.get("depends_on") != ["VERIFY-REGISTRY-DISCOVERY"]
        or not {"G08", "G11", "G14", "G15"}.issubset(set(settlement.get("domains", [])))
        or build.get("depends_on") != ["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] != [build["id"]]
        or tasks["VERIFY-RESTORE"]["depends_on"] != [build["id"]]
    )
    previous_order_invalid = expected_version == PREVIOUS_COMPLETE_CATALOG_VERSION and (
        settlement is not None
        or build.get("depends_on") != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"] != [build["id"]]
        or tasks["VERIFY-RESTORE"]["depends_on"] != [build["id"]]
    )
    legacy_order_invalid = expected_version == LEGACY_COMPLETE_CATALOG_VERSION and (
        settlement is not None
        or
        build.get("depends_on") != [
            "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
            "VERIFY-RUNTIME-PARITY", "VERIFY-RESTORE",
        ]
        or tasks["VERIFY-RUNTIME-PARITY"]["depends_on"]
        != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
        or tasks["VERIFY-RESTORE"]["depends_on"]
        != ["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"]
    )
    if validate_release_ordering and (
        common_build_invalid
        or current_order_invalid
        or previous_order_invalid
        or legacy_order_invalid
    ):
        raise QueueError(
            "fresh discovery must precede fail-closed memory settlement, and "
            "Current build must follow settlement before parity, restore, and freshness"
        )
    for mode in TARGETS:
        prefix = f"{mode}-CLOSEOUT"
        chain = [f"{prefix}-FINGERPRINT", f"{prefix}-REPETITION-RECORD", f"{prefix}-REPETITION-QUERY", f"{prefix}-ITERATION-ROUTE", f"{prefix}-CANDIDATE-HANDOFF", prefix]
        if any(task_id not in tasks for task_id in chain):
            raise QueueError(f"{mode} closeout iteration chain is incomplete")
        for previous, current in zip(chain, chain[1:]):
            if tasks[current]["depends_on"] != [previous]:
                raise QueueError(f"{mode} closeout iteration dependency is invalid: {current}")
        handoff = tasks[f"{prefix}-CANDIDATE-HANDOFF"]
        if handoff.get("required") is not False or handoff.get("action_class") != "A2":
            raise QueueError(f"{mode} candidate handoff must be optional isolated A2 work")
    owners = {domain: [] for domain in DOMAINS}
    for task in tasks.values():
        if task.get("domain_owner") is True:
            if len(task["domains"]) != 1:
                raise QueueError(f"{task['id']} domain owner must own exactly one domain")
            owners[task["domains"][0]].append(task["id"])
        for dependency in task["depends_on"]:
            if dependency not in tasks:
                raise QueueError(f"{task['id']} depends on missing task {dependency}")
            if STAGES.index(tasks[dependency]["stage"]) > STAGES.index(task["stage"]):
                raise QueueError(f"{task['id']} has forward dependency {dependency}")
        for mode in task["applies_to"]:
            for dependency in task["depends_on"]:
                if mode not in tasks[dependency]["applies_to"]:
                    raise QueueError(f"{task['id']} has target-mode dependency gap on {dependency} for {mode}")
    bad_owners = {domain: ids for domain, ids in owners.items() if len(ids) != 1}
    if bad_owners:
        raise QueueError(f"each G01-G15 domain needs exactly one owner task: {bad_owners}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"catalog dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in tasks[task_id]["depends_on"]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in tasks:
        visit(task_id)
    return {"task_count": len(tasks), "domain_owner_count": sum(map(len, owners.values())), "tasks": tasks}


def load_catalog(path: Path) -> tuple[dict[str, Any], str, dict[str, Any]]:
    path = path.resolve()
    data = read_json(path)
    summary = validate_catalog_data(data)
    binding = data["capability_registry"]
    registry_path = path.parents[1] / binding["path"]
    if not registry_path.is_file():
        raise QueueError("bound internal capability registry is missing")
    if binding["sha256"] != "sha256:" + sha256_file(registry_path):
        raise QueueError("bound internal capability registry hash mismatch")
    return data, sha256_file(path), summary


def _sealed_value_hash(value: Any) -> str:
    return sha256_bytes(
        json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        ).encode("utf-8")
    )


def _sealed_value_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, list):
        return "array"
    return "object"


def _sealed_pointer_part(value: Any) -> str:
    return str(value).replace("~", "~0").replace("/", "~1")


def _sealed_recursive_delta(
    old: Any, new: Any, old_pointer: str, new_pointer: str,
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    if type(old) is not type(new):
        return [{
            "old_pointer": old_pointer,
            "new_pointer": new_pointer,
            "change_class": "type_changed",
            "old_type": _sealed_value_type(old),
            "new_type": _sealed_value_type(new),
            "old_sha256": _sealed_value_hash(old),
            "new_sha256": _sealed_value_hash(new),
        }]
    if isinstance(old, dict):
        for key in sorted(set(old) | set(new)):
            old_child = old_pointer + "/" + _sealed_pointer_part(key)
            new_child = new_pointer + "/" + _sealed_pointer_part(key)
            if key not in old:
                result.append({
                    "old_pointer": None,
                    "new_pointer": new_child,
                    "change_class": "added",
                    "old_type": "absent",
                    "new_type": _sealed_value_type(new[key]),
                    "old_sha256": None,
                    "new_sha256": _sealed_value_hash(new[key]),
                })
            elif key not in new:
                result.append({
                    "old_pointer": old_child,
                    "new_pointer": None,
                    "change_class": "removed",
                    "old_type": _sealed_value_type(old[key]),
                    "new_type": "absent",
                    "old_sha256": _sealed_value_hash(old[key]),
                    "new_sha256": None,
                })
            else:
                result.extend(
                    _sealed_recursive_delta(
                        old[key], new[key], old_child, new_child,
                    )
                )
    elif isinstance(old, list) and old != new:
        result.append({
            "old_pointer": old_pointer,
            "new_pointer": new_pointer,
            "change_class": "array_changed",
            "old_type": "array",
            "new_type": "array",
            "old_sha256": _sealed_value_hash(old),
            "new_sha256": _sealed_value_hash(new),
            "old_count": len(old),
            "new_count": len(new),
            "order_preserved": old == new,
        })
    elif old != new:
        result.append({
            "old_pointer": old_pointer,
            "new_pointer": new_pointer,
            "change_class": "value_changed",
            "old_type": _sealed_value_type(old),
            "new_type": _sealed_value_type(new),
            "old_sha256": _sealed_value_hash(old),
            "new_sha256": _sealed_value_hash(new),
        })
    return result


def _sealed_catalog_delta(
    old: dict[str, Any], current: dict[str, Any],
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for key in sorted((set(old) - {"tasks"}) | (set(current) - {"tasks"})):
        old_pointer = "/" + _sealed_pointer_part(key)
        current_pointer = "/" + _sealed_pointer_part(key)
        if key not in old:
            result.append({
                "old_pointer": None,
                "new_pointer": current_pointer,
                "change_class": "added",
                "old_type": "absent",
                "new_type": _sealed_value_type(current[key]),
                "old_sha256": None,
                "new_sha256": _sealed_value_hash(current[key]),
            })
        elif key not in current:
            result.append({
                "old_pointer": old_pointer,
                "new_pointer": None,
                "change_class": "removed",
                "old_type": _sealed_value_type(old[key]),
                "new_type": "absent",
                "old_sha256": _sealed_value_hash(old[key]),
                "new_sha256": None,
            })
        else:
            result.extend(
                _sealed_recursive_delta(
                    old[key], current[key], old_pointer, current_pointer,
                )
            )
    old_tasks = old["tasks"]
    current_tasks = current["tasks"]
    old_index = {
        item["id"]: (index, item) for index, item in enumerate(old_tasks)
    }
    current_index = {
        item["id"]: (index, item) for index, item in enumerate(current_tasks)
    }
    result.append({
        "old_pointer": "/tasks",
        "new_pointer": "/tasks",
        "change_class": "ordered_set_changed",
        "old_type": "array",
        "new_type": "array",
        "old_sha256": _sealed_value_hash([item["id"] for item in old_tasks]),
        "new_sha256": _sealed_value_hash(
            [item["id"] for item in current_tasks]
        ),
        "old_count": len(old_tasks),
        "new_count": len(current_tasks),
        "common_order_preserved": (
            [item["id"] for item in old_tasks if item["id"] in current_index]
            == [item["id"] for item in current_tasks if item["id"] in old_index]
        ),
    })
    for task_id in sorted(set(old_index) | set(current_index)):
        if task_id not in old_index:
            index, item = current_index[task_id]
            result.append({
                "old_pointer": None,
                "new_pointer": f"/tasks/{index}",
                "change_class": "task_added",
                "old_type": "absent",
                "new_type": "object",
                "old_sha256": None,
                "new_sha256": _sealed_value_hash(item),
            })
        elif task_id not in current_index:
            index, item = old_index[task_id]
            result.append({
                "old_pointer": f"/tasks/{index}",
                "new_pointer": None,
                "change_class": "task_removed",
                "old_type": "object",
                "new_type": "absent",
                "old_sha256": _sealed_value_hash(item),
                "new_sha256": None,
            })
        else:
            old_position, old_item = old_index[task_id]
            current_position, current_item = current_index[task_id]
            result.extend(
                _sealed_recursive_delta(
                    old_item,
                    current_item,
                    f"/tasks/{old_position}",
                    f"/tasks/{current_position}",
                )
            )
    return sorted(
        result,
        key=lambda row: (
            row.get("old_pointer") or "~",
            row.get("new_pointer") or "~",
            row["change_class"],
        ),
    )


def _sealed_task_spans(text: str) -> dict[str, tuple[int, int, str]]:
    marker = '"tasks": ['
    start = text.find(marker)
    if start < 0 or text.find(marker, start + 1) >= 0:
        raise QueueError("sealed catalog tasks array is ambiguous")
    cursor = start + len(marker)
    decoder = json.JSONDecoder()
    spans: dict[str, tuple[int, int, str]] = {}
    while True:
        while cursor < len(text) and text[cursor] in " \t\r\n,":
            cursor += 1
        if cursor >= len(text) or text[cursor] == "]":
            break
        try:
            item, end = decoder.raw_decode(text, cursor)
        except json.JSONDecodeError as exc:
            raise QueueError("sealed catalog task JSON is invalid") from exc
        task_id = item.get("id") if isinstance(item, dict) else None
        if not isinstance(task_id, str) or task_id in spans:
            raise QueueError("sealed catalog task identity is invalid")
        spans[task_id] = (cursor, end, text[cursor:end])
        cursor = end
    return spans


def _decode_sealed_task(
    task_id: str, encoded: str, expected_hash: str,
) -> str:
    try:
        raw = zlib.decompress(base64.b85decode(encoded.encode("ascii")))
        text = raw.decode("utf-8")
        item = strict_json_text(text, f"sealed-task:{task_id}")
    except (ValueError, UnicodeDecodeError, zlib.error) as exc:
        raise QueueError("sealed catalog task payload is invalid") from exc
    if not isinstance(item, dict) or item.get("id") != task_id:
        raise QueueError("sealed catalog task identity mismatch")
    if _sealed_value_hash(item) != expected_hash:
        raise QueueError("sealed catalog task payload hash mismatch")
    return text


def _reconstruct_sealed_catalog_bytes(
    current_payload: bytes, expected_sha256: str,
) -> tuple[bytes, list[dict[str, Any]]]:
    if sha256_bytes(current_payload) != SEALED_RECONSTRUCTION_CURRENT_SHA256:
        raise QueueError("sealed reconstruction current catalog hash mismatch")
    profile = SEALED_RECONSTRUCTION_PROFILES.get(expected_sha256)
    if profile is None:
        raise QueueError("sealed catalog digest is not allowlisted")
    try:
        text = current_payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError("current catalog is not UTF-8") from exc
    current = strict_json_text(text, "sealed-current-catalog")
    version_current = '"catalog_version": "1.4.0"'
    version_old = (
        f'"catalog_version": "{profile["catalog_version"]}"'
    )
    registry_current = (
        '"sha256": "sha256:080ac175e718d3a06423fef73994d74db634d3a3b7aa4fce7089a3093859b7a3"'
    )
    registry_old = f'"sha256": "{SEALED_RECONSTRUCTION_REGISTRY_SHA256}"'
    if text.count(version_current) != 1 or text.count(registry_current) != 1:
        raise QueueError("sealed catalog top-level delta is unavailable")
    text = text.replace(version_current, version_old, 1)
    text = text.replace(registry_current, registry_old, 1)
    for task_id, task_binding in profile["task_overrides"].items():
        current_hash, old_hash, encoded = task_binding
        spans = _sealed_task_spans(text)
        if task_id not in spans:
            raise QueueError("sealed catalog task is missing")
        start, end, raw_current = spans[task_id]
        current_item = strict_json_text(
            raw_current, f"current-task:{task_id}",
        )
        if _sealed_value_hash(current_item) != current_hash:
            raise QueueError("sealed catalog current task hash mismatch")
        raw_old = _decode_sealed_task(task_id, encoded, old_hash)
        text = text[:start] + raw_old + text[end:]
    spans = _sealed_task_spans(text)
    settlement_id = "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"
    if settlement_id not in spans:
        raise QueueError("sealed catalog settlement task is missing")
    start, end, raw_settlement = spans[settlement_id]
    settlement = strict_json_text(raw_settlement, "sealed-current-settlement")
    if _sealed_value_hash(settlement) != (
        "55c2911728c67c08c5c882e602ce59ed222abe8e562551a0d6c966b2739285f0"
    ):
        raise QueueError("sealed catalog settlement task hash mismatch")
    line_start = text.rfind("\n", 0, start) + 1
    if text[end:end + 2] != ",\n":
        raise QueueError("sealed catalog settlement delimiter mismatch")
    text = text[:line_start] + text[end + 2:]
    reconstructed_payload = text.encode("utf-8")
    if sha256_bytes(reconstructed_payload) != expected_sha256:
        raise QueueError("sealed catalog exact-byte hash mismatch")
    reconstructed = strict_json_text(text, f"sealed:{expected_sha256}")
    delta = _sealed_catalog_delta(reconstructed, current)
    if len(delta) != profile["delta_entry_count"]:
        raise QueueError("sealed catalog delta entry count mismatch")
    if _sealed_value_hash(delta) != profile["delta_digest"]:
        raise QueueError("sealed catalog field delta digest mismatch")
    return reconstructed_payload, delta


def load_queue_bound_catalog(
    path: Path, expected_sha256: str, *, allow_complete_legacy: bool,
) -> tuple[dict[str, Any], str, dict[str, Any]]:
    """Load current catalog or reconstruct one sealed terminal legacy catalog.

    The canonical path remains single-authority.  Exact byte reconstruction
    keeps frozen 1.3.0 and 1.2.0 terminal ledgers readable without allowing an
    active old queue to execute a superseded ordering or handler.
    """
    path = path.resolve()
    raw_digest = sha256_file(path)
    if raw_digest == expected_sha256:
        data = read_json(path)
        profile = LEGACY_COMPLETE_CATALOGS.get(raw_digest) if allow_complete_legacy else None
        version = profile["catalog_version"] if profile else CURRENT_CATALOG_VERSION
        summary = validate_catalog_data(data, expected_version=version)
        binding = data["capability_registry"]
        registry_path = path.parents[1] / binding["path"]
        if (
            not registry_path.is_file()
            or binding["sha256"] != "sha256:" + sha256_file(registry_path)
        ):
            raise QueueError("bound internal capability registry hash mismatch")
        return data, raw_digest, summary
    load_catalog(path)
    profile = LEGACY_COMPLETE_CATALOGS.get(expected_sha256)
    if not allow_complete_legacy or profile is None:
        raise QueueError("catalog hash drift")
    legacy_payload, _ = _reconstruct_sealed_catalog_bytes(
        path.read_bytes(), expected_sha256,
    )
    try:
        legacy_text = legacy_payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise QueueError("legacy completed-catalog is not UTF-8") from exc
    legacy = strict_json_text(legacy_text, f"legacy:{path}")
    legacy_summary = validate_catalog_data(
        legacy,
        expected_version=profile["catalog_version"],
        validate_release_ordering=False,
    )
    return legacy, expected_sha256, legacy_summary


def catalog_task_ids(catalog: dict[str, Any], mode: str) -> list[str]:
    """Return fixed task IDs for one catalog target in canonical order."""
    return [task["id"] for task in catalog["tasks"] if mode in task["applies_to"]]


def queue_prefix_hashes(queue: dict[str, Any]) -> dict[str, str]:
    """Hash the immutable pre-continuation ledger and its three prefixes."""
    return {
        "queue_prefix_sha256": sha256_bytes(canonical_json(queue)),
        "task_prefix_sha256": sha256_bytes(canonical_json(queue["tasks"])),
        "event_prefix_sha256": sha256_bytes(canonical_json(queue["events"])),
        "stage_prefix_sha256": sha256_bytes(canonical_json(queue["stage_history"])),
    }


def engine_sha256() -> str:
    return sha256_file(Path(__file__).resolve())


def bound_catalog_engine_sha256(catalog_sha256: str) -> str:
    profile = LEGACY_COMPLETE_CATALOGS.get(catalog_sha256)
    return profile["engine_sha256"] if profile else engine_sha256()


def validate_remediation_approval_engine_binding(
    approval: dict[str, Any], queue: dict[str, Any],
    expected_engine_sha256: str | None = None,
) -> None:
    """Fail closed if a v2 REMEDIATE approval predates this engine or slice ledger."""
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) != APPROVAL_CONTRACT_CURRENT:
        return
    if queue.get("target_mode") != "REMEDIATE":
        return
    if approval.get("engine_sha256") != (expected_engine_sha256 or engine_sha256()):
        raise QueueError("REMEDIATE approval engine identity drifted")
    if approval.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest"):
        raise QueueError("REMEDIATE approval phase-slice binding digest drifted")


def validate_partial_remediation_scope(value: Any, queue: dict[str, Any]) -> dict[str, Any]:
    """Validate a gate approval scoped to exact Finding IDs or phase-slice tasks."""
    if not isinstance(value, dict) or set(value) != PARTIAL_REMEDIATION_SCOPE_FIELDS:
        raise QueueError("partial remediation scope fields mismatch")
    if value.get("schema_version") != PARTIAL_REMEDIATION_SCOPE_SCHEMA:
        raise QueueError("partial remediation scope schema mismatch")
    finding_ids = _str_list(value.get("finding_ids"), "partial scope finding_ids")
    phase_task_ids = _str_list(value.get("phase_slice_task_ids"), "partial scope phase_slice_task_ids")
    if not finding_ids and not phase_task_ids:
        raise QueueError("partial remediation scope cannot be empty")
    if len(finding_ids) != len(set(finding_ids)) or len(phase_task_ids) != len(set(phase_task_ids)):
        raise QueueError("partial remediation scope contains duplicates")
    for finding_id in finding_ids:
        _string(finding_id, "partial scope finding_id", pattern=FINDING_ID)
    for task_id in phase_task_ids:
        _string(task_id, "partial scope phase_slice_task_id", pattern=SLUG)

    bindings_by_finding: dict[str, list[dict[str, Any]]] = {}
    task_ids_by_finding: dict[str, set[str]] = {}
    for binding in queue.get("phase_slice_bindings", []):
        if not isinstance(binding, dict):
            raise QueueError("partial remediation scope requires valid phase-slice bindings")
        finding_id = _string(
            binding.get("parent_finding_id"),
            "phase-slice parent_finding_id",
            pattern=FINDING_ID,
        )
        task_id = phase_slice_task_id(finding_id, binding["slice_id"])
        bindings_by_finding.setdefault(finding_id, []).append(binding)
        task_ids_by_finding.setdefault(finding_id, set()).add(task_id)

    scoped_findings = set(finding_ids)
    scoped_tasks = set(phase_task_ids)
    for task_id in scoped_tasks:
        record = queue["tasks"].get(task_id)
        binding = (
            record.get("definition", {}).get("phase_slice_binding")
            if isinstance(record, dict) else None
        )
        if not isinstance(binding, dict):
            raise QueueError(f"partial scope phase-slice task is invalid: {task_id}")
        scoped_findings.add(binding["parent_finding_id"])
    if not scoped_findings:
        raise QueueError("partial remediation scope has no derived Finding IDs")

    for finding_id in scoped_findings:
        parent_task_id = f"REMEDIATE-FINDING-{finding_id}"
        parent = queue["tasks"].get(parent_task_id)
        if (
            not isinstance(parent, dict)
            or parent.get("definition", {}).get("finding_binding", {}).get("finding_action")
            != "approval_required"
            or not bindings_by_finding.get(finding_id)
        ):
            raise QueueError(f"partial scope Finding has no phase-slice binding: {finding_id}")
        if scoped_tasks and finding_id in finding_ids:
            expected_tasks = task_ids_by_finding[finding_id]
            if not expected_tasks.issubset(scoped_tasks):
                raise QueueError(f"partial scope omits phase-slice tasks for Finding: {finding_id}")

    if scoped_tasks:
        valid_tasks = set().union(*task_ids_by_finding.values()) if task_ids_by_finding else set()
        if not scoped_tasks.issubset(valid_tasks):
            raise QueueError("partial scope references unknown phase-slice tasks")
    return {
        "schema_version": PARTIAL_REMEDIATION_SCOPE_SCHEMA,
        "finding_ids": sorted(scoped_findings),
        "phase_slice_task_ids": sorted(
            scoped_tasks or set().union(
                *(task_ids_by_finding[finding_id] for finding_id in scoped_findings)
            )
        ),
    }


def capability_registry_sha256(catalog: dict[str, Any]) -> str:
    binding = catalog["capability_registry"]["sha256"]
    return binding.removeprefix("sha256:")


def validate_new_post_audit_directory(
    post_audit: Path,
    *,
    queue_path: Path,
    audit_directory: Path,
) -> Path:
    """Validate an absent canonical post-audit path without creating it."""
    if not post_audit.is_absolute() or not AUDIT_DIR.fullmatch(post_audit.name):
        raise QueueError("post-audit directory must be an absolute canonical audit path")
    if post_audit.exists() or post_audit.is_symlink():
        raise QueueError("post-audit directory must be absent at continuation time")
    if not post_audit.parent.is_dir() or post_audit.parent.is_symlink():
        raise QueueError("post-audit parent must be an existing non-symlink directory")
    resolved = post_audit.resolve(strict=False)
    if resolved != post_audit:
        raise QueueError("post-audit directory must be a normalized non-symlink path")
    if resolved in {queue_path.resolve(), audit_directory.resolve()}:
        raise QueueError("post-audit directory must be distinct from source Queue and audit")
    return resolved


def continuation_authorization_bindings(
    queue: dict[str, Any], post_audit: Path, queue_path: Path,
) -> dict[str, Any]:
    """Return immutable bindings; this helper never grants approval."""
    if not queue_path.is_absolute() or queue_path.resolve() != queue_path:
        raise QueueError("continuation Queue path binding must be absolute and canonical")
    if queue.get("continuation") is not None:
        raise QueueError("queue already has a continuation marker")
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if digest != queue["catalog_sha256"]:
        raise QueueError("catalog hash drift")
    validate_current_lineage(queue)
    lineage = queue["audit_lineage"]
    prefixes = queue_prefix_hashes(queue)
    bindings: dict[str, Any] = {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "source_target_mode": "AUDIT",
        "target_mode": "REMEDIATE",
        "binding_revision": queue["revision"],
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "audit_id": lineage["audit_id"],
        "audit_artifact_hashes": lineage["artifact_hashes"],
        "audit_artifact_set_sha256": lineage["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        **prefixes,
        "post_audit_directory": str(post_audit),
        "post_audit_pre_hash": "missing",
        "engine_sha256": engine_sha256(),
    }
    bindings["idempotency_key"] = sha256_bytes(canonical_json({
        "operation": CONTINUATION_OPERATION,
        "queue_id": bindings["queue_id"],
        "run_id": bindings["run_id"],
        "queue_path": bindings["queue_path"],
        "binding_revision": bindings["binding_revision"],
        "catalog_sha256": bindings["catalog_sha256"],
        "queue_prefix_sha256": bindings["queue_prefix_sha256"],
        "post_audit_directory": bindings["post_audit_directory"],
        "engine_sha256": bindings["engine_sha256"],
    }))
    return bindings


def validate_continuation_authorization(
    value: Any, queue: dict[str, Any], post_audit: Path, queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != CONTINUATION_AUTH_FIELDS:
        raise QueueError("continuation authorization fields mismatch")
    if value.get("schema_version") != CONTINUATION_AUTH_SCHEMA:
        raise QueueError("continuation authorization schema mismatch")
    if value.get("operation") != CONTINUATION_OPERATION or value.get("decision") != "approved":
        raise QueueError("continuation authorization decision is invalid")
    _string(value.get("approver"), "continuation approver", pattern=SLUG)
    _string(value.get("rationale"), "continuation rationale")
    parse_time(value.get("issued_at"), "continuation issued_at")
    expected_false = (
        "remediation_authority", "external_side_effect", "data_leaves_device",
        "sensitive_data_included", "raw_session_content_included",
    )
    if any(value.get(field) is not False for field in expected_false):
        raise QueueError("continuation authorization cannot grant mutation or export authority")
    if value.get("expires_on_drift") is not True:
        raise QueueError("continuation authorization must expire on drift")
    if value.get("plan_digest") is not None or value.get("target_bindings_digest") is not None:
        raise QueueError("continuation authorization cannot carry a remediation plan or targets")
    expected = continuation_authorization_bindings(queue, post_audit, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"continuation authorization binding mismatch: {field}")
    return value


def continuation_event_detail(marker: dict[str, Any], added: int) -> str:
    return (
        f"authorization_sha256={marker['authorization_sha256']}; "
        f"remediation_authority=false; added_fixed_tasks={added}"
    )


def _sha_or_none(value: Any, label: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not SHA256.fullmatch(value):
        raise QueueError(f"{label} must be SHA-256 or null")
    return value


def successful_result_hashes(queue: dict[str, Any]) -> list[dict[str, str]]:
    """Return stable hashes for successful stored results without raw evidence."""
    rows = []
    for task_id, record in sorted(queue["tasks"].items()):
        if record.get("status") != "SUCCEEDED" or record.get("result") is None:
            continue
        rows.append({
            "task_id": task_id,
            "result_sha256": sha256_bytes(canonical_json(record["result"])),
        })
    return rows


def _validate_successful_result_hashes(
    value: Any, queue: dict[str, Any], *, legacy: bool = False,
) -> list[dict[str, str]]:
    if not isinstance(value, list):
        raise QueueError("preserved successful result hashes must be a list")
    rows: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        if not isinstance(item, dict) or set(item) != {"task_id", "result_sha256"}:
            raise QueueError(f"invalid preserved successful result row {index}")
        task_id = _string(item.get("task_id"), f"preserved result task {index}", pattern=SLUG)
        digest = _sha_or_none(item.get("result_sha256"), f"preserved result hash {index}")
        if task_id in seen or digest is None:
            raise QueueError("duplicate or null preserved successful result hash")
        record = queue["tasks"].get(task_id)
        if not record or record.get("status") != "SUCCEEDED" or record.get("result") is None:
            raise QueueError(f"preserved result is not a successful task: {task_id}")
        if digest != sha256_bytes(canonical_json(record["result"])):
            raise QueueError(f"preserved successful result hash drifted: {task_id}")
        seen.add(task_id)
        rows.append({"task_id": task_id, "result_sha256": digest})
    if not legacy and rows != successful_result_hashes(queue):
        raise QueueError("preserved successful result set is incomplete")
    return rows


def _queue_audit_bindings(queue: dict[str, Any]) -> dict[str, Any]:
    lineage = queue.get("audit_lineage") or {}
    return {
        "audit_id": lineage.get("audit_id"),
        "audit_artifact_set_sha256": lineage.get("artifact_set_sha256"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
    }


def stored_remediation_approval_engine_sha256(queue: dict[str, Any]) -> str | None:
    """Return the single engine identity carried by stored REMEDIATE approvals."""
    if (
        queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
        != APPROVAL_CONTRACT_CURRENT
        or queue.get("target_mode") != "REMEDIATE"
    ):
        return None
    engines: set[str] = set()
    for record in queue.get("tasks", {}).values():
        if not isinstance(record, dict):
            continue
        approval = record.get("approval")
        definition = record.get("definition") or {}
        if approval is None or definition.get("action_class") not in {"A3", "A4"}:
            continue
        engine = _sha_or_none(approval.get("engine_sha256"), "stored approval engine_sha256")
        if engine is not None:
            engines.add(engine)
    if len(engines) > 1:
        raise QueueError("stored REMEDIATE approval engine identities drifted")
    return next(iter(engines), None)


def has_verified_legacy_invalid_a3_termination(queue: dict[str, Any]) -> bool:
    """Recognize only the immutable r104 invalid-A3 terminal disposition."""
    marker = queue.get("termination")
    task_id = LEGACY_A3_NO_OVERWRITE_RECLAIM_TASK_ID
    record = queue.get("tasks", {}).get(task_id)
    return (
        isinstance(marker, dict)
        and isinstance(record, dict)
        and queue.get("queue_id") == LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_ID
        and queue.get("revision") == LEGACY_A3_INVALID_TERMINATION_REVISION
        and queue.get("state") == "CANCELLED"
        and queue.get("current_stage") == "CLOSEOUT"
        and queue.get("cancel_requested") is True
        and record.get("status") == "CANCELLED"
        and record.get("lease") is None
        and marker.get("schema_version") == TERMINATION_SCHEMA
        and marker.get("operation") == "terminate-queue"
        and marker.get("disposition") == "superseded"
        and marker.get("reason_code") == INVALID_LEASE_SUPERSEDE_REASON
        and marker.get("invalid_termination_contract")
        == INVALID_LEASE_SUPERSEDE_CONTRACT
        and marker.get("source_revision")
        == LEGACY_A3_NO_OVERWRITE_RECLAIM_QUEUE_REVISION
        and marker.get("termination_revision")
        == LEGACY_A3_INVALID_TERMINATION_REVISION
        and marker.get("source_queue_pre_sha256")
        == LEGACY_A3_INVALID_TERMINATION_SOURCE_QUEUE_SHA256
        and marker.get("invalid_termination_task_id") == task_id
        and marker.get("invalid_termination_lease_token_sha256")
        == LEGACY_A3_NO_OVERWRITE_RECLAIM_LEASE_TOKEN_SHA256
        and marker.get("authorization_sha256")
        == LEGACY_A3_INVALID_TERMINATION_AUTHORIZATION_SHA256
        and marker.get("engine_sha256") == LEGACY_A3_INVALID_TERMINATION_ENGINE_SHA256
    )


def double_expired_terminal_historical_a3_task_ids(
    queue: dict[str, Any],
) -> set[str]:
    marker = queue.get("termination")
    if (
        not isinstance(marker, dict)
        or marker.get("invalid_termination_contract")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
    ):
        return set()
    evidence = marker.get("double_expired_a3_terminal_evidence")
    if not isinstance(evidence, dict):
        return set()
    claims = evidence.get("expired_a3_claims")
    stale = evidence.get("ready_a3_stale_parent")
    if not isinstance(claims, list) or not isinstance(stale, dict):
        return set()
    task_ids = {
        item.get("task_id") for item in claims if isinstance(item, dict)
    }
    task_ids.add(stale.get("task_id"))
    return {
        task_id for task_id in task_ids
        if isinstance(task_id, str) and SLUG.fullmatch(task_id)
    }


def validate_queue_termination_source(
    queue: dict[str, Any],
    path: Path,
    *,
    verify_catalog: bool = True,
) -> None:
    """Validate a source Queue for terminal supersede/cancel replay only."""
    # A complete-audit successor carries the engine identity that created its
    # immutable predecessor link.  A later, reviewed Portable engine repair
    # must not make that *historical terminal source* unverifiable.  This
    # override is deliberately confined to supersede/cancel source validation;
    # ordinary active-queue validation, claims, approvals, and applies still
    # require the current engine identity.
    predecessor = queue.get("predecessor")
    historical_successor_engine_sha256 = (
        predecessor.get("successor_engine_sha256")
        if isinstance(predecessor, dict)
        and predecessor.get("schema_version") == COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA
        else None
    )
    validate_queue_data(
        queue,
        path=path,
        verify_catalog=verify_catalog,
        _approval_engine_sha256=stored_remediation_approval_engine_sha256(queue),
        _allow_historical_approval_targets=True,
        _successor_engine_sha256=historical_successor_engine_sha256,
        _allow_historical_terminal_engine=True,
    )


def successor_link_detail(link: dict[str, Any]) -> str:
    return (
        f"predecessor_revision={link['predecessor_revision']}; "
        f"predecessor_sha256={link['predecessor_queue_sha256']}; target=AUDIT"
    )


def complete_audit_successor_link_detail(link: dict[str, Any]) -> str:
    return (
        f"predecessor_revision={link['predecessor_revision']}; "
        f"predecessor_sha256={link['predecessor_queue_sha256']}; "
        f"audit_artifact_set_sha256={link['predecessor_audit_lineage']['artifact_set_sha256']}; "
        "target=AUDIT"
    )


def partial_closeout_successor_link_detail(link: dict[str, Any]) -> str:
    return (
        f"predecessor_revision={link['predecessor_revision']}; "
        f"predecessor_sha256={link['predecessor_queue_sha256']}; "
        f"finding_snapshot_sha256={link['predecessor_finding_snapshot_sha256']}; "
        "scope=G15-exact14; target=REMEDIATE"
    )


def partial_closeout_active_fixed_task_ids(
    catalog_summary: dict[str, Any],
) -> set[str]:
    """Derive the immutable G15 remediation chain from catalog dependencies."""
    tasks = catalog_summary["tasks"]
    reverse: dict[str, set[str]] = {task_id: set() for task_id in tasks}
    for task_id, definition in tasks.items():
        for dependency in definition.get("depends_on", []):
            reverse[dependency].add(task_id)
    active = {"REMEDIATE-PLAN"}
    pending = ["REMEDIATE-PLAN"]
    while pending:
        current = pending.pop()
        for dependent in reverse[current]:
            if dependent not in active:
                active.add(dependent)
                pending.append(dependent)
    return active


def required_task_not_applicable_receipt(task_id: str) -> dict[str, Any]:
    return {
        "schema_version": REQUIRED_TASK_NOT_APPLICABLE_SCHEMA,
        "task_id": task_id,
        "reason_code": "outside-g15-exact14-remediation-successor-scope",
        "dependency_disposition": "satisfied-only-for-successor-scope",
        "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
        "engine_generated": True,
        "runtime_mutation": False,
    }


def _source_dynamic_finding_record(
    source: dict[str, Any], finding_id: str,
) -> tuple[str, dict[str, Any]]:
    matches = [
        (task_id, record)
        for task_id, record in source.get("tasks", {}).items()
        if (record.get("definition", {}).get("finding_binding") or {}).get(
            "finding_id"
        ) == finding_id
    ]
    if len(matches) != 1:
        raise QueueError(f"predecessor Finding scope is not exact: {finding_id}")
    return matches[0]


def _source_g15_slice_record(
    source: dict[str, Any],
) -> tuple[str, dict[str, Any]]:
    matches = [
        (task_id, record)
        for task_id, record in source.get("tasks", {}).items()
        if (record.get("definition", {}).get("phase_slice_binding") or {}).get(
            "parent_finding_id"
        ) == PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID
    ]
    if len(matches) != 1:
        raise QueueError("predecessor must contain exactly one G15 phase slice")
    return matches[0]


def validate_partial_closeout_successor_source(
    source: dict[str, Any], source_path: Path,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    """Validate the immutable PARTIAL/CLOSEOUT predecessor without reviving it."""
    source_engine = stored_remediation_approval_engine_sha256(source)
    source_predecessor = source.get("predecessor")
    historical_successor_engine = (
        source_predecessor.get("successor_engine_sha256")
        if isinstance(source_predecessor, dict)
        else None
    )
    if source_engine is None or historical_successor_engine is None:
        raise QueueError("partial-closeout predecessor lacks immutable engine lineage")
    validate_queue_data(
        source,
        path=source_path,
        verify_catalog=False,
        _approval_engine_sha256=source_engine,
        _allow_historical_approval_targets=True,
        _successor_engine_sha256=historical_successor_engine,
        _allow_historical_terminal_engine=True,
        _catalog_drift_engine_sha256=source_engine,
    )
    if (
        source.get("state") != "PARTIAL"
        or source.get("current_stage") != "CLOSEOUT"
        or source.get("cancel_requested") is not False
        or source.get("revision", 0) < 1
        or source.get("audit_lineage", {}).get("artifact_set_sha256") is None
        or source.get("finding_snapshot_sha256") is None
        or source.get("plan_digest") is None
        or source.get("target_bindings_digest") is None
        or source.get("phase_slice_bindings_digest") is None
        or any(record.get("lease") is not None for record in source["tasks"].values())
    ):
        raise QueueError("successor requires immutable PARTIAL/CLOSEOUT/no-lease source")
    g08_task_id, g08 = _source_dynamic_finding_record(
        source, PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
    )
    g15_task_id, g15 = _source_dynamic_finding_record(
        source, PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
    )
    slice_task_id, slice_record = _source_g15_slice_record(source)
    g08_binding = g08["definition"]["finding_binding"]
    g15_binding = g15["definition"]["finding_binding"]
    slice_binding = slice_record["definition"]["phase_slice_binding"]
    if (
        g08_binding.get("scope_disposition") != "report_only_unbound"
        or g08_binding.get("targets_bound") is not False
        or g08_binding.get("target_realpaths") != []
        or g08_binding.get("current_pre_hashes") != {}
        or g15_binding.get("targets_bound") is not True
        or len(g15_binding.get("target_realpaths", [])) != 14
        or slice_binding.get("target_realpaths") != g15_binding.get("target_realpaths")
        or slice_binding.get("current_pre_hashes") != g15_binding.get("current_pre_hashes")
        or slice_binding.get("phase") != "A3"
        or slice_binding.get("user_action_class") != "A1"
        or source.get("phase_slice_bindings") != [slice_binding]
        or source.get("phase_slices_digest")
        != source.get("phase_slice_bindings_digest")
    ):
        raise QueueError("predecessor G08/G15 exact14 scope drifted")
    allowed_dynamic = {g08_task_id, g15_task_id, slice_task_id}
    actual_dynamic = {
        task_id for task_id, record in source["tasks"].items()
        if record.get("definition", {}).get("dynamic") is True
    }
    if actual_dynamic != allowed_dynamic:
        raise QueueError("predecessor carries additional Finding or dynamic targets")
    return g08["definition"], g15["definition"], slice_record["definition"]


def validate_complete_audit_successor_source(
    source: dict[str, Any], source_path: Path,
) -> dict[str, Any]:
    """Accept only one immutable, successfully closed AUDIT ledger as a source."""
    if (
        source.get("target_mode") != "AUDIT"
        or source.get("state") != "COMPLETE"
        or source.get("current_stage") != "CLOSEOUT"
        or source.get("cancel_requested") is not False
        or source.get("termination") is not None
        or source.get("continuation") is not None
    ):
        raise QueueError("complete-audit successor requires an immutable COMPLETE AUDIT/CLOSEOUT source")
    if (
        source.get("plan_digest") is not None
        or source.get("target_bindings_digest") is not None
        or source.get("phase_slices_digest") is not None
    ):
        raise QueueError("complete-audit successor source cannot carry remediation bindings")
    if any(
        record.get("status") not in TERMINAL or record.get("lease") is not None
        for record in source["tasks"].values()
    ):
        raise QueueError("complete-audit successor source must be terminal and lease-free")
    if (
        source["tasks"].get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "SUCCEEDED"
        or source["tasks"].get("AUDIT-CLOSEOUT", {}).get("status") != "SUCCEEDED"
    ):
        raise QueueError("complete-audit successor source requires validated audit closeout")
    validate_current_lineage(source)
    lineage = source.get("audit_lineage")
    if not isinstance(lineage, dict) or set(lineage) != {
        "audit_id", "artifact_hashes", "artifact_set_sha256"
    }:
        raise QueueError("complete-audit successor source audit lineage is invalid")
    return lineage


def has_exact_termination_marker_fields(marker: Any) -> bool:
    if not isinstance(marker, dict):
        return False
    fields = set(marker)
    contract = marker.get("invalid_termination_contract")
    if fields == LEGACY_TERMINATION_MARKER_FIELDS:
        return contract != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
    if fields != TERMINATION_MARKER_FIELDS:
        return False
    evidence = marker.get("double_expired_a3_terminal_evidence")
    if contract == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT:
        return isinstance(evidence, dict)
    return evidence is None


def validate_successor_link(
    queue: dict[str, Any], *, expected_successor_engine_sha256: str | None = None,
) -> None:
    """Validate immutable linkage from a fresh AUDIT ledger to its exact source."""
    link = queue.get("predecessor")
    if link is None:
        if any(
            event.get("event") in {
                SUCCESSOR_EVENT, COMPLETE_AUDIT_SUCCESSOR_EVENT,
                PARTIAL_CLOSEOUT_SUCCESSOR_EVENT,
            }
            for event in queue["events"]
        ):
            raise QueueError("ordinary Queue cannot carry a successor event")
        return
    if not isinstance(link, dict):
        raise QueueError("successor predecessor linkage fields mismatch")
    predecessor_path = Path(_string(
        link.get("predecessor_queue_path"), "predecessor queue path", limit=4096,
    ))
    if (
        not predecessor_path.is_absolute()
        or os.path.realpath(predecessor_path) != str(predecessor_path)
    ):
        raise QueueError("successor predecessor Queue path is not canonical")
    _sha_or_none(link.get("predecessor_queue_sha256"), "predecessor Queue SHA-256")
    predecessor_revision = _int(
        link.get("predecessor_revision"), "predecessor revision", 1, 2**63 - 1,
    )
    schema = link.get("schema_version")
    if schema == SUCCESSOR_LINK_SCHEMA:
        if set(link) != SUCCESSOR_LINK_FIELDS:
            raise QueueError("successor predecessor linkage fields mismatch")
        marker = link.get("termination_marker")
        if not has_exact_termination_marker_fields(marker):
            raise QueueError("successor predecessor termination marker is invalid")
        if (
            marker.get("schema_version") != TERMINATION_SCHEMA
            or marker.get("operation") != "terminate-queue"
            or marker.get("disposition") != "superseded"
            or marker.get("queue_id") != queue.get("queue_id")
            or marker.get("queue_path") != str(predecessor_path)
            or marker.get("termination_revision") != predecessor_revision
        ):
            raise QueueError("successor predecessor termination binding drifted")
        predecessor_run_id = marker.get("run_id")
        expected_event = SUCCESSOR_EVENT
        expected_detail = successor_link_detail(link)
    elif schema == COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA:
        if set(link) != COMPLETE_AUDIT_SUCCESSOR_LINK_FIELDS:
            raise QueueError("complete-audit successor linkage fields mismatch")
        if (
            link.get("predecessor_queue_id") != queue.get("queue_id")
            or link.get("predecessor_state") != "COMPLETE"
            or link.get("predecessor_current_stage") != "CLOSEOUT"
            or not isinstance(link.get("predecessor_run_id"), str)
            or link.get("successor_engine_sha256")
            != (expected_successor_engine_sha256 or engine_sha256())
        ):
            raise QueueError("complete-audit successor identity binding drifted")
        source = load_queue(predecessor_path)
        lineage = validate_complete_audit_successor_source(source, predecessor_path)
        catalog, digest, _ = load_catalog(Path(source["catalog_path"]))
        if (
            link.get("predecessor_queue_sha256") != sha256_file(predecessor_path)
            or predecessor_revision != source.get("revision")
            or link.get("predecessor_queue_id") != source.get("queue_id")
            or link.get("predecessor_run_id") != source.get("run_id")
            or link.get("predecessor_catalog_sha256") != digest
            or link.get("predecessor_capability_registry_sha256")
            != capability_registry_sha256(catalog)
            or link.get("predecessor_audit_lineage") != lineage
            or link.get("predecessor_audit_lineage_sha256")
            != sha256_bytes(canonical_json(lineage))
            or link.get("predecessor_finding_snapshot_sha256")
            != source.get("finding_snapshot_sha256")
        ):
            raise QueueError("complete-audit successor source binding drifted")
        predecessor_run_id = source["run_id"]
        expected_event = COMPLETE_AUDIT_SUCCESSOR_EVENT
        expected_detail = complete_audit_successor_link_detail(link)
    elif schema == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        if set(link) != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_FIELDS:
            raise QueueError("partial-closeout successor linkage fields mismatch")
        source, source_sha256 = read_private_json_with_sha(predecessor_path)
        validate_partial_closeout_successor_source(source, predecessor_path)
        catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
        if (
            link.get("predecessor_queue_sha256") != source_sha256
            or predecessor_revision != source.get("revision")
            or link.get("predecessor_queue_id") != source.get("queue_id")
            or link.get("predecessor_queue_id") != queue.get("queue_id")
            or link.get("predecessor_run_id") != source.get("run_id")
            or link.get("predecessor_catalog_sha256") != source.get("catalog_sha256")
            or link.get("predecessor_catalog_sha256") != digest
            or link.get("predecessor_capability_registry_sha256")
            != capability_registry_sha256(catalog)
            or link.get("successor_engine_sha256") not in {
                engine_sha256(), *PARTIAL_CLOSEOUT_SUCCESSOR_ENGINE_PREDECESSORS,
            }
            or link.get("predecessor_audit_artifact_set_sha256")
            != source.get("audit_lineage", {}).get("artifact_set_sha256")
            or link.get("predecessor_finding_snapshot_sha256")
            != source.get("finding_snapshot_sha256")
            or link.get("predecessor_plan_digest") != source.get("plan_digest")
            or link.get("predecessor_target_bindings_digest")
            != source.get("target_bindings_digest")
            or link.get("predecessor_phase_slice_bindings_digest")
            != source.get("phase_slice_bindings_digest")
            or link.get("predecessor_state") != "PARTIAL"
            or link.get("predecessor_current_stage") != "CLOSEOUT"
            or link.get("active_finding_ids")
            != [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID]
            or link.get("report_only_finding_ids")
            != [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID]
            or link.get("scope_algorithm")
            != "catalog-descendants-from-REMEDIATE-PLAN-v1"
        ):
            raise QueueError("partial-closeout successor source binding drifted")
        predecessor_run_id = source["run_id"]
        expected_event = PARTIAL_CLOSEOUT_SUCCESSOR_EVENT
        expected_detail = partial_closeout_successor_link_detail(link)
    else:
        raise QueueError("successor predecessor linkage schema mismatch")
    target_mode = queue.get("target_mode")
    if schema == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        if target_mode != "REMEDIATE" or queue.get("continuation") is not None:
            raise QueueError("partial-closeout successor must enter REMEDIATE directly")
    elif target_mode == "AUDIT":
        if queue.get("continuation") is not None:
            raise QueueError("AUDIT successor cannot carry a continuation marker")
    elif target_mode == "REMEDIATE":
        continuation = queue.get("continuation")
        # The full continuation marker, including authorization, predecessor,
        # catalog, lineage, and prefix hashes, is validated after catalog load.
        # This early gate only prevents an unmarked successor from skipping AUDIT.
        if (
            not isinstance(continuation, dict)
            or continuation.get("schema_version") != CONTINUATION_MARKER_SCHEMA
            or continuation.get("operation") != CONTINUATION_OPERATION
            or continuation.get("source_target_mode") != "AUDIT"
            or continuation.get("target_mode") != "REMEDIATE"
        ):
            raise QueueError(
                "successor REMEDIATE Queue requires a continuation marker"
            )
    else:
        raise QueueError("successor Queue must retain its AUDIT target")
    initial_successor = queue.get("revision") == 0
    if (
        initial_successor
        and schema != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
        and queue.get("current_stage") != "STATUS"
    ):
        raise QueueError(
            "successor Queue must initialize at STATUS when its AUDIT target is revision zero"
        )
    if queue.get("run_id") == predecessor_run_id:
        raise QueueError("successor Queue requires a new run ID")
    forbidden = (
        "audit_lineage", "post_audit_lineage", "finding_snapshot_sha256",
        "plan_digest", "target_bindings_digest", "phase_slices_digest",
    )
    if initial_successor and schema != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        if any(queue.get(field) is not None for field in forbidden):
            raise QueueError("successor Queue cannot carry predecessor execution bindings")
        if (
            queue.get("phase_slice_bindings") != []
            or queue.get("phase_slice_bindings_digest") != sha256_bytes(canonical_json([]))
        ):
            raise QueueError("successor Queue cannot carry predecessor phase slices")
        for record in queue["tasks"].values():
            if (
                record.get("approval") is not None
                or record.get("lease") is not None
                or record.get("result") is not None
                or record.get("command_evidence") is not None
                or record.get("attempts") != 0 and record["definition"]["id"] != "QUEUE-INIT"
            ):
                raise QueueError("successor Queue cannot carry predecessor task state")
    events = queue["events"]
    if (
        not events
        or events[0].get("event") != expected_event
        or events[0].get("task_id")
        != (None if schema == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA else "QUEUE-INIT")
        or events[0].get("detail") != expected_detail
    ):
        raise QueueError("successor Queue creation event is invalid")


def supersede_authorization_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the exact valid Queue state required by one supersede decision."""
    if (
        not queue_path.is_absolute()
        or queue_path.resolve() != queue_path
        or queue_path.is_symlink()
        or not queue_path.is_file()
    ):
        raise QueueError("supersede Queue path must be absolute and canonical")
    validate_queue_termination_source(queue, queue_path)
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if digest != queue["catalog_sha256"]:
        raise QueueError("supersede catalog drift")
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "engine_sha256": engine_sha256(),
        **_queue_audit_bindings(queue),
        "preserved_successful_result_hashes": successful_result_hashes(queue),
    }


def validate_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != SUPERSEDE_AUTH_FIELDS:
        raise QueueError("supersede authorization fields mismatch")
    if value.get("schema_version") != SUPERSEDE_AUTH_SCHEMA:
        raise QueueError("supersede authorization schema mismatch")
    if value.get("operation") != SUPERSEDE_OPERATION or value.get("decision") != "approved":
        raise QueueError("supersede authorization decision is invalid")
    _string(value.get("approver"), "supersede approver", pattern=SLUG)
    _string(value.get("rationale"), "supersede rationale")
    summary = _string(value.get("approval_evidence_summary"), "approval evidence summary")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("supersede approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "supersede issued_at")
    if value.get("expires_on_drift") is not True:
        raise QueueError("supersede authorization must expire on drift")
    for field in (
        "external_side_effect", "data_leaves_device", "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise QueueError(f"supersede authorization forbids {field}")
    expected = supersede_authorization_bindings(queue, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"supersede authorization binding mismatch: {field}")
    _validate_successful_result_hashes(
        value["preserved_successful_result_hashes"], queue,
    )
    return value


def catalog_drift_successor_termination_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the sole catalog-drift terminal path: one clean successor only."""
    validate_catalog_drift_successor_source(queue, queue_path)
    current_catalog, current_digest, _ = load_catalog(Path(queue["catalog_path"]))
    if current_digest == queue.get("catalog_sha256"):
        raise QueueError("catalog-drift successor termination requires current catalog hash mismatch")
    link = queue["predecessor"]
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "queue_catalog_sha256": queue["catalog_sha256"],
        "current_catalog_sha256": current_digest,
        "predecessor_queue_path": link["predecessor_queue_path"],
        "predecessor_queue_sha256": link["predecessor_queue_sha256"],
        "predecessor_revision": link["predecessor_revision"],
        "predecessor_termination_marker_sha256": sha256_bytes(
            canonical_json(link["termination_marker"])
        ),
        "receipt_hashes": catalog_drift_receipt_hashes(queue),
    }


def catalog_drift_receipt_hashes(queue: dict[str, Any]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for task_id in sorted(queue["tasks"]):
        record = queue["tasks"][task_id]
        result = record.get("result")
        if result is None:
            continue
        if not isinstance(result, dict):
            raise QueueError("catalog-drift successor termination task result is invalid")
        if result.get("runtime_mutation") is not False and not (
            settled_catalog_drift_manifest_receipt(task_id, record)
            or settled_catalog_drift_current_slice_receipt(queue, task_id, record)
        ):
            raise QueueError(
                "catalog-drift successor termination forbids unsettled runtime mutation"
            )
        rows.append({"task_id": task_id, "result_sha256": sha256_bytes(canonical_json(result))})
    return rows


def settled_catalog_drift_common_result(
    result: Any, task_id: str, *, verification: bool,
) -> bool:
    required = {
        "schema_version", "task_id", "outcome", "redacted_summary",
        "evidence_refs", "sensitive_data_included",
        "raw_session_content_included", "runtime_mutation",
    }
    allowed = required | ({"verification_evidence"} if verification else set())
    return (
        isinstance(result, dict)
        and set(result) == allowed
        and result.get("schema_version") == RESULT_SCHEMA
        and result.get("task_id") == task_id
        and result.get("outcome") == "SUCCEEDED"
        and isinstance(result.get("redacted_summary"), str)
        and bool(result["redacted_summary"])
        and isinstance(result.get("evidence_refs"), list)
        and all(isinstance(item, str) for item in result["evidence_refs"])
        and result.get("sensitive_data_included") is False
        and result.get("raw_session_content_included") is False
        and result.get("runtime_mutation") is True
    )


def settled_catalog_drift_record(record: Any) -> bool:
    return (
        isinstance(record, dict)
        and record.get("status") == "SUCCEEDED"
        and record.get("lease") is None
    )


def settled_catalog_drift_manifest_receipt(
    task_id: str, record: dict[str, Any],
) -> bool:
    definition = record.get("definition") or {}
    return (
        task_id == "REMEDIATE-REFRESH-MANIFESTS"
        and settled_catalog_drift_record(record)
        and definition.get("id") == task_id
        and definition.get("handler") == "generate-runtime-governance-manifests"
        and definition.get("kind") == "command"
        and settled_catalog_drift_common_result(
            record.get("result"), task_id, verification=False,
        )
    )


def settled_catalog_drift_current_slice_receipt(
    queue: dict[str, Any], task_id: str, record: dict[str, Any],
) -> bool:
    definition = record.get("definition") or {}
    binding = definition.get("phase_slice_binding") or {}
    result = record.get("result")
    expected_targets = {
        str((Path(queue["project_root"]) / relative).resolve())
        for relative in CURRENT_PACKAGE_TARGETS
    }
    targets = binding.get("target_realpaths")
    verification = result.get("verification_evidence") if isinstance(result, dict) else None
    expected_labels = {
        "zip-sha256", "zip-sidecar-sha256", "installer-sha256",
        "installer-sidecar-sha256", "prompt-sha256", "prompt-sidecar-sha256",
    }
    parsed: dict[str, str] = {}
    if isinstance(verification, list):
        for item in verification:
            if not isinstance(item, str) or ":" not in item:
                return False
            label, digest = item.split(":", 1)
            if label in parsed or label not in expected_labels or not SHA256.fullmatch(digest):
                return False
            parsed[label] = digest
    return (
        task_id.startswith("REMEDIATE-SLICE-")
        and settled_catalog_drift_record(record)
        and definition.get("id") == task_id
        and definition.get("kind") == "finding-remediation-slice"
        and definition.get("action_class") == "A4"
        and binding.get("phase") == "A4"
        and binding.get("user_action_class") == "A2"
        and binding.get("parent_finding_id") == "G15-CURRENT-PACKAGE-FRESHNESS"
        and isinstance(targets, list)
        and len(targets) == len(expected_targets)
        and len(set(targets)) == len(targets)
        and set(targets) == expected_targets
        and settled_catalog_drift_common_result(result, task_id, verification=True)
        and set(parsed) == expected_labels
    )


def settled_catalog_drift_historical_engine_sha256(queue: dict[str, Any]) -> str:
    engines = {
        record["approval"]["engine_sha256"]
        for record in queue["tasks"].values()
        if isinstance(record.get("approval"), dict)
        and record.get("definition", {}).get("action_class") in {"A3", "A4"}
        and isinstance(record["approval"].get("engine_sha256"), str)
        and SHA256.fullmatch(record["approval"]["engine_sha256"])
    }
    if len(engines) != 1:
        raise QueueError("catalog-drift approvals do not bind one historical engine")
    return next(iter(engines))


def validate_marker_bound_historical_terminal_predecessor(
    queue: dict[str, Any], queue_path: Path,
) -> None:
    """Validate a terminal predecessor without consulting its drifted catalog."""
    marker = queue.get("termination")
    if not isinstance(marker, dict):
        raise QueueError("catalog-drift successor predecessor requires a terminal marker")
    profile = HISTORICAL_PREDECESSOR_PROFILE
    terminal = profile["terminal_predecessor"]
    exact_profile = (
        queue.get("queue_id") == profile["queue_id"]
        and queue.get("catalog_sha256") == profile["catalog_sha256"]
        and queue.get("revision") in {profile["revision"], terminal["revision"]}
    )
    if not exact_profile:
        validate_queue_data(
            queue,
            path=queue_path,
            verify_catalog=False,
            _allow_historical_command_pseudosuccess=True,
        )
        if (
            queue.get("state") != "CANCELLED"
            or queue.get("current_stage") != "CLOSEOUT"
            or queue.get("cancel_requested") is not True
            or marker.get("disposition") != "superseded"
        ):
            raise QueueError(
                "catalog-drift successor predecessor is not a superseded terminal Queue"
            )
        validate_termination_marker(
            queue, None, None, queue_path,
            allow_marker_bound_historical=True,
        )
        return
    historical_engine, historical_argv = historical_predecessor_command_argv(
        queue, queue_path,
    )
    historical_results = {
        row["task_id"]: row["result_sha256"]
        for row in marker.get("preserved_successful_result_hashes", [])
        if isinstance(row, dict)
        and set(row) == {"task_id", "result_sha256"}
    }
    validate_queue_data(
        queue,
        path=queue_path,
        verify_catalog=False,
        _approval_engine_sha256=historical_engine,
        _allow_historical_approval_targets=True,
        _catalog_drift_engine_sha256=historical_engine,
        _allow_historical_command_pseudosuccess=True,
        _historical_command_argv=historical_argv,
        _historical_predecessor_result_hashes=historical_results,
    )
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or marker.get("disposition") != "superseded"
    ):
        raise QueueError("catalog-drift successor predecessor is not a superseded terminal Queue")
    # The predecessor's successful receipts are already hash-bound by its
    # terminal marker.  The narrow settled-mutation gate applies to the active
    # nonterminal successor only; it must not reinterpret an older terminal
    # transaction under the successor's newer receipt policy.
    # The marker is the only historical catalog/engine authority in this
    # branch. Its source prefixes and authorization hash remain fully bound.
    validate_termination_marker(
        queue, None, None, queue_path,
        allow_marker_bound_historical=True,
        historical_command_argv=historical_argv,
        historical_predecessor_result_hashes=historical_results,
    )


def historical_predecessor_profile_matches(queue: dict[str, Any]) -> bool:
    profile = HISTORICAL_PREDECESSOR_PROFILE
    return (
        queue.get("queue_id") == profile["queue_id"]
        and queue.get("revision") == profile["revision"]
        and queue.get("catalog_sha256") == profile["catalog_sha256"]
    )


def historical_predecessor_command_argv(
    queue: dict[str, Any], queue_path: Path,
) -> tuple[str, dict[str, list[str]]]:
    """Rebuild old command argv from exact predecessor-bound immutable bytes."""
    profile = HISTORICAL_PREDECESSOR_PROFILE
    terminal = profile["terminal_predecessor"]
    if historical_predecessor_profile_matches(queue):
        binding = profile
    elif (
        queue.get("queue_id") == profile["queue_id"]
        and queue.get("revision") == terminal["revision"]
        and queue.get("catalog_sha256") == profile["catalog_sha256"]
    ):
        binding = terminal
    else:
        raise QueueError("unsupported historical predecessor profile")
    project = Path(queue.get("project_root", ""))
    if (
        not project.is_absolute() or project.resolve() != project
        or project.is_symlink() or not project.is_dir()
        or queue_path != project / binding["queue_relative_path"]
        or sha256_file(queue_path) != binding["queue_sha256"]
    ):
        raise QueueError("historical predecessor Queue path or hash drift")

    def archive(relative: str, expected: str, label: str) -> Path:
        path = project / relative
        try:
            path.relative_to(project)
        except ValueError as exc:
            raise QueueError(f"historical {label} path escapes project") from exc
        if (
            path.is_symlink() or not path.is_file()
            or path.resolve() != path or sha256_file(path) != expected
        ):
            raise QueueError(f"historical {label} bytes or path drift")
        return path

    catalog_path = archive(
        profile["catalog_archive"], profile["catalog_sha256"], "catalog",
    )
    registry_path = archive(
        profile["registry_archive"], profile["registry_sha256"], "registry",
    )
    engine_path = archive(
        profile["engine_archive"], profile["engine_sha256"], "engine",
    )
    catalog = read_json(catalog_path)
    summary = validate_catalog_data(catalog)
    registry_binding = catalog.get("capability_registry")
    if (
        not isinstance(registry_binding, dict)
        or registry_binding.get("path") != "contracts/internal-capability-registry.json"
        or registry_binding.get("sha256") != "sha256:" + profile["registry_sha256"]
        or sha256_file(registry_path) != profile["registry_sha256"]
    ):
        raise QueueError("historical catalog/registry authority mismatch")
    spec = importlib.util.spec_from_file_location(
        "paishu_historical_predecessor_engine_22a44e0d", engine_path,
    )
    if spec is None or spec.loader is None:
        raise QueueError("historical engine cannot be loaded")
    old_engine = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = old_engine
    spec.loader.exec_module(old_engine)
    if old_engine.engine_sha256() != profile["engine_sha256"]:
        raise QueueError("historical engine identity drift")
    if (
        profile["engine_sha256"] == engine_sha256()
        or profile["catalog_sha256"] == sha256_file(Path(queue["catalog_path"]))
    ):
        raise QueueError("historical/current authority confusion")

    lineage = queue.get("audit_lineage") or {}
    if (
        lineage.get("audit_id") != binding["audit_id"]
        or lineage.get("artifact_set_sha256")
        != binding["audit_artifact_set_sha256"]
        or queue.get("finding_snapshot_sha256")
        != binding["finding_snapshot_sha256"]
        or lineage.get("artifact_hashes") != binding["artifact_hashes"]
    ):
        raise QueueError("historical Audit or Finding lineage drift")
    audit = Path(queue.get("audit_directory", ""))
    if (
        not audit.is_absolute() or audit.is_symlink() or not audit.is_dir()
        or audit.resolve() != audit
    ):
        raise QueueError("historical Audit path substitution")
    for name, expected in binding["artifact_hashes"].items():
        artifact = audit / name
        if artifact.is_symlink() or not artifact.is_file() or sha256_file(artifact) != expected:
            raise QueueError("historical Audit artifact drift")

    argv: dict[str, list[str]] = {}
    for task_id, record in queue["tasks"].items():
        definition = record.get("definition") or {}
        if not definition.get("dynamic"):
            historical = summary["tasks"].get(task_id)
            if historical is None:
                raise QueueError(f"historical catalog lacks fixed task: {task_id}")
            expected = old_engine.effective_task(
                historical, catalog["default_task_policy"],
            )
            if definition != expected:
                raise QueueError(f"historical fixed task definition drift: {task_id}")
        if definition.get("kind") == "command":
            handler = definition.get("handler")
            if handler not in old_engine.HANDLER_BUILDERS:
                raise QueueError(f"unsupported historical handler: {handler}")
            if record.get("status") in {"SUCCEEDED", "MANUAL_CHECK"}:
                argv[task_id] = old_engine.handler_argv(queue, task_id)
    return profile["engine_sha256"], argv


def validate_catalog_drift_successor_source(queue: dict[str, Any], queue_path: Path) -> None:
    """Validate a nonterminal successor without rehabilitating catalog drift."""
    if (
        not queue_path.is_absolute() or queue_path.resolve() != queue_path
        or queue_path.is_symlink() or not queue_path.is_file()
        or stat.S_IMODE(queue_path.stat().st_mode) != 0o600
    ):
        raise QueueError("catalog-drift successor Queue must be canonical mode-0600")
    if historical_predecessor_profile_matches(queue):
        historical_engine, historical_argv = historical_predecessor_command_argv(
            queue, queue_path,
        )
        validate_queue_data(
            queue, path=queue_path, verify_catalog=False,
            _approval_engine_sha256=historical_engine,
            _allow_historical_approval_targets=True,
            _catalog_drift_engine_sha256=historical_engine,
            _historical_command_argv=historical_argv,
        )
    else:
        try:
            validate_queue_data(queue, path=queue_path, verify_catalog=False)
        except QueueError as exc:
            if str(exc) != "REMEDIATE approval engine identity drifted":
                raise
            historical_engine = settled_catalog_drift_historical_engine_sha256(queue)
            validate_queue_data(
                queue, path=queue_path, verify_catalog=False,
                _approval_engine_sha256=historical_engine,
                _allow_historical_approval_targets=True,
                _catalog_drift_engine_sha256=historical_engine,
            )
    if queue.get("predecessor") is None:
        raise QueueError("catalog-drift termination rejects ordinary Queue")
    if queue.get("termination") is not None or queue.get("state") in {"COMPLETE", "CANCELLED"}:
        raise QueueError("catalog-drift successor must be nonterminal and unmarked")
    validate_successor_link(queue)
    link = queue["predecessor"]
    predecessor_path = Path(link["predecessor_queue_path"])
    if (
        not predecessor_path.is_file() or predecessor_path.is_symlink()
        or predecessor_path.resolve() != predecessor_path
    ):
        raise QueueError("catalog-drift successor predecessor Queue is unavailable")
    try:
        predecessor = load_queue(predecessor_path)
    except QueueError:
        raw_predecessor, _ = read_private_json_with_sha(predecessor_path)
        predecessor_catalog_path = Path(
            raw_predecessor.get("catalog_path", "")
        ) if isinstance(raw_predecessor, dict) else Path("")
        historical_catalog_drift = (
            isinstance(raw_predecessor, dict)
            and predecessor_catalog_path.is_file()
            and not predecessor_catalog_path.is_symlink()
            and sha256_file(predecessor_catalog_path)
            != raw_predecessor.get("catalog_sha256")
        )
        if not historical_catalog_drift:
            raise
        # The Queue is allowed to retain the marker-bound historical digest,
        # but the current catalog must still be a valid canonical catalog.
        load_catalog(predecessor_catalog_path)
        validate_marker_bound_historical_terminal_predecessor(
            raw_predecessor, predecessor_path,
        )
        predecessor = raw_predecessor
    if (
        sha256_file(predecessor_path) != link["predecessor_queue_sha256"]
        or predecessor["revision"] != link["predecessor_revision"]
        or canonical_json(predecessor.get("termination"))
        != canonical_json(link["termination_marker"])
    ):
        raise QueueError("catalog-drift successor predecessor linkage drifted")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise QueueError("catalog-drift successor termination requires a lease-free Queue")
    catalog_drift_receipt_hashes(queue)


def validate_catalog_drift_successor_termination_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_FIELDS:
        raise QueueError("catalog-drift successor termination authorization fields mismatch")
    if (
        value.get("schema_version") != CATALOG_DRIFT_SUCCESSOR_TERMINATION_AUTH_SCHEMA
        or value.get("operation") != CATALOG_DRIFT_SUCCESSOR_TERMINATION_OPERATION
        or value.get("decision") != "approved"
    ):
        raise QueueError("catalog-drift successor termination authorization decision is invalid")
    _string(value.get("approver"), "catalog-drift successor termination approver", pattern=SLUG)
    _string(value.get("rationale"), "catalog-drift successor termination rationale")
    summary = _string(value.get("approval_evidence_summary"), "catalog-drift approval evidence summary")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("catalog-drift successor termination approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "catalog-drift successor termination issued_at")
    if value.get("expires_on_drift") is not True:
        raise QueueError("catalog-drift successor termination authorization must expire on drift")
    for field in ("external_side_effect", "data_leaves_device", "sensitive_data_included", "raw_session_content_included"):
        if value.get(field) is not False:
            raise QueueError(f"catalog-drift successor termination forbids {field}")
    expected = catalog_drift_successor_termination_bindings(queue, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"catalog-drift successor termination binding mismatch: {field}")
    return value


def invalid_lease_supersede_authorization_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the only invalid-ledger contract eligible for termination."""
    if (
        not queue_path.is_absolute()
        or queue_path.resolve() != queue_path
        or queue_path.is_symlink()
        or not queue_path.is_file()
        or stat.S_IMODE(queue_path.stat().st_mode) != 0o600
    ):
        raise QueueError("invalid-lease supersede Queue path must be canonical mode-0600")
    invalid = invalid_lease_termination_contract(queue, queue_path)
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "catalog_sha256": queue["catalog_sha256"],
        **invalid,
    }


def invalid_lease_termination_contract(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Validate a single expired RUNNING A3 lease without rehabilitating it."""
    if queue.get("termination") is not None or queue.get("state") in {"COMPLETE", "CANCELLED"}:
        raise QueueError("invalid-lease supersede requires a nonterminal unmarked Queue")
    _string(queue.get("queue_id"), "queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "run_id", pattern=SLUG)
    _int(queue.get("revision"), "revision", 0, 2**63 - 2)
    if not isinstance(queue.get("tasks"), dict) or not queue["tasks"]:
        raise QueueError("invalid-lease supersede requires Queue task evidence")
    candidates = []
    for task_id, record in queue["tasks"].items():
        definition = record.get("definition") if isinstance(record, dict) else None
        lease = record.get("lease") if isinstance(record, dict) else None
        if record.get("status") == "RUNNING":
            if not isinstance(definition, dict) or definition.get("action_class") != "A3":
                raise QueueError("invalid-lease supersede permits only one RUNNING A3 task")
            if not isinstance(lease, dict) or set(lease) - {
                "worker", "token", "claimed_at", "expires_at", "a3_no_overwrite_claim",
            }:
                raise QueueError("invalid-lease supersede A3 lease is malformed")
            if not isinstance(lease.get("token"), str) or not lease["token"]:
                raise QueueError("invalid-lease supersede A3 lease token is invalid")
            parse_time(lease.get("claimed_at"), "invalid-lease claimed_at")
            expiry = parse_time(lease.get("expires_at"), "invalid-lease expires_at")
            if expiry >= dt.datetime.now(dt.timezone.utc):
                raise QueueError("invalid-lease supersede requires an expired lease")
            candidates.append((task_id, lease))
        elif lease is not None:
            raise QueueError("invalid-lease supersede permits no additional leases")
    if len(candidates) != 1:
        raise QueueError("invalid-lease supersede requires exactly one RUNNING A3 lease")
    try:
        validate_queue_data(queue, path=queue_path)
    except QueueError as exc:
        error_code = classify_queue_validation_error(exc)[1]
    else:
        raise QueueError("invalid-lease supersede rejects a normally valid Queue")
    task_id, lease = candidates[0]
    return {
        "invalid_contract": INVALID_LEASE_SUPERSEDE_CONTRACT,
        "invalid_task_id": task_id,
        "invalid_lease_expires_at": lease["expires_at"],
        "invalid_lease_token_sha256": sha256_bytes(lease["token"].encode("utf-8")),
        "source_validation_error_code": error_code,
    }


def validate_invalid_lease_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != INVALID_LEASE_SUPERSEDE_AUTH_FIELDS:
        raise QueueError("invalid-lease supersede authorization fields mismatch")
    if (
        value.get("schema_version") != INVALID_LEASE_SUPERSEDE_AUTH_SCHEMA
        or value.get("operation") != INVALID_LEASE_SUPERSEDE_OPERATION
        or value.get("decision") != "approved"
    ):
        raise QueueError("invalid-lease supersede authorization decision is invalid")
    _string(value.get("approver"), "invalid-lease supersede approver", pattern=SLUG)
    _string(value.get("rationale"), "invalid-lease supersede rationale")
    summary = _string(value.get("approval_evidence_summary"), "invalid-lease approval evidence summary")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("invalid-lease supersede approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "invalid-lease supersede issued_at")
    if value.get("expires_on_drift") is not True:
        raise QueueError("invalid-lease supersede authorization must expire on drift")
    for field in (
        "external_side_effect", "data_leaves_device", "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise QueueError(f"invalid-lease supersede forbids {field}")
    expected = invalid_lease_supersede_authorization_bindings(queue, queue_path)
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(f"invalid-lease supersede authorization binding mismatch: {field}")
    return value


def _double_expired_target_states(targets: list[str]) -> dict[str, str]:
    states: dict[str, str] = {}
    for target in targets:
        target_path = Path(_string(target, "double-expired target", limit=4096))
        if (
            not target_path.is_absolute()
            or os.path.realpath(target_path) != str(target_path)
            or str(target_path) in states
        ):
            raise QueueError("double-expired target path is invalid")
        states[str(target_path)] = sha256_path(target_path)
    return states


def _double_expired_phase_binding(
    record: dict[str, Any], task_id: str, phase: str,
) -> dict[str, Any]:
    definition = record.get("definition") if isinstance(record, dict) else None
    binding = definition.get("phase_slice_binding") if isinstance(definition, dict) else None
    expected_user_action = LEGACY_PHASE_TO_USER_FACING[phase]
    if (
        not isinstance(binding, dict)
        or definition.get("kind") != "finding-remediation-slice"
        or definition.get("stage") != "REMEDIATE"
        or definition.get("action_class") != phase
        or binding.get("phase") != phase
        or binding.get("user_action_class") != expected_user_action
        or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]
        or binding.get("parent_task_id")
        != f"REMEDIATE-FINDING-{binding.get('parent_finding_id')}"
    ):
        raise QueueError(f"double-expired phase-slice binding is invalid: {task_id}")
    _string(binding.get("slice_id"), "double-expired slice_id", pattern=SLUG)
    targets = binding.get("target_realpaths")
    prehashes = binding.get("current_pre_hashes")
    if (
        not isinstance(targets, list)
        or not targets
        or not isinstance(prehashes, dict)
        or set(targets) != set(prehashes)
        or len(targets) != len(set(targets))
    ):
        raise QueueError(f"double-expired target binding is invalid: {task_id}")
    return binding


def double_expired_a3_terminal_supersede_contract(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Freeze the one terminal-only shape with two interrupted A3 slices."""
    if (
        queue.get("schema_version") != QUEUE_SCHEMA
        or queue.get("target_mode") != "REMEDIATE"
        or queue.get("state") != "RUNNING"
        or queue.get("current_stage") != "REMEDIATE"
        or queue.get("termination") is not None
        or queue.get("cancel_requested") is not False
    ):
        raise QueueError("double-expired recovery requires an active REMEDIATE source")
    _string(queue.get("queue_id"), "double-expired queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "double-expired run_id", pattern=SLUG)
    _int(queue.get("revision"), "double-expired revision", 0, 2**63 - 2)
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        raise QueueError("double-expired recovery requires Queue task evidence")
    for field in (
        "catalog_sha256", "plan_digest", "target_bindings_digest",
        "phase_slice_bindings_digest", "phase_slices_digest",
        "finding_snapshot_sha256",
    ):
        _sha_or_none(queue.get(field), f"double-expired {field}")
    bindings = queue.get("phase_slice_bindings")
    if (
        not isinstance(bindings, list)
        or queue.get("phase_slice_bindings_digest")
        != sha256_bytes(canonical_json(bindings))
        or queue.get("phase_slices_digest")
        != queue.get("phase_slice_bindings_digest")
    ):
        raise QueueError("double-expired phase-slice digest drifted")
    catalog, catalog_sha256, _ = load_catalog(Path(queue["catalog_path"]))
    if catalog_sha256 != queue.get("catalog_sha256"):
        raise QueueError("double-expired catalog drifted")
    source_engine = stored_remediation_approval_engine_sha256(queue)
    if source_engine is None:
        raise QueueError("double-expired source approval engine is missing")

    leased = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("lease") is not None
    ]
    running = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("status") == "RUNNING"
    ]
    if len(leased) != 2 or len(running) != 2 or {row[0] for row in leased} != {row[0] for row in running}:
        raise QueueError("double-expired recovery requires exactly two RUNNING leases")

    expired_claims: list[dict[str, Any]] = []
    post_state_groups: list[dict[str, Any]] = []
    for task_id, record in sorted(running):
        binding = _double_expired_phase_binding(record, task_id, "A3")
        lease = record.get("lease")
        if not isinstance(lease, dict) or set(lease) != {
            "worker", "token", "claimed_at", "expires_at",
            "a3_no_overwrite_claim",
        }:
            raise QueueError("double-expired A3 lease shape is invalid")
        _string(lease.get("worker"), "double-expired lease worker", pattern=SLUG)
        token = _string(lease.get("token"), "double-expired lease token")
        parse_time(lease.get("claimed_at"), "double-expired lease claimed_at")
        expiry = parse_time(lease.get("expires_at"), "double-expired lease expires_at")
        if expiry >= dt.datetime.now(dt.timezone.utc):
            raise QueueError("double-expired recovery requires expired A3 leases")
        claim = validate_a3_no_overwrite_active_lease(
            queue, task_id, record, queue_path,
        )
        if claim is None:
            raise QueueError("double-expired A3 lease lacks a no-overwrite claim")
        bundle_sha256, changed_prehashes = a3_changed_bound_targets(
            queue, task_id, record, queue_path,
        )
        if not changed_prehashes:
            raise QueueError("double-expired A3 group has no observed post-state")
        current_post_hashes = {
            target: sha256_path(Path(target))
            for target in sorted(changed_prehashes)
        }
        post_payload = {
            "changed_target_prehashes": changed_prehashes,
            "current_post_hashes": current_post_hashes,
        }
        approval = record.get("approval")
        if not isinstance(approval, dict):
            raise QueueError("double-expired A3 task lacks its approval")
        expired_claims.append({
            "task_id": task_id,
            "slice_id": binding["slice_id"],
            "approval_binding_revision": approval.get("binding_revision"),
            "approval_bundle_sha256": bundle_sha256,
            "lease_claimed_at": lease["claimed_at"],
            "lease_expires_at": lease["expires_at"],
            "lease_token_sha256": sha256_bytes(token.encode("utf-8")),
            "lease_claim_sha256": sha256_bytes(canonical_json(claim)),
            "changed_target_count": len(changed_prehashes),
        })
        post_state_groups.append({
            "task_id": task_id,
            **post_payload,
            "post_state_digest": sha256_bytes(canonical_json(post_payload)),
        })

    ready_a3 = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict)
        and record.get("status") == "READY"
        and (record.get("definition") or {}).get("action_class") == "A3"
    ]
    all_ready = [
        task_id for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("status") == "READY"
    ]
    if len(ready_a3) != 1 or len(all_ready) != 1:
        raise QueueError("double-expired recovery requires one READY A3 task")
    ready_task_id, ready_record = ready_a3[0]
    ready_binding = _double_expired_phase_binding(ready_record, ready_task_id, "A3")
    if ready_record.get("lease") is not None:
        raise QueueError("double-expired READY A3 task must be lease-free")
    ready_approval = ready_record.get("approval")
    if not isinstance(ready_approval, dict):
        raise QueueError("double-expired READY A3 task lacks approval evidence")
    ready_bundle_sha256, ready_prehashes = a3_bound_target_prehashes(
        queue, ready_task_id, ready_record, queue_path,
        require_current_target_state=True,
        allow_claimed_a3_target_parent_directory=True,
    )
    if len(ready_prehashes) != 1 or set(ready_prehashes.values()) != {"missing"}:
        raise QueueError("double-expired READY A3 target is not the frozen missing target")
    ready_current = _double_expired_target_states(sorted(ready_prehashes))
    if ready_current != ready_prehashes:
        raise QueueError("double-expired READY A3 target state drifted")
    bundle_path = Path(_string(
        ready_approval.get("plan_authorization_bundle_path"),
        "double-expired READY approval bundle", limit=4096,
    ))
    bundle_value = read_private_json(bundle_path)
    try:
        queue_binding = bundle_value["plan"]["queue_binding"]
        bundle_targets = bundle_value["plan"]["targets"]
    except (KeyError, TypeError):
        raise QueueError("double-expired READY approval bundle shape drifted") from None
    if not isinstance(bundle_targets, list) or len(bundle_targets) != 1:
        raise QueueError("double-expired READY approval bundle target set drifted")
    target_parent = Path(_string(
        bundle_targets[0].get("target_parent_directory"),
        "double-expired READY target parent", limit=4096,
    ))
    if (
        not target_parent.is_absolute()
        or os.path.realpath(target_parent) != str(target_parent)
        or target_parent.is_symlink()
        or not target_parent.is_dir()
        or stat.S_IMODE(target_parent.stat().st_mode) != 0o755
    ):
        raise QueueError("double-expired READY stale parent is invalid")
    approval_revision = _int(
        ready_approval.get("binding_revision"),
        "double-expired READY approval revision", 0, 2**63 - 2,
    )
    bundle_revision = _int(
        queue_binding.get("queue_revision"),
        "double-expired READY bundle revision", 0, 2**63 - 2,
    )
    bundle_queue_sha256 = _sha_or_none(
        queue_binding.get("queue_sha256"),
        "double-expired READY bundle Queue SHA-256",
    )
    if (
        approval_revision != bundle_revision
        or bundle_revision >= queue["revision"]
        or bundle_queue_sha256 == sha256_file(queue_path)
    ):
        raise QueueError("double-expired READY parent evidence is not stale")
    parent_task_id = "REMEDIATE-PREHASH-CHECK"
    parent = tasks.get(parent_task_id)
    if (
        not isinstance(parent, dict)
        or parent.get("status") != "SUCCEEDED"
        or not isinstance(parent.get("result"), dict)
    ):
        raise QueueError("double-expired READY parent result is invalid")
    post_state_groups_digest = sha256_bytes(canonical_json(post_state_groups))
    ready_stale_parent = {
        "task_id": ready_task_id,
        "slice_id": ready_binding["slice_id"],
        "approval_binding_revision": approval_revision,
        "approval_bundle_sha256": ready_bundle_sha256,
        "approval_queue_revision": bundle_revision,
        "approval_queue_sha256": bundle_queue_sha256,
        "parent_task_id": parent_task_id,
        "parent_status": parent["status"],
        "parent_result_sha256": sha256_bytes(canonical_json(parent["result"])),
        "current_pre_hashes": ready_prehashes,
        "current_state_hashes": ready_current,
        "target_parent_directory": str(target_parent),
        "target_parent_mode": "0755",
        "target_parent_tree_sha256": sha256_path(target_parent),
        "parent_global_prehash_stale": True,
        "post_state_groups_digest": post_state_groups_digest,
    }

    waiting = [
        (task_id, record)
        for task_id, record in tasks.items()
        if isinstance(record, dict) and record.get("status") == "WAITING_APPROVAL"
    ]
    if len(waiting) != 1:
        raise QueueError("double-expired recovery requires one WAITING_APPROVAL task")
    waiting_task_id, waiting_record = waiting[0]
    waiting_binding = _double_expired_phase_binding(
        waiting_record, waiting_task_id, "A4",
    )
    if waiting_record.get("lease") is not None or waiting_record.get("approval") is not None:
        raise QueueError("double-expired A4 boundary carries authority")
    waiting_prehashes = waiting_binding["current_pre_hashes"]
    waiting_current = _double_expired_target_states(
        sorted(waiting_binding["target_realpaths"]),
    )
    if waiting_current != waiting_prehashes:
        raise QueueError("double-expired A4 boundary target drifted")
    waiting_a4_boundary = {
        "task_id": waiting_task_id,
        "slice_id": waiting_binding["slice_id"],
        "status": waiting_record["status"],
        "current_pre_hashes": waiting_prehashes,
        "current_state_hashes": waiting_current,
    }

    result_rows = successful_result_hashes(queue)
    result_digest = sha256_bytes(canonical_json(result_rows))
    counts = {
        state: sum(
            1 for record in tasks.values()
            if isinstance(record, dict) and record.get("status") == state
        )
        for state in TASK_STATES
    }
    if queue.get("counts") != counts or counts["RUNNING"] != 2 or counts["READY"] != 1 or counts["WAITING_APPROVAL"] != 1:
        raise QueueError("double-expired Queue counts drifted")
    try:
        validate_queue_data(
            queue, path=queue_path,
            _approval_engine_sha256=source_engine,
            _allow_historical_approval_targets=True,
        )
    except QueueError as exc:
        source_validation_error_code = classify_queue_validation_error(exc)[1]
    else:
        raise QueueError("double-expired recovery rejects a normally valid Queue")

    return {
        "invalid_contract": DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT,
        "source_validation_error_code": source_validation_error_code,
        "source_approval_engine_sha256": source_engine,
        "recovery_engine_sha256": engine_sha256(),
        "expired_a3_claims": expired_claims,
        "current_post_state_groups": post_state_groups,
        "ready_a3_stale_parent": ready_stale_parent,
        "waiting_a4_boundary": waiting_a4_boundary,
        "successful_result_count": len(result_rows),
        "successful_result_set_digest": result_digest,
    }


def double_expired_a3_terminal_supersede_authorization_bindings(
    queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    """Bind the exact invalid source and all observed terminal-only evidence."""
    if (
        not queue_path.is_absolute()
        or queue_path.resolve() != queue_path
        or queue_path.is_symlink()
        or not queue_path.is_file()
        or stat.S_IMODE(queue_path.stat().st_mode) != 0o600
    ):
        raise QueueError("double-expired Queue path must be canonical mode-0600")
    catalog, catalog_sha256, _ = load_catalog(Path(queue["catalog_path"]))
    evidence = double_expired_a3_terminal_supersede_contract(queue, queue_path)
    return {
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "binding_revision": queue["revision"],
        "queue_pre_sha256": sha256_file(queue_path),
        "catalog_sha256": catalog_sha256,
        "capability_registry_sha256": capability_registry_sha256(catalog),
        **_queue_audit_bindings(queue),
        "phase_slices_digest": queue.get("phase_slices_digest"),
        **evidence,
    }


def validate_double_expired_a3_terminal_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> dict[str, Any]:
    if (
        not isinstance(value, dict)
        or set(value) != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_AUTH_FIELDS
    ):
        raise QueueError("double-expired terminal authorization fields mismatch")
    if (
        value.get("schema_version")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_SCHEMA
        or value.get("operation")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION
        or value.get("decision") != "approved"
    ):
        raise QueueError("double-expired terminal authorization decision is invalid")
    _string(value.get("approver"), "double-expired approver", pattern=SLUG)
    _string(value.get("rationale"), "double-expired rationale")
    summary = _string(
        value.get("approval_evidence_summary"),
        "double-expired approval evidence summary",
    )
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("double-expired approval evidence hash mismatch")
    parse_time(value.get("issued_at"), "double-expired issued_at")
    if (
        value.get("expires_on_drift") is not True
        or value.get("terminal_queue_supersede_authority") is not True
        or value.get("successor_required") is not True
        or value.get("excluded_actions") != DOUBLE_EXPIRED_A3_TERMINAL_EXCLUSIONS
    ):
        raise QueueError("double-expired terminal authority boundary is invalid")
    for field in (
        "external_side_effect", "data_leaves_device", "sensitive_data_included",
        "raw_session_content_included",
    ):
        if value.get(field) is not False:
            raise QueueError(f"double-expired terminal authorization forbids {field}")
    expected = double_expired_a3_terminal_supersede_authorization_bindings(
        queue, queue_path,
    )
    for field, binding in expected.items():
        if value.get(field) != binding:
            raise QueueError(
                f"double-expired terminal authorization binding mismatch: {field}"
            )
    return value


def termination_event_detail(marker: dict[str, Any]) -> str:
    return (
        f"disposition={marker['disposition']}; reason_code={marker['reason_code']}; "
        f"authorization_sha256={marker['authorization_sha256']}; "
        "verification_completed=false; closeout_completed=false"
    )


def task_record(definition: dict[str, Any], status: str = "PENDING") -> dict[str, Any]:
    return {
        "definition": definition, "status": status, "attempts": 0, "lease": None,
        "approval": None, "result": None, "command_evidence": None,
        "dynamic_depends_on": [],
    }


def diagnostic_event_window(queue: dict[str, Any], limit: int = 5) -> list[dict[str, Any]]:
    """Return a bounded event view without free-form detail text."""
    return [
        {
            "seq": event["seq"],
            "timestamp": event["timestamp"],
            "event": event["event"],
            "task_id": event["task_id"],
        }
        for event in queue.get("events", [])[-limit:]
    ]


def refresh_failure_summary(queue: dict[str, Any]) -> None:
    """Persist only stable redacted failure metadata and a five-event window."""
    failed_task: str | None = None
    for event in reversed(queue.get("events", [])):
        task_id = event.get("task_id")
        record = queue.get("tasks", {}).get(task_id) if task_id else None
        if record and record.get("status") in {"FAILED", "BLOCKED"}:
            failed_task = task_id
            break
    if failed_task is None:
        for task_id, record in reversed(list(queue.get("tasks", {}).items())):
            if record.get("status") in {"FAILED", "BLOCKED"}:
                failed_task = task_id
                break
    if failed_task is None:
        queue.pop("failure_summary", None)
        return
    evidence = queue["tasks"][failed_task].get("command_evidence") or {}
    queue["failure_summary"] = {
        "error_class": evidence.get("error_class", "state"),
        "error_code": evidence.get("error_code", "TASK_FAILED"),
        "last_failed_task": failed_task,
        "event_window": diagnostic_event_window(queue),
    }


def append_event(queue: dict[str, Any], event: str, task_id: str | None, detail: str) -> None:
    events = queue.setdefault("events", [])
    events.append({"seq": len(events) + 1, "timestamp": now(), "event": event, "task_id": task_id, "detail": detail[:500]})
    if "failure_summary" in queue or any(
        record.get("status") in {"FAILED", "BLOCKED"}
        for record in queue.get("tasks", {}).values()
    ):
        refresh_failure_summary(queue)


def _target_closeout(target: str) -> str:
    return {"STATUS": "STATUS-CLOSEOUT", "AUDIT": "AUDIT-CLOSEOUT", "REMEDIATE": "REMEDIATE-CLOSEOUT"}[target]


def refresh(queue: dict[str, Any]) -> None:
    tasks = queue["tasks"]
    changed = True
    while changed:
        changed = False
        for task_id, record in tasks.items():
            if record["status"] in TERMINAL | {"RUNNING", "WAITING_APPROVAL"}:
                continue
            dependencies = record["definition"]["depends_on"] + record.get("dynamic_depends_on", [])
            states = [tasks[item]["status"] for item in dependencies]
            target = "PENDING"
            if any(state in DEPENDENCY_FAILURE for state in states):
                target = "BLOCKED"
            elif any(
                (task_id, dependency) in STRICT_SUCCESS_DEPENDENCIES
                and state in TERMINAL
                and state != "SUCCEEDED"
                for dependency, state in zip(dependencies, states)
            ):
                target = "BLOCKED"
            elif all(
                state == "SUCCEEDED"
                if (task_id, dependency) in STRICT_SUCCESS_DEPENDENCIES
                else state in DEPENDENCY_SUCCESS
                for dependency, state in zip(dependencies, states)
            ):
                if record["definition"]["action_class"] in {"A3", "A4"} and record["approval"] is None:
                    target = "WAITING_APPROVAL"
                else:
                    target = "READY"
            if record["status"] != target:
                record["status"] = target
                changed = True
    nonterminal = [(task_id, rec) for task_id, rec in tasks.items() if rec["status"] not in TERMINAL]
    if queue.get("cancel_requested"):
        queue["state"] = "CANCELLED"
    elif not nonterminal:
        queue["state"] = "COMPLETE" if tasks[_target_closeout(queue["target_mode"])]["status"] == "SUCCEEDED" else "PARTIAL"
    elif any(rec["status"] == "READY" or rec["status"] == "RUNNING" for _, rec in nonterminal):
        queue["state"] = "RUNNING"
    elif any(rec["status"] == "WAITING_APPROVAL" for _, rec in nonterminal):
        queue["state"] = "WAITING_APPROVAL"
    elif any(rec["status"] == "BLOCKED" for _, rec in tasks.items()):
        queue["state"] = "BLOCKED"
    else:
        queue["state"] = "PARTIAL"
    active = [rec["definition"]["stage"] for _, rec in nonterminal]
    queue["current_stage"] = min(active, key=STAGES.index) if active else "CLOSEOUT"
    counts = {state: 0 for state in sorted(TASK_STATES)}
    for rec in tasks.values():
        counts[rec["status"]] += 1
    queue["counts"] = counts


def validate_continuation_marker(
    queue: dict[str, Any], catalog: dict[str, Any], summary: dict[str, Any],
    path: Path | None = None, expected_engine_sha256: str | None = None,
) -> None:
    marker = queue.get("continuation")
    if not isinstance(marker, dict) or set(marker) != CONTINUATION_MARKER_FIELDS:
        raise QueueError("continued queue requires an exact continuation marker")
    if marker.get("schema_version") != CONTINUATION_MARKER_SCHEMA:
        raise QueueError("continuation marker schema mismatch")
    if (
        marker.get("operation") != CONTINUATION_OPERATION
        or marker.get("source_target_mode") != "AUDIT"
        or marker.get("target_mode") != "REMEDIATE"
        or queue.get("target_mode") != "REMEDIATE"
    ):
        raise QueueError("continuation marker mode transition is invalid")
    if marker.get("remediation_authority") is not False:
        raise QueueError("continuation marker cannot grant remediation authority")
    if marker.get("queue_id") != queue.get("queue_id") or marker.get("run_id") != queue.get("run_id"):
        raise QueueError("continuation Queue/Run identity binding is invalid")
    queue_path = Path(_string(
        marker.get("queue_path"), "continuation.queue_path", limit=4096,
    ))
    if (
        not queue_path.is_absolute()
        or os.path.realpath(queue_path) != str(queue_path)
        or (path is not None and queue_path != path)
    ):
        raise QueueError("continuation Queue path binding is invalid")
    source_revision = _int(
        marker.get("source_revision"), "continuation.source_revision", 0, 2**63 - 2,
    )
    continuation_revision = _int(
        marker.get("continuation_revision"),
        "continuation.continuation_revision",
        1,
        2**63 - 1,
    )
    if continuation_revision != source_revision + 1 or queue["revision"] < continuation_revision:
        raise QueueError("continuation revision lineage is invalid")
    source_task_count = _int(
        marker.get("source_task_count"), "continuation.source_task_count", 1, 100000,
    )
    source_event_count = _int(
        marker.get("source_event_count"), "continuation.source_event_count", 1, 1000000,
    )
    source_stage_count = _int(
        marker.get("source_stage_count"), "continuation.source_stage_count", 1, 100,
    )
    parse_time(marker.get("source_updated_at"), "continuation.source_updated_at")
    parse_time(marker.get("continued_at"), "continuation.continued_at")
    for field in (
        "queue_prefix_sha256", "task_prefix_sha256", "event_prefix_sha256",
        "stage_prefix_sha256", "catalog_sha256",
        "capability_registry_sha256", "audit_artifact_set_sha256",
        "finding_snapshot_sha256", "engine_sha256", "authorization_sha256",
        "idempotency_key",
    ):
        if not isinstance(marker.get(field), str) or not SHA256.fullmatch(marker[field]):
            raise QueueError(f"continuation marker hash is invalid: {field}")
    _string(marker.get("audit_id"), "continuation.audit_id", pattern=SLUG)
    source_counts = marker.get("source_counts")
    if not isinstance(source_counts, dict) or set(source_counts) != TASK_STATES:
        raise QueueError("continuation source_counts must cover every task state")
    for state, count in source_counts.items():
        _int(count, f"continuation.source_counts.{state}", 0, 1000000)

    audit_ids = catalog_task_ids(catalog, "AUDIT")
    remediate_ids = catalog_task_ids(catalog, "REMEDIATE")
    expected_fixed = set(audit_ids) | set(remediate_ids)
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    if fixed_ids != expected_fixed:
        raise QueueError("continued queue fixed task set does not match AUDIT/REMEDIATE union")
    if source_task_count != len(audit_ids):
        raise QueueError("continuation source task count mismatch")
    source_tasks = {task_id: queue["tasks"][task_id] for task_id in audit_ids}
    if sha256_bytes(canonical_json(source_tasks)) != marker["task_prefix_sha256"]:
        raise QueueError("continued queue source task prefix drifted")
    computed_source_counts = {state: 0 for state in sorted(TASK_STATES)}
    for record in source_tasks.values():
        computed_source_counts[record["status"]] += 1
    if computed_source_counts != source_counts:
        raise QueueError("continued queue source task counts drifted")

    events = queue["events"]
    if len(events) <= source_event_count:
        raise QueueError("continued queue is missing its continuation event")
    event_prefix = events[:source_event_count]
    if sha256_bytes(canonical_json(event_prefix)) != marker["event_prefix_sha256"]:
        raise QueueError("continued queue event prefix drifted")
    continuation_events = [event for event in events if event["event"] == CONTINUATION_EVENT]
    if len(continuation_events) != 1 or continuation_events[0] is not events[source_event_count]:
        raise QueueError("continued queue must contain exactly one event at the bound prefix")
    expected_added = len(set(remediate_ids) - set(audit_ids))
    continuation_event = events[source_event_count]
    if (
        continuation_event["seq"] != source_event_count + 1
        or continuation_event["task_id"] is not None
        or continuation_event["timestamp"] != marker["continued_at"]
        or continuation_event["detail"] != continuation_event_detail(marker, expected_added)
    ):
        raise QueueError("continuation event binding is invalid")

    stages = queue["stage_history"]
    if len(stages) <= source_stage_count:
        raise QueueError("continued queue is missing its REMEDIATE stage entry")
    stage_prefix = stages[:source_stage_count]
    if sha256_bytes(canonical_json(stage_prefix)) != marker["stage_prefix_sha256"]:
        raise QueueError("continued queue stage prefix drifted")
    if [entry["stage"] for entry in stage_prefix] != ["STATUS", "AUDIT", "CLOSEOUT"]:
        raise QueueError("continuation source stage path is not a completed AUDIT")
    promoted_names = [entry["stage"] for entry in stages]
    if (
        promoted_names != list(PROMOTED_STAGE_PATH[:len(promoted_names)])
        or promoted_names[-1] != queue["current_stage"]
        or stages[source_stage_count]["stage"] != "REMEDIATE"
        or stages[source_stage_count]["revision"] != continuation_revision
        or stages[source_stage_count]["entered_at"] != marker["continued_at"]
    ):
        raise QueueError("continued queue stage history is invalid")

    if marker["catalog_sha256"] != queue["catalog_sha256"]:
        raise QueueError("continuation catalog binding drifted")
    if marker["capability_registry_sha256"] != capability_registry_sha256(catalog):
        raise QueueError("continuation capability registry binding drifted")
    expected_engine = expected_engine_sha256 or bound_catalog_engine_sha256(
        queue.get("catalog_sha256", "")
    )
    if marker["engine_sha256"] != expected_engine:
        raise QueueError("continuation engine identity drifted")
    lineage = queue.get("audit_lineage") or {}
    if (
        marker["audit_id"] != lineage.get("audit_id")
        or marker["audit_artifact_set_sha256"] != lineage.get("artifact_set_sha256")
        or marker["finding_snapshot_sha256"] != queue.get("finding_snapshot_sha256")
    ):
        raise QueueError("continuation audit lineage binding drifted")
    post_audit = marker.get("post_audit_directory")
    if (
        not isinstance(post_audit, str)
        or not Path(post_audit).is_absolute()
        or os.path.realpath(post_audit) != post_audit
        or not AUDIT_DIR.fullmatch(Path(post_audit).name)
        or queue.get("post_audit_directory") != post_audit
        or post_audit == queue.get("audit_directory")
    ):
        raise QueueError("continuation post-audit binding is invalid")

    source = json.loads(json.dumps(queue))
    source.pop("continuation", None)
    # Pre-binding scope is created only after the AUDIT source has continued
    # into REMEDIATE. It must not be replayed into the immutable AUDIT prefix.
    source.pop("prebinding_finding_scope", None)
    # ``failure_summary`` is derived from post-continuation REMEDIATE state.
    # It never belonged to the completed AUDIT source ledger represented by
    # ``queue_prefix_sha256`` and must not be replayed into that source.
    source.pop("failure_summary", None)
    source["target_mode"] = "AUDIT"
    source["current_stage"] = "CLOSEOUT"
    source["state"] = "COMPLETE"
    source["revision"] = source_revision
    source["post_audit_directory"] = None
    source["post_audit_lineage"] = None
    source["plan_digest"] = None
    source["target_bindings_digest"] = None
    source["phase_slice_bindings"] = []
    source["phase_slice_bindings_digest"] = sha256_bytes(canonical_json([]))
    source["phase_slices_digest"] = None
    source["cancel_requested"] = False
    source["updated_at"] = marker["source_updated_at"]
    source["tasks"] = source_tasks
    source["events"] = event_prefix
    source["stage_history"] = stage_prefix
    source["counts"] = source_counts
    if sha256_bytes(canonical_json(source)) != marker["queue_prefix_sha256"]:
        raise QueueError("continued queue source ledger prefix drifted")


def _reconstruct_legacy_authorized_source(
    queue: dict[str, Any], catalog: dict[str, Any], *,
    authorized_revision: int, authorized_queue_sha256: str,
    legacy_engine_sha256: str, expected_state: str | None = None,
    expected_event_count: int | None = None,
) -> dict[str, Any]:
    """Deterministically recover the exact source before the legacy cancel.

    The former global-cancel implementation changed every non-terminal task to
    ``CANCELLED``, appended one canonical event, refreshed the derived queue
    fields, and appended one accounting ``CLOSEOUT`` stage.  Recovery is
    accepted only when undoing exactly those operations reproduces the
    authorization-bound canonical Queue hash.
    """
    if queue.get("continuation") is not None or queue.get("termination") is not None:
        raise QueueError("legacy cancel recovery source must be a direct unmarked queue")
    _int(authorized_revision, "legacy authorized source revision", 0, 2**63 - 2)
    if _sha_or_none(
        authorized_queue_sha256, "legacy authorized source Queue SHA-256",
    ) is None:
        raise QueueError("legacy authorized source Queue SHA-256 is required")
    if _sha_or_none(legacy_engine_sha256, "legacy engine SHA-256") is None:
        raise QueueError("legacy engine SHA-256 is required")
    if queue.get("revision") != authorized_revision + 1:
        raise QueueError("legacy cancel authorized revision lineage mismatch")
    if expected_state is not None and expected_state not in QUEUE_STATES:
        raise QueueError("legacy authorized source state is invalid")
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    if fixed_ids != set(catalog_task_ids(catalog, queue["target_mode"])):
        raise QueueError("legacy cancel fixed task set drifted")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or any(
            record.get("status") not in TERMINAL or record.get("lease") is not None
            for record in queue["tasks"].values()
        )
    ):
        raise QueueError("legacy cancel source is not terminal and lease-free")

    events = queue.get("events") or []
    authorized_event_count = (
        len(events) - 1 if expected_event_count is None else expected_event_count
    )
    _int(authorized_event_count, "legacy authorized event count", 1, 1000000)
    if (
        len(events) != authorized_event_count + 1
        or events[-1].get("seq") != authorized_event_count + 1
        or events[-1].get("event") != "QUEUE_CANCELLED"
        or events[-1].get("task_id") is not None
        or events[-1].get("detail") != "explicit cancellation"
    ):
        raise QueueError("legacy cancel event signature mismatch")

    names = [entry["stage"] for entry in queue["stage_history"]]
    if len(names) < 2 or names[-1] != "CLOSEOUT":
        raise QueueError("legacy cancel stage signature is invalid")
    source_prefix = names[:-1]
    direct = DIRECT_STAGE_PATHS[queue["target_mode"]]
    final_stage = queue["stage_history"][-1]
    if (
        source_prefix != list(direct[:len(source_prefix)])
        or final_stage.get("revision") != queue["revision"]
        or final_stage.get("entered_at") != events[-1].get("timestamp")
        or queue.get("updated_at") != events[-1].get("timestamp")
    ):
        raise QueueError("legacy cancel source stage prefix is invalid")

    source = json.loads(json.dumps(queue))
    source["events"].pop()
    source["stage_history"].pop()
    if not source["events"] or not source["stage_history"]:
        raise QueueError("legacy cancel source prefix is empty")
    source["revision"] = authorized_revision
    source["updated_at"] = source["events"][-1]["timestamp"]
    source["cancel_requested"] = False
    restored = 0
    for record in source["tasks"].values():
        if record.get("lease") is not None:
            raise QueueError("legacy cancel source carries a lease")
        if record["status"] == "CANCELLED":
            record["status"] = "PENDING"
            restored += 1
    if restored == 0:
        raise QueueError("legacy cancel did not change any task status")
    refresh(source)
    if expected_state is not None and source.get("state") != expected_state:
        raise QueueError("legacy authorized source state drifted")
    if sha256_bytes(canonical_json(source)) != authorized_queue_sha256:
        raise QueueError("legacy authorized source Queue pre-hash drifted")
    validate_queue_data(
        source,
        verify_catalog=True,
        _approval_engine_sha256=legacy_engine_sha256,
        _allow_legacy_catalog=(
            source.get("catalog_sha256") in LEGACY_COMPLETE_CATALOGS
        ),
    )
    return source


def _validate_legacy_cancel_stage_shape(
    queue: dict[str, Any], catalog: dict[str, Any], marker: dict[str, Any],
) -> None:
    if (
        marker.get("legacy_cancel_recovery") is not True
        or marker.get("source_revision") != queue.get("revision")
    ):
        raise QueueError("legacy cancel source signature mismatch")
    cancel_event_seq = _int(
        marker.get("cancel_event_seq"), "legacy cancel event sequence", 2, 1000000,
    )
    _reconstruct_legacy_authorized_source(
        queue,
        catalog,
        authorized_revision=_int(
            marker.get("legacy_authorized_source_revision"),
            "legacy authorized source revision",
            0,
            2**63 - 2,
        ),
        authorized_queue_sha256=_sha_or_none(
            marker.get("legacy_authorized_source_queue_sha256"),
            "legacy authorized source Queue SHA-256",
        ) or "",
        legacy_engine_sha256=_sha_or_none(
            marker.get("legacy_engine_sha256"), "legacy engine SHA-256",
        ) or "",
        expected_state=marker.get("legacy_authorized_source_state"),
        expected_event_count=marker.get(
            "legacy_authorized_event_count", cancel_event_seq - 1,
        ),
    )


def _validate_double_expired_hash_map(value: Any, label: str) -> dict[str, str]:
    if not isinstance(value, dict) or not value:
        raise QueueError(f"{label} must be a non-empty target hash map")
    result: dict[str, str] = {}
    for target, digest in value.items():
        target_path = Path(_string(target, f"{label} target", limit=4096))
        if (
            not target_path.is_absolute()
            or os.path.realpath(target_path) != str(target_path)
            or target in result
            or (digest != "missing" and not (isinstance(digest, str) and SHA256.fullmatch(digest)))
        ):
            raise QueueError(f"{label} contains an invalid target binding")
        result[target] = digest
    return result


def validate_double_expired_a3_terminal_evidence(
    evidence: Any, queue: dict[str, Any], marker: dict[str, Any],
    cancelled: dict[str, str],
) -> None:
    if (
        not isinstance(evidence, dict)
        or set(evidence) != DOUBLE_EXPIRED_A3_TERMINATION_EVIDENCE_FIELDS
        or evidence.get("invalid_contract")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
    ):
        raise QueueError("double-expired terminal evidence fields mismatch")
    _string(
        evidence.get("source_validation_error_code"),
        "double-expired source validation error", pattern=ERROR_CODE,
    )
    source_engine = _sha_or_none(
        evidence.get("source_approval_engine_sha256"),
        "double-expired source approval engine",
    )
    recovery_engine = _sha_or_none(
        evidence.get("recovery_engine_sha256"),
        "double-expired recovery engine",
    )
    if (
        source_engine != stored_remediation_approval_engine_sha256(queue)
        or recovery_engine != marker.get("engine_sha256")
    ):
        raise QueueError("double-expired terminal engine lineage drifted")

    claims = evidence.get("expired_a3_claims")
    groups = evidence.get("current_post_state_groups")
    if not isinstance(claims, list) or len(claims) != 2:
        raise QueueError("double-expired terminal requires two claim rows")
    if not isinstance(groups, list) or len(groups) != 2:
        raise QueueError("double-expired terminal requires two post-state groups")
    claim_ids: list[str] = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict) or set(claim) != DOUBLE_EXPIRED_A3_CLAIM_FIELDS:
            raise QueueError(f"double-expired claim row {index} is invalid")
        task_id = _string(claim.get("task_id"), "double-expired claim task", pattern=SLUG)
        _string(claim.get("slice_id"), "double-expired claim slice", pattern=SLUG)
        _int(
            claim.get("approval_binding_revision"),
            "double-expired claim approval revision", 0, 2**63 - 2,
        )
        for field in (
            "approval_bundle_sha256", "lease_token_sha256", "lease_claim_sha256",
        ):
            _sha_or_none(claim.get(field), f"double-expired claim {field}")
        parse_time(claim.get("lease_claimed_at"), "double-expired claim start")
        expiry = parse_time(claim.get("lease_expires_at"), "double-expired claim expiry")
        if expiry >= dt.datetime.now(dt.timezone.utc):
            raise QueueError("double-expired terminal claim is not expired")
        _int(
            claim.get("changed_target_count"),
            "double-expired changed target count", 1, 100000,
        )
        record = queue.get("tasks", {}).get(task_id)
        binding = (record or {}).get("definition", {}).get("phase_slice_binding") or {}
        if (
            task_id in claim_ids
            or cancelled.get(task_id) != "RUNNING"
            or not isinstance(record, dict)
            or record.get("status") != "CANCELLED"
            or record.get("lease") is not None
            or record.get("definition", {}).get("action_class") != "A3"
            or binding.get("slice_id") != claim.get("slice_id")
        ):
            raise QueueError("double-expired terminal claim task drifted")
        claim_ids.append(task_id)
    if claim_ids != sorted(claim_ids):
        raise QueueError("double-expired terminal claims are not canonical")

    group_ids: list[str] = []
    for index, group in enumerate(groups):
        if (
            not isinstance(group, dict)
            or set(group) != DOUBLE_EXPIRED_A3_POST_STATE_GROUP_FIELDS
        ):
            raise QueueError(f"double-expired post-state group {index} is invalid")
        task_id = _string(group.get("task_id"), "double-expired post-state task", pattern=SLUG)
        before = _validate_double_expired_hash_map(
            group.get("changed_target_prehashes"),
            "double-expired changed prehashes",
        )
        after = _validate_double_expired_hash_map(
            group.get("current_post_hashes"),
            "double-expired current post-hashes",
        )
        payload = {
            "changed_target_prehashes": before,
            "current_post_hashes": after,
        }
        if (
            task_id in group_ids
            or set(before) != set(after)
            or all(before[target] == after[target] for target in before)
            or group.get("post_state_digest")
            != sha256_bytes(canonical_json(payload))
        ):
            raise QueueError("double-expired post-state group drifted")
        expected_count = next(
            item["changed_target_count"] for item in claims
            if item["task_id"] == task_id
        ) if task_id in claim_ids else None
        if expected_count != len(before):
            raise QueueError("double-expired post-state count drifted")
        group_ids.append(task_id)
    if group_ids != claim_ids:
        raise QueueError("double-expired claim/post-state task set drifted")

    stale = evidence.get("ready_a3_stale_parent")
    if not isinstance(stale, dict) or set(stale) != DOUBLE_EXPIRED_A3_STALE_PARENT_FIELDS:
        raise QueueError("double-expired READY stale-parent evidence is invalid")
    ready_task_id = _string(
        stale.get("task_id"), "double-expired READY task", pattern=SLUG,
    )
    ready_record = queue.get("tasks", {}).get(ready_task_id)
    ready_binding = (ready_record or {}).get("definition", {}).get("phase_slice_binding") or {}
    ready_before = _validate_double_expired_hash_map(
        stale.get("current_pre_hashes"), "double-expired READY prehashes",
    )
    ready_current = _validate_double_expired_hash_map(
        stale.get("current_state_hashes"), "double-expired READY current state",
    )
    target_parent = Path(_string(
        stale.get("target_parent_directory"),
        "double-expired READY target parent", limit=4096,
    ))
    if (
        cancelled.get(ready_task_id) != "READY"
        or not isinstance(ready_record, dict)
        or ready_record.get("status") != "CANCELLED"
        or ready_record.get("lease") is not None
        or ready_record.get("definition", {}).get("action_class") != "A3"
        or ready_binding.get("slice_id") != stale.get("slice_id")
        or ready_before != ready_current
        or set(ready_current.values()) != {"missing"}
        or stale.get("parent_task_id") != "REMEDIATE-PREHASH-CHECK"
        or stale.get("parent_status") != "SUCCEEDED"
        or stale.get("parent_global_prehash_stale") is not True
        or stale.get("post_state_groups_digest")
        != sha256_bytes(canonical_json(groups))
        or stale.get("target_parent_mode") != "0755"
        or not target_parent.is_absolute()
        or os.path.realpath(target_parent) != str(target_parent)
    ):
        raise QueueError("double-expired READY stale-parent binding drifted")
    for field in (
        "approval_bundle_sha256", "approval_queue_sha256",
        "parent_result_sha256", "target_parent_tree_sha256",
    ):
        _sha_or_none(stale.get(field), f"double-expired READY {field}")
    approval_revision = _int(
        stale.get("approval_binding_revision"),
        "double-expired READY approval revision", 0, 2**63 - 2,
    )
    bundle_revision = _int(
        stale.get("approval_queue_revision"),
        "double-expired READY bundle revision", 0, 2**63 - 2,
    )
    ready_approval = ready_record.get("approval")
    parent_record = queue.get("tasks", {}).get("REMEDIATE-PREHASH-CHECK")
    if (
        approval_revision != bundle_revision
        or bundle_revision >= marker.get("source_revision", 0)
        or not isinstance(ready_approval, dict)
        or ready_approval.get("binding_revision") != approval_revision
        or ready_approval.get("plan_authorization_bundle_sha256")
        != stale.get("approval_bundle_sha256")
        or not isinstance(parent_record, dict)
        or parent_record.get("status") != "SUCCEEDED"
        or not isinstance(parent_record.get("result"), dict)
        or stale.get("parent_result_sha256")
        != sha256_bytes(canonical_json(parent_record["result"]))
    ):
        raise QueueError("double-expired READY approval/parent lineage drifted")

    waiting = evidence.get("waiting_a4_boundary")
    if not isinstance(waiting, dict) or set(waiting) != DOUBLE_EXPIRED_A4_BOUNDARY_FIELDS:
        raise QueueError("double-expired A4 boundary evidence is invalid")
    waiting_task_id = _string(
        waiting.get("task_id"), "double-expired A4 task", pattern=SLUG,
    )
    waiting_record = queue.get("tasks", {}).get(waiting_task_id)
    waiting_binding = (waiting_record or {}).get("definition", {}).get("phase_slice_binding") or {}
    waiting_before = _validate_double_expired_hash_map(
        waiting.get("current_pre_hashes"), "double-expired A4 prehashes",
    )
    waiting_current = _validate_double_expired_hash_map(
        waiting.get("current_state_hashes"), "double-expired A4 current state",
    )
    if (
        waiting.get("status") != "WAITING_APPROVAL"
        or cancelled.get(waiting_task_id) != "WAITING_APPROVAL"
        or not isinstance(waiting_record, dict)
        or waiting_record.get("status") != "CANCELLED"
        or waiting_record.get("lease") is not None
        or waiting_record.get("approval") is not None
        or waiting_record.get("definition", {}).get("action_class") != "A4"
        or waiting_binding.get("slice_id") != waiting.get("slice_id")
        or waiting_before != waiting_current
    ):
        raise QueueError("double-expired A4 boundary drifted")

    result_count = _int(
        evidence.get("successful_result_count"),
        "double-expired successful result count", 1, 100000,
    )
    result_digest = _sha_or_none(
        evidence.get("successful_result_set_digest"),
        "double-expired successful result set digest",
    )
    preserved = marker.get("preserved_successful_result_hashes")
    if (
        not isinstance(preserved, list)
        or result_count != len(preserved)
        or result_digest != sha256_bytes(canonical_json(preserved))
        or marker.get("source_counts", {}).get("RUNNING") != 2
        or marker.get("source_counts", {}).get("READY") != 1
        or marker.get("source_counts", {}).get("WAITING_APPROVAL") != 1
    ):
        raise QueueError("double-expired successful-result or source-count binding drifted")


def validate_termination_marker(
    queue: dict[str, Any], catalog: dict[str, Any] | None,
    summary: dict[str, Any] | None, path: Path | None = None,
    *, allow_marker_bound_historical: bool = False,
    allow_historical_engine_identity: bool = False,
    historical_command_argv: dict[str, list[str]] | None = None,
    historical_predecessor_result_hashes: dict[str, str] | None = None,
) -> None:
    marker = queue.get("termination")
    if not has_exact_termination_marker_fields(marker):
        raise QueueError("terminated queue requires an exact queue-termination-v1 marker")
    if marker.get("schema_version") != TERMINATION_SCHEMA or marker.get("operation") != "terminate-queue":
        raise QueueError("termination marker schema or operation mismatch")
    if marker.get("disposition") not in {"cancelled", "superseded"}:
        raise QueueError("termination disposition is invalid")
    _string(marker.get("reason_code"), "termination reason_code", pattern=SLUG)
    if marker.get("queue_id") != queue.get("queue_id") or marker.get("run_id") != queue.get("run_id"):
        raise QueueError("termination Queue/Run binding mismatch")
    queue_path = Path(_string(marker.get("queue_path"), "termination.queue_path", limit=4096))
    if (
        not queue_path.is_absolute()
        or os.path.realpath(queue_path) != str(queue_path)
        or (path is not None and queue_path != path)
    ):
        raise QueueError("termination Queue path binding mismatch")
    source_revision = _int(marker.get("source_revision"), "termination.source_revision", 0, 2**63 - 2)
    termination_revision = _int(marker.get("termination_revision"), "termination.termination_revision", 1, 2**63 - 1)
    if termination_revision != source_revision + 1 or queue.get("revision") != termination_revision:
        raise QueueError("termination revision lineage mismatch")
    parse_time(marker.get("source_updated_at"), "termination.source_updated_at")
    parse_time(marker.get("created_at"), "termination.created_at")
    if marker.get("source_state") not in QUEUE_STATES or marker.get("source_current_stage") not in STAGES:
        raise QueueError("termination source state or stage is invalid")
    _bool(marker.get("source_cancel_requested"), "termination.source_cancel_requested")
    source_task_count = _int(marker.get("source_task_count"), "termination.source_task_count", 1, 100000)
    source_event_count = _int(marker.get("source_event_count"), "termination.source_event_count", 1, 1000000)
    source_stage_count = _int(marker.get("source_stage_count"), "termination.source_stage_count", 1, 100)
    if source_task_count != len(queue["tasks"]):
        raise QueueError("termination source task count mismatch")
    for field in (
        "source_queue_pre_sha256", "source_event_prefix_sha256",
        "source_stage_prefix_sha256", "catalog_sha256",
        "capability_registry_sha256", "engine_sha256", "authorization_sha256",
        "approval_evidence_sha256",
    ):
        _sha_or_none(marker.get(field), f"termination.{field}")
    for field in (
        "audit_artifact_set_sha256", "finding_snapshot_sha256", "plan_digest",
        "target_bindings_digest", "phase_slice_bindings_digest",
        "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
    ):
        _sha_or_none(marker.get(field), f"termination.{field}")
    if marker.get("audit_id") is not None:
        _string(marker.get("audit_id"), "termination.audit_id", pattern=SLUG)
    if marker.get("catalog_sha256") != queue.get("catalog_sha256"):
        raise QueueError("termination catalog binding drifted")
    if allow_marker_bound_historical:
        if catalog is not None or summary is not None:
            raise QueueError("historical termination validation must not use a live catalog")
    else:
        if catalog is None or summary is None:
            raise QueueError("termination validation requires a catalog")
        if marker.get("capability_registry_sha256") != capability_registry_sha256(catalog):
            raise QueueError("termination registry binding drifted")
        expected_engine = bound_catalog_engine_sha256(queue.get("catalog_sha256", ""))
        double_evidence = marker.get("double_expired_a3_terminal_evidence")
        double_engine_bound = (
            marker.get("invalid_termination_contract")
            == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
            and isinstance(double_evidence, dict)
            and double_evidence.get("source_approval_engine_sha256")
            == expected_engine
            and double_evidence.get("recovery_engine_sha256")
            == marker.get("engine_sha256")
        )
        if (
            marker.get("engine_sha256") != expected_engine
            and not has_verified_legacy_invalid_a3_termination(queue)
            and not double_engine_bound
            and not allow_historical_engine_identity
        ):
            raise QueueError("termination engine identity drifted")
    for field, binding in _queue_audit_bindings(queue).items():
        if marker.get(field) != binding:
            raise QueueError(f"termination audit/plan binding drifted: {field}")
    if (
        marker.get("verification_completed") is not False
        or marker.get("closeout_completed") is not False
        or marker.get("successor_required") is not True
    ):
        raise QueueError("termination cannot claim VERIFY/CLOSEOUT success")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or any(record.get("status") not in TERMINAL or record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("terminated queue is not terminal and lease-free")

    source_counts = marker.get("source_counts")
    if not isinstance(source_counts, dict) or set(source_counts) != TASK_STATES:
        raise QueueError("termination source_counts must cover every task state")
    for state, count in source_counts.items():
        _int(count, f"termination.source_counts.{state}", 0, 1000000)
    cancelled = marker.get("cancelled_task_statuses")
    if not isinstance(cancelled, dict):
        raise QueueError("termination cancelled_task_statuses must be an object")
    for task_id, old_status in cancelled.items():
        if task_id not in queue["tasks"] or old_status not in (TASK_STATES - TERMINAL):
            raise QueueError("termination cancelled task binding is invalid")
        if queue["tasks"][task_id]["status"] != "CANCELLED":
            raise QueueError("termination cancelled task no longer has CANCELLED status")

    events = queue["events"]
    if len(events) != source_event_count + 1:
        raise QueueError("terminated queue must append exactly one event")
    event_prefix = events[:source_event_count]
    if sha256_bytes(canonical_json(event_prefix)) != marker["source_event_prefix_sha256"]:
        raise QueueError("termination event prefix drifted")
    event = events[source_event_count]
    expected_event = "QUEUE_CANCELLED" if marker["disposition"] == "cancelled" else SUPERSEDE_EVENT
    if (
        event.get("seq") != source_event_count + 1
        or event.get("event") != expected_event
        or event.get("task_id") is not None
        or event.get("timestamp") != marker["created_at"]
        or event.get("detail") != termination_event_detail(marker)
    ):
        raise QueueError("termination event binding is invalid")
    if sum(item.get("event") == SUPERSEDE_EVENT for item in events) > 1:
        raise QueueError("supersede event replay is forbidden")

    stages = queue["stage_history"]
    if len(stages) < source_stage_count:
        raise QueueError("termination stage prefix is truncated")
    stage_prefix = stages[:source_stage_count]
    if sha256_bytes(canonical_json(stage_prefix)) != marker["source_stage_prefix_sha256"]:
        raise QueueError("termination stage prefix drifted")
    if marker["source_current_stage"] == "CLOSEOUT":
        if len(stages) != source_stage_count:
            raise QueueError("termination appended a duplicate CLOSEOUT stage")
    else:
        if (
            len(stages) != source_stage_count + 1
            or stages[-1] != {
                "stage": "CLOSEOUT",
                "entered_at": marker["created_at"],
                "revision": termination_revision,
            }
        ):
            raise QueueError("termination CLOSEOUT accounting stage is invalid")

    invalid_contract = marker.get("invalid_termination_contract")
    invalid_fields = (
        "invalid_termination_task_id", "invalid_termination_lease_expires_at",
        "invalid_termination_lease_token_sha256",
        "invalid_termination_validation_error_code",
    )
    if invalid_contract is None:
        if (
            any(marker.get(field) is not None for field in invalid_fields)
            or marker.get("double_expired_a3_terminal_evidence") is not None
        ):
            raise QueueError("standard termination carries invalid-ledger evidence")
    elif invalid_contract == INVALID_LEASE_SUPERSEDE_CONTRACT:
        if (
            marker.get("disposition") != "superseded"
            or marker.get("reason_code") != INVALID_LEASE_SUPERSEDE_REASON
            or marker.get("invalid_termination_task_id") not in cancelled
            or cancelled[marker["invalid_termination_task_id"]] != "RUNNING"
            or marker.get("double_expired_a3_terminal_evidence") is not None
        ):
            raise QueueError("invalid-ledger termination contract is invalid")
        parse_time(marker.get("invalid_termination_lease_expires_at"), "invalid termination lease expiry")
        if parse_time(marker["invalid_termination_lease_expires_at"], "invalid termination lease expiry") >= dt.datetime.now(dt.timezone.utc):
            raise QueueError("invalid-ledger termination lease is not expired")
        _sha_or_none(marker.get("invalid_termination_lease_token_sha256"), "invalid termination lease token hash")
        _string(marker.get("invalid_termination_validation_error_code"), "invalid termination validation error", pattern=ERROR_CODE)
    elif invalid_contract == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT:
        if (
            marker.get("disposition") != "superseded"
            or marker.get("reason_code")
            != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_REASON
            or any(marker.get(field) is not None for field in invalid_fields)
            or marker.get("legacy_cancel_recovery") is not False
            or any(marker.get(field) is not None for field in (
                "cancel_revision", "cancel_event_seq",
                "legacy_authorized_source_revision",
                "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
            ))
        ):
            raise QueueError("double-expired terminal marker boundary is invalid")
        validate_double_expired_a3_terminal_evidence(
            marker.get("double_expired_a3_terminal_evidence"),
            queue, marker, cancelled,
        )
    else:
        raise QueueError("invalid-ledger termination contract is unknown")

    source = json.loads(json.dumps(queue))
    source.pop("termination", None)
    source["revision"] = source_revision
    source["updated_at"] = marker["source_updated_at"]
    source["state"] = marker["source_state"]
    source["current_stage"] = marker["source_current_stage"]
    source["counts"] = source_counts
    source["cancel_requested"] = marker["source_cancel_requested"]
    source["events"] = event_prefix
    source["stage_history"] = stage_prefix
    for task_id, old_status in cancelled.items():
        source["tasks"][task_id]["status"] = old_status
    if invalid_contract is None and sha256_bytes(canonical_json(source)) != marker["source_queue_pre_sha256"]:
        raise QueueError("termination source Queue pre-hash drifted")

    legacy = marker.get("legacy_cancel_recovery") is True
    preserved = _validate_successful_result_hashes(
        marker.get("preserved_successful_result_hashes"), source, legacy=legacy,
    )
    if legacy:
        if allow_marker_bound_historical:
            raise QueueError("historical legacy termination requires its bound catalog")
        cancel_revision = _int(marker.get("cancel_revision"), "termination.cancel_revision", 1, 2**63 - 1)
        cancel_event_seq = _int(marker.get("cancel_event_seq"), "termination.cancel_event_seq", 1, 1000000)
        authorized_revision = _int(
            marker.get("legacy_authorized_source_revision"),
            "termination.legacy_authorized_source_revision", 0, 2**63 - 2,
        )
        if (
            marker["disposition"] != "superseded"
            or cancel_revision != source_revision
            or authorized_revision + 1 != cancel_revision
            or cancel_event_seq != source_event_count
            or marker.get("source_cancel_requested") is not True
            or marker.get("legacy_authorized_source_queue_sha256") is None
            or marker.get("legacy_engine_sha256") is None
        ):
            raise QueueError("legacy cancel recovery lineage is invalid")
        validate_queue_data(
            source,
            verify_catalog=True,
            path=queue_path,
            _legacy_cancel_marker=marker,
            # The recovered source was authorized by the retired engine, while
            # the outer termination marker is emitted by this candidate.  Keep
            # those two engine identities distinct during source replay.
            _approval_engine_sha256=marker.get("legacy_engine_sha256"),
        )
    elif invalid_contract is None:
        if any(marker.get(field) is not None for field in (
            "cancel_revision", "cancel_event_seq", "legacy_authorized_source_revision",
            "legacy_authorized_source_queue_sha256", "legacy_engine_sha256",
        )):
            raise QueueError("non-legacy termination carries legacy recovery fields")
        if allow_marker_bound_historical:
            historical_engine = marker.get("engine_sha256")
            validate_queue_data(
                source, path=queue_path, verify_catalog=False,
                _approval_engine_sha256=historical_engine,
                _allow_historical_approval_targets=True,
                _catalog_drift_engine_sha256=historical_engine,
                _allow_historical_command_pseudosuccess=True,
                _historical_command_argv=historical_command_argv,
                _historical_predecessor_result_hashes=(
                    historical_predecessor_result_hashes
                ),
            )
        else:
            validate_queue_termination_source(source, queue_path, verify_catalog=True)
        if preserved != successful_result_hashes(source):
            raise QueueError("termination successful-result preservation drifted")


def validate_fixed_task_and_stage_shape(
    queue: dict[str, Any], catalog: dict[str, Any], summary: dict[str, Any],
    path: Path | None = None, _legacy_cancel_marker: dict[str, Any] | None = None,
    _approval_engine_sha256: str | None = None,
    _allow_historical_terminal_engine: bool = False,
) -> None:
    if _legacy_cancel_marker is not None:
        _validate_legacy_cancel_stage_shape(queue, catalog, _legacy_cancel_marker)
        return
    if queue.get("termination") is not None:
        validate_termination_marker(
            queue, catalog, summary, path,
            allow_historical_engine_identity=_allow_historical_terminal_engine,
        )
        return
    continuation = queue.get("continuation")
    if continuation is not None:
        validate_continuation_marker(
            queue, catalog, summary, path, _approval_engine_sha256,
        )
        return
    link = queue.get("predecessor")
    if (
        isinstance(link, dict)
        and link.get("schema_version") == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
    ):
        fixed_ids = {
            task_id for task_id, record in queue["tasks"].items()
            if not record["definition"].get("dynamic")
        }
        if fixed_ids != set(summary["tasks"]):
            raise QueueError(
                "partial-closeout successor must rebuild all 104 fixed catalog tasks"
            )
        names = [entry["stage"] for entry in queue["stage_history"]]
        successor_path = ["REMEDIATE", "VERIFY", "CLOSEOUT"]
        if (
            names != successor_path[:len(names)]
            or names[-1] != queue.get("current_stage")
        ):
            raise QueueError(
                "partial-closeout successor stage history is not a REMEDIATE/VERIFY/CLOSEOUT prefix"
            )
        if (
            not queue["events"]
            or queue["events"][0].get("event")
            != PARTIAL_CLOSEOUT_SUCCESSOR_EVENT
        ):
            raise QueueError("partial-closeout successor event lineage drifted")
        return
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if not record["definition"].get("dynamic")
    }
    expected = set(catalog_task_ids(catalog, queue["target_mode"]))
    if fixed_ids != expected:
        raise QueueError("queue fixed task set does not match its target mode")
    if any(event["event"] == CONTINUATION_EVENT for event in queue["events"]):
        raise QueueError("unmarked continuation event is forbidden")
    if any(event["event"] in {SUPERSEDE_EVENT, "QUEUE_CANCELLED"} for event in queue["events"]):
        # Historical STATUS cancellations remain valid only when their direct
        # stage path is intact; every newly written global cancellation carries
        # queue-termination-v1.
        names = [entry["stage"] for entry in queue["stage_history"]]
        if not (
            queue.get("target_mode") == "STATUS"
            and queue.get("state") == "CANCELLED"
            and names == ["STATUS", "CLOSEOUT"]
            and queue["events"][-1]["event"] == "QUEUE_CANCELLED"
        ):
            raise QueueError("unmarked termination event is forbidden")
    names = [entry["stage"] for entry in queue["stage_history"]]
    direct = DIRECT_STAGE_PATHS[queue["target_mode"]]
    if names != list(direct[:len(names)]) or names[-1] != queue["current_stage"]:
        raise QueueError("queue stage history is not a direct target-path prefix")


def validate_partial_closeout_successor_scope(
    queue: dict[str, Any], catalog_summary: dict[str, Any],
) -> None:
    link = queue.get("predecessor")
    if not isinstance(link, dict) or link.get("schema_version") != PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA:
        return
    if queue.get("target_mode") != "REMEDIATE" or queue.get("termination") is not None:
        raise QueueError("partial-closeout successor target or terminal state drifted")
    if (
        queue.get("audit_lineage", {}).get("artifact_set_sha256")
        != link.get("predecessor_audit_artifact_set_sha256")
        or queue.get("finding_snapshot_sha256")
        != link.get("predecessor_finding_snapshot_sha256")
    ):
        raise QueueError("partial-closeout successor immutable Audit/Finding lineage drifted")
    plan_record = queue["tasks"].get("REMEDIATE-PLAN") or {}
    plan_result = plan_record.get("result")
    fresh_plan = plan_record.get("status") == "SUCCEEDED"
    expected_plan = (
        sha256_bytes(canonical_json(plan_result))
        if fresh_plan and isinstance(plan_result, dict)
        else link.get("predecessor_plan_digest")
    )
    if queue.get("plan_digest") != expected_plan:
        raise QueueError("partial-closeout successor fresh plan receipt drifted")
    target_record = queue["tasks"].get("REMEDIATE-TARGET-BINDINGS") or {}
    target_result = target_record.get("result")
    fresh_targets = target_record.get("status") == "SUCCEEDED"
    expected_targets = (
        sha256_bytes(canonical_json(target_result.get("finding_bindings")))
        if fresh_targets
        and isinstance(target_result, dict)
        and isinstance(target_result.get("finding_bindings"), list)
        else link.get("predecessor_target_bindings_digest")
    )
    if queue.get("target_bindings_digest") != expected_targets:
        raise QueueError("partial-closeout successor fresh target receipt drifted")
    fixed_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if record["definition"].get("dynamic") is not True
    }
    if fixed_ids != set(catalog_summary["tasks"]):
        raise QueueError("partial-closeout successor fixed task set drifted")
    active = partial_closeout_active_fixed_task_ids(catalog_summary)
    out_of_scope = fixed_ids - active
    for task_id in sorted(fixed_ids):
        record = queue["tasks"][task_id]
        receipt = record.get("not_applicable_receipt")
        if task_id in out_of_scope:
            if (
                record.get("status") != "SKIPPED"
                or receipt != required_task_not_applicable_receipt(task_id)
                or record.get("attempts") != 0
                or record.get("approval") is not None
                or record.get("lease") is not None
                or record.get("result") is not None
                or record.get("command_evidence") is not None
                or record.get("dynamic_depends_on") != []
            ):
                raise QueueError(
                    f"required task not_applicable receipt drifted: {task_id}"
                )
        elif receipt is not None:
            raise QueueError(f"active successor task cannot be not_applicable: {task_id}")
    g08_task_id, g08 = _source_dynamic_finding_record(
        queue, PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
    )
    g15_task_id, g15 = _source_dynamic_finding_record(
        queue, PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
    )
    dynamic_ids = {
        task_id for task_id, record in queue["tasks"].items()
        if record["definition"].get("dynamic") is True
    }
    g08_receipt = g08.get("successor_report_only_receipt")
    if (
        g08.get("status") != "SKIPPED"
        or g08.get("approval") is not None
        or g08.get("lease") is not None
        or g08_receipt != {
            "schema_version": SUCCESSOR_REPORT_ONLY_SCHEMA,
            "finding_id": PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
            "scope_disposition": "report_only_unbound",
            "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "runtime_mutation": False,
        }
    ):
        raise QueueError("G08 successor scope must remain report_only_unbound")
    bindings = queue.get("phase_slice_bindings")
    phase_digest = sha256_bytes(canonical_json(bindings)) if isinstance(bindings, list) else None
    barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"].get("dynamic_depends_on")
    slice_records = [
        (task_id, record)
        for task_id, record in queue["tasks"].items()
        if (record.get("definition", {}).get("phase_slice_binding") or {}).get(
            "parent_finding_id"
        ) == PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID
    ]
    if not fresh_targets:
        if (
            len(slice_records) != 1
            or dynamic_ids != {g08_task_id, g15_task_id, slice_records[0][0]}
            or queue.get("phase_slice_bindings_digest")
            != link.get("predecessor_phase_slice_bindings_digest")
            or queue.get("phase_slices_digest")
            != link.get("predecessor_phase_slice_bindings_digest")
            or g15.get("status") != "SKIPPED"
            or g15.get("approval") is not None
            or g15.get("lease") is not None
            or g15.get("successor_phase_sliced_receipt") != {
                "schema_version": SUCCESSOR_PHASE_SLICED_SCHEMA,
                "finding_id": PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
                "slice_task_id": slice_records[0][0],
                "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
                "runtime_mutation": False,
            }
            or barrier != [slice_records[0][0]]
        ):
            raise QueueError("G15 inherited successor phase-slice scope drifted")
    elif not bindings:
        if (
            slice_records
            or dynamic_ids != {g08_task_id, g15_task_id}
            or queue.get("phase_slice_bindings_digest")
            != sha256_bytes(canonical_json([]))
            or queue.get("phase_slices_digest") is not None
            or g15.get("status") not in {"PENDING", "WAITING_APPROVAL"}
            or g15.get("approval") is not None
            or g15.get("lease") is not None
            or g15.get("successor_phase_sliced_receipt") is not None
            or barrier != [g15_task_id]
        ):
            raise QueueError("G15 fresh target pre-phase state drifted")
    else:
        if (
            len(bindings) != 1
            or len(slice_records) != 1
            or dynamic_ids != {g08_task_id, g15_task_id, slice_records[0][0]}
            or queue.get("phase_slice_bindings_digest") != phase_digest
            or queue.get("phase_slices_digest") != phase_digest
            or g15.get("status") != "SKIPPED"
            or g15.get("approval") is not None
            or g15.get("lease") is not None
            or barrier != [slice_records[0][0]]
        ):
            raise QueueError("G15 fresh phase receipt drifted")
    if queue.get("revision") == 0:
        permitted_fresh_results = {g08_task_id}
        for task_id, record in queue["tasks"].items():
            if task_id in out_of_scope or task_id in {g08_task_id, g15_task_id}:
                continue
            if (
                record.get("attempts") != 0
                or record.get("approval") is not None
                or record.get("lease") is not None
                or record.get("result") is not None
                or record.get("command_evidence") is not None
            ):
                raise QueueError("revision-zero successor inherited task authority or state")
        if g08.get("result") is None or g08_task_id not in permitted_fresh_results:
            raise QueueError("revision-zero successor lacks fresh G08 report-only result")
        if slice_records[0][1].get("status") != "PENDING":
            raise QueueError("revision-zero G15 slice must await fresh plan/approval/prehash")


def validate_queue_data(
    queue: Any, *, path: Path | None = None, verify_catalog: bool = True,
    _legacy_cancel_marker: dict[str, Any] | None = None,
    _approval_engine_sha256: str | None = None,
    _allow_legacy_catalog: bool = False,
    _allow_historical_approval_targets: bool = False,
    _successor_engine_sha256: str | None = None,
    _allow_historical_terminal_engine: bool = False,
    _allow_historical_command_pseudosuccess: bool = False,
    _catalog_drift_engine_sha256: str | None = None,
    _historical_command_argv: dict[str, list[str]] | None = None,
    _historical_predecessor_result_hashes: dict[str, str] | None = None,
) -> dict[str, Any]:
    if not isinstance(queue, dict) or queue.get("schema_version") != QUEUE_SCHEMA:
        raise QueueError("queue schema_version mismatch")
    _string(queue.get("queue_id"), "queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "run_id", pattern=SLUG)
    if queue.get("target_mode") not in TARGETS or queue.get("current_stage") not in STAGES or queue.get("state") not in QUEUE_STATES:
        raise QueueError("queue target, stage, or state is invalid")
    _int(queue.get("revision"), "revision", 0, 2**63 - 1)
    approval_contract_version = queue.get(
        "approval_contract_version", APPROVAL_CONTRACT_LEGACY,
    )
    if approval_contract_version not in {
        APPROVAL_CONTRACT_LEGACY, APPROVAL_CONTRACT_PHASE_SLICES,
        APPROVAL_CONTRACT_CURRENT,
    }:
        raise QueueError("queue approval contract version is invalid")
    transitions = queue.get("engine_transitions", [])
    if not isinstance(transitions, list) or len(transitions) > 2:
        raise QueueError("queue engine transition ledger is invalid")
    for index, marker in enumerate(transitions):
        if not isinstance(marker, dict):
            raise QueueError(f"queue engine transition fields mismatch: {index}")
        if marker.get("schema_version") == ENGINE_RESUME_SCHEMA:
            if index != 0 or set(marker) != ENGINE_RESUME_FIELDS:
                raise QueueError(f"queue engine transition fields mismatch: {index}")
            if (
                marker.get("operation") != "compatible-resume"
                or marker.get("old_engine_sha256")
                not in COMPATIBLE_ENGINE_PREDECESSORS
            ):
                raise QueueError("queue engine transition operation drifted")
            sha_fields = (
                "queue_pre_sha256", "old_engine_sha256", "new_engine_sha256",
                "approval_evidence_sha256", "authorization_sha256",
            )
        elif marker.get("schema_version") == PID_PREHASH_ENGINE_RECOVERY_SCHEMA:
            if index != 1 or len(transitions) != 2 or set(marker) != PID_PREHASH_ENGINE_RECOVERY_FIELDS:
                raise QueueError(f"queue PID-prehash recovery transition fields mismatch: {index}")
            prior = transitions[0]
            if (
                marker.get("operation") != "recover-pid-prehash-engine"
                or marker.get("queue_id") != PID_PREHASH_ENGINE_RECOVERY_QUEUE_ID
                or marker.get("queue_revision")
                != PID_PREHASH_ENGINE_RECOVERY_SOURCE_REVISION
                or marker.get("old_engine_sha256")
                != PID_PREHASH_ENGINE_RECOVERY_PREDECESSOR_SHA256
                or marker.get("old_engine_sha256") != prior.get("new_engine_sha256")
                or marker.get("new_engine_sha256")
                != (_catalog_drift_engine_sha256 or engine_sha256())
                or marker.get("prior_transition_sha256")
                != sha256_bytes(canonical_json(prior))
                or marker.get("target_bindings_digest") != queue.get("target_bindings_digest")
                or marker.get("phase_slice_bindings_digest")
                != queue.get("phase_slice_bindings_digest")
                or marker.get("failed_task_id") != "REMEDIATE-PREHASH-CHECK"
            ):
                raise QueueError("queue PID-prehash recovery transition chain drifted")
            sha_fields = (
                "queue_pre_sha256", "old_engine_sha256", "new_engine_sha256",
                "prior_transition_sha256", "preserved_prefix_sha256",
                "expected_launchd_state_sha256", "current_launchd_state_sha256",
                "postgresql_state_sha256", "approval_evidence_sha256",
                "authorization_sha256",
            )
        else:
            raise QueueError(f"queue engine transition schema mismatch: {index}")
        if (
            marker.get("decision") != "approved"
            or marker.get("queue_id") != queue.get("queue_id")
            or not isinstance(marker.get("queue_path"), str)
            or not Path(marker["queue_path"]).is_absolute()
            or os.path.realpath(marker["queue_path"]) != marker["queue_path"]
            or (path is not None and marker.get("queue_path") != str(path.resolve()))
            or not isinstance(marker.get("queue_revision"), int)
            or isinstance(marker.get("queue_revision"), bool)
            or marker.get("queue_revision") >= queue.get("revision")
            or marker.get("catalog_sha256") != queue.get("catalog_sha256")
            or marker.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
            or marker.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
            or marker.get("plan_digest") != queue.get("plan_digest")
            or marker.get("excluded_actions") != ENGINE_RESUME_EXCLUSIONS
            or marker.get("expires_on_drift") is not True
            or marker.get("sensitive_data_included") is not False
            or marker.get("raw_session_content_included") is not False
        ):
            raise QueueError("queue engine transition lineage or scope drifted")
        for field in sha_fields:
            _sha_or_none(marker.get(field), f"engine transition {field}")
        parse_time(marker.get("issued_at"), "engine transition issued_at")
    if _approval_engine_sha256 is not None:
        _sha_or_none(_approval_engine_sha256, "approval engine override")
    if _successor_engine_sha256 is not None:
        _sha_or_none(_successor_engine_sha256, "successor engine override")
    if _catalog_drift_engine_sha256 is not None:
        _sha_or_none(_catalog_drift_engine_sha256, "catalog-drift engine override")
        if (
            verify_catalog
            or path is None
            or _approval_engine_sha256 != _catalog_drift_engine_sha256
            or not _allow_historical_approval_targets
        ):
            raise QueueError("catalog-drift engine context is invalid")
    if _historical_command_argv is not None and (
        verify_catalog
        or path is None
        or _catalog_drift_engine_sha256 is None
        or not _allow_historical_approval_targets
        or not all(
            isinstance(task_id, str)
            and isinstance(argv, list)
            and all(isinstance(item, str) and item for item in argv)
            for task_id, argv in _historical_command_argv.items()
        )
    ):
        raise QueueError("historical command argv context is invalid")
    if _historical_predecessor_result_hashes is not None and (
        _historical_command_argv is None
        or verify_catalog
        or not all(
            isinstance(task_id, str)
            and isinstance(digest, str)
            and SHA256.fullmatch(digest)
            for task_id, digest in _historical_predecessor_result_hashes.items()
        )
    ):
        raise QueueError("historical predecessor target-receipt context is invalid")
    legacy_profile = LEGACY_COMPLETE_CATALOGS.get(queue.get("catalog_sha256", ""))
    if _allow_legacy_catalog and (
        _approval_engine_sha256 is None
        or legacy_profile is None
        or _approval_engine_sha256 != legacy_profile["engine_sha256"]
    ):
        raise QueueError("legacy catalog replay context is invalid")
    if approval_contract_version == APPROVAL_CONTRACT_LEGACY:
        if "phase_slice_bindings" in queue or "phase_slice_bindings_digest" in queue:
            raise QueueError("legacy queue cannot carry phase-slice-binding-v1 data")
    else:
        bindings = queue.get("phase_slice_bindings")
        if not isinstance(bindings, list) or any(not isinstance(item, dict) for item in bindings):
            raise QueueError("phase_slice_bindings must be an append-only array")
        if queue.get("phase_slice_bindings_digest") != sha256_bytes(canonical_json(bindings)):
            raise QueueError("phase_slice_bindings_digest drifted")
    project = Path(_string(queue.get("project_root"), "project_root", limit=4096))
    catalog_path = Path(_string(queue.get("catalog_path"), "catalog_path", limit=4096))
    if not project.is_absolute() or not catalog_path.is_absolute() or not SHA256.fullmatch(str(queue.get("catalog_sha256", ""))):
        raise QueueError("queue authority paths or catalog hash are invalid")
    if verify_catalog:
        raw_tasks = queue.get("tasks")
        legacy_engines = {
            profile["engine_sha256"] for profile in LEGACY_COMPLETE_CATALOGS.values()
        }
        legacy_engine_context = (
            _approval_engine_sha256 in legacy_engines
            or _allow_legacy_catalog
            or (_legacy_cancel_marker or {}).get("engine_sha256")
            in legacy_engines
            or (_legacy_cancel_marker or {}).get("legacy_engine_sha256")
            in legacy_engines
        )
        frozen_terminal_legacy = (
            (
                queue.get("state") == "COMPLETE"
                and queue.get("cancel_requested") is False
            )
            or (
                queue.get("state") == "CANCELLED"
                and queue.get("cancel_requested") is True
                and isinstance(queue.get("termination"), dict)
            )
        ) and (
            queue.get("current_stage") == "CLOSEOUT"
            and isinstance(raw_tasks, dict)
            and bool(raw_tasks)
            and all(
                isinstance(record, dict)
                and record.get("status") in TERMINAL
                and record.get("lease") is None
                for record in raw_tasks.values()
            )
        )
        allow_complete_legacy = frozen_terminal_legacy or legacy_engine_context
        catalog, digest, summary = load_queue_bound_catalog(
            catalog_path, queue["catalog_sha256"],
            allow_complete_legacy=allow_complete_legacy,
        )
    else:
        catalog = None
        summary = None
    if queue["target_mode"] in {"AUDIT", "REMEDIATE"}:
        audit = Path(_string(queue.get("audit_directory"), "audit_directory", limit=4096))
        if not audit.is_absolute() or not AUDIT_DIR.fullmatch(audit.name):
            raise QueueError("bound audit directory is invalid")
    post_audit_value = queue.get("post_audit_directory")
    if queue["target_mode"] == "REMEDIATE":
        post_audit = Path(_string(post_audit_value, "post_audit_directory", limit=4096))
        if not post_audit.is_absolute() or not AUDIT_DIR.fullmatch(post_audit.name) or post_audit == Path(queue["audit_directory"]):
            raise QueueError("bound post-remediation audit directory is invalid or not distinct")
    elif post_audit_value is not None:
        raise QueueError("post_audit_directory is REMEDIATE-only")
    phase_slices_digest = queue.get("phase_slices_digest")
    if phase_slices_digest is not None and (
        not isinstance(phase_slices_digest, str)
        or not SHA256.fullmatch(phase_slices_digest)
    ):
        raise QueueError("phase_slices_digest is invalid")
    if queue["target_mode"] != "REMEDIATE" and phase_slices_digest is not None:
        raise QueueError("phase_slices_digest is REMEDIATE-only")
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        raise QueueError("queue tasks must be a non-empty object")
    validate_successor_link(
        queue,
        expected_successor_engine_sha256=_successor_engine_sha256,
    )
    if verify_catalog:
        validate_partial_closeout_successor_scope(queue, summary)
    dynamic_ids: set[str] = set()
    graph: dict[str, list[str]] = {}
    for task_id, record in tasks.items():
        _string(task_id, "task id", pattern=SLUG)
        if not isinstance(record, dict) or record.get("status") not in TASK_STATES or not isinstance(record.get("definition"), dict):
            raise QueueError(f"invalid task record: {task_id}")
        definition = record["definition"]
        if definition.get("id") != task_id or definition.get("stage") not in STAGES:
            raise QueueError(f"invalid immutable definition: {task_id}")
        _int(record.get("attempts"), f"{task_id}.attempts", 0, definition.get("max_attempts", 0))
        dynamic_dependencies = _str_list(record.get("dynamic_depends_on", []), f"{task_id}.dynamic_depends_on")
        dependencies = definition.get("depends_on", []) + dynamic_dependencies
        graph[task_id] = dependencies
        for dependency in dependencies:
            if dependency not in tasks:
                raise QueueError(f"queue task {task_id} has missing dependency {dependency}")
        if verify_catalog and not definition.get("dynamic"):
            if task_id not in summary["tasks"]:
                raise QueueError(f"unexpected fixed task: {task_id}")
            expected = effective_task(summary["tasks"][task_id], catalog["default_task_policy"])
            if definition != expected:
                raise QueueError(f"fixed task definition drift: {task_id}")
        elif definition.get("dynamic"):
            dynamic_ids.add(task_id)
            phase_slice = definition.get("phase_slice_binding")
            if phase_slice is not None:
                expected_slice_kind = (
                    "finding-remediation-slice"
                    if approval_contract_version == APPROVAL_CONTRACT_CURRENT
                    else "finding-remediation"
                )
                if (
                    definition.get("finding_binding") is not None
                    or not isinstance(phase_slice, dict)
                    or definition.get("kind") != expected_slice_kind
                    or definition.get("handler") is not None
                    or definition.get("stage") != "REMEDIATE"
                    or definition.get("applies_to") != ["REMEDIATE"]
                    or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]
                ):
                    raise QueueError(f"unsafe dynamic phase slice task: {task_id}")
            else:
                binding = definition.get("finding_binding")
                if not isinstance(binding, dict) or task_id != f"REMEDIATE-FINDING-{binding.get('finding_id')}":
                    raise QueueError(f"invalid dynamic Finding definition: {task_id}")
                if definition.get("kind") != "finding-remediation" or definition.get("handler") is not None or definition.get("stage") != "REMEDIATE" or definition.get("applies_to") != ["REMEDIATE"]:
                    raise QueueError(f"unsafe dynamic Finding task: {task_id}")
                action = binding.get("finding_action")
                expected_action = "A2" if action in {"auto_fix_safe", "manual_only"} else "A3"
                if action not in FINDING_ACTIONS or definition.get("action_class") != expected_action or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]:
                    raise QueueError(f"invalid dynamic Finding lifecycle: {task_id}")
                expected_key = sha256_bytes(canonical_json([queue["queue_id"], binding.get("finding_id"), queue["catalog_sha256"], binding.get("finding_snapshot_sha256")]))
                expected_plan = sha256_bytes(canonical_json(finding_plan_payload(binding)))
                expected_prehash = sha256_bytes(canonical_json(binding_prehash_payload(binding)))
                if binding.get("idempotency_key") != expected_key or binding.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id") or binding.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256") or binding.get("finding_plan_digest") != expected_plan or binding.get("prehash_digest") != expected_prehash:
                    raise QueueError(f"dynamic Finding lineage mismatch: {task_id}")
        evidence = record.get("command_evidence")
        if definition.get("kind") == "command" and record["status"] in {"SUCCEEDED", "MANUAL_CHECK"}:
            if not isinstance(evidence, dict) or evidence.get("exit_code") not in definition.get("accepted_exit_codes", [0]) or evidence.get("handler") != definition.get("handler"):
                raise QueueError(f"terminal command lacks canonical execution evidence: {task_id}")
            expected_argv = (
                _historical_command_argv.get(task_id)
                if _historical_command_argv is not None
                else handler_argv(queue, task_id, path)
            )
            if expected_argv is None:
                raise QueueError(f"unsupported historical successful command: {task_id}")
            if evidence.get("argv") != expected_argv:
                raise QueueError(f"successful command argv drift: {task_id}")
            for field in ("stdout_sha256", "stderr_sha256"):
                if not isinstance(evidence.get(field), str) or not SHA256.fullmatch(evidence[field]):
                    raise QueueError(f"invalid command evidence hash: {task_id}.{field}")
            for field in ("stdout_bytes", "stderr_bytes"):
                _int(evidence.get(field), f"{task_id}.{field}", 0, 2**63 - 1)
            expected_signal = (
                definition.get("command_semantics") == "collector"
                and evidence.get("exit_code") != 0
            )
            if (
                record["status"] == "SUCCEEDED"
                and evidence.get("exit_code") != 0
                and not _allow_historical_command_pseudosuccess
            ):
                raise QueueError(f"successful command has nonzero exit code: {task_id}")
            if record["status"] == "MANUAL_CHECK" and not expected_signal:
                raise QueueError(f"manual-check command lacks an accepted collector finding: {task_id}")
            # New executions always persist this redacted signal.  Historical
            # valid success ledgers may omit a false signal; a non-zero collector
            # receipt must still be MANUAL_CHECK rather than pseudo-success.
            if (
                "finding_signal" in evidence
                and evidence.get("finding_signal") is not expected_signal
            ):
                raise QueueError(f"command finding signal drift: {task_id}")
        if definition.get("kind") == "command" and record["status"] == "FAILED":
            if not isinstance(evidence, dict) or set(evidence) != {
                "handler", "exit_code", "stdout_bytes", "stderr_bytes",
                "stdout_sha256", "stderr_sha256", "error_class", "error_code",
            }:
                raise QueueError(f"failed command evidence is not redacted: {task_id}")
            if evidence.get("handler") != definition.get("handler"):
                raise QueueError(f"failed command handler drift: {task_id}")
            _int(evidence.get("exit_code"), f"{task_id}.exit_code", 0, 255)
            for field in ("stdout_sha256", "stderr_sha256"):
                if not isinstance(evidence.get(field), str) or not SHA256.fullmatch(evidence[field]):
                    raise QueueError(f"invalid failed command evidence hash: {task_id}.{field}")
            for field in ("stdout_bytes", "stderr_bytes"):
                _int(evidence.get(field), f"{task_id}.{field}", 0, 2**63 - 1)
            _string(evidence.get("error_class"), f"{task_id}.error_class", pattern=ERROR_CLASS)
            _string(evidence.get("error_code"), f"{task_id}.error_code", pattern=ERROR_CODE)
        stored_result = record.get("result")
        a3_no_overwrite_post_hash_settled = False
        delegated_prerequisite = None
        if stored_result is not None:
            if not isinstance(stored_result, dict) or stored_result.get("task_id") != task_id or stored_result.get("schema_version") != RESULT_SCHEMA or stored_result.get("outcome") != record["status"]:
                raise QueueError(f"stored task result mismatch: {task_id}")
            _string(stored_result.get("redacted_summary"), f"{task_id}.redacted_summary")
            if stored_result.get("sensitive_data_included") is not False or stored_result.get("raw_session_content_included") is not False:
                raise QueueError(f"stored task result leaks governed content: {task_id}")
            if definition.get("kind") not in {"command", "approval-gate"} and task_id != "REMEDIATE-INGEST-FINDINGS":
                validate_result(stored_result, task_id, record, queue)
            delegated_prerequisite = stored_result.get("delegated_fixed_task_prerequisite")
            if isinstance(delegated_prerequisite, dict):
                a3_no_overwrite_post_hash_settled = delegated_prerequisite.get("finding_closed") is True
            if (
                record["status"] == "SUCCEEDED"
                and approval_requires_persisted_plan_bundle(queue, definition)
                # The approval gate only freezes authority.  The post-hash
                # receipt belongs to the later claimed A3 write task.
                and definition.get("kind") != "approval-gate"
                and not has_verified_legacy_invalid_a3_termination(queue)
                and not isinstance(delegated_prerequisite, dict)
            ):
                if path is None:
                    raise QueueError("A3 post-hash receipt requires a bound Queue path")
                if _historical_predecessor_result_hashes is not None:
                    if _historical_predecessor_result_hashes.get(task_id) != sha256_bytes(
                        canonical_json(stored_result)
                    ):
                        raise QueueError(
                            f"historical predecessor result hash drift: {task_id}"
                        )
                    a3_no_overwrite_post_hash_settled = True
                else:
                    a3_no_overwrite_post_hash_settled = (
                        validate_legacy_a3_no_overwrite_reclaim(
                            queue, task_id, record, stored_result, path,
                            require_active_lease=False,
                        )
                        if "legacy_a3_no_overwrite_reclaim" in stored_result
                        else validate_a3_no_overwrite_post_hash_receipt(
                            queue, task_id, record, stored_result, path,
                            require_active_lease=False,
                        )
                    )
        approval = record.get("approval")
        if approval is not None:
            if not isinstance(approval, dict) or approval.get("schema_version") != APPROVAL_SCHEMA or approval.get("task_id") != task_id or approval.get("sensitive_data_included") is not False or approval.get("raw_session_content_included") is not False:
                raise QueueError(f"stored approval is invalid: {task_id}")
            if (
                approval_contract_version == APPROVAL_CONTRACT_CURRENT
                and queue["target_mode"] == "REMEDIATE"
                and definition.get("action_class") in {"A3", "A4"}
            ):
                legacy_engine = _approval_engine_sha256 or _catalog_drift_engine_sha256
                termination = queue.get("termination")
                if isinstance(termination, dict) and termination.get("legacy_cancel_recovery") is True:
                    marker_engine = termination.get("legacy_engine_sha256")
                    if legacy_engine is not None and legacy_engine != marker_engine:
                        raise QueueError("legacy approval engine override drifted")
                    legacy_engine = marker_engine
                elif isinstance(termination, dict):
                    marker_engine = termination.get("engine_sha256")
                    if (
                        legacy_engine is not None
                        and legacy_engine != marker_engine
                        and not _allow_historical_terminal_engine
                    ):
                        raise QueueError("termination approval engine override drifted")
                    legacy_engine = (
                        stored_remediation_approval_engine_sha256(queue)
                        or marker_engine
                    )
                elif _legacy_cancel_marker is not None:
                    marker_engine = _legacy_cancel_marker.get("legacy_engine_sha256")
                    if legacy_engine is not None and legacy_engine != marker_engine:
                        raise QueueError("legacy approval engine override drifted")
                    legacy_engine = marker_engine
                elif (
                    legacy_engine is None
                    and queue.get("catalog_sha256") in LEGACY_COMPLETE_CATALOGS
                    and queue.get("state") == "COMPLETE"
                ):
                    legacy_engine = LEGACY_COMPLETE_CATALOGS[
                        queue["catalog_sha256"]
                    ]["engine_sha256"]
                elif (
                    legacy_engine is None
                    and isinstance(queue.get("predecessor"), dict)
                    and queue["predecessor"].get("schema_version")
                    == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
                    and approval.get("engine_sha256")
                    in PARTIAL_CLOSEOUT_SUCCESSOR_ENGINE_PREDECESSORS
                ):
                    legacy_engine = approval.get("engine_sha256")
                validate_remediation_approval_engine_binding(
                    approval, queue, expected_engine_sha256=legacy_engine,
                )
            if (
                approval_requires_persisted_plan_bundle(queue, definition)
                # The approval gate freezes authority before A3 writes.  Its
                # source bundle must not keep requiring missing targets after
                # the later claimed A3 slice has created them.
                and definition.get("kind") != "approval-gate"
                and not has_verified_legacy_invalid_a3_termination(queue)
            ):
                bundle_path = approval.get("plan_authorization_bundle_path")
                bundle_sha256 = approval.get("plan_authorization_bundle_sha256")
                if not isinstance(bundle_path, str):
                    raise QueueError("stored approval bundle path is invalid")
                if path is None:
                    raise QueueError("stored approval bundle requires a bound Queue path")
                require_current_target_state = not (
                    _allow_historical_approval_targets
                    or isinstance(queue.get("termination"), dict)
                )
                # A settled no-overwrite A3 receipt proves the formerly absent
                # target now exists.  Historical/terminal validation must
                # accept that exact post-state, including the bound direct
                # parent which the original apply created, while retaining the
                # normal fail-closed path for every unproved target.
                allow_claimed_a3_target_parent_directory = (
                    a3_no_overwrite_post_hash_settled
                    or task_id
                    in double_expired_terminal_historical_a3_task_ids(queue)
                )
                if require_current_target_state:
                    active_claim = None
                    try:
                        active_claim = validate_a3_no_overwrite_active_lease(
                            queue, task_id, record, path,
                        )
                    except QueueError:
                        # A single historical A3 task lost only its claim metadata.
                        # Do not admit it unless the complete hash-bound reclaim can
                        # already be derived from the frozen targets and live lease.
                        if not legacy_a3_no_overwrite_reclaim_pre_mutation_allowed(
                            queue, task_id, record, path,
                        ):
                            raise
                        require_current_target_state = False
                        allow_claimed_a3_target_parent_directory = True
                    if active_claim is not None:
                        require_current_target_state = False
                        allow_claimed_a3_target_parent_directory = True
                    elif a3_no_overwrite_post_hash_settled:
                        require_current_target_state = False
                        allow_claimed_a3_target_parent_directory = True
                validate_persisted_plan_bundle(
                    Path(bundle_path), bundle_sha256, queue, path,
                    require_current_queue_binding=False,
                    require_current_target_state=require_current_target_state,
                    allow_claimed_a3_target_parent_directory=(
                        allow_claimed_a3_target_parent_directory
                    ),
                )
    if queue.get("audit_lineage"):
        validate_current_lineage(queue)
    if queue.get("post_audit_lineage"):
        current_post = _audit_lineage(Path(queue["post_audit_directory"]).resolve())
        if current_post != queue["post_audit_lineage"]:
            raise QueueError("bound post-remediation audit artifacts drifted")
    validate_audit_supplements(queue)
    validate_manual_check_supplements(queue, path)
    prebinding_scope = validate_prebinding_finding_scope(
        queue, engine_digest=_catalog_drift_engine_sha256,
    )
    phase_sliced_parents = validate_phase_slice_state(queue)
    barrier_dynamic = set(tasks.get("REMEDIATE-APPLY-BARRIER", {}).get("dynamic_depends_on", []))
    omitted_scope_tasks = {
        f"REMEDIATE-FINDING-{finding_id}"
        for finding_id in (prebinding_scope or {}).get("omitted_finding_ids", [])
    }
    if dynamic_ids - phase_sliced_parents - omitted_scope_tasks != barrier_dynamic or any(record.get("dynamic_depends_on") for task_id, record in tasks.items() if task_id != "REMEDIATE-APPLY-BARRIER"):
        raise QueueError("dynamic dependencies must exactly bind Finding tasks to the apply barrier")
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"queue dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in graph[task_id]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)
    for task_id in graph:
        visit(task_id)
    events = queue.get("events")
    if not isinstance(events, list) or any(not isinstance(event, dict) or set(event) != {"seq", "timestamp", "event", "task_id", "detail"} or event.get("seq") != index or not isinstance(event.get("event"), str) or not event["event"] or (event.get("task_id") is not None and event["task_id"] not in tasks) or not isinstance(event.get("detail"), str) or len(event["detail"]) > 500 for index, event in enumerate(events, 1)):
        raise QueueError("queue event sequence is invalid")
    for index, event in enumerate(events):
        parse_time(event["timestamp"], f"events[{index}].timestamp")
    failure_summary = queue.get("failure_summary")
    if failure_summary is not None:
        if not isinstance(failure_summary, dict) or set(failure_summary) != {
            "error_class", "error_code", "last_failed_task", "event_window",
        }:
            raise QueueError("failure summary fields mismatch")
        _string(failure_summary.get("error_class"), "failure error_class", pattern=ERROR_CLASS)
        _string(failure_summary.get("error_code"), "failure error_code", pattern=ERROR_CODE)
        last_failed_task = _string(
            failure_summary.get("last_failed_task"), "failure last_failed_task", pattern=SLUG,
        )
        if last_failed_task not in tasks:
            raise QueueError("failure summary task is unknown")
        window = failure_summary.get("event_window")
        if not isinstance(window, list) or len(window) > 5:
            raise QueueError("failure event window must contain at most five events")
        for item in window:
            if not isinstance(item, dict) or set(item) != {
                "seq", "timestamp", "event", "task_id",
            }:
                raise QueueError("failure event window fields mismatch")
            _int(item.get("seq"), "failure event seq", 1, len(events))
            parse_time(item.get("timestamp"), "failure event timestamp")
            _string(item.get("event"), "failure event name", pattern=EVENT_NAME)
            if item.get("task_id") is not None and item["task_id"] not in tasks:
                raise QueueError("failure event task is unknown")
    history = queue.get("stage_history")
    partial_closeout_successor = (
        isinstance(queue.get("predecessor"), dict)
        and queue["predecessor"].get("schema_version")
        == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
    )
    expected_initial_stage = "REMEDIATE" if partial_closeout_successor else "STATUS"
    if (
        not isinstance(history, list)
        or not history
        or history[0].get("stage") != expected_initial_stage
    ):
        raise QueueError("queue stage_history must begin with STATUS")
    previous_revision = -1
    for index, entry in enumerate(history):
        if not isinstance(entry, dict) or set(entry) != {"stage", "entered_at", "revision"} or entry.get("stage") not in STAGES:
            raise QueueError(f"invalid stage_history entry {index}")
        parse_time(entry.get("entered_at"), f"stage_history[{index}].entered_at")
        revision = _int(entry.get("revision"), f"stage_history[{index}].revision", 0, queue["revision"])
        if revision <= previous_revision:
            raise QueueError("stage_history revisions must be strictly ordered")
        if index and entry["stage"] == history[index - 1]["stage"]:
            raise QueueError("stage_history cannot contain adjacent duplicates")
        previous_revision = revision
    if verify_catalog:
        validate_fixed_task_and_stage_shape(
            queue, catalog, summary, path, _legacy_cancel_marker,
            _approval_engine_sha256,
            _allow_historical_terminal_engine,
        )
    if path is not None:
        if not path.is_absolute() or path.is_symlink() or not path.is_file() or stat.S_IMODE(path.stat().st_mode) != 0o600:
            raise QueueError("queue must be an absolute mode-0600 regular non-symlink file")
    clone = json.loads(json.dumps(queue))
    refresh(clone)
    for field in ("state", "current_stage", "counts"):
        if clone[field] != queue.get(field):
            raise QueueError(f"queue derived field is stale: {field}")
    return {"ok": True, "task_count": len(tasks), "revision": queue["revision"], "state": queue["state"]}


def atomic_write(path: Path, value: dict[str, Any], *, create: bool = False) -> None:
    if not path.is_absolute():
        raise QueueError("queue path must be absolute")
    if create and path.exists():
        raise QueueError(f"queue output already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        payload = canonical_json(value)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        if create:
            # Hard-link creation is an atomic O_EXCL-style publish.  Unlike
            # os.replace it cannot overwrite a writer that won the init race.
            try:
                os.link(name, path, follow_symlinks=False)
            except FileExistsError as exc:
                raise QueueError(f"queue output already exists: {path}") from exc
            os.unlink(name)
        else:
            os.replace(name, path)
        os.chmod(path, 0o600)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(name)


@contextlib.contextmanager
def locked(queue_path: Path) -> Iterator[None]:
    lock_path = queue_path.with_name(queue_path.name + ".lock")
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def load_queue(path: Path) -> dict[str, Any]:
    value = read_json(path)
    validate_queue_data(value, path=path)
    return value


def record_stage_progression(
    queue: dict[str, Any], previous_stage: str, stamp: str,
) -> int:
    """Append every accounting stage crossed by one validated mutation.

    Failure propagation can terminalize all remaining tasks at once.  In a
    REMEDIATE queue that may move the derived stage from REMEDIATE directly to
    CLOSEOUT; the immutable history must still account for VERIFY instead of
    publishing a path with a skipped stage.  Each appended stage consumes one
    revision so history revisions remain strictly ordered.
    """
    if queue["current_stage"] == previous_stage:
        return 0
    link = queue.get("predecessor")
    partial_successor = (
        isinstance(link, dict)
        and link.get("schema_version")
        == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
    )
    if partial_successor:
        if (
            queue.get("target_mode") != "REMEDIATE"
            or queue.get("continuation") is not None
            or link.get("predecessor_queue_id") != queue.get("queue_id")
            or link.get("predecessor_run_id") == queue.get("run_id")
            or link.get("predecessor_state") != "PARTIAL"
            or link.get("predecessor_current_stage") != "CLOSEOUT"
            or queue.get("audit_lineage", {}).get("artifact_set_sha256")
            != link.get("predecessor_audit_artifact_set_sha256")
            or queue.get("finding_snapshot_sha256")
            != link.get("predecessor_finding_snapshot_sha256")
            or not queue.get("stage_history")
            or queue["stage_history"][0].get("stage") != "REMEDIATE"
            or queue["stage_history"][0].get("revision") != 0
        ):
            raise QueueError(
                "partial-closeout successor stage progression lineage drifted"
            )
        path = ("REMEDIATE", "VERIFY", "CLOSEOUT")
        if queue.get("current_stage") in {"VERIFY", "CLOSEOUT"} and any(
            record.get("definition", {}).get("stage") == "REMEDIATE"
            and record.get("status") not in TERMINAL
            for record in queue.get("tasks", {}).values()
        ):
            raise QueueError(
                "partial-closeout successor cannot leave incomplete REMEDIATE work"
            )
    else:
        path = (
            PROMOTED_STAGE_PATH
            if queue.get("continuation") is not None
            else DIRECT_STAGE_PATHS[queue["target_mode"]]
        )
    names = [entry["stage"] for entry in queue["stage_history"]]
    if names != list(path[:len(names)]) or not names or names[-1] != previous_stage:
        raise QueueError("queue stage history cannot advance from its current prefix")
    stop = next(
        (
            index
            for index in range(len(names), len(path))
            if path[index] == queue["current_stage"]
        ),
        None,
    )
    if stop is None:
        previous_index = len(names) - 1
        rewind_index = next(
            (
                index
                for index in range(previous_index - 1, -1, -1)
                if path[index] == queue["current_stage"]
            ),
            None,
        )
        if rewind_index is not None:
            del queue["stage_history"][rewind_index + 1:]
            return 0
        raise QueueError("queue stage transition is not on its target path")
    crossed = list(path[len(names):stop + 1])
    for offset, stage in enumerate(crossed, 1):
        queue["stage_history"].append({
            "stage": stage,
            "entered_at": stamp,
            "revision": queue["revision"] + offset,
        })
    return len(crossed)


def mutate(
    path: Path, expected_revision: int, operation: Callable[[dict[str, Any]], Any],
    *, expected_queue_sha256: str | None = None,
    allow_frozen_manual_check_approval_engine: bool = False,
) -> tuple[dict[str, Any], Any]:
    if expected_queue_sha256 is not None:
        _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        validation_kwargs: dict[str, Any] = {}
        if expected_queue_sha256 is None:
            queue = load_queue(path)
        else:
            queue, current_sha = read_private_json_with_sha(path)
            if current_sha != expected_queue_sha256:
                raise QueueError("Queue pre-hash drifted")
            if allow_frozen_manual_check_approval_engine:
                # This is not a general old-engine escape hatch.  The sole
                # caller is the receipt-only terminal MANUAL_CHECK path below;
                # it cannot claim, retry, or revive any A3/A4 task.
                validate_manual_check_source(queue)
                validation_kwargs = {
                    "_approval_engine_sha256": (
                        stored_remediation_approval_engine_sha256(queue)
                        or engine_sha256()
                    ),
                    "_allow_historical_approval_targets": True,
                }
            validate_queue_data(queue, path=path, **validation_kwargs)
        if queue["revision"] != expected_revision:
            raise QueueError(f"stale revision: expected {expected_revision}, current {queue['revision']}")
        previous_stage = queue["current_stage"]
        result = operation(queue)
        refresh(queue)
        stamp = now()
        stage_revisions = record_stage_progression(queue, previous_stage, stamp)
        queue["revision"] += max(1, stage_revisions)
        queue["updated_at"] = stamp
        validate_queue_data(queue, path=path, **validation_kwargs)
        atomic_write(path, queue)
        return queue, result


def mutate_owned_lease(path: Path, task_id: str, token: str, operation: Callable[[dict[str, Any]], Any]) -> tuple[dict[str, Any], Any]:
    """Merge an execute completion after unrelated revisions, bound to its lease."""
    with locked(path):
        queue = load_queue(path)
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "RUNNING" or (record.get("lease") or {}).get("token") != token:
            raise QueueError("command task lease changed during execution")
        previous_stage = queue["current_stage"]
        result = operation(queue)
        refresh(queue)
        stamp = now()
        stage_revisions = record_stage_progression(queue, previous_stage, stamp)
        queue["revision"] += max(1, stage_revisions)
        queue["updated_at"] = stamp
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue, result


def init_queue(catalog_path: Path, project_root: Path, output: Path, run_id: str, target: str, audit_directory: Path | None, post_audit_directory: Path | None = None, *, queue_id: str | None = None, predecessor: dict[str, Any] | None = None, predecessor_event: str | None = None) -> dict[str, Any]:
    catalog_path = catalog_path.resolve()
    project_root = project_root.resolve()
    if not project_root.is_dir() or not output.is_absolute() or output.exists() or output.is_symlink():
        raise QueueError("project root must exist and output must be a new absolute path")
    _string(run_id, "run_id", pattern=SLUG)
    if queue_id is not None:
        _string(queue_id, "queue_id", pattern=SLUG)
    if target not in TARGETS:
        raise QueueError("target_mode is invalid")
    if target in {"AUDIT", "REMEDIATE"}:
        if audit_directory is None or not audit_directory.is_absolute() or not AUDIT_DIR.fullmatch(audit_directory.name):
            raise QueueError("AUDIT/REMEDIATE require a new absolute canonical audit directory")
        if audit_directory.exists():
            raise QueueError("audit directory must be new at queue initialization")
    elif audit_directory is not None:
        raise QueueError("STATUS target cannot bind an audit directory")
    if target == "REMEDIATE":
        if post_audit_directory is None or not post_audit_directory.is_absolute() or not AUDIT_DIR.fullmatch(post_audit_directory.name) or post_audit_directory == audit_directory:
            raise QueueError("REMEDIATE requires a distinct new absolute canonical post-audit directory")
        if post_audit_directory.exists():
            raise QueueError("post-audit directory must be new at queue initialization")
    elif post_audit_directory is not None:
        raise QueueError("post-audit directory is REMEDIATE-only")
    catalog, digest, summary = load_catalog(catalog_path)
    tasks: dict[str, Any] = {}
    for raw in catalog["tasks"]:
        if target in raw["applies_to"]:
            definition = effective_task(raw, catalog["default_task_policy"])
            tasks[definition["id"]] = task_record(definition, "SUCCEEDED" if definition["id"] == "QUEUE-INIT" else "PENDING")
    stamp = now()
    queue = {
        "schema_version": QUEUE_SCHEMA,
        "queue_id": queue_id or f"queue-{secrets.token_hex(12)}",
        "run_id": run_id,
        "target_mode": target,
        "approval_contract_version": APPROVAL_CONTRACT_CURRENT,
        "current_stage": "STATUS",
        "state": "RUNNING",
        "revision": 0,
        "catalog_path": str(catalog_path),
        "catalog_sha256": digest,
        "project_root": str(project_root),
        "audit_directory": str(audit_directory) if audit_directory else None,
        "post_audit_directory": str(post_audit_directory) if post_audit_directory else None,
        "audit_lineage": None,
        "post_audit_lineage": None,
        "finding_snapshot_sha256": None,
        "plan_digest": None,
        "target_bindings_digest": None,
        "phase_slice_bindings": [],
        "phase_slice_bindings_digest": sha256_bytes(canonical_json([])),
        "phase_slices_digest": None,
        "cancel_requested": False,
        "created_at": stamp,
        "updated_at": stamp,
        "tasks": tasks,
        "events": [],
        "stage_history": [{"stage": "STATUS", "entered_at": stamp, "revision": 0}],
        "counts": {},
    }
    if predecessor is None:
        append_event(queue, "QUEUE_CREATED", "QUEUE-INIT", f"target={target}; catalog_tasks={summary['task_count']}")
    else:
        event = predecessor_event or SUCCESSOR_EVENT
        if event == SUCCESSOR_EVENT:
            detail = successor_link_detail(predecessor)
        elif event == COMPLETE_AUDIT_SUCCESSOR_EVENT:
            detail = complete_audit_successor_link_detail(predecessor)
        else:
            raise QueueError("successor event type is invalid")
        queue["predecessor"] = predecessor
        append_event(queue, event, "QUEUE-INIT", detail)
    refresh(queue)
    validate_queue_data(queue)
    atomic_write(output, queue, create=True)
    return queue


def successor_from_terminated(
    predecessor_path: Path,
    catalog_path: Path,
    project_root: Path,
    output: Path,
    run_id: str,
    audit_directory: Path,
) -> dict[str, Any]:
    """Atomically create a fresh STATUS -> AUDIT ledger from a superseded terminal Queue."""
    if (
        not predecessor_path.is_absolute()
        or not predecessor_path.is_file()
        or predecessor_path.is_symlink()
        or predecessor_path.resolve() != predecessor_path
    ):
        raise QueueError("successor requires an absolute existing canonical predecessor Queue")
    if output == predecessor_path:
        raise QueueError("successor output must differ from the predecessor Queue")
    with locked(predecessor_path):
        try:
            predecessor = load_queue(predecessor_path)
        except QueueError:
            predecessor = read_private_json_with_sha(predecessor_path)[0]
            try:
                # A regular load intentionally uses the current engine.  This
                # branch only recovers a terminal predecessor through the
                # bounded historical validator, never an active Queue.
                validate_queue_termination_source(predecessor, predecessor_path)
            except QueueError:
                marker = predecessor.get("termination") if isinstance(predecessor, dict) else None
                if (
                    not isinstance(marker, dict)
                    or marker.get("reason_code") != CATALOG_DRIFT_SUCCESSOR_TERMINATION_REASON
                    or marker.get("disposition") != "superseded"
                    or predecessor.get("state") != "CANCELLED"
                    or predecessor.get("cancel_requested") is not True
                    or any(
                        not isinstance(record, dict)
                        or record.get("status") not in TERMINAL
                        or record.get("lease") is not None
                        for record in predecessor.get("tasks", {}).values()
                    )
                ):
                    raise QueueError("successor requires a strictly validated superseded terminal Queue")
        marker = predecessor.get("termination")
        if (
            predecessor.get("state") != "CANCELLED"
            or predecessor.get("cancel_requested") is not True
            or not isinstance(marker, dict)
            or marker.get("disposition") != "superseded"
            or marker.get("successor_required") is not True
        ):
            raise QueueError("successor requires a strictly validated superseded terminal Queue")
        if run_id == predecessor["run_id"]:
            raise QueueError("successor Queue requires a new run ID")
        predecessor_sha256 = sha256_file(predecessor_path)
        link = {
            "schema_version": SUCCESSOR_LINK_SCHEMA,
            "predecessor_queue_path": str(predecessor_path),
            "predecessor_queue_sha256": predecessor_sha256,
            "predecessor_revision": predecessor["revision"],
            "termination_marker": json.loads(json.dumps(marker)),
        }
        return init_queue(
            catalog_path, project_root, output, run_id, "AUDIT", audit_directory,
            queue_id=predecessor["queue_id"], predecessor=link,
        )


def successor_from_complete_audit(
    predecessor_path: Path,
    catalog_path: Path,
    project_root: Path,
    output: Path,
    run_id: str,
    audit_directory: Path,
) -> dict[str, Any]:
    """Create a new AUDIT lineage without changing a completed audit source.

    This is deliberately separate from ``supersede`` and from terminated-queue
    recovery.  It is valid only for a fully validated AUDIT closeout and retains
    the predecessor file byte-for-byte while binding its current Queue, catalog,
    registry, engine, and complete audit-lineage hashes into the new ledger.
    """
    if (
        not predecessor_path.is_absolute()
        or not predecessor_path.is_file()
        or predecessor_path.is_symlink()
        or predecessor_path.resolve() != predecessor_path
    ):
        raise QueueError("complete-audit successor requires an absolute existing canonical predecessor Queue")
    if output == predecessor_path:
        raise QueueError("complete-audit successor output must differ from the predecessor Queue")
    if (
        not output.is_absolute()
        or output.exists()
        or output.is_symlink()
        or output.parent.is_symlink()
        or not output.parent.is_dir()
        or output.parent.resolve() != output.parent
    ):
        raise QueueError("complete-audit successor output must be an absent canonical path")
    if (
        not audit_directory.is_absolute()
        or audit_directory.exists()
        or audit_directory.is_symlink()
        or audit_directory.parent.is_symlink()
        or not audit_directory.parent.is_dir()
        or audit_directory.parent.resolve() != audit_directory.parent
        or not AUDIT_DIR.fullmatch(audit_directory.name)
    ):
        raise QueueError("complete-audit successor audit directory must be an absent canonical path")
    with locked(predecessor_path):
        predecessor = load_queue(predecessor_path)
        lineage = validate_complete_audit_successor_source(predecessor, predecessor_path)
        if run_id == predecessor["run_id"]:
            raise QueueError("complete-audit successor requires a new run ID")
        catalog, digest, _ = load_catalog(catalog_path.resolve())
        if digest != predecessor["catalog_sha256"]:
            raise QueueError("complete-audit successor catalog hash drift")
        source_sha256 = sha256_file(predecessor_path)
        link = {
            "schema_version": COMPLETE_AUDIT_SUCCESSOR_LINK_SCHEMA,
            "predecessor_queue_path": str(predecessor_path),
            "predecessor_queue_sha256": source_sha256,
            "predecessor_revision": predecessor["revision"],
            "predecessor_queue_id": predecessor["queue_id"],
            "predecessor_run_id": predecessor["run_id"],
            "predecessor_catalog_sha256": digest,
            "predecessor_capability_registry_sha256": capability_registry_sha256(catalog),
            "successor_engine_sha256": engine_sha256(),
            "predecessor_audit_lineage": json.loads(json.dumps(lineage)),
            "predecessor_audit_lineage_sha256": sha256_bytes(canonical_json(lineage)),
            "predecessor_finding_snapshot_sha256": predecessor["finding_snapshot_sha256"],
            "predecessor_state": predecessor["state"],
            "predecessor_current_stage": predecessor["current_stage"],
        }
        return init_queue(
            catalog_path, project_root, output, run_id, "AUDIT", audit_directory,
            queue_id=predecessor["queue_id"], predecessor=link,
            predecessor_event=COMPLETE_AUDIT_SUCCESSOR_EVENT,
        )


def create_remediation_successor_from_partial_closeout(
    predecessor_path: Path,
    catalog_path: Path,
    project_root: Path,
    output: Path,
    run_id: str,
    post_audit_directory: Path,
) -> dict[str, Any]:
    """Create a fresh rev0 G15-only remediation successor without source mutation."""
    predecessor_path = predecessor_path.resolve()
    catalog_path = catalog_path.resolve()
    project_root = project_root.resolve()
    if (
        not predecessor_path.is_file()
        or predecessor_path.is_symlink()
        or not output.is_absolute()
        or output.exists()
        or output.is_symlink()
        or output.parent.is_symlink()
        or not output.parent.is_dir()
        or output.parent.resolve() != output.parent
        or output == predecessor_path
    ):
        raise QueueError("partial-closeout successor output must be an absent canonical path")
    if (
        not project_root.is_dir()
        or project_root.is_symlink()
        or not post_audit_directory.is_absolute()
        or post_audit_directory.exists()
        or post_audit_directory.is_symlink()
        or post_audit_directory.parent.is_symlink()
        or not post_audit_directory.parent.is_dir()
        or post_audit_directory.parent.resolve() != post_audit_directory.parent
        or not AUDIT_DIR.fullmatch(post_audit_directory.name)
    ):
        raise QueueError("partial-closeout successor requires a new canonical post-audit path")
    _string(run_id, "run_id", pattern=SLUG)
    with locked(predecessor_path):
        source, source_sha256 = read_private_json_with_sha(predecessor_path)
        g08_definition, g15_definition, slice_definition = (
            validate_partial_closeout_successor_source(source, predecessor_path)
        )
        if run_id == source["run_id"]:
            raise QueueError("partial-closeout successor requires a unique new run ID")
        catalog, digest, summary = load_catalog(catalog_path)
        if (
            digest != source["catalog_sha256"]
            or capability_registry_sha256(catalog)
            != capability_registry_sha256(load_catalog(Path(source["catalog_path"]))[0])
        ):
            raise QueueError("partial-closeout successor Catalog or Registry drifted")
        active = partial_closeout_active_fixed_task_ids(summary)
        tasks: dict[str, Any] = {}
        for raw in catalog["tasks"]:
            definition = effective_task(raw, catalog["default_task_policy"])
            record = task_record(definition)
            if definition["id"] not in active:
                record["status"] = "SKIPPED"
                record["not_applicable_receipt"] = (
                    required_task_not_applicable_receipt(definition["id"])
                )
            tasks[definition["id"]] = record

        g08_task_id = g08_definition["id"]
        g08_record = task_record(json.loads(json.dumps(g08_definition)), "SKIPPED")
        g08_record["result"] = {
            "schema_version": RESULT_SCHEMA,
            "task_id": g08_task_id,
            "outcome": "SKIPPED",
            "redacted_summary": (
                "Fresh successor retains G08 as report_only_unbound; no target or authority is inherited."
            ),
            "evidence_refs": ["report_only_unbound"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        g08_record["successor_report_only_receipt"] = {
            "schema_version": SUCCESSOR_REPORT_ONLY_SCHEMA,
            "finding_id": PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
            "scope_disposition": "report_only_unbound",
            "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "runtime_mutation": False,
        }
        tasks[g08_task_id] = g08_record

        g15_task_id = g15_definition["id"]
        slice_task_id = slice_definition["id"]
        g15_record = task_record(json.loads(json.dumps(g15_definition)), "SKIPPED")
        g15_record["successor_phase_sliced_receipt"] = {
            "schema_version": SUCCESSOR_PHASE_SLICED_SCHEMA,
            "finding_id": PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
            "slice_task_id": slice_task_id,
            "successor_schema": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "runtime_mutation": False,
        }
        tasks[g15_task_id] = g15_record
        tasks[slice_task_id] = task_record(
            json.loads(json.dumps(slice_definition)), "PENDING",
        )
        tasks["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"] = [slice_task_id]

        stamp = now()
        link = {
            "schema_version": PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
            "predecessor_queue_path": str(predecessor_path),
            "predecessor_queue_sha256": source_sha256,
            "predecessor_revision": source["revision"],
            "predecessor_queue_id": source["queue_id"],
            "predecessor_run_id": source["run_id"],
            "predecessor_catalog_sha256": source["catalog_sha256"],
            "predecessor_capability_registry_sha256": capability_registry_sha256(catalog),
            "successor_engine_sha256": engine_sha256(),
            "predecessor_audit_artifact_set_sha256": source["audit_lineage"]["artifact_set_sha256"],
            "predecessor_finding_snapshot_sha256": source["finding_snapshot_sha256"],
            "predecessor_plan_digest": source["plan_digest"],
            "predecessor_target_bindings_digest": source["target_bindings_digest"],
            "predecessor_phase_slice_bindings_digest": source["phase_slice_bindings_digest"],
            "predecessor_state": source["state"],
            "predecessor_current_stage": source["current_stage"],
            "active_finding_ids": [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID],
            "report_only_finding_ids": [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID],
            "scope_algorithm": "catalog-descendants-from-REMEDIATE-PLAN-v1",
        }
        queue = {
            "schema_version": QUEUE_SCHEMA,
            "queue_id": source["queue_id"],
            "run_id": run_id,
            "target_mode": "REMEDIATE",
            "approval_contract_version": APPROVAL_CONTRACT_CURRENT,
            "current_stage": "REMEDIATE",
            "state": "RUNNING",
            "revision": 0,
            "catalog_path": str(catalog_path),
            "catalog_sha256": digest,
            "project_root": str(project_root),
            "audit_directory": source["audit_directory"],
            "post_audit_directory": str(post_audit_directory),
            "audit_lineage": json.loads(json.dumps(source["audit_lineage"])),
            "post_audit_lineage": None,
            "finding_snapshot_sha256": source["finding_snapshot_sha256"],
            "plan_digest": source["plan_digest"],
            "target_bindings_digest": source["target_bindings_digest"],
            "phase_slice_bindings": json.loads(json.dumps(source["phase_slice_bindings"])),
            "phase_slice_bindings_digest": source["phase_slice_bindings_digest"],
            "phase_slices_digest": source["phase_slice_bindings_digest"],
            "predecessor": link,
            "cancel_requested": False,
            "created_at": stamp,
            "updated_at": stamp,
            "tasks": tasks,
            "events": [],
            "stage_history": [{"stage": "REMEDIATE", "entered_at": stamp, "revision": 0}],
            "counts": {},
        }
        queue["prebinding_finding_scope"] = {
            "schema_version": PREBINDING_SCOPE_SCHEMA,
            "operation": PREBINDING_SCOPE_OPERATION,
            "decision": "scope_selected",
            "owner_role": "rule-governor",
            "selected_finding_ids": [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID],
            "omitted_finding_ids": [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID],
            "scope_digest": prebinding_scope_digest(
                queue,
                [PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID],
                [PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID],
            ),
            "packet_sha256": sha256_bytes(canonical_json([
                PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA,
                source_sha256,
                run_id,
                PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID,
                PARTIAL_CLOSEOUT_REPORT_ONLY_FINDING_ID,
            ])),
            "bound_at": stamp,
            "approval_authority": False,
            "mutation_authority": False,
        }
        append_event(
            queue,
            PARTIAL_CLOSEOUT_SUCCESSOR_EVENT,
            None,
            partial_closeout_successor_link_detail(link),
        )
        refresh(queue)
        validate_queue_data(queue)
        atomic_write(output, queue, create=True)
        return queue


def continue_to_remediate(
    path: Path,
    post_audit_directory: Path,
    authorization_path: Path,
    expected_revision: int,
) -> dict[str, Any]:
    """Promote one completed AUDIT ledger without granting remediation authority."""
    if (
        not path.is_absolute()
        or not path.is_file()
        or path.is_symlink()
        or path.resolve() != path
    ):
        raise QueueError("continuation requires an absolute existing canonical Queue path")
    with locked(path):
        queue = load_queue(path)
        if queue["revision"] != expected_revision:
            raise QueueError(
                f"stale revision: expected {expected_revision}, current {queue['revision']}"
            )
        if (
            queue["target_mode"] != "AUDIT"
            or queue["state"] != "COMPLETE"
            or queue["current_stage"] != "CLOSEOUT"
            or queue.get("cancel_requested") is not False
        ):
            raise QueueError("only a non-cancelled COMPLETE AUDIT/CLOSEOUT queue may continue")
        post_audit = validate_new_post_audit_directory(
            post_audit_directory,
            queue_path=path,
            audit_directory=Path(queue["audit_directory"]),
        )
        if queue.get("continuation") is not None:
            raise QueueError("queue was already continued")
        if queue.get("post_audit_directory") is not None or queue.get("post_audit_lineage") is not None:
            raise QueueError("AUDIT source already carries a post-audit binding")
        if (
            queue.get("plan_digest") is not None
            or queue.get("target_bindings_digest") is not None
            or queue.get("phase_slices_digest") is not None
        ):
            raise QueueError("AUDIT source cannot carry a remediation plan or target bindings")
        if any(record.get("approval") is not None for record in queue["tasks"].values()):
            raise QueueError("AUDIT source cannot carry an old task approval")
        if (
            queue["tasks"].get("AUDIT-VALIDATE-ARTIFACTS", {}).get("status") != "SUCCEEDED"
            or queue["tasks"].get("AUDIT-CLOSEOUT", {}).get("status") != "SUCCEEDED"
        ):
            raise QueueError("continuation requires successful audit validation and closeout")
        if any(record["status"] not in TERMINAL for record in queue["tasks"].values()):
            raise QueueError("continuation source contains a nonterminal task")
        if any(record.get("lease") is not None for record in queue["tasks"].values()):
            raise QueueError("continuation source contains an active lease")
        if any(record["definition"].get("dynamic") for record in queue["tasks"].values()):
            raise QueueError("continuation source cannot contain dynamic tasks")
        validate_current_lineage(queue)

        catalog, digest, summary = load_catalog(Path(queue["catalog_path"]))
        if digest != queue["catalog_sha256"]:
            raise QueueError("catalog hash drift")
        source_ids = catalog_task_ids(catalog, "AUDIT")
        target_ids = catalog_task_ids(catalog, "REMEDIATE")
        if set(queue["tasks"]) != set(source_ids):
            raise QueueError("AUDIT source task set drifted")
        for task_id in source_ids:
            expected = effective_task(summary["tasks"][task_id], catalog["default_task_policy"])
            if queue["tasks"][task_id]["definition"] != expected:
                raise QueueError(f"AUDIT source task definition drifted: {task_id}")

        authorization = read_private_json(authorization_path)
        validated_authorization = validate_continuation_authorization(
            authorization, queue, post_audit, path,
        )
        authorization_sha256 = sha256_bytes(canonical_json(validated_authorization))
        source_prefixes = queue_prefix_hashes(queue)
        source_revision = queue["revision"]
        source_task_count = len(queue["tasks"])
        source_event_count = len(queue["events"])
        source_stage_count = len(queue["stage_history"])
        source_updated_at = queue["updated_at"]
        source_counts = json.loads(json.dumps(queue["counts"]))

        missing: list[str] = []
        for raw in catalog["tasks"]:
            if "REMEDIATE" not in raw["applies_to"] or raw["id"] in queue["tasks"]:
                continue
            definition = effective_task(raw, catalog["default_task_policy"])
            if definition["id"] in queue["tasks"]:
                raise QueueError(f"continuation task collision: {definition['id']}")
            queue["tasks"][definition["id"]] = task_record(definition)
            missing.append(definition["id"])
        expected_missing = [task_id for task_id in target_ids if task_id not in source_ids]
        if missing != expected_missing or not missing:
            raise QueueError("continuation missing-task derivation is not exact")

        stamp = now()
        marker = {
            "schema_version": CONTINUATION_MARKER_SCHEMA,
            "operation": CONTINUATION_OPERATION,
            "source_target_mode": "AUDIT",
            "target_mode": "REMEDIATE",
            "queue_id": queue["queue_id"],
            "run_id": queue["run_id"],
            "queue_path": str(path),
            "source_revision": source_revision,
            "continuation_revision": source_revision + 1,
            "source_task_count": source_task_count,
            "source_event_count": source_event_count,
            "source_stage_count": source_stage_count,
            "source_updated_at": source_updated_at,
            "source_counts": source_counts,
            **source_prefixes,
            "catalog_sha256": queue["catalog_sha256"],
            "capability_registry_sha256": capability_registry_sha256(catalog),
            "audit_id": queue["audit_lineage"]["audit_id"],
            "audit_artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
            "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
            "post_audit_directory": str(post_audit),
            "engine_sha256": engine_sha256(),
            "authorization_sha256": authorization_sha256,
            "idempotency_key": validated_authorization["idempotency_key"],
            "remediation_authority": False,
            "continued_at": stamp,
        }
        queue["continuation"] = marker
        queue["target_mode"] = "REMEDIATE"
        queue["post_audit_directory"] = str(post_audit)
        queue["post_audit_lineage"] = None
        queue["plan_digest"] = None
        queue["target_bindings_digest"] = None
        queue["phase_slices_digest"] = None
        queue["events"].append({
            "seq": source_event_count + 1,
            "timestamp": stamp,
            "event": CONTINUATION_EVENT,
            "task_id": None,
            "detail": continuation_event_detail(marker, len(missing)),
        })
        refresh(queue)
        if (
            queue["state"] != "RUNNING"
            or queue["current_stage"] != "REMEDIATE"
            or [item["task_id"] for item in next_tasks(queue)]
            != ["REMEDIATE-INGEST-FINDINGS"]
        ):
            raise QueueError("continued queue did not produce the exact remediation intake boundary")
        if any(queue["tasks"][task_id].get("approval") is not None for task_id in missing):
            raise QueueError("continued queue cannot carry task approvals")
        queue["stage_history"].append({
            "stage": "REMEDIATE",
            "entered_at": stamp,
            "revision": source_revision + 1,
        })
        queue["revision"] = source_revision + 1
        queue["updated_at"] = stamp
        validate_queue_data(queue)
        validate_new_post_audit_directory(
            post_audit,
            queue_path=path,
            audit_directory=Path(queue["audit_directory"]),
        )
        atomic_write(path, queue)
        return queue


def next_tasks(queue: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for task_id, record in queue["tasks"].items():
        if record["status"] in {"READY", "WAITING_APPROVAL"}:
            result.append({"task_id": task_id, "stage": record["definition"]["stage"], "status": record["status"], "action_class": record["definition"]["action_class"]})
    return result


def claim_task(path: Path, task_id: str, worker: str, lease_seconds: int, revision: int) -> dict[str, Any]:
    _string(worker, "worker", pattern=SLUG)
    _int(lease_seconds, "lease_seconds", 1, 3600)
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "READY":
            raise QueueError(f"task is not READY: {task_id}")
        if record["attempts"] >= record["definition"]["max_attempts"]:
            raise QueueError(f"task retry budget exhausted: {task_id}")
        if (
            queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
            == APPROVAL_CONTRACT_CURRENT
            and queue.get("target_mode") == "REMEDIATE"
            and record["definition"].get("action_class") in {"A3", "A4"}
        ):
            approval = record.get("approval")
            if not isinstance(approval, dict):
                raise QueueError("REMEDIATE task lacks a current approval")
            validate_remediation_approval_engine_binding(approval, queue)
        if task_id == "REMEDIATE-PREHASH-CHECK":
            gate_approval = queue["tasks"]["REMEDIATE-APPROVAL-GATE"].get("approval")
            if not isinstance(gate_approval, dict):
                raise QueueError("REMEDIATE prehash check lacks an approved gate")
            validate_remediation_approval_engine_binding(gate_approval, queue)
        binding = remediation_binding(record["definition"])
        if isinstance(binding, dict):
            validate_current_lineage(queue)
            validate_current_prehashes(binding)
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            settlement_record = queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
            settlement_result = settlement_record.get("result")
            settlement = (
                settlement_result.get("memory_settlement")
                if isinstance(settlement_result, dict)
                else None
            )
            if (
                settlement_record.get("status") != "SUCCEEDED"
                or not isinstance(settlement_result, dict)
                or settlement_result.get("outcome") != "SUCCEEDED"
                or not isinstance(settlement, dict)
                or settlement.get("schema_version")
                not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, FRESH_MEMORY_SETTLEMENT_SCHEMA_V3, FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}
            ):
                raise QueueError("Current build requires the latest successful settlement v2 or explicit v3")
            validate_fresh_memory_settlement(settlement, "SUCCEEDED")
            if settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}:
                validate_current_profile_live_binding(queue, settlement)
                current = settlement["after"]
            else:
                current = current_fresh_memory_snapshot(queue)
            if settlement.get("after") != current:
                raise QueueError(
                    "current durable-memory inventory drifted after fresh settlement"
                )
            approval = record.get("approval") or {}
            for target, expected in (approval.get("current_pre_hashes") or {}).items():
                if sha256_path(Path(target)) != expected:
                    raise QueueError(f"Current build target drift after approval: {target}")
        record["status"] = "RUNNING"
        record["attempts"] += 1
        token = secrets.token_hex(16)
        lease = {
            "worker": worker,
            "token": token,
            "claimed_at": now(),
            "expires_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=lease_seconds)).isoformat(timespec="seconds"),
        }
        claim = a3_no_overwrite_lease_claim(
            queue, task_id, record, path, token,
            require_current_target_state=True,
        )
        if claim is not None:
            lease["a3_no_overwrite_claim"] = claim
        record["lease"] = lease
        append_event(queue, "TASK_CLAIMED", task_id, f"worker={worker}; attempt={record['attempts']}")
    return mutate(path, revision, operation)[0]


def memory_inventory(root: Path, label: str) -> list[dict[str, Any]]:
    if not root.is_absolute():
        raise QueueError(f"{label} memory root must be absolute")
    try:
        if root.resolve(strict=True) != root or root.is_symlink() or not root.is_dir():
            raise QueueError(f"{label} memory root must be canonical and non-symlink")
    except OSError as exc:
        raise QueueError(f"{label} memory root is unavailable") from exc
    rows: list[dict[str, Any]] = []

    def walk(directory: Path, relative: Path) -> None:
        try:
            entries = sorted(os.scandir(directory), key=lambda item: item.name)
        except OSError as exc:
            raise QueueError(f"{label} memory inventory is unavailable") from exc
        for entry in entries:
            path = Path(entry.path)
            child = relative / entry.name
            if ".git" in child.parts:
                continue
            if entry.is_symlink():
                raise QueueError(f"{label} memory inventory contains a symlink")
            if entry.is_dir(follow_symlinks=False):
                walk(path, child)
                continue
            if not entry.is_file(follow_symlinks=False):
                raise QueueError(f"{label} memory inventory contains a non-regular entry")
            info = entry.stat(follow_symlinks=False)
            rows.append({
                "path_sha256": "sha256:" + sha256_bytes(child.as_posix().encode("utf-8")),
                "content_sha256": "sha256:" + sha256_file(path),
                "mode": stat.S_IMODE(info.st_mode),
                "size": info.st_size,
            })

    walk(root, Path())
    rows.sort(key=lambda item: item["path_sha256"])
    return rows


def inventory_difference_count(
    portable_entries: list[dict[str, Any]], live_entries: list[dict[str, Any]],
) -> int:
    def indexed(entries: list[dict[str, Any]]) -> dict[str, tuple[Any, ...]]:
        return {
            row["path_sha256"]: (
                row["content_sha256"], row["mode"], row["size"],
            )
            for row in entries
        }

    portable = indexed(portable_entries)
    live = indexed(live_entries)
    return sum(
        portable.get(key) != live.get(key)
        for key in set(portable) | set(live)
    )


def snapshot_fresh_memory_roots(portable_root: Path, live_root: Path) -> dict[str, Any]:
    portable_entries = memory_inventory(portable_root, "portable")
    live_entries = memory_inventory(live_root, "live")
    evidence = {
        "schema_version": FRESH_MEMORY_INVENTORY_SCHEMA,
        "source": "direct-root-inventory",
        "portable_entries": portable_entries,
        "live_entries": live_entries,
    }
    return {
        "portable_digest": "sha256:" + sha256_bytes(canonical_json(portable_entries)),
        "live_digest": "sha256:" + sha256_bytes(canonical_json(live_entries)),
        "difference_count": inventory_difference_count(portable_entries, live_entries),
        "inventory_evidence": evidence,
    }


def current_fresh_memory_snapshot(queue: dict[str, Any]) -> dict[str, Any]:
    project = Path(queue["project_root"])
    portable = (project / "portable-runtime/.codex/memories").resolve(strict=True)
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    live = (codex_home / "memories").resolve(strict=True)
    first = snapshot_fresh_memory_roots(portable, live)
    second = snapshot_fresh_memory_roots(portable, live)
    if first != second:
        raise QueueError("durable-memory inventory changed during settlement scan")
    return first


def validate_current_settlement_snapshot(
    queue: dict[str, Any], settlement: dict[str, Any], outcome: str,
) -> None:
    if settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}:
        validate_current_profile_live_binding(queue, settlement)
        return
    try:
        current = current_fresh_memory_snapshot(queue)
    except (QueueError, OSError):
        if (
            settlement.get("settlement_status") == "evidence_incomplete"
            and outcome in {"FAILED", "MANUAL_CHECK"}
        ):
            return
        raise
    if settlement.get("after") != current:
        raise QueueError("fresh memory settlement does not match current direct inventory")


def validate_memory_inventory_entries(value: Any, label: str) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise QueueError(f"{label} must be an array")
    previous = ""
    for index, row in enumerate(value):
        if not isinstance(row, dict) or set(row) != FRESH_MEMORY_INVENTORY_ENTRY_FIELDS:
            raise QueueError(f"{label}[{index}] fields mismatch")
        for field in ("path_sha256", "content_sha256"):
            digest = row.get(field)
            if not isinstance(digest, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None:
                raise QueueError(f"{label}[{index}].{field} is invalid")
        if row["path_sha256"] <= previous:
            raise QueueError(f"{label} must have unique sorted path fingerprints")
        previous = row["path_sha256"]
        _int(row.get("mode"), f"{label}[{index}].mode", 0, 0o7777)
        _int(row.get("size"), f"{label}[{index}].size", 0, 2**63 - 1)
    return value


def validate_inventory_evidence(value: Any, label: str) -> dict[str, Any]:
    fields = {"schema_version", "source", "portable_entries", "live_entries"}
    if not isinstance(value, dict) or set(value) != fields:
        raise QueueError(f"{label}.inventory_evidence fields mismatch")
    if (
        value.get("schema_version") != FRESH_MEMORY_INVENTORY_SCHEMA
        or value.get("source") != "direct-root-inventory"
    ):
        raise QueueError(f"{label}.inventory_evidence authority mismatch")
    validate_memory_inventory_entries(value.get("portable_entries"), f"{label}.portable_entries")
    validate_memory_inventory_entries(value.get("live_entries"), f"{label}.live_entries")
    return value


def validate_fresh_memory_snapshot(
    value: Any, label: str, *, require_inventory_evidence: bool = False,
) -> dict[str, Any]:
    if not isinstance(value, dict) or not FRESH_MEMORY_SNAPSHOT_FIELDS.issubset(value):
        raise QueueError(f"{label} memory snapshot fields mismatch")
    allowed = FRESH_MEMORY_SNAPSHOT_FIELDS | {"inventory_evidence"}
    if not set(value).issubset(allowed):
        raise QueueError(f"{label} memory snapshot fields mismatch")
    digests = []
    for field in ("portable_digest", "live_digest"):
        digest = value.get(field)
        if digest != "unavailable" and (
            not isinstance(digest, str)
            or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None
        ):
            raise QueueError(f"{label}.{field} is not a SHA-256 or unavailable")
        digests.append(digest)
    difference_count = value.get("difference_count")
    if "unavailable" in digests:
        if difference_count is not None:
            raise QueueError(f"{label}.difference_count must be null when a digest is unavailable")
        if value.get("inventory_evidence") is not None:
            raise QueueError(f"{label}.inventory_evidence must be absent when unavailable")
    else:
        _int(difference_count, f"{label}.difference_count", 0, 100000000)
        evidence = value.get("inventory_evidence")
        if require_inventory_evidence and evidence is None:
            raise QueueError(f"{label} requires direct current inventory evidence")
        if evidence is not None:
            validated = validate_inventory_evidence(evidence, label)
            portable_entries = validated["portable_entries"]
            live_entries = validated["live_entries"]
            expected_portable = "sha256:" + sha256_bytes(canonical_json(portable_entries))
            expected_live = "sha256:" + sha256_bytes(canonical_json(live_entries))
            expected_count = inventory_difference_count(portable_entries, live_entries)
            if (
                value["portable_digest"] != expected_portable
                or value["live_digest"] != expected_live
                or value["difference_count"] != expected_count
            ):
                raise QueueError(f"{label} does not match its direct current inventory evidence")
    return value


def validate_fresh_memory_settlement(value: Any, outcome: str) -> dict[str, Any]:
    if isinstance(value,dict) and value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:
        return validate_selected_profile_settlement(value,outcome)
    if isinstance(value, dict) and value.get("schema_version") == FRESH_MEMORY_SETTLEMENT_SCHEMA_V3:
        return validate_current_profile_settlement(value, outcome)
    if not isinstance(value, dict) or set(value) != FRESH_MEMORY_SETTLEMENT_FIELDS:
        raise QueueError("fresh memory settlement fields mismatch")
    schema_version = value.get("schema_version")
    if schema_version not in {
        FRESH_MEMORY_SETTLEMENT_SCHEMA, FRESH_MEMORY_SETTLEMENT_SCHEMA_V2,
    }:
        raise QueueError("fresh memory settlement schema mismatch")
    _bool(value.get("agent_runtime_mutation"), "agent_runtime_mutation")
    _bool(value.get("host_side_effect_observed"), "host_side_effect_observed")
    _bool(value.get("successor_required"), "successor_required")
    _bool(
        value.get("durable_memory_union_authorized"),
        "durable_memory_union_authorized",
    )
    if value["agent_runtime_mutation"] is not False:
        raise QueueError("fresh memory settlement is A1 and cannot mutate Runtime memory")
    if value["durable_memory_union_authorized"] is not False:
        raise QueueError("fresh memory settlement cannot authorize durable-memory union")
    require_inventory = schema_version == FRESH_MEMORY_SETTLEMENT_SCHEMA_V2
    before = validate_fresh_memory_snapshot(
        value.get("before"), "before", require_inventory_evidence=require_inventory,
    )
    after = validate_fresh_memory_snapshot(
        value.get("after"), "after", require_inventory_evidence=require_inventory,
    )
    refs = _str_list(
        value.get("audit_evidence_refs"), "audit_evidence_refs", nonempty=True,
    )
    if len(refs) < 2:
        raise QueueError("fresh memory settlement needs independent before/after audit evidence")
    incomplete = any(
        snapshot[field] == "unavailable"
        for snapshot in (before, after)
        for field in ("portable_digest", "live_digest")
    )
    expected_host_side_effect = not incomplete and any(
        before[field] != after[field]
        for field in ("portable_digest", "live_digest", "difference_count")
    )
    if value["host_side_effect_observed"] is not expected_host_side_effect:
        raise QueueError(
            "host_side_effect_observed does not match the before/after memory evidence"
        )
    if (
        not incomplete
        and before["portable_digest"] == after["portable_digest"]
        and before["live_digest"] == after["live_digest"]
        and before["difference_count"] != after["difference_count"]
    ):
        raise QueueError("unchanged memory root digests cannot change difference_count")
    drift = (
        not incomplete
        and (
            after["portable_digest"] != after["live_digest"]
            or after["difference_count"] != 0
        )
    )
    expected_status = "evidence_incomplete" if incomplete else "drift" if drift else "parity"
    if value.get("settlement_status") != expected_status:
        raise QueueError("fresh memory settlement status does not match its bound evidence")
    if expected_status == "parity":
        if outcome != "SUCCEEDED" or value["successor_required"] is not False:
            raise QueueError("only proven post-discovery memory parity may succeed")
    elif outcome not in {"FAILED", "MANUAL_CHECK"} or value["successor_required"] is not True:
        raise QueueError("memory drift or incomplete evidence requires a fresh successor")
    return value


def exact14_absolute_targets(queue: dict[str, Any]) -> list[str]:
    project = Path(queue["project_root"])
    return sorted(str(project / relative) for relative in MANIFEST_EXACT14_RELATIVE_TARGETS)


def exact14_poststate_digest(queue: dict[str, Any]) -> str:
    rows = []
    for target in exact14_absolute_targets(queue):
        path = Path(target)
        if path.is_symlink() or not path.is_file():
            raise QueueError("delegated exact14 poststate target is unavailable")
        rows.append({
            "path": target,
            "sha256": sha256_file(path),
            "mode": stat.S_IMODE(path.stat().st_mode),
        })
    return sha256_bytes(canonical_json(rows))


def exact14_receipt_stdout_digest(receipt: dict[str, Any]) -> str:
    emitted = (json.dumps(receipt, sort_keys=True) + "\n").encode("utf-8")
    return sha256_bytes(emitted)


def validate_delegated_fixed_task_prerequisite(
    value: Any, queue: dict[str, Any], task_id: str, record: dict[str, Any],
) -> dict[str, Any]:
    binding = record.get("definition", {}).get("phase_slice_binding")
    if not isinstance(binding, dict):
        raise QueueError("delegated prerequisite requires a phase-slice binding")
    if not isinstance(value, dict) or set(value) != DELEGATED_FIXED_TASK_PREREQUISITE_FIELDS:
        raise QueueError("delegated prerequisite fields mismatch")
    if (
        value.get("schema_version") != DELEGATED_FIXED_TASK_PREREQUISITE_SCHEMA
        or value.get("fixed_task_id") != DELEGATED_EXACT14_TASK_ID
        or value.get("fixed_handler") != DELEGATED_EXACT14_HANDLER
        or value.get("queue_id") != queue.get("queue_id")
        or value.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
        or value.get("artifact_set_sha256")
        != (queue.get("audit_lineage") or {}).get("artifact_set_sha256")
        or value.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
        or value.get("plan_digest") != queue.get("plan_digest")
        or value.get("target_bindings_digest") != queue.get("target_bindings_digest")
        or value.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
        or value.get("runtime_mutation") is not False
        or value.get("mutation_authority") is not False
    ):
        raise QueueError("delegated prerequisite authority binding drift")
    fixed = queue.get("tasks", {}).get(DELEGATED_EXACT14_TASK_ID)
    if (
        not isinstance(fixed, dict)
        or fixed.get("definition", {}).get("id") != DELEGATED_EXACT14_TASK_ID
        or fixed.get("definition", {}).get("kind") != "command"
        or fixed.get("definition", {}).get("handler") != DELEGATED_EXACT14_HANDLER
    ):
        raise QueueError("delegated prerequisite fixed task substitution")
    targets = binding.get("target_realpaths")
    if (
        not isinstance(targets, list)
        or sorted(targets) != exact14_absolute_targets(queue)
        or value.get("target_set_digest") != sha256_bytes(canonical_json(targets))
    ):
        raise QueueError("delegated prerequisite exact14 target set drift")
    _str_list(value.get("preflight_evidence"), "delegated preflight_evidence", nonempty=True)
    finding_closed = value.get("finding_closed")
    if finding_closed is False:
        if value.get("settlement_receipt_sha256") is not None or value.get("poststate_digest") is not None:
            raise QueueError("delegated prerequisite closes evidence before fixed task")
        if fixed.get("status") == "SUCCEEDED":
            raise QueueError("delegated prerequisite missed fixed task settlement")
    elif finding_closed is True:
        if (
            fixed.get("status") != "SUCCEEDED"
            or fixed.get("definition", {}).get("handler") != DELEGATED_EXACT14_HANDLER
            or not isinstance(value.get("settlement_receipt_sha256"), str)
            or not SHA256.fullmatch(value["settlement_receipt_sha256"])
            or (fixed.get("command_evidence") or {}).get("stdout_sha256")
            != value.get("settlement_receipt_sha256")
            or value.get("poststate_digest") != exact14_poststate_digest(queue)
        ):
            raise QueueError("delegated prerequisite final settlement drift")
    else:
        raise QueueError("delegated prerequisite finding_closed must be boolean")
    return value


def settle_delegated_fixed_task_prerequisites(
    queue: dict[str, Any], receipt: dict[str, Any],
) -> None:
    receipt_sha256 = exact14_receipt_stdout_digest(receipt)
    poststate_digest = exact14_poststate_digest(queue)
    settled = 0
    for task_id, record in queue.get("tasks", {}).items():
        result = record.get("result")
        delegated = (
            result.get("delegated_fixed_task_prerequisite")
            if isinstance(result, dict) else None
        )
        if not isinstance(delegated, dict) or delegated.get("fixed_task_id") != DELEGATED_EXACT14_TASK_ID:
            continue
        if delegated.get("finding_closed") is not False:
            raise QueueError("delegated prerequisite duplicate settlement")
        delegated["finding_closed"] = True
        delegated["settlement_receipt_sha256"] = receipt_sha256
        delegated["poststate_digest"] = poststate_digest
        settled += 1
        append_event(queue, "DELEGATED_FIXED_TASK_SETTLED", task_id, f"fixed_task={DELEGATED_EXACT14_TASK_ID}")
    if settled != 1:
        raise QueueError("exact14 must settle exactly one delegated prerequisite")


def _current_exact_six(queue: dict[str, Any]) -> list[str]:
    return [
        str((Path(queue["project_root"]) / relative).resolve())
        for relative in CURRENT_PACKAGE_TARGETS
    ]


def _delegated_current_build_records(queue: dict[str, Any]) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    rows = []
    for task_id, record in queue.get("tasks", {}).items():
        result = record.get("result")
        delegated = (
            result.get("delegated_current_build_prerequisite")
            if isinstance(result, dict) else None
        )
        if isinstance(delegated, dict):
            rows.append((task_id, record, delegated))
    return rows


def validate_current_build_settlement_receipt(
    value: Any, queue: dict[str, Any], record: dict[str, Any],
) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != CURRENT_BUILD_SETTLEMENT_RECEIPT_FIELDS:
        raise QueueError("Current build settlement receipt fields mismatch")
    definition = record.get("definition") or {}
    approval = record.get("approval") or {}
    targets = _current_exact_six(queue)
    prehashes = value.get("current_pre_hashes")
    posthashes = value.get("current_post_hashes")
    if (
        value.get("schema_version") != CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA
        or value.get("task_id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or value.get("mutation_authority") is not False
        or definition.get("id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or definition.get("kind") != "queue-operation"
        or definition.get("action_class") != "A4"
        or definition.get("handler") is not None
        or definition.get("exact_project_targets") != CURRENT_PACKAGE_TARGETS
        or value.get("target_realpaths") != targets
        or approval.get("target_realpaths") != targets
        or not isinstance(prehashes, dict)
        or prehashes != approval.get("current_pre_hashes")
        or set(prehashes) != set(targets)
        or not isinstance(posthashes, dict)
        or set(posthashes) != set(targets)
    ):
        raise QueueError("Current build settlement receipt binding drift")
    for target in targets:
        pre = prehashes[target]
        post = posthashes[target]
        if (
            not isinstance(pre, str)
            or (pre != "missing" and not SHA256.fullmatch(pre))
            or not isinstance(post, str)
            or not SHA256.fullmatch(post)
            or not Path(target).is_file()
            or Path(target).is_symlink()
            or sha256_file(Path(target)) != post
        ):
            raise QueueError("Current build settlement posthash drift")
    if all(prehashes[target] == posthashes[target] for target in targets):
        raise QueueError("Current build settlement reports no replacement")
    return value


def validate_delegated_current_build_prerequisite(
    value: Any, queue: dict[str, Any], task_id: str, record: dict[str, Any],
) -> dict[str, Any]:
    binding = record.get("definition", {}).get("phase_slice_binding")
    if not isinstance(binding, dict):
        raise QueueError("delegated Current build requires a phase-slice binding")
    if not isinstance(value, dict) or set(value) != DELEGATED_CURRENT_BUILD_PREREQUISITE_FIELDS:
        raise QueueError("delegated Current build fields mismatch")
    targets = _current_exact_six(queue)
    fixed = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE")
    if (
        value.get("schema_version") != DELEGATED_CURRENT_BUILD_PREREQUISITE_SCHEMA
        or value.get("fixed_task_id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or value.get("queue_id") != queue.get("queue_id")
        or value.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
        or value.get("artifact_set_sha256") != (queue.get("audit_lineage") or {}).get("artifact_set_sha256")
        or value.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
        or value.get("plan_digest") != queue.get("plan_digest")
        or value.get("target_bindings_digest") != queue.get("target_bindings_digest")
        or value.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
        or value.get("runtime_mutation") is not False
        or value.get("mutation_authority") is not False
        or binding.get("parent_finding_id") != "G15-CURRENT-PACKAGE-FRESHNESS"
        or binding.get("phase") != "A4"
        or binding.get("user_action_class") != "A2"
        or binding.get("target_realpaths") != targets
        or set(binding.get("current_pre_hashes") or {}) != set(targets)
        or value.get("target_set_digest") != sha256_bytes(canonical_json(targets))
        or value.get("current_pre_hashes_digest") != sha256_bytes(canonical_json(binding["current_pre_hashes"]))
        or not isinstance(fixed, dict)
        or fixed.get("definition", {}).get("id") != "VERIFY-BUILD-CURRENT-PACKAGE"
        or fixed.get("definition", {}).get("depends_on") != ["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]
    ):
        raise QueueError("delegated Current build authority binding drift")
    _str_list(value.get("preflight_evidence"), "delegated Current build preflight", nonempty=True)
    if value.get("finding_closed") is False:
        if (
            value.get("settlement_state") != "deferred"
            or value.get("settlement_receipt_sha256") is not None
            or value.get("poststate_digest") is not None
            or fixed.get("status") == "SUCCEEDED"
        ):
            raise QueueError("delegated Current build deferred state drift")
    elif value.get("finding_closed") is True:
        receipt = (fixed.get("result") or {}).get("current_build_settlement_receipt")
        if (
            value.get("settlement_state") != "settled"
            or fixed.get("status") != "SUCCEEDED"
            or (fixed.get("result") or {}).get("outcome") != "SUCCEEDED"
            or (fixed.get("result") or {}).get("runtime_mutation") is not True
            or not isinstance(value.get("settlement_receipt_sha256"), str)
            or value.get("settlement_receipt_sha256") != sha256_bytes(canonical_json(receipt))
            or value.get("poststate_digest") != sha256_bytes(canonical_json((receipt or {}).get("current_post_hashes")))
        ):
            raise QueueError("delegated Current build final settlement drift")
        validate_current_build_settlement_receipt(receipt, queue, fixed)
    else:
        raise QueueError("delegated Current build finding_closed must be boolean")
    return value


def settle_delegated_current_build_prerequisites(queue: dict[str, Any]) -> None:
    rows = _delegated_current_build_records(queue)
    if not rows:
        return
    if len(rows) != 1:
        raise QueueError("Current build must settle exactly one delegated G15 slice")
    task_id, record, delegated = rows[0]
    fixed = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE") or {}
    receipt = (fixed.get("result") or {}).get("current_build_settlement_receipt")
    if (
        record.get("status") != "SUCCEEDED"
        or delegated.get("finding_closed") is not False
        or fixed.get("status") != "SUCCEEDED"
        or (fixed.get("result") or {}).get("outcome") != "SUCCEEDED"
        or (fixed.get("result") or {}).get("runtime_mutation") is not True
    ):
        raise QueueError("Current build cannot settle an incomplete delegated G15 slice")
    validate_current_build_settlement_receipt(receipt, queue, fixed)
    delegated["finding_closed"] = True
    delegated["settlement_state"] = "settled"
    delegated["settlement_receipt_sha256"] = sha256_bytes(canonical_json(receipt))
    delegated["poststate_digest"] = sha256_bytes(canonical_json(receipt["current_post_hashes"]))
    append_event(queue, "DELEGATED_CURRENT_BUILD_SETTLED", task_id, "fixed_task=VERIFY-BUILD-CURRENT-PACKAGE")


def validate_result(
    value: Any, task_id: str, record: dict[str, Any], queue: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != RESULT_SCHEMA or value.get("task_id") != task_id:
        raise QueueError("task result schema or task_id mismatch")
    required = {"schema_version", "task_id", "outcome", "redacted_summary", "evidence_refs", "sensitive_data_included", "raw_session_content_included", "runtime_mutation"}
    binding = remediation_binding(record["definition"])
    allowed = required | ({"verification_evidence", "delegated_fixed_task_prerequisite", "delegated_current_build_prerequisite"} if isinstance(binding, dict) else set())
    if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
        allowed.add("current_build_settlement_receipt")
        allowed.add("healthy_current_acceptance")
    if isinstance(binding, dict) and binding.get("resource_bindings"):
        allowed.add("resource_postconditions")
    if record["definition"].get("action_class") == "A3":
        allowed.add("a3_no_overwrite_post_hash_receipt")
        allowed.add("legacy_a3_no_overwrite_reclaim")
    if task_id == "REMEDIATE-TARGET-BINDINGS":
        allowed.add("finding_bindings")
    if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
        allowed.add("iteration_route")
    if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
        allowed.add("handoff_mode")
    if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
        required.add("memory_settlement")
        allowed.add("memory_settlement")
    if not required.issubset(value) or not set(value).issubset(allowed):
        raise QueueError(f"task result fields mismatch: required {sorted(required)}; allowed {sorted(allowed)}")
    outcome = value.get("outcome")
    allowed_outcomes = {"SUCCEEDED", "FAILED", "MANUAL_CHECK"}
    if record["definition"].get("required") is False:
        allowed_outcomes.add("SKIPPED")
    if outcome not in allowed_outcomes:
        raise QueueError("task result outcome is invalid")
    _string(value.get("redacted_summary"), "redacted_summary")
    _str_list(value.get("evidence_refs"), "evidence_refs", nonempty=True)
    if value.get("sensitive_data_included") is not False or value.get("raw_session_content_included") is not False:
        raise QueueError("task result must exclude sensitive and raw session content")
    _bool(value.get("runtime_mutation"), "runtime_mutation")
    if value["runtime_mutation"] and record["definition"]["action_class"] == "A1":
        raise QueueError("A1 task cannot report a Runtime mutation")
    delegated = value.get("delegated_fixed_task_prerequisite")
    delegated_current = value.get("delegated_current_build_prerequisite")
    if delegated is not None and delegated_current is not None:
        raise QueueError("Finding slice cannot mix delegated prerequisite types")
    if delegated is not None:
        if queue is None:
            raise QueueError("delegated prerequisite requires the bound Queue")
        validate_delegated_fixed_task_prerequisite(delegated, queue, task_id, record)
        if outcome != "SUCCEEDED" or value.get("runtime_mutation") is not False:
            raise QueueError("delegated prerequisite cannot claim remediation mutation")
    elif delegated_current is not None:
        if queue is None:
            raise QueueError("delegated Current build requires the bound Queue")
        validate_delegated_current_build_prerequisite(
            delegated_current, queue, task_id, record,
        )
        if outcome != "SUCCEEDED" or value.get("runtime_mutation") is not False:
            raise QueueError("delegated Current build cannot claim early mutation")
    elif isinstance(binding, dict) and outcome == "SUCCEEDED":
        _str_list(value.get("verification_evidence"), "verification_evidence", nonempty=True)
        if value["runtime_mutation"] is not True:
            raise QueueError("successful Finding remediation must report the scoped Runtime mutation")
        if binding.get("resource_bindings"):
            validate_resource_postconditions(
                binding["resource_bindings"], value.get("resource_postconditions"),
            )
    if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE") and outcome == "SUCCEEDED":
        if value.get("iteration_route") not in {"extend-existing", "new-skill", "knowledge-only", "automation-only", "evolve-agent", "reject"}:
            raise QueueError("closeout iteration route is invalid")
    if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF") and outcome == "SUCCEEDED":
        if value.get("handoff_mode") not in {"SKILL_FACTORY", "EVOLVE_AGENT"}:
            raise QueueError("qualified candidate handoff must target an independent foreground mode")
    if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
        if value["runtime_mutation"] is not False:
            raise QueueError("fresh memory settlement cannot report a Runtime mutation")
        validate_fresh_memory_settlement(value.get("memory_settlement"), outcome)
    if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
        receipt = value.get("current_build_settlement_receipt")
        acceptance = value.get("healthy_current_acceptance")
        has_delegated = bool(_delegated_current_build_records(queue or {}))
        if outcome == "SUCCEEDED" and has_delegated:
            if value.get("runtime_mutation") is not True or acceptance is not None:
                raise QueueError("successful Current build must report its exact-six mutation")
            validate_current_build_settlement_receipt(receipt, queue, record)
        elif outcome == "SUCCEEDED" and acceptance is not None:
            if value.get("runtime_mutation") is not False or receipt is not None:
                raise QueueError("healthy Current acceptance cannot report a build mutation")
            validate_healthy_current_acceptance_receipt(
                acceptance, queue or {}, record,
            )
        elif receipt is not None or acceptance is not None:
            raise QueueError("Current build receipt is allowed only for delegated successful build")
    return value


def manual_check_lineage_sha256(queue: dict[str, Any]) -> str:
    """Bind the narrow supplement to the current audit and remediation lineage."""
    return sha256_bytes(canonical_json({
        "audit_lineage": queue.get("audit_lineage"),
        "post_audit_lineage": queue.get("post_audit_lineage"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "post_finding_snapshot_sha256": queue.get("post_finding_snapshot_sha256"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slices_digest": queue.get("phase_slices_digest"),
    }))


def manual_check_memory_roots(queue: dict[str, Any]) -> tuple[Path, Path]:
    project = Path(queue["project_root"]).resolve()
    portable = (project / "portable-runtime/.codex/memories").resolve()
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    live = (codex_home / "memories").resolve()
    return portable, live


def _manual_check_hash_or_missing(value: Any, label: str) -> str:
    if value == "missing":
        return value
    return _sha_or_none(value, label) or ""


def _manual_check_optional_int(value: Any, label: str) -> int | None:
    if value is None:
        return None
    return _int(value, label, 0, 2**63 - 1)


def _read_bound_json_with_sha(path: Path, label: str) -> tuple[Any, str]:
    """Read one regular, canonical JSON evidence file without following links."""
    if not path.is_absolute():
        raise QueueError(f"{label} path must be absolute")
    try:
        if path.resolve(strict=True) != path:
            raise QueueError(f"{label} path must be canonical")
        before = os.lstat(path)
    except (FileNotFoundError, OSError) as exc:
        raise QueueError(f"{label} is unavailable") from exc
    if not stat.S_ISREG(before.st_mode):
        raise QueueError(f"{label} must be a regular non-symlink file")
    flags = os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise QueueError(f"{label} cannot be opened safely") from exc
    try:
        opened = os.fstat(descriptor)
        if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (
            before.st_dev, before.st_ino,
        ):
            raise QueueError(f"{label} identity changed before read")
        chunks: list[bytes] = []
        while True:
            block = os.read(descriptor, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
        after = os.fstat(descriptor)
        current = os.lstat(path)
        stable = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        if (
            path.resolve(strict=True) != path
            or any(getattr(opened, field) != getattr(after, field) for field in stable)
            or any(getattr(after, field) != getattr(current, field) for field in stable)
            or not stat.S_ISREG(current.st_mode)
        ):
            raise QueueError(f"{label} changed while it was being read")
    except OSError as exc:
        raise QueueError(f"{label} changed or became unavailable") from exc
    finally:
        os.close(descriptor)
    payload = b"".join(chunks)
    try:
        value = strict_json_text(payload.decode("utf-8"), str(path))
    except UnicodeDecodeError as exc:
        raise QueueError(f"{label} is not valid UTF-8 JSON") from exc
    return value, sha256_bytes(payload)


def validate_manual_check_source(queue: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Allow only the known terminal pair to use this narrow A1 receipt path."""
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("state") != "PARTIAL"
        or queue.get("current_stage") != "CLOSEOUT"
    ):
        raise QueueError("manual-check supplement requires a terminal partial REMEDIATE Queue")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise QueueError("manual-check supplement requires a lease-free Queue")
    if queue.get("manual_check_supplements") not in (None, []):
        raise QueueError("manual-check supplement source must not already carry a receipt")
    registry = queue["tasks"].get(MANUAL_CHECK_REGISTRY_TASK)
    settlement = queue["tasks"].get(MANUAL_CHECK_SETTLEMENT_TASK)
    if not isinstance(registry, dict) or not isinstance(settlement, dict):
        raise QueueError("manual-check supplement task pair is missing")
    if (
        registry["definition"].get("kind") != "agent-inspection"
        or registry["definition"].get("action_class") != "A1"
        or settlement["definition"].get("action_class") != "A1"
    ):
        raise QueueError("manual-check supplement task definitions are out of scope")
    for task_id, record in (
        (MANUAL_CHECK_REGISTRY_TASK, registry),
        (MANUAL_CHECK_SETTLEMENT_TASK, settlement),
    ):
        if (
            record.get("status") != "MANUAL_CHECK"
            or record.get("attempts") != record["definition"].get("max_attempts")
            or record.get("attempts") != 1
            or record.get("lease") is not None
            or not isinstance(record.get("result"), dict)
        ):
            raise QueueError(f"manual-check supplement source task is not terminal: {task_id}")
        validate_result(record["result"], task_id, record)
    settlement_result = settlement["result"]
    if (
        settlement_result.get("outcome") != "MANUAL_CHECK"
        or settlement_result.get("memory_settlement", {}).get("schema_version")
        != FRESH_MEMORY_SETTLEMENT_SCHEMA_V2
    ):
        raise QueueError("manual-check supplement requires a v2 memory-drift result")
    return registry, settlement


def manual_check_readonly_approval_engine_context(queue: dict[str, Any]) -> str:
    """Return the sole historical engine admitted for a read-only source check.

    This is deliberately narrower than ``load_queue``: it admits only the
    all-terminal pre-receipt MANUAL_CHECK shape and is not a claim, retry, or
    remediation mutation path.
    """
    validate_manual_check_source(queue)
    historical_engine = stored_remediation_approval_engine_sha256(queue)
    if historical_engine is None:
        raise QueueError("manual-check source has no frozen approval engine identity")
    return historical_engine


def validate_queue_for_readonly_cli(path: Path) -> dict[str, Any]:
    """Validate ordinary Queues strictly, with one terminal historical exception.

    A Queue whose approval engine predates this engine remains invalid for every
    mutable entrypoint.  The CLI validator may inspect the exact frozen
    MANUAL_CHECK source shape so an operator can establish whether the narrow
    receipt-only command is still eligible.
    """
    # CLI callers may supply a relative path.  Make it absolute without
    # resolving symlinks so read_json retains the canonical non-symlink guard.
    path = path.absolute()
    queue = read_json(path)
    try:
        return validate_queue_data(queue, path=path)
    except QueueError as exc:
        if "successful command has nonzero exit code" in str(exc):
            raise QueueError(
                "Queue contains a recorded nonzero pseudo-success",
                error_class="validation",
                error_code="QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS",
            ) from exc
        if str(exc) != "REMEDIATE approval engine identity drifted":
            raise
    historical_engine = manual_check_readonly_approval_engine_context(queue)
    return validate_queue_data(
        queue,
        path=path,
        _approval_engine_sha256=historical_engine,
        _allow_historical_approval_targets=True,
    )


def validate_manual_check_registry_discovery(value: Any, queue: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != MANUAL_CHECK_REGISTRY_FIELDS:
        raise QueueError("manual-check registry evidence fields mismatch")
    if (
        value.get("agent_name") != MANUAL_CHECK_FDE_AGENT
        or value.get("primary_owner") != MANUAL_CHECK_FDE_OWNER
        or value.get("explicit_only") is not True
        or value.get("callable_status") != MANUAL_CHECK_CALLABLE_STATUS
        or value.get("portable_live_toml_parity") is not True
        or value.get("root_host_registry_exposed") is not True
    ):
        raise QueueError("manual-check registry evidence authority mismatch")
    for field in (
        "portable_toml_sha256", "live_toml_sha256", "fresh_session_evidence_sha256",
    ):
        _sha_or_none(value.get(field), f"manual-check registry {field}")
    project = Path(queue["project_root"]).resolve()
    portable = project / "portable-runtime/.codex/agents/paishu-fde-agent.toml"
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    live = codex_home / "agents/paishu-fde-agent.toml"
    for label, path, expected in (
        ("portable", portable, value["portable_toml_sha256"]),
        ("live", live, value["live_toml_sha256"]),
    ):
        if path.is_symlink() or not path.is_file() or sha256_file(path) != expected:
            raise QueueError(f"manual-check FDE {label} TOML hash drifted")
        try:
            definition = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            raise QueueError(f"manual-check FDE {label} TOML is invalid") from exc
        instructions = definition.get("developer_instructions")
        if (
            definition.get("name") != MANUAL_CHECK_FDE_AGENT
            or definition.get("sandbox_mode") != "read-only"
            or not isinstance(instructions, str)
            or "explicit-only" not in instructions
            or MANUAL_CHECK_FDE_OWNER not in instructions
        ):
            raise QueueError(f"manual-check FDE {label} TOML contract drifted")
    if value["portable_toml_sha256"] != value["live_toml_sha256"]:
        raise QueueError("manual-check FDE TOML parity hash drifted")
    return value


def validate_manual_check_authority_boundary(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != MANUAL_CHECK_AUTHORITY_BOUNDARY_FIELDS:
        raise QueueError("manual-check authority boundary fields mismatch")
    for field in sorted(MANUAL_CHECK_AUTHORITY_BOUNDARY_FIELDS):
        if _bool(value.get(field), f"manual-check authority boundary {field}") is not False:
            raise QueueError(f"manual-check supplement cannot authorize {field}")
    return value


def _manual_check_inventory_rows(snapshot: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], set[str]]:
    evidence = snapshot.get("inventory_evidence")
    validate_inventory_evidence(evidence, "manual-check current snapshot")
    portable = {row["path_sha256"]: row for row in evidence["portable_entries"]}
    live = {row["path_sha256"]: row for row in evidence["live_entries"]}
    differences = {
        fingerprint for fingerprint in set(portable) | set(live)
        if portable.get(fingerprint) != live.get(fingerprint)
    }
    return portable, live, differences


def validate_manual_check_memory_settlement(value: Any, queue: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != MANUAL_CHECK_MEMORY_FIELDS:
        raise QueueError("manual-check memory settlement fields mismatch")
    portable_root, live_root = manual_check_memory_roots(queue)
    if value.get("portable_root") != str(portable_root) or value.get("live_root") != str(live_root):
        raise QueueError("manual-check memory roots drifted")
    for field in ("portable_digest", "live_digest"):
        digest = value.get(field)
        if not isinstance(digest, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None:
            raise QueueError(f"manual-check {field} is invalid")
    difference_count = _int(value.get("difference_count"), "manual-check difference_count", 0, 100000000)
    classifications = value.get("classifications")
    if not isinstance(classifications, list) or len(classifications) != 6 or difference_count != 6:
        raise QueueError("manual-check supplement is bound to exactly six classified differences")
    union_plan_sha = _sha_or_none(
        value.get("union_first_plan_sha256"), "manual-check union-first plan SHA-256",
    )
    if union_plan_sha is None:
        raise QueueError("manual-check union-first plan SHA-256 is required")
    current = current_fresh_memory_snapshot(queue)
    if any(current[field] != value[field] for field in (
        "portable_digest", "live_digest", "difference_count",
    )):
        raise QueueError("manual-check memory settlement drifted before Queue write")
    portable, live, differences = _manual_check_inventory_rows(current)
    if len(differences) != 6:
        raise QueueError("manual-check supplement current inventory is not the frozen six-difference set")
    seen: set[str] = set()
    for index, row in enumerate(classifications):
        if not isinstance(row, dict) or set(row) != MANUAL_CHECK_CLASSIFICATION_FIELDS:
            raise QueueError(f"manual-check classification fields mismatch: {index}")
        fingerprint = row.get("relative_path_sha256")
        if not isinstance(fingerprint, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", fingerprint) is None:
            raise QueueError(f"manual-check classification fingerprint is invalid: {index}")
        if fingerprint in seen or fingerprint not in differences:
            raise QueueError("manual-check classifications must cover each current difference once")
        seen.add(fingerprint)
        for side, inventory in (("portable", portable), ("live", live)):
            entry = inventory.get(fingerprint)
            expected_hash = "missing" if entry is None else entry["content_sha256"][7:]
            expected_mode = None if entry is None else entry["mode"]
            expected_size = None if entry is None else entry["size"]
            actual_hash = _manual_check_hash_or_missing(
                row.get(f"{side}_pre_sha256"),
                f"manual-check classification {index} {side} pre-hash",
            )
            actual_mode = _manual_check_optional_int(
                row.get(f"{side}_mode"),
                f"manual-check classification {index} {side} mode",
            )
            actual_size = _manual_check_optional_int(
                row.get(f"{side}_size"),
                f"manual-check classification {index} {side} size",
            )
            if (actual_hash, actual_mode, actual_size) != (
                expected_hash, expected_mode, expected_size,
            ):
                raise QueueError("manual-check classification pre-state drifted")
        if row.get("classification") not in MANUAL_CHECK_CLASSIFICATIONS:
            raise QueueError("manual-check classification decision is invalid")
    if seen != differences:
        raise QueueError("manual-check classifications do not exhaust the frozen differences")
    return value


def validate_manual_check_union_first_plan(
    path: Path, queue_path: Path, queue: dict[str, Any], source_queue_sha256: str,
    memory_settlement: dict[str, Any],
) -> str:
    project = Path(queue["project_root"]).resolve()
    try:
        relative = path.relative_to(project)
    except ValueError as exc:
        raise QueueError("manual-check union-first plan is outside the bound project") from exc
    if (
        len(relative.parts) != 4
        or relative.parts[:2] != ("00_RUNTIME_GOVERNANCE", "remediation")
        or path.name != f"A1-REGISTRY-MEMORY-SUCCESSOR-PLAN-REV{queue['revision']}.json"
    ):
        raise QueueError("manual-check union-first plan path is not canonical")
    plan, plan_sha = _read_bound_json_with_sha(path, "manual-check union-first plan")
    if plan_sha != memory_settlement["union_first_plan_sha256"]:
        raise QueueError("manual-check union-first plan hash drifted")
    if not isinstance(plan, dict) or plan.get("schema_version") != (
        "paishu-ceo-agent/a1-registry-memory-successor-plan-v1"
    ):
        raise QueueError("manual-check union-first plan schema is invalid")
    if (
        plan.get("route_contract") != "CEO_SCOPE_V1"
        or plan.get("mode") != "REMEDIATE"
        or plan.get("scope") != "GLOBAL_CONTROL_PLANE"
    ):
        raise QueueError("manual-check union-first plan route is invalid")
    for field in (
        "mutation_authority", "direct_queue_mutation", "runtime_memory_mutation",
        "sensitive_data_included", "raw_session_content_included",
    ):
        if plan.get(field) is not False:
            raise QueueError(f"manual-check union-first plan cannot enable {field}")
    binding = plan.get("queue_binding")
    lineage = queue.get("audit_lineage") or {}
    post_lineage = queue.get("post_audit_lineage") or {}
    expected_binding = {
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path),
        "queue_revision": queue["revision"],
        "queue_pre_sha256": source_queue_sha256,
        "queue_state": queue["state"],
        "catalog_sha256": queue["catalog_sha256"],
        "audit_id": lineage.get("audit_id"),
        "audit_artifact_set_sha256": lineage.get("artifact_set_sha256"),
        "post_audit_id": post_lineage.get("audit_id"),
        "post_audit_artifact_set_sha256": post_lineage.get("artifact_set_sha256"),
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slices_digest": queue.get("phase_slices_digest"),
    }
    if not isinstance(binding, dict):
        raise QueueError("manual-check union-first plan Queue binding is invalid")
    for field, expected in expected_binding.items():
        if binding.get(field) != expected:
            raise QueueError(f"manual-check union-first plan Queue binding drifted: {field}")
    task_contract = plan.get("task_contract")
    if not isinstance(task_contract, dict):
        raise QueueError("manual-check union-first plan task contract is invalid")
    registry_contract = task_contract.get(MANUAL_CHECK_REGISTRY_TASK)
    settlement_contract = task_contract.get(MANUAL_CHECK_SETTLEMENT_TASK)
    if (
        not isinstance(registry_contract, dict)
        or not isinstance(settlement_contract, dict)
        or registry_contract.get("before_status") != "MANUAL_CHECK"
        or registry_contract.get("desired_evidence_outcome") != "SUCCEEDED"
        or settlement_contract.get("before_status") != "MANUAL_CHECK"
        or settlement_contract.get("desired_evidence_outcome") != "MANUAL_CHECK"
        or task_contract.get("contract_blocker") is None
    ):
        raise QueueError("manual-check union-first plan task contract drifted")
    snapshot = plan.get("memory_snapshot")
    if not isinstance(snapshot, dict) or any(
        snapshot.get(field) != memory_settlement[field]
        for field in ("portable_root", "live_root", "portable_digest", "live_digest", "difference_count")
    ) or snapshot.get("decision_policy") != "union_first_no_byte_mutation":
        raise QueueError("manual-check union-first plan memory snapshot drifted")
    if (
        not isinstance(plan.get("memory_differences"), list)
        or len(plan["memory_differences"]) != 6
        or plan.get("changed_task_ids") != []
        or not isinstance(plan.get("forbidden_actions_preserved"), list)
        or not plan["forbidden_actions_preserved"]
        or not isinstance(plan.get("next_action"), str)
    ):
        raise QueueError("manual-check union-first plan scope is invalid")
    return plan_sha


def manual_check_registry_result(receipt: dict[str, Any]) -> dict[str, Any]:
    registry = receipt["registry_discovery"]
    return {
        "schema_version": RESULT_SCHEMA,
        "task_id": MANUAL_CHECK_REGISTRY_TASK,
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            "fresh-session FDE registry discovery was recorded through a "
            "hash-bound manual-check supplement"
        ),
        "evidence_refs": [
            f"manual-check-supplement:{receipt['receipt_id']}",
            "fresh-session-evidence-sha256:"
            f"{registry['fresh_session_evidence_sha256']}",
            "portable-live-fde-toml-sha256:"
            f"{registry['portable_toml_sha256']}",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
    }


def manual_check_supplement_event_detail(receipt: dict[str, Any]) -> str:
    return (
        f"receipt_id={receipt['receipt_id']}; registry=SUCCEEDED; "
        "settlement=MANUAL_CHECK; runtime_memory_mutation=false"
    )


def validate_manual_check_supplements(
    queue: dict[str, Any], queue_path: Path | None,
) -> None:
    supplements = queue.get("manual_check_supplements", [])
    if not isinstance(supplements, list):
        raise QueueError("manual-check supplements must be an append-only array")
    if not supplements:
        registry = queue.get("tasks", {}).get(MANUAL_CHECK_REGISTRY_TASK, {})
        result = registry.get("result") if isinstance(registry, dict) else None
        refs = result.get("evidence_refs", []) if isinstance(result, dict) else []
        if (
            registry.get("status") == "SUCCEEDED"
            and isinstance(refs, list)
            and any(
                isinstance(ref, str) and ref.startswith("manual-check-supplement:")
                for ref in refs
            )
        ):
            raise QueueError("manual-check registry receipt reference has no receipt")
        return
    if len(supplements) != 1:
        raise QueueError("manual-check supplement permits exactly one receipt")
    receipt = supplements[0]
    if not isinstance(receipt, dict) or set(receipt) != MANUAL_CHECK_RECEIPT_FIELDS:
        raise QueueError("manual-check supplement receipt fields mismatch")
    if receipt.get("schema_version") != MANUAL_CHECK_SUPPLEMENT_SCHEMA:
        raise QueueError("manual-check supplement receipt schema mismatch")
    source_input_sha = _sha_or_none(
        receipt.get("supplement_input_sha256"), "manual-check supplement input SHA-256",
    )
    if source_input_sha is None or receipt.get("receipt_id") != (
        f"manual-check-supplement-{source_input_sha[:16]}"
    ):
        raise QueueError("manual-check supplement receipt identity drifted")
    parse_time(receipt.get("recorded_at"), "manual-check supplement recorded_at")
    _int(receipt.get("source_queue_revision"), "manual-check source revision", 0, queue["revision"])
    for field in (
        "source_queue_pre_sha256", "catalog_sha256", "lineage_sha256",
        "union_first_plan_sha256", "previous_registry_result_sha256",
        "settlement_result_sha256",
    ):
        _sha_or_none(receipt.get(field), f"manual-check receipt {field}")
    if (
        receipt.get("queue_id") != queue.get("queue_id")
        or receipt.get("run_id") != queue.get("run_id")
        or receipt.get("catalog_sha256") != queue.get("catalog_sha256")
        or receipt.get("lineage_sha256") != manual_check_lineage_sha256(queue)
    ):
        raise QueueError("manual-check supplement Queue lineage drifted")
    receipt_queue_path = Path(_string(
        receipt.get("queue_path"), "manual-check receipt Queue path", limit=4096,
    ))
    if not receipt_queue_path.is_absolute() or (
        queue_path is not None and receipt_queue_path != queue_path
    ):
        raise QueueError("manual-check supplement Queue path drifted")
    registry, settlement = validate_manual_check_source_after_supplement(queue)
    validate_manual_check_registry_discovery(receipt.get("registry_discovery"), queue)
    validate_manual_check_authority_boundary(receipt.get("authority_boundary"))
    memory = receipt.get("memory_settlement")
    if not isinstance(memory, dict) or set(memory) != MANUAL_CHECK_MEMORY_FIELDS:
        raise QueueError("manual-check receipt memory settlement fields mismatch")
    for field in ("portable_digest", "live_digest"):
        digest = memory.get(field)
        if not isinstance(digest, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", digest) is None:
            raise QueueError(f"manual-check receipt {field} is invalid")
    if _int(memory.get("difference_count"), "manual-check receipt difference_count", 0, 100000000) != 6:
        raise QueueError("manual-check receipt difference count drifted")
    classifications = memory.get("classifications")
    if not isinstance(classifications, list) or len(classifications) != 6:
        raise QueueError("manual-check receipt classifications drifted")
    seen: set[str] = set()
    for index, row in enumerate(classifications):
        if not isinstance(row, dict) or set(row) != MANUAL_CHECK_CLASSIFICATION_FIELDS:
            raise QueueError(f"manual-check receipt classification fields mismatch: {index}")
        fingerprint = row.get("relative_path_sha256")
        if (
            not isinstance(fingerprint, str)
            or re.fullmatch(r"sha256:[0-9a-f]{64}", fingerprint) is None
            or fingerprint in seen
        ):
            raise QueueError("manual-check receipt classification fingerprint drifted")
        seen.add(fingerprint)
        for side in ("portable", "live"):
            _manual_check_hash_or_missing(
                row.get(f"{side}_pre_sha256"),
                f"manual-check receipt classification {index} {side} pre-hash",
            )
            _manual_check_optional_int(
                row.get(f"{side}_mode"),
                f"manual-check receipt classification {index} {side} mode",
            )
            _manual_check_optional_int(
                row.get(f"{side}_size"),
                f"manual-check receipt classification {index} {side} size",
            )
        if row.get("classification") not in MANUAL_CHECK_CLASSIFICATIONS:
            raise QueueError("manual-check receipt classification decision drifted")
    if memory.get("union_first_plan_sha256") != receipt.get("union_first_plan_sha256"):
        raise QueueError("manual-check receipt union-first plan binding drifted")
    previous = receipt.get("previous_registry_result")
    if not isinstance(previous, dict) or sha256_bytes(canonical_json(previous)) != receipt.get(
        "previous_registry_result_sha256"
    ):
        raise QueueError("manual-check receipt previous registry result hash drifted")
    previous_record = dict(registry)
    previous_record["status"] = "MANUAL_CHECK"
    validate_result(previous, MANUAL_CHECK_REGISTRY_TASK, previous_record)
    if previous.get("outcome") != "MANUAL_CHECK":
        raise QueueError("manual-check receipt previous registry result must be manual")
    if sha256_bytes(canonical_json(settlement["result"])) != receipt.get("settlement_result_sha256"):
        raise QueueError("manual-check settlement result was changed")
    if registry.get("result") != manual_check_registry_result(receipt):
        raise QueueError("manual-check registry result is not receipt-derived")
    events = [entry for entry in queue["events"] if entry["event"] == MANUAL_CHECK_SUPPLEMENT_EVENT]
    if (
        len(events) != 1
        or events[0].get("task_id") != MANUAL_CHECK_REGISTRY_TASK
        or events[0].get("detail") != manual_check_supplement_event_detail(receipt)
    ):
        raise QueueError("manual-check supplement event binding drifted")


def validate_manual_check_source_after_supplement(
    queue: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate the post-receipt state without treating it as a generic retry."""
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("state") != "PARTIAL"
        or queue.get("current_stage") != "CLOSEOUT"
        or any(record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("manual-check supplement post-state is out of scope")
    registry = queue["tasks"].get(MANUAL_CHECK_REGISTRY_TASK)
    settlement = queue["tasks"].get(MANUAL_CHECK_SETTLEMENT_TASK)
    if not isinstance(registry, dict) or not isinstance(settlement, dict):
        raise QueueError("manual-check supplement task pair is missing")
    if (
        registry["definition"].get("kind") != "agent-inspection"
        or registry["definition"].get("action_class") != "A1"
        or registry.get("status") != "SUCCEEDED"
        or registry.get("attempts") != registry["definition"].get("max_attempts")
        or registry.get("attempts") != 1
        or registry.get("lease") is not None
        or not isinstance(registry.get("result"), dict)
    ):
        raise QueueError("manual-check registry post-state is invalid")
    if (
        settlement["definition"].get("action_class") != "A1"
        or settlement.get("status") != "MANUAL_CHECK"
        or settlement.get("attempts") != settlement["definition"].get("max_attempts")
        or settlement.get("attempts") != 1
        or settlement.get("lease") is not None
        or not isinstance(settlement.get("result"), dict)
    ):
        raise QueueError("manual-check settlement post-state is invalid")
    validate_result(registry["result"], MANUAL_CHECK_REGISTRY_TASK, registry)
    validate_result(settlement["result"], MANUAL_CHECK_SETTLEMENT_TASK, settlement)
    if settlement["result"].get("outcome") != "MANUAL_CHECK":
        raise QueueError("manual-check settlement post-state must remain manual")
    return registry, settlement


def record_manual_check_supplement(
    path: Path, supplement_path: Path, union_first_plan: Path,
    revision: int, expected_queue_sha256: str,
) -> dict[str, Any]:
    """Record one hash-bound A1 receipt without mutating memory, Live, or Current."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    supplement, supplement_sha = read_private_json_with_sha(supplement_path)
    if (
        not isinstance(supplement, dict)
        or set(supplement) != MANUAL_CHECK_SUPPLEMENT_INPUT_FIELDS
        or supplement.get("schema_version") != MANUAL_CHECK_SUPPLEMENT_INPUT_SCHEMA
    ):
        raise QueueError("manual-check supplement input fields or schema mismatch")
    if not union_first_plan.is_absolute():
        raise QueueError("manual-check union-first plan path must be absolute")
    try:
        if union_first_plan.resolve(strict=True) != union_first_plan:
            raise QueueError("manual-check union-first plan path must be canonical")
    except (FileNotFoundError, OSError) as exc:
        raise QueueError("manual-check union-first plan is unavailable") from exc

    def operation(queue: dict[str, Any]) -> None:
        registry, settlement = validate_manual_check_source(queue)
        if queue.get("manual_check_supplements") not in (None, []):
            raise QueueError("manual-check supplement is already recorded")
        binding = supplement.get("queue_binding")
        if not isinstance(binding, dict) or set(binding) != MANUAL_CHECK_QUEUE_BINDING_FIELDS:
            raise QueueError("manual-check supplement Queue binding fields mismatch")
        expected_binding = {
            "queue_id": queue["queue_id"],
            "run_id": queue["run_id"],
            "queue_path": str(path),
            "queue_revision": queue["revision"],
            "queue_pre_sha256": expected_queue_sha256,
            "catalog_sha256": queue["catalog_sha256"],
            "plan_digest": queue.get("plan_digest"),
            "lineage_sha256": manual_check_lineage_sha256(queue),
        }
        if binding != expected_binding:
            raise QueueError("manual-check supplement Queue binding drifted")
        registry_evidence = validate_manual_check_registry_discovery(
            supplement.get("registry_discovery"), queue,
        )
        authority_boundary = validate_manual_check_authority_boundary(
            supplement.get("authority_boundary"),
        )
        memory_settlement = validate_manual_check_memory_settlement(
            supplement.get("memory_settlement"), queue,
        )
        validate_manual_check_union_first_plan(
            union_first_plan, path, queue, expected_queue_sha256, memory_settlement,
        )
        before_statuses = {
            task_id: record["status"] for task_id, record in queue["tasks"].items()
        }
        receipt = {
            "schema_version": MANUAL_CHECK_SUPPLEMENT_SCHEMA,
            "receipt_id": f"manual-check-supplement-{supplement_sha[:16]}",
            "recorded_at": now(),
            "source_queue_revision": queue["revision"],
            "source_queue_pre_sha256": expected_queue_sha256,
            "queue_path": str(path),
            "queue_id": queue["queue_id"],
            "run_id": queue["run_id"],
            "catalog_sha256": queue["catalog_sha256"],
            "lineage_sha256": manual_check_lineage_sha256(queue),
            "plan_digest": queue.get("plan_digest"),
            "supplement_input_sha256": supplement_sha,
            "union_first_plan_sha256": memory_settlement["union_first_plan_sha256"],
            "registry_discovery": registry_evidence,
            "memory_settlement": memory_settlement,
            "authority_boundary": authority_boundary,
            "previous_registry_result": registry["result"],
            "previous_registry_result_sha256": sha256_bytes(canonical_json(registry["result"])),
            "settlement_result_sha256": sha256_bytes(canonical_json(settlement["result"])),
        }
        registry["status"] = "SUCCEEDED"
        registry["result"] = manual_check_registry_result(receipt)
        queue["manual_check_supplements"] = [receipt]
        simulated = json.loads(json.dumps(queue))
        refresh(simulated)
        changed = {
            task_id for task_id, record in simulated["tasks"].items()
            if record["status"] != before_statuses[task_id]
        }
        if changed != {MANUAL_CHECK_REGISTRY_TASK}:
            raise QueueError("manual-check supplement would change an out-of-scope task")
        append_event(
            queue, MANUAL_CHECK_SUPPLEMENT_EVENT, MANUAL_CHECK_REGISTRY_TASK,
            manual_check_supplement_event_detail(receipt),
        )

    return mutate(
        path,
        revision,
        operation,
        expected_queue_sha256=expected_queue_sha256,
        allow_frozen_manual_check_approval_engine=True,
    )[0]


def complete_task(path: Path, task_id: str, result_path: Path, revision: int) -> dict[str, Any]:
    result = read_json(result_path.resolve())
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "RUNNING":
            raise QueueError(f"task is not RUNNING: {task_id}")
        if record["definition"]["kind"] == "command":
            raise QueueError("command tasks can be completed only by execute")
        if task_id == "REMEDIATE-INGEST-FINDINGS":
            raise QueueError("finding ingestion can be completed only by enqueue-findings")
        validated = validate_result(result, task_id, record, queue)
        if validated["outcome"] == "SUCCEEDED":
            if "legacy_a3_no_overwrite_reclaim" in validated:
                raise QueueError("legacy A3 no-overwrite reclaim record is engine-generated only")
            reclaim = legacy_a3_no_overwrite_reclaim_record(
                queue, task_id, record, path,
            )
            if reclaim is not None:
                if "a3_no_overwrite_post_hash_receipt" in validated:
                    raise QueueError("legacy A3 no-overwrite reclaim cannot mix receipt paths")
                validated["legacy_a3_no_overwrite_reclaim"] = reclaim
                validate_legacy_a3_no_overwrite_reclaim(
                    queue, task_id, record, validated, path,
                    require_active_lease=True,
                )
            else:
                validate_a3_no_overwrite_post_hash_receipt(
                    queue, task_id, record, validated, path,
                    require_active_lease=True,
                )
        if task_id == "VERIFY-POST-FRESH-MEMORY-SETTLEMENT":
            if (
                validated["memory_settlement"].get("schema_version")
                not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, FRESH_MEMORY_SETTLEMENT_SCHEMA_V3, FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}
            ):
                raise QueueError(
                    "new fresh memory settlement completion requires schema v2 or explicit v3"
                )
            validate_current_settlement_snapshot(
                queue, validated["memory_settlement"], validated["outcome"],
            )
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE" and validated["outcome"] == "SUCCEEDED":
            settlement = (queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"].get("result") or {}).get("memory_settlement")
            if isinstance(settlement, dict) and settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}:
                validate_current_profile_zip(queue, settlement)
        if task_id == "REMEDIATE-TARGET-BINDINGS" and validated["outcome"] == "SUCCEEDED":
            apply_target_bindings(queue, validated.get("finding_bindings"))
        record["status"] = validated["outcome"]
        record["result"] = validated
        record["lease"] = None
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE" and validated["outcome"] == "SUCCEEDED":
            settle_delegated_current_build_prerequisites(queue)
        if task_id == "REMEDIATE-PLAN" and validated["outcome"] == "SUCCEEDED":
            queue["plan_digest"] = sha256_bytes(canonical_json(validated))
        append_event(queue, "TASK_COMPLETED", task_id, f"outcome={validated['outcome']}")
    return mutate(path, revision, operation)[0]


def validate_approval(
    value: Any, queue: dict[str, Any], task_id: str, *, queue_path: Path | None = None,
) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != APPROVAL_SCHEMA or value.get("task_id") != task_id:
        raise QueueError("approval schema or task_id mismatch")
    base_fields = {"schema_version", "task_id", "decision", "approver", "rationale", "queue_id", "catalog_sha256", "target_mode", "binding_revision", "plan_digest", "target_bindings_digest", "issued_at", "sensitive_data_included", "raw_session_content_included"}
    finding_fields = {"audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"}
    build_fields = {"target_realpaths", "current_pre_hashes"}
    record = queue["tasks"][task_id]
    definition = record["definition"]
    binding = remediation_binding(definition)
    phase_binding = definition.get("phase_slice_binding")
    phase_fields = {
        "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
        "slice_plan_digest", "slice_prehash_digest", "target_realpaths",
        "current_pre_hashes",
    }
    current_contract = (
        queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
        == APPROVAL_CONTRACT_CURRENT
    )
    remediation_engine_fields = {
        "engine_sha256", "phase_slice_bindings_digest",
    } if current_contract and queue.get("target_mode") == "REMEDIATE" else set()
    bundle_fields = {
        "plan_authorization_bundle_path", "plan_authorization_bundle_sha256",
    } if approval_requires_persisted_plan_bundle(queue, definition) else set()
    binding_fields = (
        {"audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"}
        if isinstance(phase_binding, dict)
        else finding_fields if isinstance(binding, dict) else set()
    )
    expected_fields = (
        base_fields
        | binding_fields
        | (build_fields if task_id == "VERIFY-BUILD-CURRENT-PACKAGE" else set())
        | (phase_fields if isinstance(phase_binding, dict) else set())
        | remediation_engine_fields
        | bundle_fields
        | ({"phase_slices_digest"} if not current_contract and task_id == "REMEDIATE-APPROVAL-GATE" and queue.get("phase_slices_digest") is not None else set())
    )
    allowed_field_sets = {frozenset(expected_fields)}
    if current_contract and task_id == "REMEDIATE-APPROVAL-GATE":
        allowed_field_sets.add(
            frozenset(expected_fields | {"partial_remediation_scope"})
        )
    if isinstance(phase_binding, dict) and "user_action_class" in phase_binding:
        # New bindings expose the label, but historical approval packets bind
        # only the legacy A3/A4 phase.  Both retain the same exact authority.
        allowed_field_sets.add(frozenset(expected_fields | {"user_action_class"}))
    if frozenset(value) not in allowed_field_sets:
        raise QueueError(f"approval fields mismatch: expected {sorted(expected_fields)}")
    if value.get("decision") not in {"approved", "accepted_risk", "not_applicable"}:
        raise QueueError("approval decision is invalid")
    _string(value.get("approver"), "approver", pattern=SLUG)
    _string(value.get("rationale"), "rationale")
    if value.get("queue_id") != queue["queue_id"] or value.get("catalog_sha256") != queue["catalog_sha256"] or value.get("target_mode") != queue["target_mode"]:
        raise QueueError("approval authority binding mismatch")
    if value.get("target_bindings_digest") != queue.get("target_bindings_digest"):
        raise QueueError("approval target binding digest mismatch")
    if value.get("binding_revision") != queue["revision"]:
        raise QueueError("approval revision binding mismatch")
    if remediation_engine_fields:
        validate_remediation_approval_engine_binding(value, queue)
    if bundle_fields:
        bundle_path = value.get("plan_authorization_bundle_path")
        if not isinstance(bundle_path, str) or queue_path is None:
            raise QueueError("approval bundle path requires the bound Queue path")
        validate_persisted_plan_bundle(
            Path(bundle_path), value.get("plan_authorization_bundle_sha256"),
            queue, queue_path,
        )
    parse_time(value.get("issued_at"), "approval.issued_at")
    if value.get("sensitive_data_included") is not False or value.get("raw_session_content_included") is not False:
        raise QueueError("approval must exclude sensitive and raw session data")
    if task_id == "REMEDIATE-APPROVAL-GATE":
        validate_current_lineage(queue)
        actionable = [
            binding
            for _, binding in selected_actionable_finding_records(queue).values()
        ]
        if any(item.get("targets_bound") is not True for item in actionable):
            raise QueueError("remediation plan cannot be approved before all actionable targets are frozen")
        if current_contract:
            partial_scope = value.get("partial_remediation_scope")
            phase_sliced_parent_ids = {
                binding.get("parent_finding_id")
                for binding in queue.get("phase_slice_bindings", [])
                if isinstance(binding, dict)
            }
            if partial_scope is not None:
                validate_partial_remediation_scope(partial_scope, queue)
            else:
                if any(
                    item.get("finding_action") == "approval_required"
                    and item.get("finding_id") not in phase_sliced_parent_ids
                    for item in actionable
                ):
                    raise QueueError("approval-required Finding must have immutable A3/A4 phase-slice-binding-v1 children")
            validate_phase_slice_state(queue)
        elif queue.get("phase_slices_digest") is not None:
            if value.get("phase_slices_digest") != queue.get("phase_slices_digest"):
                raise QueueError("approval phase slice digest mismatch")
            if phase_slice_digest(queue) != queue.get("phase_slices_digest"):
                raise QueueError("phase slice digest drift before approval")
    if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
        expected_targets = [str((Path(queue["project_root"]) / relative).resolve()) for relative in CURRENT_PACKAGE_TARGETS]
        if value.get("target_realpaths") != expected_targets:
            raise QueueError("Current build approval must bind exactly the six Current delivery targets")
        prehashes = value.get("current_pre_hashes")
        if not isinstance(prehashes, dict) or set(prehashes) != set(expected_targets):
            raise QueueError("Current build approval pre-hashes must cover all exact targets")
        for target in expected_targets:
            if prehashes[target] != sha256_path(Path(target)):
                raise QueueError(f"Current build approval pre-hash drift: {target}")
    if isinstance(binding, dict) and not isinstance(phase_binding, dict):
        validate_current_lineage(queue)
        validate_current_prehashes(binding)
        for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"):
            if value.get(field) != binding.get(field):
                raise QueueError(f"approval finding binding mismatch: {field}")
        if value.get("plan_digest") != queue.get("plan_digest"):
            raise QueueError("Finding approval plan_digest mismatch")
    if isinstance(phase_binding, dict):
        validate_current_lineage(queue)
        validate_current_prehashes(phase_binding)
        for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key"):
            if value.get(field) != phase_binding.get(field):
                raise QueueError(f"approval phase slice lineage mismatch: {field}")
        if value.get("plan_digest") != queue.get("plan_digest"):
            raise QueueError("phase-slice approval plan_digest mismatch")
        for field in (
            "parent_finding_id", "slice_id", "phase", "parent_binding_digest",
            "slice_plan_digest", "slice_prehash_digest",
        ):
            if value.get(field) != phase_binding.get(field):
                raise QueueError(f"approval phase slice binding mismatch: {field}")
        if (
            value.get("target_realpaths") != phase_binding.get("target_realpaths")
            or value.get("current_pre_hashes") != phase_binding.get("current_pre_hashes")
            or value.get("phase_slice_bindings_digest")
            != queue.get("phase_slice_bindings_digest")
        ):
            raise QueueError("approval phase slice target or digest mismatch")
        if value.get("phase") != definition.get("action_class"):
            raise QueueError("approval phase slice action class mismatch")
        translated_user_action = user_facing_action_for_legacy_phase(
            value.get("phase"), value.get("user_action_class"),
            label="approval phase slice",
        )
        if (
            "user_action_class" in phase_binding
            and translated_user_action != phase_binding.get("user_action_class")
        ):
            raise QueueError("approval user-facing action class mismatch")
    if task_id == "REMEDIATE-APPROVAL-GATE" and value.get("plan_digest") != queue.get("plan_digest"):
        raise QueueError("approval plan_digest mismatch")
    return value


def approve_task(path: Path, task_id: str, approval_path: Path, revision: int) -> dict[str, Any]:
    approval = read_json(approval_path.resolve())
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "WAITING_APPROVAL" or record["definition"]["action_class"] not in {"A3", "A4"}:
            raise QueueError(f"task is not waiting for approval: {task_id}")
        parent_binding = record["definition"].get("finding_binding")
        if (
            queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
            == APPROVAL_CONTRACT_CURRENT
            and isinstance(parent_binding, dict)
            and parent_binding.get("finding_action") == "approval_required"
        ):
            raise QueueError("approval-required parent Finding must be approved only through phase-slice children")
        validated = validate_approval(approval, queue, task_id, queue_path=path)
        record["approval"] = validated
        if validated["decision"] == "not_applicable":
            if record["definition"].get("required") is not False:
                raise QueueError("required A3/A4 task cannot be approved as not_applicable")
            record["status"] = "SKIPPED"
        elif (remediation_binding(record["definition"]) or {}).get("finding_action") == "accepted_risk":
            if validated["decision"] != "accepted_risk":
                raise QueueError("accepted-risk finding requires accepted_risk decision")
            record["status"] = "SKIPPED"
        elif record["definition"]["kind"] == "approval-gate":
            record["status"] = "SUCCEEDED"
            record["result"] = {"schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SUCCEEDED", "redacted_summary": "Bound remediation plan approved.", "evidence_refs": [], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": False}
        else:
            record["status"] = "READY"
        append_event(queue, "TASK_APPROVED", task_id, f"decision={validated['decision']}")
    return mutate(path, revision, operation)[0]


def handler_argv(queue: dict[str, Any], task_id: str, queue_path: Path | None = None) -> list[str]:
    record = queue["tasks"].get(task_id)
    if not record or record["definition"].get("kind") != "command":
        raise QueueError(f"task is not an allowlisted command: {task_id}")
    handler = record["definition"].get("handler")
    builder = HANDLER_BUILDERS.get(handler)
    if builder is None:
        raise QueueError(f"unknown handler: {handler}")
    argv = builder(Path(queue["project_root"]), queue)
    settlement = (queue.get("tasks", {}).get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT", {}).get("result") or {}).get("memory_settlement")
    if task_id == "VERIFY-RUNTIME-PARITY" and isinstance(settlement, dict) and settlement.get("schema_version") in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}:
        if queue_path is None:
            raise QueueError("v3 runtime parity requires its exact Queue path")
        argv.extend(["--current-memory-profile-queue", str(queue_path.absolute())])
    if not argv or any(not isinstance(item, str) or not item for item in argv):
        raise QueueError("handler produced invalid argv")
    return argv


def has_execute_receipt(
    queue: dict[str, Any], task_id: str, outcome: str,
) -> bool:
    """Confirm that execute persisted its terminal, redacted receipt."""
    record = queue.get("tasks", {}).get(task_id)
    if not isinstance(record, dict):
        return False
    result = record.get("result")
    evidence = record.get("command_evidence")
    return (
        record.get("status") == outcome
        and record.get("lease") is None
        and isinstance(result, dict)
        and result.get("schema_version") == RESULT_SCHEMA
        and result.get("task_id") == task_id
        and result.get("outcome") == outcome
        and isinstance(evidence, dict)
        and isinstance(evidence.get("error_class"), str) == (outcome == "FAILED")
        and isinstance(evidence.get("error_code"), str) == (outcome == "FAILED")
    )


def validate_exact14_manifest_receipt(
    queue: dict[str, Any], stdout: bytes,
) -> dict[str, Any]:
    try:
        receipt = strict_json_text(stdout.decode("utf-8"), "exact14 manifest receipt")
    except QueueError as exc:
        raise QueueError("exact14 receipt parse failed", error_class="validation", error_code="MANIFEST14_RECEIPT_PARSE") from exc
    required = {
        "schema_version", "status", "plan_id", "plan_digest",
        "authorization_sha256", "queue_binding", "target_count", "targets",
        "rollback_used", "legacy_deleted", "extra_outputs",
    }
    if (
        not isinstance(receipt, dict) or set(receipt) != required
        or receipt.get("schema_version") != "paishu-ceo-agent/exact14-manifest-receipt-v1"
        or receipt.get("status") != "applied" or receipt.get("target_count") != 14
        or receipt.get("rollback_used") is not False
        or receipt.get("legacy_deleted") is not False
        or receipt.get("extra_outputs") != 0
    ):
        raise QueueError("exact14 receipt invalid", error_class="validation", error_code="MANIFEST14_RECEIPT_INVALID")
    binding = receipt.get("queue_binding") or {}
    if (
        binding.get("queue_id") != queue["queue_id"]
        or binding.get("catalog_sha256") != queue["catalog_sha256"]
        or binding.get("audit_id") != queue["audit_lineage"]["audit_id"]
        or binding.get("artifact_set_sha256") != queue["audit_lineage"]["artifact_set_sha256"]
        or binding.get("task_id") != "REMEDIATE-REFRESH-MANIFESTS"
    ):
        raise QueueError("exact14 receipt Queue binding drift", error_class="validation", error_code="MANIFEST14_RECEIPT_QUEUE_DRIFT")
    rows = receipt.get("targets")
    expected = {str(Path(queue["project_root"]) / item) for item in MANIFEST_EXACT14_RELATIVE_TARGETS}
    if not isinstance(rows, list) or {row.get("path") for row in rows if isinstance(row, dict)} != expected:
        raise QueueError("exact14 receipt target set drift", error_class="validation", error_code="MANIFEST14_RECEIPT_TARGET_DRIFT")
    for row in rows:
        path = Path(row["path"])
        if (
            set(row) != {"path", "pre_sha256", "post_sha256", "mode"}
            or path.is_symlink() or not path.is_file()
            or sha256_file(path) != row["post_sha256"]
            or stat.S_IMODE(path.stat().st_mode) != row["mode"]
        ):
            raise QueueError("exact14 receipt post-state drift", error_class="validation", error_code="MANIFEST14_RECEIPT_POSTSTATE_DRIFT")
    if (Path(queue["project_root"]) / "00_RUNTIME_GOVERNANCE/skills/installed-by-route").exists():
        raise QueueError("exact14 legacy path appeared", error_class="validation", error_code="MANIFEST14_LEGACY_PATH_APPEARED")
    return receipt


def recover_post_exact14_finalization(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Atomically settle an already-applied exact14 transaction without rerun."""
    path = path.resolve()
    authorization_path = authorization_path.resolve()
    queue, queue_sha = read_private_json_with_sha(path)
    authorization, _ = read_private_json_with_sha(authorization_path)
    if not isinstance(authorization, dict) or set(authorization) != POST_EXACT14_RECOVERY_FIELDS:
        raise QueueError("post-exact14 recovery authorization fields mismatch")
    if (
        authorization.get("schema_version") != POST_EXACT14_RECOVERY_SCHEMA
        or authorization.get("operation") != POST_EXACT14_RECOVERY_OPERATION
        or authorization.get("decision") != "approved"
        or authorization.get("no_generator_rerun") is not True
        or authorization.get("mutation_authority") is not False
        or authorization.get("target_mutation_authority") is not False
        or authorization.get("sensitive_data_included") is not False
        or authorization.get("raw_session_content_included") is not False
    ):
        raise QueueError("post-exact14 recovery authorization boundary mismatch")
    if (
        queue_sha != expected_queue_sha256
        or queue.get("revision") != expected_revision
        or authorization.get("queue_sha256") != queue_sha
        or authorization.get("queue_revision") != expected_revision
        or authorization.get("queue_id") != queue.get("queue_id")
        or authorization.get("run_id") != queue.get("run_id")
        or authorization.get("queue_path") != str(path)
        or authorization.get("task_id") != DELEGATED_EXACT14_TASK_ID
        or authorization.get("engine_sha256") != engine_sha256()
        or authorization.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
        or authorization.get("artifact_set_sha256") != (queue.get("audit_lineage") or {}).get("artifact_set_sha256")
        or authorization.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
        or authorization.get("plan_digest") != queue.get("plan_digest")
        or authorization.get("target_bindings_digest") != queue.get("target_bindings_digest")
        or authorization.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
    ):
        raise QueueError("post-exact14 recovery Queue lineage drift")
    record = queue.get("tasks", {}).get(DELEGATED_EXACT14_TASK_ID)
    lease = record.get("lease") if isinstance(record, dict) else None
    if (
        not isinstance(record, dict)
        or record.get("status") != "RUNNING"
        or record.get("attempts") != 1
        or record.get("result") is not None
        or record.get("command_evidence") is not None
        or not isinstance(lease, dict)
        or sha256_bytes(lease.get("token", "").encode("utf-8"))
        != authorization.get("lease_token_sha256")
        or lease.get("expires_at") != authorization.get("lease_expires_at")
        or parse_time(lease.get("expires_at"), "post-exact14 lease expiry")
        >= dt.datetime.now(dt.timezone.utc)
    ):
        raise QueueError("post-exact14 recovery requires the exact expired RUNNING lease")
    plan_path = Path(_string(authorization.get("exact14_plan_path"), "exact14 plan path", limit=4096))
    exact_authorization_path = Path(_string(authorization.get("exact14_authorization_path"), "exact14 authorization path", limit=4096))
    plan, plan_sha = read_private_json_with_sha(plan_path.resolve())
    exact_authorization, exact_authorization_sha = read_private_json_with_sha(
        exact_authorization_path.resolve()
    )
    if (
        plan_sha != authorization.get("exact14_plan_sha256")
        or exact_authorization_sha != authorization.get("exact14_authorization_sha256")
        or plan.get("plan_digest") != "e554ea6c5edcc9a6d0598517829fadf765e23f4095f7d860c2a05c588a2fe1e5"
        or (plan.get("queue_binding") or {}).get("target_set_digest")
        != authorization.get("target_set_digest")
        or exact_authorization.get("plan_sha256") != plan_sha
        or exact_authorization.get("queue_binding") != plan.get("queue_binding")
    ):
        raise QueueError("post-exact14 recovery plan or authorization drift")
    poststates = authorization.get("poststates")
    if not isinstance(poststates, list) or len(poststates) != 14:
        raise QueueError("post-exact14 recovery requires fourteen poststates")
    expected_rows = []
    for target in plan.get("targets", []):
        target_path = Path(plan["project_root"]) / target["relative_path"]
        expected_rows.append({
            "path": str(target_path), "pre_sha256": target["pre_sha256"],
            "post_sha256": sha256_file(target_path), "mode": target["pre_mode"],
        })
    if poststates != expected_rows:
        raise QueueError("post-exact14 recovery poststate drift")
    receipt = {
        "schema_version": "paishu-ceo-agent/exact14-manifest-receipt-v1",
        "status": "applied", "plan_id": plan["plan_id"],
        "plan_digest": plan["plan_digest"],
        "authorization_sha256": exact_authorization_sha,
        "queue_binding": plan["queue_binding"], "target_count": 14,
        "targets": expected_rows, "rollback_used": False,
        "legacy_deleted": False, "extra_outputs": 0,
    }
    stdout = (json.dumps(receipt, sort_keys=True) + "\n").encode("utf-8")
    if sha256_bytes(stdout) != authorization.get("stdout_sha256"):
        raise QueueError("post-exact14 recovery stdout hash drift")
    validate_exact14_manifest_receipt(queue, stdout)
    candidate = json.loads(json.dumps(queue))
    recovered = candidate["tasks"][DELEGATED_EXACT14_TASK_ID]
    recovered["status"] = "SUCCEEDED"
    recovered["lease"] = None
    recovered["command_evidence"] = {
        "handler": DELEGATED_EXACT14_HANDLER, "exit_code": 0,
        "stdout_bytes": len(stdout), "stderr_bytes": 0,
        "stdout_sha256": authorization["stdout_sha256"],
        "stderr_sha256": sha256_bytes(b""),
        "argv": handler_argv(queue, DELEGATED_EXACT14_TASK_ID),
        "finding_signal": False,
    }
    recovered["result"] = {
        "schema_version": RESULT_SCHEMA, "task_id": DELEGATED_EXACT14_TASK_ID,
        "outcome": "SUCCEEDED", "redacted_summary": "Recovered the already-applied exact14 receipt without rerunning the generator.",
        "evidence_refs": [f"exact14-plan:{plan_sha}", f"exact14-authorization:{exact_authorization_sha}"],
        "sensitive_data_included": False, "raw_session_content_included": False,
        "runtime_mutation": True,
    }
    settle_delegated_fixed_task_prerequisites(candidate, receipt)
    append_event(
        candidate, "POST_EXACT14_FINALIZATION_RECOVERED",
        DELEGATED_EXACT14_TASK_ID,
        f"plan={plan['plan_id']}; targets=14; generator_rerun=false",
    )
    refresh(candidate)
    candidate["revision"] += 1
    candidate["updated_at"] = now()
    validate_queue_data(candidate, path=path)
    atomic_write(path, candidate)
    return candidate


def execute_task(path: Path, task_id: str, revision: int) -> dict[str, Any]:
    queue = load_queue(path)
    if queue["revision"] != revision:
        raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
    record = queue["tasks"].get(task_id)
    if not record or record["status"] != "READY" or record["definition"]["action_class"] in {"A3", "A4"}:
        raise QueueError("execute requires a READY A1/A2 allowlisted command")
    if record["definition"].get("kind") == "agent-inspection":
        return execute_capability_matrix_inspection(path, task_id, revision)
    argv = handler_argv(queue, task_id, path)
    preflight_handler_argv(queue, task_id, argv, path)
    claimed = claim_task(path, task_id, "queue-engine", record["definition"]["timeout_seconds"], revision)
    timeout = claimed["tasks"][task_id]["definition"]["timeout_seconds"]
    failure_override: tuple[str, str] | None = None
    pending_interrupt: BaseException | None = None
    exact14_receipt: dict[str, Any] | None = None
    try:
        completed = subprocess.run(argv, cwd=claimed["project_root"], shell=False, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False)
        raw_return_code = completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        if (
            raw_return_code == 0
            and claimed["tasks"][task_id]["definition"].get("handler")
            == "generate-runtime-governance-manifests"
        ):
            try:
                exact14_receipt = validate_exact14_manifest_receipt(claimed, stdout)
            except QueueError as exc:
                raw_return_code = 1
                stderr = (stderr or b"") + str(exc).encode("utf-8")
                failure_override = (exc.error_class, exc.error_code)
        if raw_return_code < 0:
            signal_number = abs(raw_return_code)
            return_code = min(255, 128 + signal_number)
            outcome = "FAILED"
            failure_override = ("signal", f"COMMAND_SIGNAL_{signal_number}")
        else:
            return_code = min(255, raw_return_code)
            definition = claimed["tasks"][task_id]["definition"]
            accepted_codes = definition.get("accepted_exit_codes", [0])
            if raw_return_code == 0:
                outcome = "SUCCEEDED"
            elif (
                definition.get("command_semantics") == "collector"
                and raw_return_code in accepted_codes
            ):
                outcome = "MANUAL_CHECK"
            else:
                outcome = "FAILED"
            if raw_return_code > 255:
                failure_override = ("execution", "COMMAND_EXIT_OUT_OF_RANGE")
    except BaseException as exc:
        return_code, error_class, error_code = classify_launch_exception(exc)
        stdout = _exception_stream(getattr(exc, "stdout", None))
        stderr = _exception_stream(getattr(exc, "stderr", None))
        outcome = "FAILED"
        failure_override = (error_class, error_code)
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            pending_interrupt = exc
    lease_token = claimed["tasks"][task_id]["lease"]["token"]
    def finish(current: dict[str, Any]) -> None:
        rec = current["tasks"][task_id]
        rec["status"] = outcome
        rec["lease"] = None
        handler = rec["definition"]["handler"]
        evidence = {
            "handler": handler, "exit_code": return_code,
            "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
            "stdout_sha256": sha256_bytes(stdout), "stderr_sha256": sha256_bytes(stderr),
        }
        if outcome in {"SUCCEEDED", "MANUAL_CHECK"}:
            evidence["argv"] = argv
            evidence["finding_signal"] = (
                rec["definition"].get("command_semantics") == "collector"
                and return_code != 0
            )
        else:
            error_class, error_code = failure_override or classify_command_failure(
                handler, return_code,
            )
            evidence["error_class"] = error_class
            evidence["error_code"] = error_code
        rec["command_evidence"] = evidence
        rec["result"] = {"schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": outcome, "redacted_summary": f"Allowlisted handler exited with code {return_code}.", "evidence_refs": [], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": task_id == "REMEDIATE-REFRESH-MANIFESTS" and outcome == "SUCCEEDED"}
        if outcome == "SUCCEEDED" and task_id == DELEGATED_EXACT14_TASK_ID:
            if exact14_receipt is None:
                raise QueueError("exact14 success lacks the strict parsed receipt")
            if any(
                isinstance((record.get("result") or {}).get("delegated_fixed_task_prerequisite"), dict)
                for record in current.get("tasks", {}).values()
            ):
                settle_delegated_fixed_task_prerequisites(current, exact14_receipt)
        if outcome == "SUCCEEDED" and task_id == "AUDIT-VALIDATE-ARTIFACTS":
            lineage = _audit_lineage(Path(current["audit_directory"]).resolve())
            current["audit_lineage"] = lineage
            current["finding_snapshot_sha256"] = lineage["artifact_hashes"]["FINDINGS.jsonl"]
        if outcome == "SUCCEEDED" and rec["definition"].get("handler") == "validate-post-audit-artifacts":
            current["post_audit_lineage"] = _audit_lineage(Path(current["post_audit_directory"]).resolve())
        append_event(current, "COMMAND_COMPLETED", task_id, f"handler={rec['definition']['handler']}; exit_code={return_code}; outcome={outcome}")
    try:
        finished_state = mutate_owned_lease(path, task_id, lease_token, finish)[0]
        if not has_execute_receipt(finished_state, task_id, outcome):
            raise QueueError("command finalization did not persist a terminal receipt")
    except BaseException as exc:
        # A post-claim validator, lineage, or filesystem failure must not leave
        # a durable RUNNING lease behind.  This fallback writes only stable
        # classifications and hashes; exception text is deliberately omitted.
        final_code, final_class, final_error = classify_launch_exception(exc)

        def fail_closed(current: dict[str, Any]) -> None:
            rec = current["tasks"][task_id]
            rec["status"] = "FAILED"
            rec["lease"] = None
            handler = rec["definition"]["handler"]
            rec["command_evidence"] = {
                "handler": handler,
                "exit_code": final_code,
                "stdout_bytes": len(stdout),
                "stderr_bytes": len(stderr),
                "stdout_sha256": sha256_bytes(stdout),
                "stderr_sha256": sha256_bytes(stderr),
                "error_class": final_class,
                "error_code": final_error,
            }
            rec["result"] = {
                "schema_version": RESULT_SCHEMA,
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": "Allowlisted command finalization failed.",
                "evidence_refs": [],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": False,
            }
            append_event(
                current, "COMMAND_FINALIZATION_FAILED", task_id,
                f"handler={handler}; error_class={final_class}; error_code={final_error}",
            )

        failed_state = mutate_owned_lease(path, task_id, lease_token, fail_closed)[0]
        if not has_execute_receipt(failed_state, task_id, "FAILED"):
            raise QueueError("command failure finalization did not persist a terminal receipt")
        if pending_interrupt is not None:
            raise pending_interrupt
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise exc
        return failed_state
    if pending_interrupt is not None:
        raise pending_interrupt
    return finished_state


def execute_capability_matrix_inspection(
    path: Path, task_id: str, revision: int,
) -> dict[str, Any]:
    """Execute the fixed capability validator and persist one terminal receipt."""
    queue = load_queue(path)
    if queue["revision"] != revision:
        raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
    record = queue["tasks"].get(task_id)
    if (
        not record
        or record["status"] != "READY"
        or record["definition"].get("action_class") not in {"A1", "A2"}
    ):
        raise QueueError("capability inspection requires a READY A1/A2 task")
    argv = capability_matrix_argv(queue, task_id)
    preflight_capability_matrix_argv(queue, task_id, argv)
    claimed = claim_task(
        path, task_id, "queue-engine",
        record["definition"]["timeout_seconds"], revision,
    )
    timeout = claimed["tasks"][task_id]["definition"]["timeout_seconds"]
    stdout = b""
    stderr = b""
    return_code = 125
    failure_override: tuple[str, str] | None = None
    pending_interrupt: BaseException | None = None
    try:
        completed = run_capability_matrix_process(
            argv, cwd=claimed["project_root"], timeout=timeout,
        )
        raw_return_code = completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        if raw_return_code < 0:
            signal_number = abs(raw_return_code)
            return_code = min(255, 128 + signal_number)
            outcome = "FAILED"
            failure_override = ("signal", f"COMMAND_SIGNAL_{signal_number}")
        else:
            receipt, failure_override, return_code = validate_capability_matrix_output(
                raw_return_code, stdout,
            )
            outcome = "SUCCEEDED" if receipt is not None and failure_override is None else "FAILED"
    except BaseException as exc:
        return_code, error_class, error_code = classify_launch_exception(exc)
        stdout = _exception_stream(getattr(exc, "stdout", None))
        stderr = _exception_stream(getattr(exc, "stderr", None))
        outcome = "FAILED"
        failure_override = (error_class, error_code)
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            pending_interrupt = exc
    lease_token = claimed["tasks"][task_id]["lease"]["token"]

    def finish(current: dict[str, Any]) -> None:
        rec = current["tasks"][task_id]
        rec["status"] = outcome
        rec["lease"] = None
        evidence = {
            "handler": "capability-matrix-inspection",
            "exit_code": return_code,
            "stdout_bytes": len(stdout),
            "stderr_bytes": len(stderr),
            "stdout_sha256": sha256_bytes(stdout),
            "stderr_sha256": sha256_bytes(stderr),
        }
        if outcome == "FAILED":
            error_class, error_code = failure_override or (
                "validator", "CAPABILITY_MATRIX_EXECUTION_FAILED",
            )
            evidence["error_class"] = error_class
            evidence["error_code"] = error_code
        rec["command_evidence"] = evidence
        rec["result"] = {
            "schema_version": RESULT_SCHEMA,
            "task_id": task_id,
            "outcome": outcome,
            "redacted_summary": f"Capability inspection exited with code {return_code}.",
            "evidence_refs": ["CAPABILITY_MATRIX_PROCESS_RECEIPT"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        append_event(current, "CAPABILITY_INSPECTION_COMPLETED", task_id, f"exit_code={return_code}")

    try:
        finished_state = mutate_owned_lease(path, task_id, lease_token, finish)[0]
        if not has_execute_receipt(finished_state, task_id, outcome):
            raise QueueError("capability inspection did not persist a terminal receipt")
    except BaseException as exc:
        final_code, final_class, final_error = classify_launch_exception(exc)

        def fail_closed(current: dict[str, Any]) -> None:
            rec = current["tasks"][task_id]
            rec["status"] = "FAILED"
            rec["lease"] = None
            rec["command_evidence"] = {
                "handler": "capability-matrix-inspection",
                "exit_code": final_code,
                "stdout_bytes": len(stdout),
                "stderr_bytes": len(stderr),
                "stdout_sha256": sha256_bytes(stdout),
                "stderr_sha256": sha256_bytes(stderr),
                "error_class": final_class,
                "error_code": final_error,
            }
            rec["result"] = {
                "schema_version": RESULT_SCHEMA,
                "task_id": task_id,
                "outcome": "FAILED",
                "redacted_summary": "Capability inspection finalization failed.",
                "evidence_refs": ["CAPABILITY_MATRIX_PROCESS_RECEIPT"],
                "sensitive_data_included": False,
                "raw_session_content_included": False,
                "runtime_mutation": False,
            }
            append_event(
                current, "CAPABILITY_INSPECTION_FINALIZATION_FAILED", task_id,
                f"error_class={final_class}; error_code={final_error}",
            )

        failed_state = mutate_owned_lease(path, task_id, lease_token, fail_closed)[0]
        if not has_execute_receipt(failed_state, task_id, "FAILED"):
            raise QueueError("capability inspection failure did not persist a terminal receipt")
        if pending_interrupt is not None:
            raise pending_interrupt
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise exc
        return failed_state
    if pending_interrupt is not None:
        raise pending_interrupt
    return finished_state


def restore_retry_runtime_hashes(queue: dict[str, Any]) -> dict[str, str]:
    """Hash every source/target surface the restore dry-run is allowed to inspect."""
    project = Path(queue["project_root"]).resolve()
    home = Path.home().resolve()
    targets = {
        "portable_skills": project / "portable-runtime/.codex/skills",
        "portable_memories": project / "portable-runtime/.codex/memories",
        "portable_agents": project / "portable-runtime/.codex/agents",
        "portable_agent_skills": project / "portable-runtime/.agents/skills",
        "runtime_version": project / "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
        "restore_script": project / "scripts/restore_on_new_mac.sh",
        "live_skills": home / ".codex/skills",
        "live_memories": home / ".codex/memories",
        "live_agents": home / ".codex/agents",
        "live_agent_skills": home / ".agents/skills",
        "live_runtime_prompt": home / ".codex/AGENTS.md",
    }
    return {label: sha256_path(path) for label, path in targets.items()}


def validate_restore_retry_candidate(queue: dict[str, Any], revision: int) -> dict[str, Any]:
    if queue.get("revision") != revision:
        raise QueueError(
            f"stale revision: expected {revision}, current {queue.get('revision')}",
            error_class="state",
            error_code="RESTORE_RETRY_STALE_REVISION",
        )
    record = queue.get("tasks", {}).get("VERIFY-RESTORE")
    if (
        not isinstance(record, dict)
        or record.get("status") not in {"FAILED", "BLOCKED"}
        or record.get("lease") is not None
        or record.get("definition", {}).get("kind") != "command"
        or record.get("definition", {}).get("handler") != "verify-restored-runtime"
    ):
        raise QueueError(
            "restore retry requires one failed or blocked unleased VERIFY-RESTORE task",
            error_class="state",
            error_code="RESTORE_RETRY_STATE_INVALID",
        )
    if record["attempts"] >= record["definition"]["max_attempts"]:
        raise QueueError(
            "restore retry budget exhausted",
            error_class="state",
            error_code="RESTORE_RETRY_BUDGET_EXHAUSTED",
        )
    return record


def _retry_task_after_preflight(
    path: Path,
    task_id: str,
    revision: int,
    *,
    restore_runtime_snapshot: dict[str, str] | None = None,
) -> dict[str, Any]:
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] not in {"FAILED", "BLOCKED"}:
            raise QueueError("only FAILED/BLOCKED tasks may be retried")
        if record["attempts"] >= record["definition"]["max_attempts"]:
            raise QueueError("task retry budget exhausted")
        if task_id == "VERIFY-RESTORE":
            if restore_runtime_snapshot is None:
                raise QueueError(
                    "VERIFY-RESTORE retry requires the dedicated zero-write preflight",
                    error_class="restore",
                    error_code="RESTORE_RETRY_PREFLIGHT_REQUIRED",
                )
            if restore_retry_runtime_hashes(queue) != restore_runtime_snapshot:
                raise QueueError(
                    "restore retry preflight became stale before Queue mutation",
                    error_class="restore",
                    error_code="RESTORE_RETRY_PREFLIGHT_STALE",
                )
        record["result"] = None
        record["command_evidence"] = None
        record["lease"] = None
        if record["definition"]["action_class"] in {"A3", "A4"}:
            record["approval"] = None
            record["status"] = "WAITING_APPROVAL"
        else:
            record["status"] = "PENDING"
        unblocked = 0
        changed = True
        while changed:
            changed = False
            for candidate in queue["tasks"].values():
                if candidate["status"] != "BLOCKED":
                    continue
                dependencies = candidate["definition"]["depends_on"] + candidate.get(
                    "dynamic_depends_on", []
                )
                dependency_states = [
                    queue["tasks"][dependency]["status"] for dependency in dependencies
                ]
                if any(state in DEPENDENCY_FAILURE for state in dependency_states):
                    continue
                candidate["status"] = "PENDING"
                candidate["result"] = None
                candidate["lease"] = None
                unblocked += 1
                changed = True
        append_event(
            queue,
            "TASK_RETRY_REQUESTED",
            task_id,
            f"explicit retry; unblocked_descendants={unblocked}",
        )
    return mutate(path, revision, operation)[0]


def retry_task(path: Path, task_id: str, revision: int) -> dict[str, Any]:
    if task_id == "VERIFY-RESTORE":
        raise QueueError(
            "VERIFY-RESTORE uses retry-restore and its zero-write union preflight",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_REQUIRED",
        )
    return _retry_task_after_preflight(path, task_id, revision)


def retry_restore_task(path: Path, revision: int) -> dict[str, Any]:
    """Retry VERIFY-RESTORE only after a current, zero-Runtime-write dry-run."""
    queue = load_queue(path)
    record = validate_restore_retry_candidate(queue, revision)
    project = Path(queue["project_root"]).resolve()
    argv = ["bash", str(project / "scripts/restore_on_new_mac.sh"), "--dry-run"]
    preflight_handler_argv(queue, "VERIFY-RESTORE", argv)
    before = restore_retry_runtime_hashes(queue)
    try:
        completed = subprocess.run(
            argv,
            cwd=project,
            shell=False,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=record["definition"]["timeout_seconds"],
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise QueueError(
            "restore retry preflight timed out without changing the Queue",
            error_class="timeout",
            error_code="RESTORE_RETRY_PREFLIGHT_TIMEOUT",
        ) from exc
    except OSError as exc:
        raise QueueError(
            "restore retry preflight could not launch without changing the Queue",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_LAUNCH_FAILED",
        ) from exc
    after = restore_retry_runtime_hashes(queue)
    if after != before:
        raise QueueError(
            "restore retry dry-run changed a governed Runtime surface",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_MUTATED_STATE",
        )
    ready = (
        completed.returncode == 0
        and b"restore_dry_run_ready=1" in completed.stdout
        and b"restore_dry_run_ready=0" not in completed.stdout
    )
    if not ready:
        raise QueueError(
            "restore union preflight is not ready; retry was not consumed",
            error_class="restore",
            error_code="RESTORE_RETRY_PREFLIGHT_NOT_READY",
        )
    return _retry_task_after_preflight(
        path,
        "VERIFY-RESTORE",
        revision,
        restore_runtime_snapshot=after,
    )


def _termination_marker(
    queue: dict[str, Any], queue_path: Path, source_sha256: str, *,
    disposition: str, reason_code: str, authorization_sha256: str,
    approval_evidence_sha256: str,
    preserved_successful_result_hashes: list[dict[str, str]],
    legacy_cancel_recovery: bool = False,
    legacy_authorized_source_revision: int | None = None,
    legacy_authorized_source_queue_sha256: str | None = None,
    legacy_engine_sha256: str | None = None,
    invalid_termination: dict[str, str] | None = None,
    double_expired_a3_terminal_evidence: dict[str, Any] | None = None,
    current_catalog: dict[str, Any] | None = None,
    current_catalog_sha256: str | None = None,
) -> tuple[dict[str, Any], dict[str, str]]:
    if queue.get("termination") is not None:
        raise QueueError("queue already has a termination marker")
    if (
        invalid_termination is None
        and double_expired_a3_terminal_evidence is None
        and any(record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("queue termination requires every lease to be absent")
    if invalid_termination is not None and double_expired_a3_terminal_evidence is not None:
        raise QueueError("queue termination cannot combine invalid-ledger contracts")
    if not legacy_cancel_recovery and queue.get("state") in {"COMPLETE", "CANCELLED"}:
        raise QueueError("completed or cancelled queue cannot be terminated again")
    _string(reason_code, "termination reason_code", pattern=SLUG)
    _sha_or_none(source_sha256, "termination source Queue pre-hash")
    _sha_or_none(authorization_sha256, "termination authorization hash")
    _sha_or_none(approval_evidence_sha256, "termination approval evidence hash")

    source_revision = queue["revision"]
    source_state = queue["state"]
    source_stage = queue["current_stage"]
    source_counts = json.loads(json.dumps(queue["counts"]))
    source_cancel_requested = queue.get("cancel_requested") is True
    source_event_count = len(queue["events"])
    source_stage_count = len(queue["stage_history"])
    created_at = now()
    cancelled_statuses: dict[str, str] = {}
    for task_id, record in queue["tasks"].items():
        if record["status"] in TERMINAL:
            continue
        cancelled_statuses[task_id] = record["status"]
        record["status"] = "CANCELLED"
        record["lease"] = None
    queue["cancel_requested"] = True
    refresh(queue)
    if queue["current_stage"] != source_stage:
        queue["stage_history"].append({
            "stage": queue["current_stage"],
            "entered_at": created_at,
            "revision": source_revision + 1,
        })
    catalog, digest, _ = load_catalog(Path(queue["catalog_path"]))
    if current_catalog is not None or current_catalog_sha256 is not None:
        if current_catalog_sha256 != digest:
            raise QueueError("catalog-drift termination current catalog binding drifted")
    elif digest != queue["catalog_sha256"]:
        raise QueueError("termination catalog drift")
    marker = {
        "schema_version": TERMINATION_SCHEMA,
        "operation": "terminate-queue",
        "disposition": disposition,
        "reason_code": reason_code,
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "queue_path": str(queue_path),
        "source_revision": source_revision,
        "termination_revision": source_revision + 1,
        "source_queue_pre_sha256": source_sha256,
        "source_updated_at": queue["updated_at"],
        "source_state": source_state,
        "source_current_stage": source_stage,
        "source_counts": source_counts,
        "source_cancel_requested": source_cancel_requested,
        "source_task_count": len(queue["tasks"]),
        "source_event_count": source_event_count,
        "source_event_prefix_sha256": sha256_bytes(canonical_json(queue["events"])),
        "source_stage_count": source_stage_count,
        "source_stage_prefix_sha256": sha256_bytes(
            canonical_json(queue["stage_history"][:source_stage_count])
        ),
        "cancelled_task_statuses": cancelled_statuses,
        "catalog_sha256": queue["catalog_sha256"],
        "capability_registry_sha256": capability_registry_sha256(catalog),
        "engine_sha256": engine_sha256(),
        "authorization_sha256": authorization_sha256,
        "approval_evidence_sha256": approval_evidence_sha256,
        **_queue_audit_bindings(queue),
        "preserved_successful_result_hashes": preserved_successful_result_hashes,
        "cancel_revision": source_revision if legacy_cancel_recovery else None,
        "cancel_event_seq": source_event_count if legacy_cancel_recovery else None,
        "legacy_authorized_source_revision": legacy_authorized_source_revision,
        "legacy_authorized_source_queue_sha256": legacy_authorized_source_queue_sha256,
        "legacy_engine_sha256": legacy_engine_sha256,
        "invalid_termination_contract": (
            invalid_termination["invalid_contract"]
            if invalid_termination
            else (
                double_expired_a3_terminal_evidence["invalid_contract"]
                if double_expired_a3_terminal_evidence
                else None
            )
        ),
        "invalid_termination_task_id": (
            invalid_termination["invalid_task_id"] if invalid_termination else None
        ),
        "invalid_termination_lease_expires_at": (
            invalid_termination["invalid_lease_expires_at"] if invalid_termination else None
        ),
        "invalid_termination_lease_token_sha256": (
            invalid_termination["invalid_lease_token_sha256"] if invalid_termination else None
        ),
        "invalid_termination_validation_error_code": (
            invalid_termination["source_validation_error_code"] if invalid_termination else None
        ),
        "double_expired_a3_terminal_evidence": (
            json.loads(json.dumps(double_expired_a3_terminal_evidence))
            if double_expired_a3_terminal_evidence is not None
            else None
        ),
        "verification_completed": False,
        "closeout_completed": False,
        "successor_required": True,
        "legacy_cancel_recovery": legacy_cancel_recovery,
        "created_at": created_at,
    }
    # Capture exact pre-termination source state, not an inference after refresh.
    source = strict_json_text(canonical_json(queue).decode("utf-8"), "termination source clone")
    for task_id, old_status in cancelled_statuses.items():
        source["tasks"][task_id]["status"] = old_status
    source["cancel_requested"] = source_cancel_requested
    source["counts"] = source_counts
    source["current_stage"] = source_stage
    source["state"] = marker["source_state"]
    source["stage_history"] = source["stage_history"][:source_stage_count]
    if (
        invalid_termination is None
        and double_expired_a3_terminal_evidence is None
        and sha256_bytes(canonical_json(source)) != source_sha256
    ):
        raise QueueError("termination source reconstruction failed before write")
    queue["termination"] = marker
    queue["events"].append({
        "seq": source_event_count + 1,
        "timestamp": created_at,
        "event": "QUEUE_CANCELLED" if disposition == "cancelled" else SUPERSEDE_EVENT,
        "task_id": None,
        "detail": termination_event_detail(marker),
    })
    queue["revision"] = source_revision + 1
    queue["updated_at"] = created_at
    return marker, cancelled_statuses


def _validate_legacy_supersede_authorization(
    value: Any, queue: dict[str, Any], queue_path: Path,
) -> list[dict[str, str]]:
    if not isinstance(value, dict) or set(value) != LEGACY_SUPERSEDE_AUTH_FIELDS:
        raise QueueError("legacy supersede authorization fields mismatch")
    if (
        value.get("schema_version") != LEGACY_SUPERSEDE_AUTH_SCHEMA
        or value.get("operation") != LEGACY_SUPERSEDE_OPERATION
    ):
        raise QueueError("legacy supersede authorization schema or operation mismatch")
    if value.get("old_queue_path") != str(queue_path):
        raise QueueError("legacy supersede Queue path binding mismatch")
    if value.get("old_queue_id") != queue.get("queue_id") or value.get("old_run_id") != queue.get("run_id"):
        raise QueueError("legacy supersede Queue/Run binding mismatch")
    authorized_revision = _int(
        value.get("expected_revision"), "legacy expected_revision", 0, 2**63 - 2,
    )
    if queue.get("revision") != authorized_revision + 1:
        raise QueueError("legacy supersede revision lineage mismatch")
    if value.get("expected_state") not in QUEUE_STATES:
        raise QueueError("legacy supersede expected_state is invalid")
    for field in ("old_queue_pre_sha256", "catalog_sha256", "engine_sha256", "approval_evidence_sha256"):
        _sha_or_none(value.get(field), f"legacy supersede {field}")
    for field in (
        "audit_artifact_set_sha256", "plan_digest", "target_bindings_digest",
        "phase_slice_bindings_digest",
    ):
        _sha_or_none(value.get(field), f"legacy supersede {field}")
    if value.get("audit_id") is not None:
        _string(value.get("audit_id"), "legacy supersede audit_id", pattern=SLUG)
    parse_time(value.get("issued_at"), "legacy supersede issued_at")
    summary = _string(value.get("approval_evidence_summary"), "legacy approval evidence summary")
    _string(value.get("supersede_reason"), "legacy supersede reason")
    if value.get("approval_evidence_sha256") != sha256_bytes(summary.encode("utf-8")):
        raise QueueError("legacy approval evidence hash mismatch")
    if (
        value.get("queue_cancel_authority") is not True
        or value.get("fresh_queue_init_authority") is not True
        or value.get("runtime_mutation_authority") is not False
        or value.get("sensitive_data_included") is not False
        or value.get("raw_session_content_included") is not False
    ):
        raise QueueError("legacy supersede authorization authority boundary is invalid")
    event_count = _int(value.get("event_count"), "legacy event_count", 1, 1000000)
    catalog, catalog_digest, _ = load_catalog(Path(queue["catalog_path"]))
    if catalog_digest != queue.get("catalog_sha256"):
        raise QueueError("legacy supersede catalog drift")
    authorized_source = _reconstruct_legacy_authorized_source(
        queue,
        catalog,
        authorized_revision=authorized_revision,
        authorized_queue_sha256=value.get("old_queue_pre_sha256"),
        legacy_engine_sha256=value.get("engine_sha256"),
        expected_state=value.get("expected_state"),
        expected_event_count=event_count,
    )
    expected_bindings = {
        "catalog_sha256": authorized_source.get("catalog_sha256"),
        "audit_id": (authorized_source.get("audit_lineage") or {}).get("audit_id"),
        "audit_artifact_set_sha256": (authorized_source.get("audit_lineage") or {}).get("artifact_set_sha256"),
        "plan_digest": authorized_source.get("plan_digest"),
        "target_bindings_digest": authorized_source.get("target_bindings_digest"),
        "phase_slice_bindings_digest": authorized_source.get("phase_slice_bindings_digest"),
    }
    for field, binding in expected_bindings.items():
        if value.get(field) != binding:
            raise QueueError(f"legacy supersede binding mismatch: {field}")
    if (
        len(queue.get("events", [])) != event_count + 1
        or queue["events"][-1].get("seq") != event_count + 1
        or queue["events"][-1].get("event") != "QUEUE_CANCELLED"
        or queue["events"][-1].get("task_id") is not None
        or queue["events"][-1].get("detail") != "explicit cancellation"
    ):
        raise QueueError("legacy canonical cancel event signature mismatch")
    if (
        queue.get("state") != "CANCELLED"
        or queue.get("current_stage") != "CLOSEOUT"
        or queue.get("cancel_requested") is not True
        or queue.get("termination") is not None
        or any(record.get("status") not in TERMINAL or record.get("lease") is not None for record in queue["tasks"].values())
    ):
        raise QueueError("legacy cancelled Queue is not exact and terminal")
    evidence = value.get("completed_slice_evidence")
    if not isinstance(evidence, list):
        raise QueueError("legacy completed_slice_evidence must be a list")
    preserved: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, item in enumerate(evidence):
        if not isinstance(item, dict) or set(item) != {"task_id", "finding_id", "result_sha256"}:
            raise QueueError(f"legacy completed slice evidence row {index} is invalid")
        task_id = _string(item.get("task_id"), f"legacy slice task {index}", pattern=SLUG)
        finding_id = _string(item.get("finding_id"), f"legacy slice finding {index}", pattern=FINDING_ID)
        digest = _sha_or_none(item.get("result_sha256"), f"legacy slice result {index}")
        record = queue["tasks"].get(task_id)
        binding = (record or {}).get("definition", {}).get("phase_slice_binding") or {}
        if (
            task_id in seen
            or digest is None
            or not record
            or record.get("status") != "SUCCEEDED"
            or record.get("result") is None
            or binding.get("parent_finding_id") != finding_id
        ):
            raise QueueError(f"legacy completed slice evidence drifted: {task_id}")
        seen.add(task_id)
        preserved.append({"task_id": task_id, "result_sha256": digest})
    return _validate_successful_result_hashes(preserved, queue, legacy=True)


def _write_terminated_queue(path: Path, queue: dict[str, Any]) -> dict[str, Any]:
    # Terminal publication is historical validation, not an active queue
    # operation.  In particular, a complete-audit successor may retain the
    # frozen engine identity that created its predecessor link after a later
    # reviewed Portable engine repair.  `validate_queue_termination_source`
    # is the only validation path permitted to supply that identity.
    validate_queue_termination_source(queue, path)
    atomic_write(path, queue)
    return queue


def _write_invalid_lease_terminated_queue(
    path: Path, queue: dict[str, Any],
) -> dict[str, Any]:
    """Publish only the terminal form authorized by the invalid-ledger entrypoint."""
    marker = queue.get("termination")
    if (
        not isinstance(marker, dict)
        or marker.get("invalid_termination_contract")
        != INVALID_LEASE_SUPERSEDE_CONTRACT
        or marker.get("disposition") != "superseded"
        or marker.get("reason_code") != INVALID_LEASE_SUPERSEDE_REASON
    ):
        raise QueueError("invalid-lease terminal publication is not authorized")
    atomic_write(path, queue)
    return queue


def _write_double_expired_a3_terminal_queue(
    path: Path, queue: dict[str, Any],
) -> dict[str, Any]:
    marker = queue.get("termination")
    if (
        not isinstance(marker, dict)
        or marker.get("invalid_termination_contract")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_CONTRACT
        or marker.get("disposition") != "superseded"
        or marker.get("reason_code")
        != DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_REASON
    ):
        raise QueueError("double-expired terminal publication is not authorized")
    validate_queue_data(queue, path=path)
    atomic_write(path, queue)
    return queue


def supersede(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Apply one exact hash-bound supersede to a currently valid Queue."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        validate_queue_termination_source(queue, path)
        if queue["revision"] != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("supersede revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        authorization = validate_supersede_authorization(authorization, queue, path)
        if any(record.get("lease") is not None for record in queue["tasks"].values()):
            raise QueueError("supersede requires a lease-free Queue")
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code="approved-supersede",
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=authorization["preserved_successful_result_hashes"],
        )
        return _write_terminated_queue(path, queue)


def terminate_catalog_drift_successor(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Terminally supersede exactly one clean successor after catalog drift."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("catalog-drift successor termination revision or Queue pre-hash drifted")
        validate_catalog_drift_successor_source(queue, path)
        current_catalog, current_digest, _ = load_catalog(Path(queue["catalog_path"]))
        if current_digest == queue["catalog_sha256"]:
            raise QueueError("catalog-drift successor termination requires current catalog hash mismatch")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        authorization = validate_catalog_drift_successor_termination_authorization(
            authorization, queue, path,
        )
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code=CATALOG_DRIFT_SUCCESSOR_TERMINATION_REASON,
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=successful_result_hashes(queue),
            current_catalog=current_catalog,
            current_catalog_sha256=current_digest,
        )
        # Ordinary validation intentionally rejects catalog drift. This is the
        # only already-authorized terminal publisher that may retain it.
        atomic_write(path, queue)
        return queue


def terminate_invalid_expired_a3_lease(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Terminate one hash-bound invalid ledger; this path never resumes work."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("invalid-lease supersede revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        authorization = validate_invalid_lease_supersede_authorization(
            authorization, queue, path,
        )
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code=INVALID_LEASE_SUPERSEDE_REASON,
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=successful_result_hashes(queue),
            invalid_termination={
                key: authorization[key]
                for key in (
                    "invalid_contract", "invalid_task_id", "invalid_lease_expires_at",
                    "invalid_lease_token_sha256", "source_validation_error_code",
                )
            },
        )
        # The source ledger is deliberately invalid and has already passed the
        # dedicated authorization contract above.  Do not re-run the ordinary
        # completion validator, which requires evidence this path must not invent.
        return _write_invalid_lease_terminated_queue(path, queue)


def terminate_double_expired_a3_terminal_supersede_v1(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Terminally supersede the exact two-lease interrupted A3 source."""
    _sha_or_none(expected_queue_sha256, "expected Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("double-expired terminal revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(
            authorization_path,
        )
        authorization = validate_double_expired_a3_terminal_supersede_authorization(
            authorization, queue, path,
        )
        source = json.loads(json.dumps(queue))
        evidence = {
            field: json.loads(json.dumps(authorization[field]))
            for field in DOUBLE_EXPIRED_A3_TERMINATION_EVIDENCE_FIELDS
        }
        preserved = successful_result_hashes(queue)
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code=DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_REASON,
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=preserved,
            double_expired_a3_terminal_evidence=evidence,
        )
        # Re-sample the immutable source bindings and filesystem post-state
        # immediately before publication.  Any change leaves the source bytes
        # untouched because atomic_write has not yet been reached.
        resampled = double_expired_a3_terminal_supersede_contract(source, path)
        for field in DOUBLE_EXPIRED_A3_TERMINATION_EVIDENCE_FIELDS:
            if resampled.get(field) != evidence.get(field):
                raise QueueError(
                    f"double-expired terminal post-state drifted: {field}"
                )
        return _write_double_expired_a3_terminal_queue(path, queue)


def recover_superseded_cancel(
    path: Path, authorization_path: Path, expected_revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Recover only the exact invalid ledger emitted by the legacy global cancel."""
    _sha_or_none(expected_queue_sha256, "expected legacy Queue SHA-256")
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if queue.get("revision") != expected_revision or current_sha != expected_queue_sha256:
            raise QueueError("legacy recovery revision or Queue pre-hash drifted")
        authorization, authorization_sha = read_private_json_with_sha(authorization_path)
        preserved = _validate_legacy_supersede_authorization(
            authorization, queue, path,
        )
        legacy_context = {
            "legacy_cancel_recovery": True,
            "source_revision": queue["revision"],
            "cancel_event_seq": len(queue["events"]),
            "legacy_authorized_source_revision": authorization["expected_revision"],
            "legacy_authorized_source_queue_sha256": authorization["old_queue_pre_sha256"],
            "legacy_authorized_source_state": authorization["expected_state"],
            "legacy_authorized_event_count": authorization["event_count"],
            "legacy_engine_sha256": authorization["engine_sha256"],
        }
        validate_queue_data(
            queue, path=path, _legacy_cancel_marker=legacy_context,
        )
        _termination_marker(
            queue, path, current_sha,
            disposition="superseded",
            reason_code="legacy-cancel-recovery",
            authorization_sha256=authorization_sha,
            approval_evidence_sha256=authorization["approval_evidence_sha256"],
            preserved_successful_result_hashes=preserved,
            legacy_cancel_recovery=True,
            legacy_authorized_source_revision=authorization["expected_revision"],
            legacy_authorized_source_queue_sha256=authorization["old_queue_pre_sha256"],
            legacy_engine_sha256=authorization["engine_sha256"],
        )
        return _write_terminated_queue(path, queue)


def cancel(path: Path, revision: int, task_id: str | None = None) -> dict[str, Any]:
    if task_id is None:
        with locked(path):
            queue, source_sha = read_private_json_with_sha(path)
            validate_queue_data(queue, path=path)
            if queue["revision"] != revision:
                raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
            envelope = {
                "operation": "cancel",
                "queue_id": queue["queue_id"],
                "run_id": queue["run_id"],
                "queue_path": str(path),
                "binding_revision": revision,
                "queue_pre_sha256": source_sha,
            }
            authority = sha256_bytes(canonical_json(envelope))
            _termination_marker(
                queue, path, source_sha,
                disposition="cancelled",
                reason_code="explicit-cancellation",
                authorization_sha256=authority,
                approval_evidence_sha256=sha256_bytes(b"cli-expected-revision-cancel"),
                preserved_successful_result_hashes=successful_result_hashes(queue),
            )
            return _write_terminated_queue(path, queue)

    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] in TERMINAL:
            raise QueueError("task is missing or already terminal")
        record["status"] = "CANCELLED"
        record["lease"] = None
        append_event(queue, "TASK_CANCELLED", task_id, "explicit cancellation")
    return mutate(path, revision, operation)[0]


def reconcile(path: Path, revision: int, at: dt.datetime | None = None) -> dict[str, Any]:
    at = at or dt.datetime.now(dt.timezone.utc)
    def operation(queue: dict[str, Any]) -> None:
        changed = 0
        for task_id, record in queue["tasks"].items():
            if record["status"] != "RUNNING":
                continue
            lease = record.get("lease") or {}
            if parse_time(lease.get("expires_at"), f"{task_id}.lease.expires_at") > at:
                continue
            if record["attempts"] >= record["definition"]["max_attempts"]:
                record["status"] = "BLOCKED"
            elif record["definition"]["action_class"] in {"A3", "A4"}:
                record["status"] = "WAITING_APPROVAL"
                record["approval"] = None
            else:
                record["status"] = "PENDING"
            record["lease"] = None
            changed += 1
            append_event(queue, "LEASE_EXPIRED", task_id, f"new_status={record['status']}")
        append_event(queue, "QUEUE_RECONCILED", None, f"expired_leases={changed}")
    return mutate(path, revision, operation)[0]


def _audit_lineage(audit: Path) -> dict[str, Any]:
    hashes: dict[str, str] = {}
    for name in EXPECTED_AUDIT_FILES:
        path = audit / name
        if path.is_symlink() or not path.is_file():
            raise QueueError(f"canonical audit artifact missing: {name}")
        hashes[name] = sha256_file(path)
    status = read_json(audit / "G01-G15-STATUS.json")
    audit_id = _string(status.get("audit_id"), "audit_id", pattern=SLUG)
    return {"audit_id": audit_id, "artifact_hashes": hashes, "artifact_set_sha256": sha256_bytes(canonical_json(hashes))}


def _read_findings(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = strict_json_text(line, f"{path}:{number}")
        if not isinstance(row, dict):
            raise QueueError(f"finding row {number} must be an object")
        finding_id = _string(row.get("id"), f"finding[{number}].id", pattern=FINDING_ID)
        domain = row.get("domain")
        if domain not in DOMAINS or not finding_id.startswith(domain + "-"):
            raise QueueError(f"finding[{number}] domain mismatch")
        if row.get("severity") not in SEVERITIES or row.get("status") not in FINDING_STATUSES or row.get("action_class") not in FINDING_ACTIONS:
            raise QueueError(f"finding[{number}] lifecycle fields are invalid")
        for field in ("root_cause", "owner", "recommended_fix", "verification", "scope"):
            _string(row.get(field), f"finding[{number}].{field}")
        rows.append(row)
    if len({row["id"] for row in rows}) != len(rows):
        raise QueueError("duplicate Finding ID")
    return rows


def validate_current_lineage(queue: dict[str, Any]) -> None:
    expected = queue.get("audit_lineage")
    if not expected:
        raise QueueError("remediation has no bound audit lineage")
    current = _audit_lineage(Path(queue["audit_directory"]).resolve())
    if current != expected or sha256_file(Path(queue["audit_directory"]) / "FINDINGS.jsonl") != queue.get("finding_snapshot_sha256"):
        raise QueueError("bound audit artifacts or finding snapshot drifted")


def _fresh_audit_supplement_module() -> Any:
    path = Path(__file__).resolve().with_name("generate_fresh_audit_supplement.py")
    spec = importlib.util.spec_from_file_location("fresh_audit_supplement", path)
    if spec is None or spec.loader is None:
        raise QueueError("fresh audit supplement validator is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _supplement_roots(queue: dict[str, Any]) -> tuple[Path, Path]:
    portable = Path(queue["project_root"]).resolve() / "portable-runtime/.codex/agents"
    live = Path.home() / ".codex/agents"
    return portable, live


def validate_audit_supplements(queue: dict[str, Any]) -> None:
    """Require each append-only supplement to remain current and immutable."""
    supplements = queue.get("audit_supplements", [])
    if not isinstance(supplements, list):
        raise QueueError("audit supplements must be an append-only array")
    seen: set[str] = set()
    portable, live = _supplement_roots(queue)
    module = _fresh_audit_supplement_module() if supplements else None
    for index, row in enumerate(supplements):
        if not isinstance(row, dict) or set(row) != {
            "schema_version", "audit_id", "directory", "artifact_hashes",
            "finding_ids", "target_bindings_digest",
        }:
            raise QueueError(f"audit supplement fields are invalid: {index}")
        if row.get("schema_version") != FRESH_AUDIT_SUPPLEMENT_SCHEMA:
            raise QueueError("audit supplement schema is invalid")
        audit_id = _string(row.get("audit_id"), "audit supplement audit_id", pattern=SLUG)
        if audit_id in seen:
            raise QueueError("duplicate audit supplement id")
        seen.add(audit_id)
        directory = Path(_string(row.get("directory"), "audit supplement directory", limit=4096))
        if not directory.is_absolute() or directory.is_symlink() or not directory.is_dir():
            raise QueueError("audit supplement directory is invalid")
        if audit_id in {(queue.get("audit_lineage") or {}).get("audit_id"), (queue.get("post_audit_lineage") or {}).get("audit_id")}:
            raise QueueError("audit supplement cannot amend a bound lineage")
        try:
            current = module.validate_supplement(queue, directory, portable, live)
        except Exception as exc:
            raise QueueError("audit supplement evidence or lineage drifted") from exc
        if (
            row.get("artifact_hashes") != current["artifact_hashes"]
            or row.get("finding_ids") != current["finding_ids"]
            or row.get("target_bindings_digest") != current["target_bindings_digest"]
        ):
            raise QueueError("audit supplement immutable bindings drifted")


def record_audit_supplement(path: Path, directory: Path, revision: int) -> dict[str, Any]:
    """Append one validated evidence-only supplement to the existing Queue."""
    directory = directory.resolve()
    def operation(queue: dict[str, Any]) -> None:
        if queue["target_mode"] != "REMEDIATE":
            raise QueueError("audit supplement requires a REMEDIATE queue")
        portable, live = _supplement_roots(queue)
        module = _fresh_audit_supplement_module()
        try:
            current = module.validate_supplement(queue, directory, portable, live)
        except Exception as exc:
            raise QueueError("audit supplement rejected before Queue write") from exc
        entry = {
            "schema_version": FRESH_AUDIT_SUPPLEMENT_SCHEMA,
            "audit_id": current["audit_id"],
            "directory": str(directory),
            "artifact_hashes": current["artifact_hashes"],
            "finding_ids": current["finding_ids"],
            "target_bindings_digest": current["target_bindings_digest"],
        }
        supplements = queue.setdefault("audit_supplements", [])
        if any(item.get("audit_id") == entry["audit_id"] for item in supplements if isinstance(item, dict)):
            raise QueueError("audit supplement already recorded")
        supplements.append(entry)
        append_event(queue, "AUDIT_SUPPLEMENT_RECORDED", None, f"audit_id={entry['audit_id']}; findings={len(entry['finding_ids'])}")
    return mutate(path, revision, operation)[0]


def validate_current_prehashes(binding: dict[str, Any]) -> None:
    if binding.get("finding_action") in {"auto_fix_safe", "approval_required"} and binding.get("targets_bound") is not True:
        raise QueueError(f"Finding targets were not frozen by REMEDIATE-TARGET-BINDINGS: {binding.get('finding_id')}")
    for target, expected in binding.get("current_pre_hashes", {}).items():
        path = Path(target)
        actual = sha256_path(path)
        if actual != expected:
            raise QueueError(f"current target pre-hash drift: {target}")
    # This function is used only before claim/action. Completion validates a
    # separate postcondition receipt, because a migration and service restart
    # intentionally change PostgreSQL state and launchd PID.
    validate_resource_bindings(binding.get("resource_bindings", []), sample_current=True)


def validate_legacy_phase_slice_state(queue: dict[str, Any]) -> set[str]:
    """Validate immutable A3/A4 child bindings derived from one parent Finding."""
    parents: dict[str, tuple[str, dict[str, Any]]] = {}
    children: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for task_id, record in queue["tasks"].items():
        definition = record["definition"]
        parent = definition.get("finding_binding")
        child = definition.get("phase_slice_binding")
        if child is not None and parent is not None:
            raise QueueError(f"phase slice cannot carry two bindings: {task_id}")
        if isinstance(parent, dict) and parent.get("phase_sliced") is True:
            finding_id = _string(parent.get("finding_id"), f"{task_id}.finding_id", pattern=FINDING_ID)
            if finding_id in parents or definition.get("required") is not False:
                raise QueueError(f"invalid phase-sliced parent Finding: {task_id}")
            if record["status"] != "SKIPPED" or record.get("approval") is not None or record.get("lease") is not None:
                raise QueueError(f"phase-sliced parent must be terminal without approval: {task_id}")
            slices = parent.get("phase_slices")
            if not isinstance(slices, list) or not slices:
                raise QueueError(f"phase-sliced parent has no child bindings: {task_id}")
            parents[finding_id] = (task_id, parent)
        if child is not None:
            if not isinstance(child, dict):
                raise QueueError(f"invalid phase slice binding: {task_id}")
            finding_id = _string(child.get("parent_finding_id"), f"{task_id}.parent_finding_id", pattern=FINDING_ID)
            slice_id = _string(child.get("slice_id"), f"{task_id}.slice_id", pattern=SLUG)
            phase = child.get("phase")
            if (
                task_id != phase_slice_task_id(finding_id, slice_id)
                or phase not in PHASE_SLICE_ACTIONS
                or definition.get("action_class") != phase
                or definition.get("required") is not True
                or child.get("finding_id") != finding_id
                or child.get("finding_action") != "approval_required"
                or child.get("targets_bound") is not True
            ):
                raise QueueError(f"invalid phase slice lifecycle: {task_id}")
            targets = _str_list(child.get("target_realpaths"), f"{task_id}.target_realpaths", nonempty=True)
            hashes = validate_bound_targets(targets, child.get("current_pre_hashes"), label=f"{task_id} phase slice")
            expected_plan = sha256_bytes(canonical_json({
                "parent_finding_id": finding_id,
                "slice_id": slice_id,
                "phase": phase,
                "parent_finding_plan_digest": child.get("parent_finding_plan_digest"),
                "recommended_fix": child.get("recommended_fix"),
                "verification": child.get("verification"),
                "target_realpaths": targets,
                "compensation_scope": child.get("compensation_scope"),
            }))
            expected_prehash = sha256_bytes(canonical_json(hashes))
            expected_key = sha256_bytes(canonical_json([
                queue["queue_id"], finding_id, slice_id, phase,
                queue["catalog_sha256"], child.get("finding_snapshot_sha256"),
                expected_plan, expected_prehash,
            ]))
            if (
                child.get("finding_plan_digest") != expected_plan
                or child.get("prehash_digest") != expected_prehash
                or child.get("idempotency_key") != expected_key
            ):
                raise QueueError(f"phase slice lineage mismatch: {task_id}")
            children.setdefault(finding_id, []).append((task_id, child))

    for finding_id, (parent_task_id, parent) in parents.items():
        members = children.get(finding_id, [])
        if not members:
            raise QueueError(f"phase-sliced parent has no executable children: {parent_task_id}")
        expected_parent_fields = (
            "audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "finding_id",
            "domain", "severity", "owner", "root_cause", "recommended_fix",
            "finding_action", "verification",
        )
        parent_targets = set(parent.get("target_realpaths", []))
        seen_targets: set[str] = set()
        seen_slices: set[str] = set()
        stored_slices = sorted(parent.get("phase_slices", []), key=lambda item: item.get("slice_id", ""))
        actual_slices = sorted((item for _, item in members), key=lambda item: item.get("slice_id", ""))
        if canonical_json(stored_slices) != canonical_json(actual_slices):
            raise QueueError(f"phase-sliced parent/child binding mismatch: {parent_task_id}")
        for _, child in members:
            if child.get("slice_id") in seen_slices:
                raise QueueError(f"duplicate phase slice ID for Finding: {finding_id}")
            seen_slices.add(child["slice_id"])
            if child.get("parent_finding_plan_digest") != parent.get("finding_plan_digest"):
                raise QueueError(f"phase slice parent plan mismatch: {finding_id}")
            if any(child.get(field) != parent.get(field) for field in expected_parent_fields):
                raise QueueError(f"phase slice parent lineage mismatch: {finding_id}")
            child_targets = set(child["target_realpaths"])
            if not child_targets.issubset(parent_targets) or seen_targets.intersection(child_targets):
                raise QueueError(f"phase slice target partition is invalid: {finding_id}")
            seen_targets.update(child_targets)
            for target in child_targets:
                if child["current_pre_hashes"].get(target) != parent.get("current_pre_hashes", {}).get(target):
                    raise QueueError(f"phase slice pre-hash mismatch: {target}")
                if child.get("phase") == "A3":
                    validate_a3_project_target(Path(queue["project_root"]), target)
        if seen_targets != parent_targets:
            raise QueueError(f"phase slice target partition is incomplete: {finding_id}")

    if set(children) != set(parents):
        raise QueueError("phase slice child references an unknown parent Finding")
    expected_digest = phase_slice_digest(queue)
    stored_digest = queue.get("phase_slices_digest")
    if expected_digest != stored_digest:
        raise QueueError("phase slice digest drift")
    return {task_id for task_id, _ in parents.values()}


def validate_phase_slice_binding_v1(
    queue: dict[str, Any], parent_task_id: str, parent: dict[str, Any],
    binding: dict[str, Any],
) -> None:
    """Validate one child strictly as a projection of an immutable parent."""
    if frozenset(binding) not in {
        frozenset(PHASE_SLICE_BINDING_LEGACY_FIELDS),
        frozenset(PHASE_SLICE_BINDING_FIELDS),
        frozenset(PHASE_SLICE_BINDING_TYPED_FIELDS),
    }:
        raise QueueError("phase-slice-binding-v1 fields mismatch")
    if binding.get("schema_version") != PHASE_SLICE_SCHEMA:
        raise QueueError("phase-slice-binding-v1 schema mismatch")
    finding_id = _string(
        binding.get("parent_finding_id"), "phase slice parent_finding_id", pattern=FINDING_ID,
    )
    slice_id = _string(binding.get("slice_id"), "phase slice slice_id", pattern=SLUG)
    phase = binding.get("phase")
    if (
        binding.get("queue_id") != queue["queue_id"]
        or binding.get("catalog_sha256") != queue["catalog_sha256"]
        or binding.get("parent_task_id") != parent_task_id
        or finding_id != parent.get("finding_id")
        or phase not in PHASE_SLICE_ACTIONS
    ):
        raise QueueError("phase-slice-binding-v1 authority mismatch")
    user_facing_action_for_legacy_phase(
        phase, binding.get("user_action_class"), label="phase-slice-binding-v1",
    )
    parent_digest = parent_finding_binding_digest(parent)
    if binding.get("parent_binding_digest") != parent_digest:
        raise QueueError("phase-slice-binding-v1 parent binding drifted")
    targets = _str_list(
        binding.get("target_realpaths"), "phase slice target_realpaths", nonempty=True,
    )
    hashes = validate_bound_targets(
        targets, binding.get("current_pre_hashes"), label="phase-slice-binding-v1",
    )
    resources = validate_resource_bindings(
        binding.get("resource_bindings", []), sample_current=False,
    )
    parent_targets = _str_list(
        parent.get("target_realpaths"), "parent target_realpaths", nonempty=True,
    )
    requested = set(targets)
    if not requested.issubset(set(parent_targets)):
        raise QueueError("phase slice targets are not derived from the parent binding")
    if targets != [target for target in parent_targets if target in requested]:
        raise QueueError("phase slice target order is not the immutable parent order")
    if hashes != {target: parent["current_pre_hashes"][target] for target in targets}:
        raise QueueError("phase slice pre-hashes differ from the immutable parent")
    if binding.get("compensation_scope") != parent.get("compensation_scope"):
        raise QueueError("phase slice compensation scope differs from the parent")
    for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256"):
        if binding.get(field) != parent.get(field):
            raise QueueError(f"phase slice parent lineage mismatch: {field}")
    expected_slice_id = stable_phase_slice_id(
        finding_id, parent_digest, phase, targets,
        [row["resource_id"] for row in resources] if "resource_bindings" in binding else None,
    )
    if slice_id != expected_slice_id:
        raise QueueError("phase slice ID is not the stable parent-derived ID")
    if binding.get("slice_plan_digest") != phase_slice_plan_digest(binding):
        raise QueueError("phase slice plan digest drifted")
    expected_slice_prehash = sha256_bytes(canonical_json(
        {"filesystem": hashes, "resources": binding_resource_hashes(binding)}
        if "resource_bindings" in binding else hashes
    ))
    if binding.get("slice_prehash_digest") != expected_slice_prehash:
        raise QueueError("phase slice pre-hash digest drifted")
    if binding.get("idempotency_key") != phase_slice_idempotency_key(binding):
        raise QueueError("phase slice idempotency binding drifted")
    parse_time(binding.get("created_at"), "phase slice created_at")
    if phase == "A3":
        for target in targets:
            validate_a3_project_target(Path(queue["project_root"]), target)


def validate_phase_slice_bindings_v1(queue: dict[str, Any]) -> set[str]:
    """Validate the append-only v1 ledger and its generated child tasks."""
    bindings = queue.get("phase_slice_bindings")
    if not isinstance(bindings, list):
        raise QueueError("phase_slice_bindings must be an array")
    digest = sha256_bytes(canonical_json(bindings))
    if queue.get("phase_slice_bindings_digest") != digest:
        raise QueueError("phase_slice_bindings_digest drifted")
    expected_compat_digest = digest if bindings else None
    if queue.get("phase_slices_digest") != expected_compat_digest:
        raise QueueError("phase_slices_digest must mirror the v1 append-only ledger")

    parents: dict[str, tuple[str, dict[str, Any], dict[str, Any]]] = {}
    children: dict[str, list[dict[str, Any]]] = {}
    child_records: dict[str, tuple[str, dict[str, Any]]] = {}
    for task_id, record in queue["tasks"].items():
        definition = record["definition"]
        parent = definition.get("finding_binding")
        child = definition.get("phase_slice_binding")
        if isinstance(parent, dict):
            finding_id = parent.get("finding_id")
            if finding_id in parents:
                raise QueueError(f"duplicate parent Finding binding: {finding_id}")
            parents[finding_id] = (task_id, record, parent)
        if child is not None:
            if not isinstance(child, dict):
                raise QueueError(f"invalid phase slice binding: {task_id}")
            child_records[task_id] = (task_id, record)

    seen_ids: set[str] = set()
    parents_with_slices: set[str] = set()
    for binding in bindings:
        finding_id = binding.get("parent_finding_id")
        parent_tuple = parents.get(finding_id)
        if parent_tuple is None:
            raise QueueError("phase slice references an unknown parent Finding")
        parent_task_id, parent_record, parent = parent_tuple
        if parent.get("finding_action") != "approval_required" or parent.get("targets_bound") is not True:
            raise QueueError("phase slices require a frozen approval-required parent Finding")
        validate_phase_slice_binding_v1(queue, parent_task_id, parent, binding)
        slice_id = binding["slice_id"]
        if slice_id in seen_ids:
            raise QueueError("duplicate phase slice ID")
        seen_ids.add(slice_id)
        child_task_id = phase_slice_task_id(finding_id, slice_id)
        child_tuple = child_records.get(child_task_id)
        if child_tuple is None:
            raise QueueError("phase slice is missing its executable child task")
        _, child_record = child_tuple
        definition = child_record["definition"]
        if (
            definition.get("kind") != "finding-remediation-slice"
            or definition.get("action_class") != binding["phase"]
            or definition.get("required") is not True
            or definition.get("handler") is not None
            or definition.get("stage") != "REMEDIATE"
            or definition.get("applies_to") != ["REMEDIATE"]
            or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]
            or canonical_json(definition.get("phase_slice_binding")) != canonical_json(binding)
        ):
            raise QueueError(f"unsafe v1 phase slice task: {child_task_id}")
        children.setdefault(finding_id, []).append(binding)
        parents_with_slices.add(parent_task_id)

    if set(child_records) != {
        phase_slice_task_id(binding["parent_finding_id"], binding["slice_id"])
        for binding in bindings
    }:
        raise QueueError("phase slice child task set does not match append-only ledger")
    for finding_id, members in children.items():
        parent_task_id, parent_record, parent = parents[finding_id]
        parent_targets = set(parent["target_realpaths"])
        parent_resources = {
            row["resource_id"] for row in validate_resource_bindings(
                parent.get("resource_bindings", []), sample_current=False,
            )
        }
        covered: set[str] = set()
        covered_resources: set[str] = set()
        for binding in members:
            targets = set(binding["target_realpaths"])
            if covered.intersection(targets):
                raise QueueError(f"phase slice target partition overlaps: {finding_id}")
            covered.update(targets)
            resources = {
                row["resource_id"] for row in validate_resource_bindings(
                    binding.get("resource_bindings", []), sample_current=False,
                )
            }
            if covered_resources.intersection(resources):
                raise QueueError(f"phase slice typed resource partition overlaps: {finding_id}")
            covered_resources.update(resources)
        if covered != parent_targets:
            raise QueueError(f"phase slice target partition is incomplete: {finding_id}")
        if covered_resources != parent_resources:
            raise QueueError(f"phase slice typed resource partition is incomplete: {finding_id}")
        if (
            parent_record["status"] != "SKIPPED"
            or parent_record.get("approval") is not None
            or parent_record.get("lease") is not None
            or parent_record["definition"].get("required") is not True
        ):
            raise QueueError(f"v1 phase-sliced parent is not safely superseded: {parent_task_id}")
    return parents_with_slices


def actionable_finding_records(queue: dict[str, Any]) -> dict[str, tuple[str, dict[str, Any]]]:
    result: dict[str, tuple[str, dict[str, Any]]] = {}
    for task_id, record in queue.get("tasks", {}).items():
        binding = record.get("definition", {}).get("finding_binding")
        if isinstance(binding, dict) and binding.get("finding_action") in {"auto_fix_safe", "approval_required"}:
            result[binding["finding_id"]] = (task_id, binding)
    return result


def selected_actionable_finding_records(
    queue: dict[str, Any],
) -> dict[str, tuple[str, dict[str, Any]]]:
    """Return this plan's actionable Findings after validating any prebinding scope."""
    actionable = actionable_finding_records(queue)
    scope = validate_prebinding_finding_scope(queue)
    if scope is None:
        return actionable
    return {
        finding_id: actionable[finding_id]
        for finding_id in scope["selected_finding_ids"]
    }


def prebinding_scope_digest(
    queue: dict[str, Any], selected: list[str], omitted: list[str],
    *, engine_digest: str | None = None,
) -> str:
    return sha256_bytes(canonical_json({
        "queue_id": queue["queue_id"], "run_id": queue["run_id"],
        "catalog_sha256": queue["catalog_sha256"],
        "engine_sha256": engine_digest or engine_sha256(),
        "audit_id": (queue.get("audit_lineage") or {}).get("audit_id"),
        "artifact_set_sha256": (queue.get("audit_lineage") or {}).get("artifact_set_sha256"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "selected_finding_ids": selected, "omitted_finding_ids": omitted,
    }))


def validate_empty_healthy_current_scope(
    actionable: dict[str, tuple[str, dict[str, Any]]],
    selected: list[str], omitted: list[str],
) -> None:
    """Admit a no-mutation plan only when G15 is absent and all residuals are report-only."""
    if selected:
        return
    allowed = {
        "G01-LIVE-RUNTIME-PARITY-DRIFT",
        "G08-DURABLE-MEMORY-PARITY",
    }
    if (
        not actionable
        or set(actionable) != set(omitted)
        or not set(actionable).issubset(allowed)
        or "G15-CURRENT-PACKAGE-FRESHNESS" in actionable
    ):
        raise QueueError("empty prebinding scope is limited to healthy Current report-only residuals")


def validate_prebinding_finding_scope(
    queue: dict[str, Any], *, engine_digest: str | None = None,
) -> dict[str, Any] | None:
    scope = queue.get("prebinding_finding_scope")
    if scope is None:
        return None
    if (
        queue.get("target_mode") != "REMEDIATE"
        or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
        or not isinstance(scope, dict)
        or set(scope) != PREBINDING_SCOPE_LEDGER_FIELDS
        or scope.get("schema_version") != PREBINDING_SCOPE_SCHEMA
        or scope.get("operation") != PREBINDING_SCOPE_OPERATION
        or scope.get("decision") != "scope_selected"
        or scope.get("owner_role") not in {"rule-governor", "host"}
        or scope.get("approval_authority") is not False
        or scope.get("mutation_authority") is not False
    ):
        raise QueueError("prebinding scope requires a current REMEDIATE queue")
    selected = _str_list(scope.get("selected_finding_ids"), "selected_finding_ids")
    omitted = _str_list(scope.get("omitted_finding_ids"), "omitted_finding_ids")
    if selected != sorted(selected) or omitted != sorted(omitted):
        raise QueueError("prebinding scope Finding IDs must use canonical order")
    if len(selected) != len(set(selected)) or len(omitted) != len(set(omitted)):
        raise QueueError("duplicate Finding in prebinding scope")
    if set(selected).intersection(omitted):
        raise QueueError("prebinding scope selected and omitted Findings overlap")
    actionable = actionable_finding_records(queue)
    validate_empty_healthy_current_scope(actionable, selected, omitted)
    if set(selected).union(omitted) != set(actionable):
        raise QueueError("unknown Finding or incomplete prebinding scope")
    expected_digest = prebinding_scope_digest(
        queue, selected, omitted, engine_digest=engine_digest,
    )
    if scope.get("scope_digest") != expected_digest:
        link = queue.get("predecessor")
        historical_engine = (
            link.get("successor_engine_sha256")
            if isinstance(link, dict)
            and link.get("schema_version")
            == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
            else None
        )
        historical_digest = (
            prebinding_scope_digest(
                queue, selected, omitted, engine_digest=historical_engine,
            )
            if historical_engine is not None else None
        )
        if scope.get("scope_digest") != historical_digest:
            raise QueueError("prebinding scope_digest drifted")
    _sha_or_none(scope.get("packet_sha256"), "prebinding packet_sha256")
    parse_time(scope.get("bound_at"), "prebinding bound_at")
    for finding_id in omitted:
        task_id, binding = actionable[finding_id]
        record = queue["tasks"][task_id]
        result = record.get("result") or {}
        if (
            binding.get("targets_bound") is not False
            or binding.get("target_realpaths") != []
            or binding.get("current_pre_hashes") != {}
            or record.get("status") != "SKIPPED"
            or record.get("approval") is not None
            or record.get("lease") is not None
            or result.get("outcome") != "SKIPPED"
            or "report_only_unbound" not in result.get("evidence_refs", [])
        ):
            raise QueueError("omitted Finding cannot be approved or claimed")
    return scope


def bind_prebinding_scope(path: Path, packet_path: Path, revision: int) -> dict[str, Any]:
    """Bind one immutable selected-Finding set before any target binding."""
    with locked(path):
        queue, queue_sha = read_private_json_with_sha(path)
        validate_queue_data(queue, path=path)
        if queue.get("revision") != revision:
            raise QueueError(f"stale revision: expected {revision}, current {queue.get('revision')}")
        packet, packet_sha = read_private_json_with_sha(packet_path)
        if not isinstance(packet, dict) or set(packet) != PREBINDING_SCOPE_PACKET_FIELDS:
            raise QueueError("prebinding scope packet fields mismatch")
        if (
            packet.get("schema_version") != PREBINDING_SCOPE_SCHEMA
            or packet.get("operation") != PREBINDING_SCOPE_OPERATION
            or packet.get("decision") != "scope_selected"
            or queue.get("target_mode") != "REMEDIATE"
            or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
            or queue.get("current_stage") != "REMEDIATE"
            or queue.get("prebinding_finding_scope") is not None
            or queue.get("plan_digest") is not None
            or queue.get("target_bindings_digest") is not None
            or queue["tasks"]["REMEDIATE-INGEST-FINDINGS"].get("status") != "SUCCEEDED"
            or queue["tasks"]["REMEDIATE-PLAN"].get("status") != "READY"
        ):
            raise QueueError("scope already bound or Queue is outside the pre-binding window")
        if (
            packet.get("queue_id") != queue["queue_id"]
            or packet.get("run_id") != queue["run_id"]
            or packet.get("queue_path") != str(path)
            or packet.get("binding_revision") != revision
            or packet.get("queue_sha256") != queue_sha
            or packet.get("catalog_sha256") != queue["catalog_sha256"]
            or packet.get("engine_sha256") != engine_sha256()
            or packet.get("audit_id") != queue["audit_lineage"]["audit_id"]
            or packet.get("artifact_set_sha256") != queue["audit_lineage"]["artifact_set_sha256"]
            or packet.get("finding_snapshot_sha256") != queue["finding_snapshot_sha256"]
        ):
            raise QueueError("prebinding scope Queue catalog engine or audit snapshot drift")
        if packet.get("owner_role") not in {"rule-governor", "host"}:
            raise QueueError("prebinding scope owner role is invalid")
        _string(packet.get("rationale"), "prebinding rationale")
        parse_time(packet.get("issued_at"), "prebinding issued_at")
        if (
            packet.get("expires_on_drift") is not True
            or packet.get("mutation_authority") is not False
            or packet.get("approval_authority") is not False
            or packet.get("sensitive_data_included") is not False
            or packet.get("raw_session_content_included") is not False
        ):
            raise QueueError("prebinding scope packet grants forbidden authority")
        selected = _str_list(packet.get("selected_finding_ids"), "selected_finding_ids")
        omitted = _str_list(packet.get("omitted_finding_ids"), "omitted_finding_ids")
        if selected != sorted(selected) or omitted != sorted(omitted):
            raise QueueError("prebinding scope Finding IDs must use canonical order")
        if len(selected) != len(set(selected)) or len(omitted) != len(set(omitted)):
            raise QueueError("duplicate Finding in prebinding scope")
        actionable = actionable_finding_records(queue)
        validate_empty_healthy_current_scope(actionable, selected, omitted)
        if set(selected).intersection(omitted) or set(selected).union(omitted) != set(actionable):
            raise QueueError("unknown Finding or incomplete prebinding scope")
        barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
        for finding_id in omitted:
            task_id, binding = actionable[finding_id]
            record = queue["tasks"][task_id]
            binding["scope_disposition"] = "report_only_unbound"
            record["definition"]["required"] = False
            record["status"] = "SKIPPED"
            record["lease"] = None
            record["approval"] = None
            record["result"] = {
                "schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SKIPPED",
                "redacted_summary": "Finding remains visible but was omitted from this exact pre-binding scope.",
                "evidence_refs": ["report_only_unbound"], "sensitive_data_included": False,
                "raw_session_content_included": False, "runtime_mutation": False,
            }
            if task_id in barrier:
                barrier.remove(task_id)
        queue["prebinding_finding_scope"] = {
            "schema_version": PREBINDING_SCOPE_SCHEMA,
            "operation": PREBINDING_SCOPE_OPERATION,
            "decision": "scope_selected",
            "owner_role": packet["owner_role"],
            "selected_finding_ids": selected,
            "omitted_finding_ids": omitted,
            "scope_digest": prebinding_scope_digest(queue, selected, omitted),
            "packet_sha256": packet_sha,
            "bound_at": now(),
            "approval_authority": False,
            "mutation_authority": False,
        }
        append_event(queue, "PREBINDING_FINDING_SCOPE_BOUND", None, f"selected={len(selected)}; omitted={len(omitted)}")
        previous_stage = queue["current_stage"]
        refresh(queue)
        stage_revisions = record_stage_progression(queue, previous_stage, queue["prebinding_finding_scope"]["bound_at"])
        queue["revision"] += max(1, stage_revisions)
        queue["updated_at"] = queue["prebinding_finding_scope"]["bound_at"]
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue


def validate_phase_slice_state(queue: dict[str, Any]) -> set[str]:
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        return validate_phase_slice_bindings_v1(queue)
    return validate_legacy_phase_slice_state(queue)


def apply_target_bindings(queue: dict[str, Any], value: Any) -> None:
    """Freeze exact mutation targets after planning, never during audit intake."""
    if not isinstance(value, list):
        raise QueueError("finding_bindings must be an array")
    actionable = selected_actionable_finding_records(queue)
    rows: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(value):
        if not isinstance(row, dict):
            raise QueueError(f"finding_bindings[{index}] must be an object")
        finding_id = _string(row.get("finding_id"), f"finding_bindings[{index}].finding_id", pattern=FINDING_ID)
        action = actionable.get(finding_id, (None, {}))[1].get("finding_action")
        fields = {"finding_id", "target_realpaths", "current_pre_hashes", "compensation_scope"}
        if "resource_bindings" in row:
            fields.add("resource_bindings")
        if (
            action == "approval_required"
            and queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY)
            == APPROVAL_CONTRACT_LEGACY
        ):
            fields.add("phase_slices")
        if set(row) != fields:
            raise QueueError(f"finding_bindings[{index}] fields mismatch")
        if finding_id in rows:
            raise QueueError(f"duplicate target binding: {finding_id}")
        targets = _str_list(row.get("target_realpaths"), f"finding_bindings[{index}].target_realpaths", nonempty=True)
        validate_bound_targets(targets, row.get("current_pre_hashes"), label=f"target binding {finding_id}")
        resources = validate_resource_bindings(
            row.get("resource_bindings", []), sample_current=True,
        )
        if not targets and not resources:
            raise QueueError(f"target binding {finding_id} has no filesystem or typed resource targets")
        _string(row.get("compensation_scope"), f"finding_bindings[{index}].compensation_scope")
        rows[finding_id] = row
    if set(rows) != set(actionable):
        raise QueueError("target bindings must cover every actionable Finding exactly")
    if queue.get("approval_contract_version", APPROVAL_CONTRACT_LEGACY) == APPROVAL_CONTRACT_CURRENT:
        link = queue.get("predecessor")
        partial_successor = (
            isinstance(link, dict)
            and link.get("schema_version")
            == PARTIAL_CLOSEOUT_SUCCESSOR_LINK_SCHEMA
        )
        if partial_successor and queue.get("phase_slice_bindings"):
            target_record = queue["tasks"].get("REMEDIATE-TARGET-BINDINGS") or {}
            plan_record = queue["tasks"].get("REMEDIATE-PLAN") or {}
            source_slices = [
                (task_id, record)
                for task_id, record in queue["tasks"].items()
                if (record.get("definition", {}).get("phase_slice_binding") or {}).get(
                    "parent_finding_id"
                ) == PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID
            ]
            if (
                target_record.get("status") != "RUNNING"
                or plan_record.get("status") != "SUCCEEDED"
                or len(source_slices) != 1
                or queue.get("phase_slice_bindings_digest")
                != link.get("predecessor_phase_slice_bindings_digest")
                or queue.get("phase_slices_digest")
                != link.get("predecessor_phase_slice_bindings_digest")
            ):
                raise QueueError(
                    "partial-closeout successor inherited phase ledger cannot be replaced"
                )
            slice_task_id, _ = source_slices[0]
            del queue["tasks"][slice_task_id]
            parent_task_id = (
                f"REMEDIATE-FINDING-{PARTIAL_CLOSEOUT_ACTIVE_FINDING_ID}"
            )
            parent_record = queue["tasks"][parent_task_id]
            parent_record["status"] = "PENDING"
            parent_record["approval"] = None
            parent_record["lease"] = None
            parent_record["result"] = None
            parent_record.pop("successor_phase_sliced_receipt", None)
            barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"][
                "dynamic_depends_on"
            ]
            if barrier != [slice_task_id]:
                raise QueueError(
                    "partial-closeout successor inherited apply barrier drifted"
                )
            barrier[:] = [parent_task_id]
            queue["phase_slice_bindings"] = []
            queue["phase_slice_bindings_digest"] = sha256_bytes(
                canonical_json([])
            )
            queue["phase_slices_digest"] = None
            append_event(
                queue,
                "SUCCESSOR_INHERITED_PHASE_RELEASED",
                parent_task_id,
                "fresh target binding requires a new phase-slice receipt",
            )
        if queue.get("phase_slice_bindings"):
            raise QueueError("target bindings cannot overwrite an append-only phase-slice ledger")
        for finding_id, (_, binding) in actionable.items():
            row = rows[finding_id]
            resources = validate_resource_bindings(
                row.get("resource_bindings", []), sample_current=False,
            )
            binding["target_realpaths"] = row["target_realpaths"]
            binding["current_pre_hashes"] = row["current_pre_hashes"]
            binding["compensation_scope"] = row["compensation_scope"]
            if resources:
                binding["resource_bindings"] = resources
            binding["targets_bound"] = True
            binding["finding_plan_digest"] = sha256_bytes(canonical_json(finding_plan_payload(binding)))
            binding["prehash_digest"] = sha256_bytes(canonical_json(binding_prehash_payload(binding)))
            validate_current_prehashes(binding)
        queue["target_bindings_digest"] = sha256_bytes(canonical_json(value))
        queue["phase_slice_bindings"] = []
        queue["phase_slice_bindings_digest"] = sha256_bytes(canonical_json([]))
        queue["phase_slices_digest"] = None
        return
    barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
    for finding_id, (parent_task_id, binding) in actionable.items():
        row = rows[finding_id]
        binding["target_realpaths"] = row["target_realpaths"]
        binding["current_pre_hashes"] = row["current_pre_hashes"]
        binding["compensation_scope"] = row["compensation_scope"]
        binding["targets_bound"] = True
        binding["finding_plan_digest"] = sha256_bytes(canonical_json({
            "recommended_fix": binding["recommended_fix"], "verification": binding["verification"],
            "target_realpaths": binding["target_realpaths"], "compensation_scope": binding["compensation_scope"],
        }))
        binding["prehash_digest"] = sha256_bytes(canonical_json(binding["current_pre_hashes"]))
        validate_current_prehashes(binding)
        if binding["finding_action"] != "approval_required":
            continue

        raw_slices = row["phase_slices"]
        if not isinstance(raw_slices, list) or not raw_slices:
            raise QueueError(f"approval-required Finding needs non-empty phase_slices: {finding_id}")
        phase_slices: list[dict[str, Any]] = []
        seen_slice_ids: set[str] = set()
        seen_targets: set[str] = set()
        parent_targets = set(binding["target_realpaths"])
        for index, raw_slice in enumerate(raw_slices):
            if not isinstance(raw_slice, dict) or set(raw_slice) != {
                "slice_id", "phase", "target_realpaths", "current_pre_hashes", "compensation_scope",
            }:
                raise QueueError(f"phase_slices[{finding_id}][{index}] fields mismatch")
            slice_id = _string(raw_slice.get("slice_id"), f"phase_slices[{finding_id}][{index}].slice_id", pattern=SLUG)
            phase = raw_slice.get("phase")
            if slice_id in seen_slice_ids or phase not in PHASE_SLICE_ACTIONS:
                raise QueueError(f"phase_slices[{finding_id}][{index}] identity is invalid")
            seen_slice_ids.add(slice_id)
            targets = _str_list(raw_slice.get("target_realpaths"), f"phase_slices[{finding_id}][{index}].target_realpaths", nonempty=True)
            hashes = validate_bound_targets(targets, raw_slice.get("current_pre_hashes"), label=f"phase slice {finding_id}/{slice_id}")
            if not set(targets).issubset(parent_targets) or seen_targets.intersection(targets):
                raise QueueError(f"phase slice targets are not a disjoint subset: {finding_id}/{slice_id}")
            seen_targets.update(targets)
            if any(hashes[target] != binding["current_pre_hashes"][target] for target in targets):
                raise QueueError(f"phase slice pre-hash differs from parent binding: {finding_id}/{slice_id}")
            compensation_scope = _string(raw_slice.get("compensation_scope"), f"phase_slices[{finding_id}][{index}].compensation_scope")
            if phase == "A3":
                for target in targets:
                    validate_a3_project_target(Path(queue["project_root"]), target)
            child = {
                "audit_id": binding["audit_id"], "artifact_set_sha256": binding["artifact_set_sha256"],
                "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
                "finding_id": finding_id, "parent_finding_id": finding_id,
                "slice_id": slice_id, "phase": phase, "domain": binding["domain"],
                "severity": binding["severity"], "owner": binding["owner"],
                "root_cause": binding["root_cause"], "recommended_fix": binding["recommended_fix"],
                "finding_action": binding["finding_action"], "verification": binding["verification"],
                "target_realpaths": targets, "current_pre_hashes": hashes,
                "compensation_scope": compensation_scope, "targets_bound": True,
                "parent_finding_plan_digest": binding["finding_plan_digest"],
            }
            child["finding_plan_digest"] = sha256_bytes(canonical_json({
                "parent_finding_id": finding_id, "slice_id": slice_id, "phase": phase,
                "parent_finding_plan_digest": child["parent_finding_plan_digest"],
                "recommended_fix": child["recommended_fix"], "verification": child["verification"],
                "target_realpaths": child["target_realpaths"],
                "compensation_scope": child["compensation_scope"],
            }))
            child["prehash_digest"] = sha256_bytes(canonical_json(hashes))
            child["idempotency_key"] = sha256_bytes(canonical_json([
                queue["queue_id"], finding_id, slice_id, phase, queue["catalog_sha256"],
                child["finding_snapshot_sha256"], child["finding_plan_digest"], child["prehash_digest"],
            ]))
            phase_slices.append(child)
        if seen_targets != parent_targets:
            raise QueueError(f"phase slices must partition every target exactly: {finding_id}")

        binding["phase_sliced"] = True
        binding["phase_slices"] = sorted(phase_slices, key=lambda item: item["slice_id"])
        parent = queue["tasks"][parent_task_id]
        parent["definition"]["required"] = False
        parent["status"] = "SKIPPED"
        parent["lease"] = None
        parent["approval"] = None
        parent["result"] = {
            "schema_version": RESULT_SCHEMA, "task_id": parent_task_id, "outcome": "SKIPPED",
            "redacted_summary": "Superseded by immutable A3/A4 phase-slice tasks.",
            "evidence_refs": [f"phase-slices:{finding_id}"],
            "sensitive_data_included": False, "raw_session_content_included": False,
            "runtime_mutation": False,
        }
        if parent_task_id in barrier:
            barrier.remove(parent_task_id)
        for child in binding["phase_slices"]:
            task_id = phase_slice_task_id(finding_id, child["slice_id"])
            if task_id in queue["tasks"]:
                raise QueueError(f"phase slice task collision: {task_id}")
            definition = {
                "id": task_id, "title": f"Remediate {finding_id} phase {child['slice_id']}",
                "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation", "owner": binding["owner"],
                "action_class": child["phase"], "depends_on": ["REMEDIATE-PREHASH-CHECK"],
                "domains": [binding["domain"]], "handler": None, "required": True,
                "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "phase_slice_binding": child,
            }
            queue["tasks"][task_id] = task_record(definition)
            barrier.append(task_id)
            append_event(queue, "PHASE_SLICE_BOUND", task_id, f"parent={finding_id}; phase={child['phase']}")
    queue["target_bindings_digest"] = sha256_bytes(canonical_json(value))
    queue["phase_slices_digest"] = phase_slice_digest(queue)


def bind_phase_slices(
    path: Path, request_path: Path, revision: int,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Append exact A3/A4 children from a frozen parent, never from free paths."""
    request = read_private_json(request_path)

    def operation(queue: dict[str, Any]) -> list[dict[str, Any]]:
        if (
            queue.get("target_mode") != "REMEDIATE"
            or queue.get("approval_contract_version") != APPROVAL_CONTRACT_CURRENT
        ):
            raise QueueError("phase-slice-binding-v1 requires a current REMEDIATE queue")
        gate = queue["tasks"].get("REMEDIATE-APPROVAL-GATE")
        prehash = queue["tasks"].get("REMEDIATE-PREHASH-CHECK")
        if (
            not isinstance(gate, dict)
            or gate.get("status") != "WAITING_APPROVAL"
            or gate.get("approval") is not None
            or not isinstance(prehash, dict)
            or prehash.get("status") != "PENDING"
        ):
            raise QueueError("phase slices must bind before the remediation gate is approved")
        if any(
            record["definition"].get("stage") == "REMEDIATE"
            and record.get("status") == "RUNNING"
            for record in queue["tasks"].values()
        ):
            raise QueueError("phase slices cannot bind while REMEDIATE work is running")
        if not isinstance(request, dict) or set(request) != PHASE_SLICE_REQUEST_FIELDS:
            raise QueueError("phase-slice request fields mismatch")
        if request.get("schema_version") != PHASE_SLICE_REQUEST_SCHEMA:
            raise QueueError("phase-slice request schema mismatch")
        if (
            request.get("queue_id") != queue["queue_id"]
            or request.get("plan_digest") != queue.get("plan_digest")
            or request.get("target_bindings_digest") != queue.get("target_bindings_digest")
            or request.get("binding_revision") != queue["revision"]
            or request.get("engine_sha256") != engine_sha256()
        ):
            raise QueueError("phase-slice request authority binding mismatch")
        _string(request.get("creator"), "phase-slice creator", pattern=SLUG)
        _string(request.get("rationale"), "phase-slice rationale")
        parse_time(request.get("issued_at"), "phase-slice issued_at")
        if (
            request.get("remediation_authority") is not False
            or request.get("sensitive_data_included") is not False
            or request.get("raw_session_content_included") is not False
        ):
            raise QueueError("phase-slice request cannot grant remediation or include governed content")
        finding_id = _string(
            request.get("parent_finding_id"), "phase-slice parent_finding_id", pattern=FINDING_ID,
        )
        if finding_id not in selected_actionable_finding_records(queue):
            raise QueueError("phase-slice parent is outside the selected prebinding scope")
        parent_task_id = f"REMEDIATE-FINDING-{finding_id}"
        parent_record = queue["tasks"].get(parent_task_id)
        if not isinstance(parent_record, dict):
            raise QueueError("phase-slice parent Finding task is unavailable")
        parent = parent_record["definition"].get("finding_binding")
        if (
            not isinstance(parent, dict)
            or parent.get("finding_action") != "approval_required"
            or parent.get("targets_bound") is not True
            or parent_record.get("status") not in {"PENDING", "WAITING_APPROVAL"}
            or parent_record.get("approval") is not None
        ):
            raise QueueError("phase-slice parent must be a frozen unapproved approval-required Finding")
        if any(
            binding.get("parent_finding_id") == finding_id
            for binding in queue["phase_slice_bindings"]
        ):
            raise QueueError("phase-slice parent already has an append-only binding")
        validate_current_lineage(queue)
        validate_current_prehashes(parent)
        parent_digest = parent_finding_binding_digest(parent)
        if request.get("parent_binding_digest") != parent_digest:
            raise QueueError("phase-slice request parent binding drifted")
        raw_slices = request.get("slices")
        if not isinstance(raw_slices, list) or not raw_slices:
            raise QueueError("phase-slice request requires non-empty slices")
        parent_targets = _str_list(
            parent.get("target_realpaths"), "phase-slice parent targets", nonempty=True,
        )
        parent_resources = validate_resource_bindings(
            parent.get("resource_bindings", []), sample_current=True,
        )
        parent_resources_by_id = {row["resource_id"]: row for row in parent_resources}
        parent_hashes = parent.get("current_pre_hashes")
        if not isinstance(parent_hashes, dict):
            raise QueueError("phase-slice parent pre-hashes are unavailable")
        covered: set[str] = set()
        covered_resources: set[str] = set()
        children: list[dict[str, Any]] = []
        stamp = now()
        for index, raw_slice in enumerate(raw_slices):
            phase, user_action_class = normalize_phase_slice_request_action(
                raw_slice, label=f"phase-slice request slice[{index}]",
            )
            targets = _str_list(
                raw_slice.get("target_realpaths"),
                f"phase-slice request slice[{index}].target_realpaths", nonempty=True,
            )
            for target in targets:
                if not Path(target).is_absolute() or os.path.realpath(target) != target:
                    raise QueueError(f"phase-slice request uses non-canonical target: {target}")
            target_set = set(targets)
            if not target_set.issubset(set(parent_targets)):
                raise QueueError("phase-slice request contains a superset or disjoint target")
            if targets != [target for target in parent_targets if target in target_set]:
                raise QueueError("phase-slice request target order differs from the parent")
            if covered.intersection(target_set):
                raise QueueError("phase-slice request contains duplicate or overlapping targets")
            covered.update(target_set)
            resource_ids = _str_list(
                raw_slice.get("resource_ids", []),
                f"phase-slice request slice[{index}].resource_ids",
            )
            if (
                not set(resource_ids).issubset(parent_resources_by_id)
                or covered_resources.intersection(resource_ids)
            ):
                raise QueueError("phase-slice request typed resources overlap or escape parent")
            covered_resources.update(resource_ids)
            resource_bindings = [parent_resources_by_id[item] for item in resource_ids]
            if phase == "A3":
                for target in targets:
                    validate_a3_project_target(Path(queue["project_root"]), target)
            child = {
                "schema_version": PHASE_SLICE_SCHEMA,
                "queue_id": queue["queue_id"],
                "catalog_sha256": queue["catalog_sha256"],
                "parent_finding_id": finding_id,
                "parent_task_id": parent_task_id,
                "slice_id": stable_phase_slice_id(
                    finding_id, parent_digest, phase, targets,
                    resource_ids if parent_resources else None,
                ),
                "phase": phase,
                "user_action_class": user_action_class,
                "target_realpaths": targets,
                "current_pre_hashes": {target: parent_hashes[target] for target in targets},
                "compensation_scope": parent["compensation_scope"],
                "parent_binding_digest": parent_digest,
                "slice_plan_digest": "",
                "slice_prehash_digest": "",
                "idempotency_key": "",
                "audit_id": parent["audit_id"],
                "artifact_set_sha256": parent["artifact_set_sha256"],
                "finding_snapshot_sha256": parent["finding_snapshot_sha256"],
                "created_at": stamp,
            }
            if parent_resources:
                child["resource_bindings"] = resource_bindings
            child["slice_plan_digest"] = phase_slice_plan_digest(child)
            child["slice_prehash_digest"] = sha256_bytes(canonical_json(
                {"filesystem": child["current_pre_hashes"], "resources": binding_resource_hashes(child)}
                if parent_resources else child["current_pre_hashes"]
            ))
            child["idempotency_key"] = phase_slice_idempotency_key(child)
            children.append(child)
        if covered != set(parent_targets):
            raise QueueError("phase-slice request must partition every frozen parent target")
        if covered_resources != set(parent_resources_by_id):
            raise QueueError("phase-slice request must partition every frozen typed resource")
        if len({child["slice_id"] for child in children}) != len(children):
            raise QueueError("phase-slice request generated duplicate stable slice IDs")
        children.sort(key=lambda item: item["slice_id"])
        queue["phase_slice_bindings"].extend(children)
        queue["phase_slice_bindings_digest"] = sha256_bytes(
            canonical_json(queue["phase_slice_bindings"])
        )
        queue["phase_slices_digest"] = queue["phase_slice_bindings_digest"]
        parent_record["status"] = "SKIPPED"
        parent_record["approval"] = None
        parent_record["lease"] = None
        parent_record["result"] = None
        barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
        if parent_task_id not in barrier:
            raise QueueError("phase-slice parent is absent from the apply barrier")
        barrier.remove(parent_task_id)
        for child in children:
            task_id = phase_slice_task_id(finding_id, child["slice_id"])
            if task_id in queue["tasks"] or task_id in barrier:
                raise QueueError("phase-slice task collision")
            definition = {
                "id": task_id,
                "title": f"Remediate {finding_id} phase {child['slice_id']}",
                "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation-slice", "owner": parent["owner"],
                "action_class": child["phase"], "depends_on": ["REMEDIATE-PREHASH-CHECK"],
                "domains": [parent["domain"]], "handler": None, "required": True,
                "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "phase_slice_binding": child,
            }
            queue["tasks"][task_id] = task_record(definition)
            barrier.append(task_id)
            append_event(
                queue, "PHASE_SLICE_BOUND", task_id,
                f"parent={finding_id}; phase={child['phase']}; targets={len(child['target_realpaths'])}",
            )
        return children

    return mutate(path, revision, operation)


def adopt_external_receipt(
    path: Path, packet_path: Path, revision: int,
) -> dict[str, Any]:
    """Adopt one exact already-applied A4 receipt without touching its targets."""
    fields = {
        "schema_version", "operation", "decision", "queue_id", "queue_path",
        "binding_revision", "queue_sha256", "catalog_sha256", "engine_sha256",
        "audit_id", "artifact_set_sha256", "finding_snapshot_sha256",
        "plan_digest", "target_bindings_digest", "phase_slice_bindings_digest",
        "task_id", "slice_id", "slice_plan_digest", "slice_prehash_digest",
        "original_pre_hashes", "current_posts", "portable_sources",
        "approval_sha256", "external_executor_sha256", "authorization_path",
        "authorization_sha256", "receipt_path", "receipt_sha256", "receipt_schema",
        "platform_permission_evidence_sha256", "one_time", "replay_key",
        "approval_authority", "mutation_authority", "sensitive_data_included",
        "raw_session_content_included",
    }
    with locked(path):
        queue, queue_sha = read_private_json_with_sha(path)
        validate_queue_data(queue, path=path)
        packet, packet_sha = read_private_json_with_sha(packet_path)
        if not isinstance(packet, dict) or set(packet) != fields:
            raise QueueError("external receipt adoption packet fields mismatch")
        if (
            packet.get("schema_version") != EXTERNAL_RECEIPT_ADOPTION_SCHEMA
            or packet.get("operation") != EXTERNAL_RECEIPT_ADOPTION_OPERATION
            or packet.get("decision") != "evidence_adopted"
            or packet.get("one_time") is not True
            or packet.get("approval_authority") is not False
            or packet.get("mutation_authority") is not False
            or packet.get("sensitive_data_included") is not False
            or packet.get("raw_session_content_included") is not False
        ):
            raise QueueError("external receipt adoption cannot grant authority")
        if (
            packet.get("queue_id") != queue["queue_id"]
            or packet.get("queue_path") != str(path)
            or packet.get("binding_revision") != revision
            or queue.get("revision") != revision
            or packet.get("queue_sha256") != queue_sha
            or packet.get("catalog_sha256") != queue["catalog_sha256"]
            or packet.get("engine_sha256") != engine_sha256()
            or packet.get("audit_id") != queue["audit_lineage"]["audit_id"]
            or packet.get("artifact_set_sha256") != queue["audit_lineage"]["artifact_set_sha256"]
            or packet.get("finding_snapshot_sha256") != queue["finding_snapshot_sha256"]
            or packet.get("plan_digest") != queue.get("plan_digest")
            or packet.get("target_bindings_digest") != queue.get("target_bindings_digest")
            or packet.get("phase_slice_bindings_digest") != queue.get("phase_slice_bindings_digest")
        ):
            raise QueueError("external receipt adoption Queue or lineage drift")
        task_id = _string(packet.get("task_id"), "adoption task_id", pattern=SLUG)
        record = queue["tasks"].get(task_id)
        binding = record.get("definition", {}).get("phase_slice_binding") if isinstance(record, dict) else None
        if (
            not isinstance(binding, dict)
            or record.get("status") != "READY"
            or record.get("lease") is not None
            or record.get("result") is not None
            or (record.get("approval") or {}).get("decision") != "approved"
            or binding.get("phase") != "A4"
            or binding.get("slice_id") != packet.get("slice_id")
            or binding.get("slice_plan_digest") != packet.get("slice_plan_digest")
            or binding.get("slice_prehash_digest") != packet.get("slice_prehash_digest")
            or binding.get("current_pre_hashes") != packet.get("original_pre_hashes")
        ):
            raise QueueError("external receipt adoption requires one approved READY A4 slice")
        scope = validate_prebinding_finding_scope(queue)
        if scope is None or binding.get("parent_finding_id") not in scope["selected_finding_ids"]:
            raise QueueError("external receipt adoption task is outside selected scope")
        if packet.get("approval_sha256") != sha256_bytes(canonical_json(record["approval"])):
            raise QueueError("external receipt adoption approval drift")
        auth_path = Path(packet.get("authorization_path", ""))
        receipt_path = Path(packet.get("receipt_path", ""))
        authorization, auth_sha = read_private_json_with_sha(auth_path)
        receipt, receipt_sha = read_private_json_with_sha(receipt_path)
        if (
            auth_sha != packet.get("authorization_sha256")
            or receipt_sha != packet.get("receipt_sha256")
            or receipt.get("schema_version") != packet.get("receipt_schema")
            or packet.get("receipt_schema") != EXTERNAL_RECEIPT_SCHEMA
            or receipt.get("authorization_sha256") != auth_sha
            or receipt.get("queue_id") != queue["queue_id"]
            or receipt.get("target_bindings_digest") != queue["target_bindings_digest"]
            or receipt.get("live_mutated") is not True
            or any(receipt.get(field) is not False for field in (
                "global_agents_mutated", "other_agent_files_mutated", "skills_mutated",
                "memory_mutated", "current_mutated", "cleanup_mutated",
            ))
        ):
            raise QueueError("external receipt adoption evidence drift")
        _sha_or_none(packet.get("external_executor_sha256"), "external executor sha256")
        _sha_or_none(packet.get("platform_permission_evidence_sha256"), "platform permission evidence sha256")
        expected_replay = sha256_bytes(canonical_json({
            "queue_id": queue["queue_id"], "revision": revision, "task_id": task_id,
            "receipt_sha256": receipt_sha, "authorization_sha256": auth_sha,
        }))
        if packet.get("replay_key") != expected_replay:
            raise QueueError("external receipt adoption replay key drift")
        posts = packet.get("current_posts")
        sources = packet.get("portable_sources")
        targets = binding["target_realpaths"]
        if not isinstance(posts, list) or not isinstance(sources, list) or len(posts) != len(targets) or len(sources) != len(targets):
            raise QueueError("external receipt adoption target evidence is incomplete")
        receipt_posts = {row.get("target_realpath"): row for row in receipt.get("targets", []) if isinstance(row, dict)}
        for target, post, source in zip(targets, posts, sources):
            if post.get("target_realpath") != target or source.get("target_realpath") != target:
                raise QueueError("external receipt adoption target order drift")
            target_path = Path(target)
            source_path = Path(source.get("source_realpath", ""))
            if target_path.is_symlink() or source_path.is_symlink() or not target_path.is_file() or not source_path.is_file():
                raise QueueError("external receipt adoption requires regular files")
            target_info = target_path.stat(follow_symlinks=False); source_info = source_path.stat(follow_symlinks=False)
            current_hash = sha256_file(target_path); source_hash = sha256_file(source_path)
            if (
                current_hash != post.get("post_sha256")
                or stat.S_IMODE(target_info.st_mode) != post.get("post_mode")
                or target_info.st_size != post.get("post_size")
                or source_hash != source.get("source_sha256")
                or stat.S_IMODE(source_info.st_mode) != source.get("source_mode")
                or source_info.st_size != source.get("source_size")
                or current_hash != source_hash
                or receipt_posts.get(target, {}).get("post_sha256") != current_hash
                or receipt_posts.get(target, {}).get("post_mode") != post.get("post_mode")
                or receipt_posts.get(target, {}).get("post_size") != post.get("post_size")
                or current_hash == binding["current_pre_hashes"][target]
            ):
                raise QueueError("external receipt adoption post-state drift")
        record["status"] = "SUCCEEDED"
        record["result"] = {
            "schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SUCCEEDED",
            "redacted_summary": "Adopted one exact platform-applied receipt; no target was written by Queue adoption.",
            "evidence_refs": [f"external-receipt-sha256:{receipt_sha}", f"adoption-packet-sha256:{packet_sha}"],
            "sensitive_data_included": False, "raw_session_content_included": False,
            "runtime_mutation": True,
            "verification_evidence": ["exact-post-state", "portable-live-byte-parity", "excluded-boundaries-false"],
        }
        record["lease"] = None
        append_event(queue, "EXTERNAL_RECEIPT_ADOPTED", task_id, f"receipt_sha256={receipt_sha}; target_writes=0")
        refresh(queue)
        queue["revision"] += 1; queue["updated_at"] = now()
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue


def enqueue_findings(path: Path, findings_path: Path, revision: int) -> dict[str, Any]:
    findings_path = findings_path.resolve()
    def operation(queue: dict[str, Any]) -> None:
        if queue["target_mode"] != "REMEDIATE" or queue["tasks"]["AUDIT-VALIDATE-ARTIFACTS"]["status"] != "SUCCEEDED":
            raise QueueError("findings require a REMEDIATE queue and successful canonical audit validation")
        audit = Path(queue["audit_directory"]).resolve()
        if findings_path != audit / "FINDINGS.jsonl" or findings_path.is_symlink():
            raise QueueError("findings must be canonical FINDINGS.jsonl in the bound audit directory")
        lineage = _audit_lineage(audit)
        rows = _read_findings(findings_path)
        snapshot = sha256_file(findings_path)
        prior = queue.get("finding_snapshot_sha256")
        if prior is not None and prior != snapshot:
            raise QueueError("finding snapshot drift after first ingestion")
        active = [row for row in rows if row["status"] != "fixed"]
        created: list[str] = []
        for row in active:
            task_id = f"REMEDIATE-FINDING-{row['id']}"
            if task_id in queue["tasks"]:
                continue
            action = row["action_class"]
            action_class = "A2" if action in {"auto_fix_safe", "manual_only"} else "A3"
            binding = {
                "audit_id": lineage["audit_id"], "artifact_set_sha256": lineage["artifact_set_sha256"],
                "finding_snapshot_sha256": snapshot, "finding_id": row["id"], "domain": row["domain"],
                "severity": row["severity"], "owner": row["owner"], "root_cause": row["root_cause"],
                "recommended_fix": row["recommended_fix"],
                "finding_action": action, "verification": row["verification"],
                "target_realpaths": [], "current_pre_hashes": {},
                "compensation_scope": row["scope"], "targets_bound": False,
            }
            binding["finding_plan_digest"] = sha256_bytes(canonical_json({
                "recommended_fix": row["recommended_fix"], "verification": row["verification"],
                "target_realpaths": binding["target_realpaths"], "compensation_scope": binding["compensation_scope"],
            }))
            binding["prehash_digest"] = sha256_bytes(canonical_json(binding["current_pre_hashes"]))
            binding["idempotency_key"] = sha256_bytes(canonical_json([queue["queue_id"], row["id"], queue["catalog_sha256"], snapshot]))
            definition = {
                "id": task_id, "title": f"Remediate {row['id']}", "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation", "owner": row["owner"], "action_class": action_class,
                "depends_on": ["REMEDIATE-PREHASH-CHECK"], "domains": [row["domain"]], "handler": None,
                "required": True, "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "finding_binding": binding,
            }
            status = "MANUAL_CHECK" if action == "manual_only" else "PENDING"
            queue["tasks"][task_id] = task_record(definition, status)
            created.append(task_id)
        barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
        for task_id in created:
            if task_id not in barrier:
                barrier.append(task_id)
        queue["audit_lineage"] = lineage
        queue["finding_snapshot_sha256"] = snapshot
        ingest = queue["tasks"]["REMEDIATE-INGEST-FINDINGS"]
        ingest["status"] = "SUCCEEDED"
        ingest["result"] = {"schema_version": RESULT_SCHEMA, "task_id": "REMEDIATE-INGEST-FINDINGS", "outcome": "SUCCEEDED", "redacted_summary": f"Ingested {len(active)} active findings.", "evidence_refs": [f"audit:{lineage['audit_id']}", f"findings-sha256:{snapshot}"], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": False}
        # Backward-compatible fail-closed bridge for catalogs predating the
        # explicit target-binding task.  New catalogs always bind from the
        # REMEDIATE-TARGET-BINDINGS result, not from audit-schema requirements.
        if "REMEDIATE-TARGET-BINDINGS" not in queue["tasks"]:
            legacy_bindings = [
                {"finding_id": row["id"], "target_realpaths": row.get("target_realpaths"), "current_pre_hashes": row.get("current_pre_hashes"), "compensation_scope": row.get("compensation_scope")}
                for row in active if row["action_class"] in {"auto_fix_safe", "approval_required"}
            ]
            if legacy_bindings and all(item["target_realpaths"] is not None and item["current_pre_hashes"] is not None and item["compensation_scope"] is not None for item in legacy_bindings):
                apply_target_bindings(queue, legacy_bindings)
        if not active:
            for task_id in (
                "REMEDIATE-PLAN", "REMEDIATE-TARGET-BINDINGS", "REMEDIATE-APPROVAL-GATE",
                "REMEDIATE-PREHASH-CHECK", "REMEDIATE-APPLY-BARRIER", "REMEDIATE-PROJECT-RECORD",
                "REMEDIATE-RUNTIME-MEMORY-SYNC", "REMEDIATE-REFRESH-MANIFESTS",
                "REMEDIATE-SYNC-LIVE", "REMEDIATE-SAFE-CLEANUP",
            ):
                if task_id in queue["tasks"]:
                    queue["tasks"][task_id]["status"] = "SKIPPED"
        append_event(queue, "FINDINGS_ENQUEUED", "REMEDIATE-INGEST-FINDINGS", f"active={len(active)}; created={len(created)}; audit_id={lineage['audit_id']}")
    return mutate(path, revision, operation)[0]


def output(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))


def add_output_options(parser: argparse.ArgumentParser) -> None:
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--full", action="store_true", help="Emit the full validated Queue ledger.")
    formats.add_argument("--summary", action="store_true", help="Emit only the compact Queue summary.")
    parser.add_argument("--task", help="Include one compact task view in the receipt.")
    parser.add_argument("--event", action="append", help="Filter the bounded event window by event name; repeatable.")
    parser.add_argument("--event-limit", type=int, default=5, help="Bound the receipt event window to 0-20 entries.")


def validate_output_options(
    args: argparse.Namespace, queue: dict[str, Any] | None = None,
) -> None:
    """Validate receipt controls before any Queue mutation is attempted."""
    if not hasattr(args, "event_limit"):
        return
    if args.event_limit < 0 or args.event_limit > 20:
        raise QueueError(
            "event limit is outside the supported range",
            error_class="input",
            error_code="EVENT_LIMIT_INVALID",
        )
    if args.full and (args.summary or args.task or args.event or args.event_limit != 5):
        raise QueueError(
            "full output cannot be combined with receipt filters",
            error_class="input",
            error_code="OUTPUT_FILTER_CONFLICT",
        )
    if args.task and queue is not None and args.task not in queue.get("tasks", {}):
        raise QueueError(
            "selected task is unknown",
            error_class="input",
            error_code="TASK_NOT_FOUND",
        )


def prevalidate_cli_output(args: argparse.Namespace) -> None:
    """Resolve task filters read-only before init or any existing-Queue write."""
    validate_output_options(args)
    if not getattr(args, "task", None):
        return
    if args.command in {
        "init", "successor-from-terminated", "successor-from-complete-audit",
    }:
        catalog, _, _ = load_catalog(args.catalog)
        allowed = {
            item["id"] for item in catalog["tasks"]
            if (args.target_mode if args.command == "init" else "AUDIT") in item["applies_to"]
        }
        if args.task not in allowed:
            raise QueueError(
                "selected task is unknown for target mode",
                error_class="input",
                error_code="TASK_NOT_FOUND",
            )
        return
    queue_path = getattr(args, "queue", None)
    if queue_path is not None:
        validate_output_options(args, load_queue(queue_path))


def queue_receipt(
    queue: dict[str, Any], queue_path: Path, operation: str, args: argparse.Namespace,
    *, extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    validate_output_options(args, queue)
    if args.full:
        # bind-phase-slices historically returned a wrapper containing both
        # the full Queue and the generated binding set.  Preserve that exact
        # opt-in surface while compact mode uses one receipt.
        return {"queue": queue, **extra} if extra else queue
    failure = queue.get("failure_summary") or {}
    events = queue.get("events", [])
    if args.event:
        accepted = set(args.event)
        events = [event for event in events if event.get("event") in accepted]
    event_window = [] if args.summary else [
        {
            "seq": event["seq"],
            "timestamp": event["timestamp"],
            "event": event["event"],
            "task_id": event["task_id"],
        }
        for event in events[-args.event_limit:]
    ] if args.event_limit else []
    receipt: dict[str, Any] = {
        "schema_version": RECEIPT_SCHEMA,
        "ok": True,
        "operation": operation,
        "queue_id": queue["queue_id"],
        "queue_path": str(queue_path.resolve()),
        "queue_sha256": f"sha256:{sha256_file(queue_path.resolve())}",
        "run_id": queue["run_id"],
        "revision": queue["revision"],
        "target_mode": queue["target_mode"],
        "state": queue["state"],
        "current_stage": queue["current_stage"],
        "counts": queue["counts"],
        "next_tasks": [
            {
                "task_id": item["task_id"],
                "status": item["status"],
                "action_class": queue["tasks"][item["task_id"]]["definition"]["action_class"],
                "platform_permission_required": (
                    queue["tasks"][item["task_id"]]["definition"]["action_class"]
                    in {"A3", "A4"}
                ),
            }
            for item in next_tasks(queue)
        ],
        "error_class": failure.get("error_class"),
        "error_code": failure.get("error_code"),
        "last_failed_task": failure.get("last_failed_task"),
        "event_window": event_window,
    }
    if args.task and not args.summary:
        record = queue["tasks"].get(args.task)
        if record is None:  # defensive; prevalidation and the call above reject this
            raise QueueError("selected task is unknown", error_class="input", error_code="TASK_NOT_FOUND")
        evidence = record.get("command_evidence") or {}
        receipt["selected_task"] = {
            "task_id": args.task,
            "status": record["status"],
            "attempts": record["attempts"],
            "stage": record["definition"]["stage"],
            "owner": record["definition"]["owner"],
            "action_class": record["definition"]["action_class"],
            "platform_permission_required": (
                record["definition"]["action_class"] in {"A3", "A4"}
            ),
            "error_class": evidence.get("error_class"),
            "error_code": evidence.get("error_code"),
        }
    if extra:
        if operation == "bind-phase-slices" and "phase_slice_bindings" in extra:
            bindings = extra["phase_slice_bindings"]
            receipt["phase_slice_binding_count"] = len(bindings)
            receipt["phase_slice_bindings_digest"] = queue.get(
                "phase_slice_bindings_digest",
            )
        else:
            receipt.update(extra)
    return receipt


def emit_queue(
    queue: dict[str, Any], queue_path: Path, operation: str, args: argparse.Namespace,
    *, extra: dict[str, Any] | None = None,
) -> None:
    output(queue_receipt(queue, queue_path, operation, args, extra=extra))


def compatible_resume_engine(
    path: Path, authorization_path: Path, revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Record one plan-bound engine handover without replacing Queue lineage."""
    authorization_path = authorization_path.resolve()
    authorization = read_private_json(authorization_path)
    authorization_sha256 = sha256_file(authorization_path)

    def operation(queue: dict[str, Any]) -> None:
        if not isinstance(authorization, dict) or set(authorization) != ENGINE_RESUME_FIELDS - {"authorization_sha256"}:
            raise QueueError("engine resume authorization fields mismatch")
        new_engine = engine_sha256()
        if (
            authorization.get("schema_version") != ENGINE_RESUME_SCHEMA
            or authorization.get("operation") != "compatible-resume"
            or authorization.get("decision") != "approved"
            or authorization.get("queue_id") != queue["queue_id"]
            or authorization.get("queue_path") != str(path.resolve())
            or authorization.get("queue_revision") != queue["revision"]
            or authorization.get("queue_pre_sha256") != expected_queue_sha256
            or authorization.get("catalog_sha256") != queue["catalog_sha256"]
            or authorization.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id")
            or authorization.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256")
            or authorization.get("plan_digest") != queue.get("plan_digest")
            or authorization.get("old_engine_sha256") not in COMPATIBLE_ENGINE_PREDECESSORS
            or authorization.get("new_engine_sha256") != new_engine
            or authorization.get("excluded_actions") != ENGINE_RESUME_EXCLUSIONS
            or authorization.get("expires_on_drift") is not True
            or authorization.get("sensitive_data_included") is not False
            or authorization.get("raw_session_content_included") is not False
        ):
            raise QueueError("engine resume authorization does not match exact Queue lineage")
        _string(authorization.get("approver"), "engine resume approver", pattern=SLUG)
        _string(authorization.get("rationale"), "engine resume rationale")
        _sha_or_none(authorization.get("approval_evidence_sha256"), "engine resume approval evidence")
        parse_time(authorization.get("issued_at"), "engine resume issued_at")
        if sha256_file(path.resolve()) != expected_queue_sha256:
            raise QueueError("Queue changed before compatible engine resume")
        if queue.get("target_mode") != "REMEDIATE" or queue.get("current_stage") != "REMEDIATE":
            raise QueueError("compatible engine resume requires active REMEDIATE Queue")
        if queue["tasks"]["REMEDIATE-TARGET-BINDINGS"].get("status") != "READY":
            raise QueueError("compatible engine resume must precede target binding")
        if any(record.get("lease") is not None or record.get("approval") is not None for record in queue["tasks"].values()):
            raise QueueError("compatible engine resume cannot cross a lease or approval")
        if queue.get("engine_transitions"):
            raise QueueError("compatible engine resume is single-use")
        marker = dict(authorization)
        marker["authorization_sha256"] = authorization_sha256
        queue["engine_transitions"] = [marker]
        append_event(
            queue, ENGINE_RESUME_EVENT, "REMEDIATE-TARGET-BINDINGS",
            f"old_engine={marker['old_engine_sha256'][:16]}; new_engine={new_engine[:16]}; plan_unchanged=true",
        )

    return mutate(
        path, revision, operation, expected_queue_sha256=expected_queue_sha256,
    )[0]


def _pid_recovery_preserved_prefix(queue: dict[str, Any]) -> dict[str, Any]:
    """Freeze every lineage/success prefix that this one-purpose recovery cannot edit."""
    immutable_fields = (
        "schema_version", "queue_id", "run_id", "target_mode", "project_root",
        "catalog_path", "catalog_sha256", "audit_directory",
        "post_audit_directory", "audit_lineage", "finding_snapshot_sha256",
        "findings", "plan_digest", "finding_bindings", "target_bindings_digest",
        "phase_slices_digest", "phase_slice_bindings",
        "phase_slice_bindings_digest", "approval_contract_version",
    )
    stage_prefix = [
        entry for entry in queue["stage_history"]
        if STAGES.index(entry["stage"]) <= STAGES.index("REMEDIATE")
    ]
    successful = {
        task_id: record for task_id, record in queue["tasks"].items()
        if record.get("status") == "SUCCEEDED"
        and task_id != "REMEDIATE-APPROVAL-GATE"
    }
    terminal = {
        task_id: record for task_id, record in queue["tasks"].items()
        if record.get("status") in {
            "SUCCEEDED", "MANUAL_CHECK", "CANCELLED", "SKIPPED",
        }
        and task_id not in {
            "REMEDIATE-APPROVAL-GATE", "REMEDIATE-PREHASH-CHECK",
        }
    }
    return {
        "lineage": {field: queue.get(field) for field in immutable_fields},
        "task_definitions": {
            task_id: record.get("definition")
            for task_id, record in queue["tasks"].items()
        },
        "successful_tasks": successful,
        "terminal_tasks": terminal,
        "events": queue["events"],
        "stage_prefix": stage_prefix,
        "prior_transitions": queue.get("engine_transitions", []),
    }


def _pid_recovery_descendants(queue: dict[str, Any], root_task_id: str) -> set[str]:
    descendants: set[str] = set()
    changed = True
    while changed:
        changed = False
        for task_id, record in queue["tasks"].items():
            dependencies = (
                record["definition"].get("depends_on", [])
                + record.get("dynamic_depends_on", [])
            )
            if task_id not in descendants and any(
                dependency == root_task_id or dependency in descendants
                for dependency in dependencies
            ):
                descendants.add(task_id)
                changed = True
    return descendants


def _pid_recovery_resource_proof(
    queue: dict[str, Any], authorization: dict[str, Any],
) -> tuple[str, str, str]:
    target = queue["tasks"]["REMEDIATE-TARGET-BINDINGS"].get("result") or {}
    bindings = target.get("finding_bindings")
    if not isinstance(bindings, list) or len(bindings) != 1:
        raise QueueError("PID-prehash recovery requires one exact Finding binding")
    resources = validate_resource_bindings(
        bindings[0].get("resource_bindings", []), sample_current=False,
    )
    by_type = {item["resource_type"]: item for item in resources}
    if set(by_type) != {"launchd_service", "postgresql_schema"}:
        raise QueueError("PID-prehash recovery requires exact PostgreSQL and launchd bindings")
    launchd = by_type["launchd_service"]
    postgres = by_type["postgresql_schema"]
    launchd_receipt = _TYPED_RESOURCE_STATE.sample_binding(launchd)
    postgres_receipt = _TYPED_RESOURCE_STATE.sample_binding(postgres)
    if (
        launchd_receipt.get("sensitive_data_included") is not False
        or launchd_receipt.get("raw_output_included") is not False
        or postgres_receipt.get("sensitive_data_included") is not False
        or postgres_receipt.get("raw_output_included") is not False
    ):
        raise QueueError("PID-prehash recovery forbids sensitive or raw resource evidence")
    expected_launchd = launchd["current_state_hash"]
    current_launchd = launchd_receipt.get("state_hash")
    current_postgres = postgres_receipt.get("state_hash")
    if (
        current_launchd == expected_launchd
        or not _TYPED_RESOURCE_STATE._launchd_pid_only_prehash_match(
            launchd, launchd_receipt,
        )
        or current_postgres != postgres["current_state_hash"]
        or authorization.get("expected_launchd_state_sha256") != expected_launchd
        or authorization.get("current_launchd_state_sha256") != current_launchd
        or authorization.get("postgresql_state_sha256") != current_postgres
    ):
        raise QueueError("PID-prehash recovery resource proof drifted")
    return expected_launchd, current_launchd, current_postgres


def validate_pid_prehash_engine_recovery_source(
    queue: dict[str, Any], path: Path, authorization: Any,
    authorization_sha256: str, expected_queue_sha256: str,
) -> dict[str, Any]:
    """Validate the unique rev101 PID-only failure under its stored old engine."""
    if (
        not isinstance(authorization, dict)
        or set(authorization)
        != PID_PREHASH_ENGINE_RECOVERY_FIELDS - {"authorization_sha256"}
    ):
        raise QueueError("PID-prehash recovery authorization fields mismatch")
    old_engine = stored_remediation_approval_engine_sha256(queue)
    new_engine = engine_sha256()
    prior = queue.get("engine_transitions", [])
    preserved_prefix_sha256 = sha256_bytes(
        canonical_json(_pid_recovery_preserved_prefix(queue)),
    )
    expected = {
        "schema_version": PID_PREHASH_ENGINE_RECOVERY_SCHEMA,
        "operation": "recover-pid-prehash-engine",
        "decision": "approved",
        "queue_id": queue.get("queue_id"),
        "queue_path": str(path.resolve()),
        "queue_revision": queue.get("revision"),
        "queue_pre_sha256": expected_queue_sha256,
        "catalog_sha256": queue.get("catalog_sha256"),
        "audit_id": (queue.get("audit_lineage") or {}).get("audit_id"),
        "finding_snapshot_sha256": queue.get("finding_snapshot_sha256"),
        "plan_digest": queue.get("plan_digest"),
        "target_bindings_digest": queue.get("target_bindings_digest"),
        "phase_slice_bindings_digest": queue.get("phase_slice_bindings_digest"),
        "old_engine_sha256": old_engine,
        "new_engine_sha256": new_engine,
        "prior_transition_sha256": (
            sha256_bytes(canonical_json(prior[0])) if len(prior) == 1 else None
        ),
        "preserved_prefix_sha256": preserved_prefix_sha256,
        "failed_task_id": "REMEDIATE-PREHASH-CHECK",
        "excluded_actions": ENGINE_RESUME_EXCLUSIONS,
        "expires_on_drift": True,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    for field, value in expected.items():
        if authorization.get(field) != value:
            raise QueueError(f"PID-prehash recovery authorization binding mismatch: {field}")
    _string(authorization.get("approver"), "PID-prehash recovery approver", pattern=SLUG)
    _string(authorization.get("rationale"), "PID-prehash recovery rationale")
    _sha_or_none(
        authorization.get("approval_evidence_sha256"),
        "PID-prehash recovery approval evidence",
    )
    parse_time(authorization.get("issued_at"), "PID-prehash recovery issued_at")
    _sha_or_none(
        authorization_sha256, "PID-prehash recovery authorization SHA-256",
    )
    if (
        queue.get("queue_id") != PID_PREHASH_ENGINE_RECOVERY_QUEUE_ID
        or queue.get("revision") != PID_PREHASH_ENGINE_RECOVERY_SOURCE_REVISION
        or old_engine != PID_PREHASH_ENGINE_RECOVERY_PREDECESSOR_SHA256
        or queue.get("state") != "PARTIAL"
        or queue.get("current_stage") != "CLOSEOUT"
        or len(prior) != 1
        or prior[0].get("schema_version") != ENGINE_RESUME_SCHEMA
        or prior[0].get("new_engine_sha256") != old_engine
    ):
        raise QueueError("PID-prehash recovery source Queue identity is invalid")
    if any(record.get("lease") is not None for record in queue["tasks"].values()):
        raise QueueError("PID-prehash recovery forbids active leases")
    failed = [
        task_id for task_id, record in queue["tasks"].items()
        if record.get("status") == "FAILED"
    ]
    if failed != ["REMEDIATE-PREHASH-CHECK"]:
        raise QueueError("PID-prehash recovery requires the unique failed task")
    prehash = queue["tasks"]["REMEDIATE-PREHASH-CHECK"]
    result = prehash.get("result")
    if (
        prehash.get("attempts") != 1
        or prehash.get("approval") is not None
        or not isinstance(result, dict)
        or result.get("outcome") != "FAILED"
        or result.get("runtime_mutation") is not False
        or result.get("sensitive_data_included") is not False
        or result.get("raw_session_content_included") is not False
    ):
        raise QueueError("PID-prehash recovery failure evidence is invalid")
    gate = queue["tasks"]["REMEDIATE-APPROVAL-GATE"]
    if (
        gate.get("status") != "SUCCEEDED"
        or gate.get("lease") is not None
        or not isinstance(gate.get("approval"), dict)
        or gate["approval"].get("engine_sha256") != old_engine
        or not isinstance(gate.get("result"), dict)
        or gate["result"].get("runtime_mutation") is not False
    ):
        raise QueueError("PID-prehash recovery requires the invalidated old-engine gate")
    expected_launchd, current_launchd, current_postgres = (
        _pid_recovery_resource_proof(queue, authorization)
    )
    expected_refs = [
        f"launchd-expected-state-sha256:{expected_launchd}",
        f"launchd-current-state-sha256:{current_launchd}",
        f"postgresql-current-state-sha256:{current_postgres}",
        "audit-evidence:EV-GLOBAL-KNOWLEDGE-OS-2-PREHASH",
    ]
    if result.get("evidence_refs") != expected_refs:
        raise QueueError("PID-prehash recovery failure evidence does not prove PID-only drift")
    return {
        "old_engine": old_engine,
        "new_engine": new_engine,
        "preserved_prefix_sha256": preserved_prefix_sha256,
    }


def recover_pid_prehash_engine(
    path: Path, authorization_path: Path, revision: int,
    expected_queue_sha256: str,
) -> dict[str, Any]:
    """Perform one exact append-only recovery; this is not compatible-resume."""
    path = path.resolve()
    authorization_path = authorization_path.resolve()
    authorization, authorization_sha256 = read_private_json_with_sha(authorization_path)
    with locked(path):
        queue, current_sha = read_private_json_with_sha(path)
        if current_sha != expected_queue_sha256 or queue.get("revision") != revision:
            raise QueueError("PID-prehash recovery Queue precondition drifted")
        old_engine = stored_remediation_approval_engine_sha256(queue)
        validate_queue_data(
            queue, path=path, _approval_engine_sha256=old_engine,
        )
        proof = validate_pid_prehash_engine_recovery_source(
            queue, path, authorization, authorization_sha256,
            expected_queue_sha256,
        )
        source = json.loads(json.dumps(queue))
        descendants = _pid_recovery_descendants(queue, "REMEDIATE-PREHASH-CHECK")
        blocked = {
            task_id for task_id, record in queue["tasks"].items()
            if record.get("status") == "BLOCKED"
        }
        if blocked - descendants:
            raise QueueError("PID-prehash recovery descendant state drifted")
        gate = queue["tasks"]["REMEDIATE-APPROVAL-GATE"]
        gate["status"] = "PENDING"
        gate["approval"] = None
        gate["result"] = None
        gate["command_evidence"] = None
        prehash = queue["tasks"]["REMEDIATE-PREHASH-CHECK"]
        prehash["status"] = "PENDING"
        prehash["result"] = None
        prehash["command_evidence"] = None
        for task_id in blocked:
            queue["tasks"][task_id]["status"] = "PENDING"
        queue["stage_history"] = [
            entry for entry in queue["stage_history"]
            if STAGES.index(entry["stage"]) <= STAGES.index("REMEDIATE")
        ]
        marker = dict(authorization)
        marker["authorization_sha256"] = authorization_sha256
        queue["engine_transitions"].append(marker)
        append_event(
            queue, PID_PREHASH_ENGINE_RECOVERY_EVENT,
            "REMEDIATE-PREHASH-CHECK",
            f"old_engine={proof['old_engine'][:16]}; new_engine={proof['new_engine'][:16]}; pid_only=true; reapproval_required=true",
        )
        refresh(queue)
        queue["revision"] += 1
        queue["updated_at"] = now()
        if (
            queue["tasks"]["REMEDIATE-APPROVAL-GATE"]["status"]
            != "WAITING_APPROVAL"
            or queue["tasks"]["REMEDIATE-PREHASH-CHECK"]["status"] != "PENDING"
            or queue.get("current_stage") != "REMEDIATE"
            or queue.get("state") != "WAITING_APPROVAL"
        ):
            raise QueueError("PID-prehash recovery did not restore the approval boundary")
        after = _pid_recovery_preserved_prefix(queue)
        before = _pid_recovery_preserved_prefix(source)
        preserved_checks = {
            "lineage": after["lineage"] == before["lineage"],
            "definitions": after["task_definitions"] == before["task_definitions"],
            "success": after["successful_tasks"] == before["successful_tasks"],
            "terminal": after["terminal_tasks"] == before["terminal_tasks"],
            "events": after["events"][:-1] == before["events"],
            "stage": after["stage_prefix"] == before["stage_prefix"],
            "transition": after["prior_transitions"][:-1] == before["prior_transitions"],
            "prefix_hash": sha256_bytes(canonical_json(before))
            == proof["preserved_prefix_sha256"],
        }
        if not all(preserved_checks.values()):
            failed = ",".join(key for key, passed in preserved_checks.items() if not passed)
            raise QueueError(f"PID-prehash recovery changed preserved Queue lineage: {failed}")
        validate_queue_data(queue, path=path)
        atomic_write(path, queue)
        return queue


def error_receipt(args: argparse.Namespace, exc: BaseException) -> dict[str, Any]:
    error_class = getattr(exc, "error_class", None)
    error_code = getattr(exc, "error_code", None)
    if (
        getattr(args, "command", None) == "validate-queue"
        and isinstance(exc, QueueError)
        and error_code in {"QUEUE_INVALID", "QUEUE_LEDGER_INVALID"}
    ):
        error_class, error_code = classify_queue_validation_error(exc)
    if error_class is None or error_code is None:
        if isinstance(exc, PermissionError):
            error_class, error_code = "permission", "FILESYSTEM_PERMISSION_DENIED"
        elif isinstance(exc, FileNotFoundError):
            error_class, error_code = "dependency", "FILESYSTEM_INPUT_NOT_FOUND"
        elif isinstance(exc, subprocess.TimeoutExpired):
            error_class, error_code = "timeout", "COMMAND_TIMEOUT"
        elif isinstance(exc, OSError):
            error_class, error_code = "filesystem", "FILESYSTEM_OPERATION_FAILED"
        else:
            error_class, error_code = "internal", "UNCLASSIFIED_FAILURE"
    return {
        "schema_version": ERROR_RECEIPT_SCHEMA,
        "ok": False,
        "operation": getattr(args, "command", "unknown"),
        "error_class": error_class,
        "error_code": error_code,
        # Never echo an unvalidated CLI task/path token into an error receipt.
        "last_failed_task": None,
    }


def classify_queue_validation_error(exc: QueueError) -> tuple[str, str]:
    """Map validate-queue ledger failures to stable non-secret diagnostics."""
    message = str(exc)
    mappings = (
        ("catalog hash drift", "validation", "QUEUE_CATALOG_HASH_DRIFT"),
        ("queue schema_version mismatch", "validation", "QUEUE_SCHEMA_MISMATCH"),
        ("invalid JSON in", "input", "QUEUE_JSON_INVALID"),
        ("regular non-symlink file required", "input", "QUEUE_FILE_NOT_REGULAR"),
        ("queue target, stage, or state is invalid", "validation", "QUEUE_STATE_INVALID"),
        ("queue authority paths or catalog hash are invalid", "validation", "QUEUE_AUTHORITY_INVALID"),
        ("queue tasks must be a non-empty object", "validation", "QUEUE_TASKS_INVALID"),
        ("fixed task definition drift", "validation", "QUEUE_FIXED_TASK_DEFINITION_DRIFT"),
        ("successful command has nonzero exit code", "validation", "QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS"),
        ("stage_history", "validation", "QUEUE_STAGE_HISTORY_INVALID"),
        ("bound post-remediation audit artifacts drifted", "validation", "QUEUE_POST_AUDIT_DRIFT"),
        ("failure summary", "validation", "QUEUE_FAILURE_SUMMARY_INVALID"),
    )
    for needle, error_class, error_code in mappings:
        if needle in message:
            return error_class, error_code
    return "validation", "QUEUE_LEDGER_INVALID"


class RedactedArgumentParser(argparse.ArgumentParser):
    """Convert argparse diagnostics into one stable JSON-safe error."""

    def error(self, message: str) -> None:
        raise QueueError(
            "command-line arguments are invalid",
            error_class="input",
            error_code="CLI_ARGUMENT_INVALID",
        )


def parser() -> argparse.ArgumentParser:
    root = RedactedArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    # Fixed internal child probe. It accepts only a typed identity JSON object
    # and is invoked through the allowlisted venv interpreter by this engine.
    one = sub.add_parser("_typed-postgres-probe"); one.add_argument("--identity-json", required=True)
    one = sub.add_parser("validate-catalog"); one.add_argument("--catalog", type=Path, required=True)
    one = sub.add_parser("init"); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--target-mode", choices=TARGETS, required=True); one.add_argument("--audit-directory", type=Path); one.add_argument("--post-audit-directory", type=Path)
    add_output_options(one)
    one = sub.add_parser("successor-from-terminated"); one.add_argument("--predecessor", type=Path, required=True); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--audit-directory", type=Path, required=True); add_output_options(one)
    one = sub.add_parser("successor-from-complete-audit"); one.add_argument("--predecessor", type=Path, required=True); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--audit-directory", type=Path, required=True); add_output_options(one)
    one = sub.add_parser("create-remediation-successor-from-partial-closeout"); one.add_argument("--predecessor", type=Path, required=True); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--post-audit-directory", type=Path, required=True); add_output_options(one)
    one = sub.add_parser("inspect"); one.add_argument("--queue", type=Path, required=True); add_output_options(one)
    for name in ("next", "validate-queue"):
        one = sub.add_parser(name); one.add_argument("--queue", type=Path, required=True)
    one = sub.add_parser(POST_EXACT14_RECOVERY_OPERATION); one.add_argument("--queue", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("claim"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--worker", required=True); one.add_argument("--lease-seconds", type=int, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("complete"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--result", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("approve"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--approval", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("execute"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("retry"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("retry-restore"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("cancel"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id"); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    for name in (
        "supersede", "recover-superseded-cancel",
        "terminate-invalid-expired-a3-lease",
        DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION,
        "terminate-catalog-drift-successor",
    ):
        one = sub.add_parser(name)
        one.add_argument("--queue", type=Path, required=True)
        one.add_argument("--authorization", type=Path, required=True)
        one.add_argument("--expected-revision", type=int, required=True)
        one.add_argument("--expected-queue-sha256", required=True)
        add_output_options(one)
    one = sub.add_parser("reconcile"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("enqueue-findings"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--findings", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("record-audit-supplement"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--directory", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("record-manual-check-supplement"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--supplement", type=Path, required=True); one.add_argument("--union-first-plan", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("bind-prebinding-scope"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--packet", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser(HEALTHY_CURRENT_ACCEPTANCE_OPERATION); one.add_argument("--queue", type=Path, required=True); one.add_argument("--packet", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("adopt-external-receipt"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--packet", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("bind-phase-slices"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--request", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    one = sub.add_parser("compatible-resume-engine"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("recover-pid-prehash-engine"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); one.add_argument("--expected-queue-sha256", required=True); add_output_options(one)
    one = sub.add_parser("continue-to-remediate"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--post-audit-directory", type=Path, required=True); one.add_argument("--authorization", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True); add_output_options(one)
    return root


def main(argv: list[str] | None = None) -> int:
    args = argparse.Namespace(command="parse")
    try:
        args = parser().parse_args(argv)
        prevalidate_cli_output(args)
        if args.command == "_typed-postgres-probe":
            identity = json.loads(args.identity_json, object_pairs_hook=_typed_strict_object)
            if not isinstance(identity, dict):
                raise QueueError("typed PostgreSQL identity is invalid")
            print(json.dumps(_TYPED_RESOURCE_STATE.postgres_child(identity), sort_keys=True, separators=(",", ":")))
        elif args.command == "validate-catalog":
            catalog, digest, summary = load_catalog(args.catalog); output({"ok": True, "catalog_sha256": digest, "task_count": summary["task_count"], "domain_owner_count": summary["domain_owner_count"]})
        elif args.command == "init":
            emit_queue(init_queue(args.catalog, args.project_root, args.output, args.run_id, args.target_mode, args.audit_directory, args.post_audit_directory), args.output, args.command, args)
        elif args.command == "successor-from-terminated":
            emit_queue(successor_from_terminated(
                args.predecessor, args.catalog, args.project_root, args.output,
                args.run_id, args.audit_directory,
            ), args.output, args.command, args)
        elif args.command == "successor-from-complete-audit":
            emit_queue(successor_from_complete_audit(
                args.predecessor, args.catalog, args.project_root, args.output,
                args.run_id, args.audit_directory,
            ), args.output, args.command, args)
        elif args.command == "create-remediation-successor-from-partial-closeout":
            emit_queue(create_remediation_successor_from_partial_closeout(
                args.predecessor, args.catalog, args.project_root, args.output,
                args.run_id, args.post_audit_directory,
            ), args.output, args.command, args)
        elif args.command == "inspect":
            emit_queue(load_queue(args.queue), args.queue, args.command, args)
        elif args.command == "next":
            queue = load_queue(args.queue); output({"queue_id": queue["queue_id"], "revision": queue["revision"], "state": queue["state"], "tasks": next_tasks(queue)})
        elif args.command == "validate-queue":
            output(validate_queue_for_readonly_cli(args.queue))
        elif args.command == POST_EXACT14_RECOVERY_OPERATION:
            emit_queue(recover_post_exact14_finalization(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "claim":
            emit_queue(claim_task(args.queue, args.task_id, args.worker, args.lease_seconds, args.expected_revision), args.queue, args.command, args)
        elif args.command == "complete":
            emit_queue(complete_task(args.queue, args.task_id, args.result, args.expected_revision), args.queue, args.command, args)
        elif args.command == "approve":
            emit_queue(approve_task(args.queue, args.task_id, args.approval, args.expected_revision), args.queue, args.command, args)
        elif args.command == "execute":
            emit_queue(execute_task(args.queue, args.task_id, args.expected_revision), args.queue, args.command, args)
        elif args.command == "retry":
            emit_queue(retry_task(args.queue, args.task_id, args.expected_revision), args.queue, args.command, args)
        elif args.command == "retry-restore":
            emit_queue(retry_restore_task(args.queue, args.expected_revision), args.queue, args.command, args)
        elif args.command == "cancel":
            emit_queue(cancel(args.queue, args.expected_revision, args.task_id), args.queue, args.command, args)
        elif args.command == "supersede":
            emit_queue(supersede(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "terminate-invalid-expired-a3-lease":
            emit_queue(terminate_invalid_expired_a3_lease(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == DOUBLE_EXPIRED_A3_TERMINAL_SUPERSEDE_OPERATION:
            emit_queue(terminate_double_expired_a3_terminal_supersede_v1(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "terminate-catalog-drift-successor":
            emit_queue(terminate_catalog_drift_successor(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "recover-superseded-cancel":
            emit_queue(recover_superseded_cancel(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "reconcile":
            emit_queue(reconcile(args.queue, args.expected_revision), args.queue, args.command, args)
        elif args.command == "enqueue-findings":
            emit_queue(enqueue_findings(args.queue, args.findings, args.expected_revision), args.queue, args.command, args)
        elif args.command == "record-audit-supplement":
            emit_queue(record_audit_supplement(args.queue, args.directory, args.expected_revision), args.queue, args.command, args)
        elif args.command == "record-manual-check-supplement":
            emit_queue(record_manual_check_supplement(
                args.queue, args.supplement, args.union_first_plan,
                args.expected_revision, args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "bind-prebinding-scope":
            emit_queue(bind_prebinding_scope(
                args.queue, args.packet, args.expected_revision,
            ), args.queue, args.command, args)
        elif args.command == HEALTHY_CURRENT_ACCEPTANCE_OPERATION:
            emit_queue(accept_healthy_current(
                args.queue, args.packet, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "adopt-external-receipt":
            emit_queue(adopt_external_receipt(
                args.queue, args.packet, args.expected_revision,
            ), args.queue, args.command, args)
        elif args.command == "bind-phase-slices":
            queue, bindings = bind_phase_slices(args.queue, args.request, args.expected_revision)
            emit_queue(queue, args.queue, args.command, args, extra={"phase_slice_bindings": bindings})
        elif args.command == "compatible-resume-engine":
            emit_queue(compatible_resume_engine(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "recover-pid-prehash-engine":
            emit_queue(recover_pid_prehash_engine(
                args.queue, args.authorization, args.expected_revision,
                args.expected_queue_sha256,
            ), args.queue, args.command, args)
        elif args.command == "continue-to-remediate":
            emit_queue(continue_to_remediate(args.queue, args.post_audit_directory, args.authorization, args.expected_revision), args.queue, args.command, args)
        else:
            raise QueueError("unknown command")
    except (QueueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps(error_receipt(args, exc), sort_keys=True), file=sys.stderr)
        return 2
    return 0


FORWARD_BINDING_SCHEMA = "paishu-ceo-agent/queue-forward-binding-v1"

def queue_identity_payload_v1(queue: dict[str, Any]) -> dict[str, Any]:
    """Stable forward identity: intentionally excludes mutable Queue bytes."""
    required = ("queue_id", "run_id", "revision", "catalog_sha256")
    if any(not isinstance(queue.get(key), (str, int)) for key in required):
        raise QueueError("forward Queue identity is incomplete")
    return {key: queue[key] for key in required}

def queue_identity_digest_v1(queue: dict[str, Any]) -> str:
    return sha256_bytes(canonical_json(queue_identity_payload_v1(queue)))

def validate_queue_forward_binding_v1(
    queue: dict[str, Any], binding: dict[str, Any], *, enabled: bool = False,
) -> dict[str, Any]:
    """Validate explicit v2 forward binding without changing v1 Queue parsing."""
    if enabled is not True:
        raise QueueError("forward binding v2 is not explicitly enabled")
    expected = {
        "schema_version", "queue_identity_digest", "authority_digest",
        "plan_id", "plan_digest", "plan_file_sha256",
        "authorization_file_sha256", "direction", "mutation_authority",
    }
    if not isinstance(binding, dict) or set(binding) != expected:
        raise QueueError("forward binding field set is invalid")
    if binding["schema_version"] != FORWARD_BINDING_SCHEMA:
        raise QueueError("forward binding schema mismatch")
    if binding["queue_identity_digest"] != queue_identity_digest_v1(queue):
        raise QueueError("forward Queue identity drift")
    for key in ("authority_digest", "plan_digest", "plan_file_sha256", "authorization_file_sha256"):
        if not isinstance(binding.get(key), str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", binding[key]):
            raise QueueError(f"forward binding invalid digest: {key}")
    if (
        binding.get("direction") != "queue-identity-to-plan-to-auth-to-final-record"
        or binding.get("mutation_authority") is not False
        or "queue_sha256" in binding
    ):
        raise QueueError("forward binding direction or authority is invalid")
    return binding

# Explicit v3 Current scope. Existing v1/v2 raw-memory contracts stay unchanged.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V3 = "paishu-ceo-agent/fresh-memory-settlement-v3"
CURRENT_PROFILE_CONTRACT_SHA256 = "fd6298638df69be89f1c9f7dd2d90e7d869a5062f65660860bb9c6dee49b6676"
CURRENT_MEMORY_NOTE = "portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md"
V3_DIFF_EXCLUDES = (".git", ".system", ".DS_Store", "__pycache__", ".pytest_cache", "*.pyc", "*.pyo", "skill-inventory-snapshot.json")
V3_FIELDS = {"schema_version", "agent_runtime_mutation", "observed_changes", "actor_attribution", "before", "after", "settlement_status", "successor_required", "durable_memory_union_authorized", "audit_evidence_refs", "profile_binding"}


def protected_memory_path(relative: str) -> bool:
    parts = Path(relative).parts
    return relative in {"MEMORY.md", "memory_summary.md", "raw_memories.md"} or bool(parts and parts[0] in {"rollout_summaries", "skills"})


def named_memory_inventory(root: Path) -> list[dict[str, Any]]:
    if not root.is_absolute() or root.resolve() != root or root.is_symlink() or not root.is_dir():
        raise QueueError("v3 memory root is not canonical")
    rows = []
    def walk(directory: Path) -> None:
        for entry in sorted(os.scandir(directory), key=lambda item: item.name):
            path = Path(entry.path)
            if entry.is_symlink():
                raise QueueError("v3 memory symlink forbidden")
            rel = path.relative_to(root).as_posix()
            if entry.name == ".git":
                continue
            info = entry.stat(follow_symlinks=False)
            if entry.is_dir(follow_symlinks=False):
                rows.append({"path": rel, "kind": "directory", "sha256": None, "mode": stat.S_IMODE(info.st_mode), "size": 0})
                walk(path)
            elif entry.is_file(follow_symlinks=False):
                rows.append({"path": rel, "kind": "file", "sha256": sha256_file(path), "mode": stat.S_IMODE(info.st_mode), "size": info.st_size})
            else:
                raise QueueError("v3 memory special file forbidden")
    walk(root)
    return sorted(rows, key=lambda item: item["path"])


def snapshot_current_profile_memory(portable: Path, live: Path) -> dict[str, Any]:
    before = (named_memory_inventory(portable), named_memory_inventory(live))
    argv = ["diff", "-qr"]
    for pattern in V3_DIFF_EXCLUDES:
        argv.extend(["-x", pattern])
    completed = subprocess.run(argv + [str(live), str(portable)], capture_output=True, timeout=60, check=False)
    if completed.returncode not in {0, 1} or completed.stderr:
        raise QueueError("v3 raw memory diff unavailable")
    after = (named_memory_inventory(portable), named_memory_inventory(live))
    if before != after:
        raise QueueError("v3 memory changed during scan")
    raw = completed.stdout.decode("utf-8").replace(str(live), "$LIVE_MEMORY").replace(str(portable), "$PORTABLE_MEMORY").splitlines()
    return {"portable_entries": before[0], "live_entries": before[1], "raw_diff": raw,
            "raw_difference_count": len(raw), "raw_diff_sha256": sha256_bytes(canonical_json(raw)),
            "raw_memory_parity": before[0] == before[1] and not raw}


def current_profile_memory_snapshot(queue: dict[str, Any]) -> dict[str, Any]:
    project = Path(queue["project_root"])
    codex_home = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    return snapshot_current_profile_memory(project / "portable-runtime/.codex/memories", codex_home / "memories")


def expected_raw_memory_diffs(portable_rows: list[dict[str, Any]], live_rows: list[dict[str, Any]]) -> list[str]:
    import fnmatch
    portable = {row["path"]: row for row in portable_rows}
    live = {row["path"]: row for row in live_rows}
    lines = []
    def walk(prefix: str) -> None:
        children = {key[len(prefix):].split("/")[0] for key in set(portable) | set(live) if key.startswith(prefix)}
        for name in sorted(children):
            if any(fnmatch.fnmatchcase(name, pattern) for pattern in V3_DIFF_EXCLUDES):
                continue
            key = prefix + name
            a, b = portable.get(key), live.get(key)
            suffix = "/" + prefix.rstrip("/") if prefix else ""
            if a is None or b is None:
                lines.append(f"Only in {'$LIVE_MEMORY' if a is None else '$PORTABLE_MEMORY'}{suffix}: {name}")
            elif a["kind"] != b["kind"]:
                raise QueueError("v3 memory entry type drift")
            elif a["kind"] == "directory":
                walk(key + "/")
            elif a["sha256"] != b["sha256"]:
                lines.append(f"Files $LIVE_MEMORY/{key} and $PORTABLE_MEMORY/{key} differ")
    walk("")
    return lines


def validate_profile_snapshot(snapshot: Any) -> dict[str, Any]:
    if not isinstance(snapshot, dict) or set(snapshot) != {"portable_entries", "live_entries", "raw_diff", "raw_difference_count", "raw_diff_sha256", "raw_memory_parity"}:
        raise QueueError("v3 snapshot fields mismatch")
    for field in ("portable_entries", "live_entries"):
        rows = snapshot[field]
        if not isinstance(rows, list):
            raise QueueError("v3 inventory must be a list")
        previous = ""
        for row in rows:
            if not isinstance(row, dict) or set(row) != {"path", "kind", "sha256", "mode", "size"}:
                raise QueueError("v3 inventory row shape")
            rel = row["path"]
            if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or Path(rel).as_posix() != rel or ".." in Path(rel).parts or rel <= previous:
                raise QueueError("v3 inventory path invalid")
            previous = rel
            if row["kind"] not in {"file", "directory"}:
                raise QueueError("v3 inventory kind invalid")
            if row["kind"] == "file" and (not isinstance(row["sha256"], str) or not SHA256.fullmatch(row["sha256"])):
                raise QueueError("v3 inventory hash invalid")
            if row["kind"] == "directory" and (row["sha256"] is not None or row["size"] != 0):
                raise QueueError("v3 directory evidence invalid")
            _int(row["mode"], "v3 mode", 0, 0o7777)
            _int(row["size"], "v3 size", 0, 2**63 - 1)
    raw = snapshot["raw_diff"]
    if not isinstance(raw, list) or any(not isinstance(line, str) or not line for line in raw):
        raise QueueError("v3 raw diff invalid")
    if type(snapshot["raw_difference_count"]) is not int or snapshot["raw_difference_count"] != len(raw) or snapshot["raw_diff_sha256"] != sha256_bytes(canonical_json(raw)):
        raise QueueError("v3 raw diff count/hash mismatch")
    if sorted(raw) != sorted(expected_raw_memory_diffs(snapshot["portable_entries"], snapshot["live_entries"])):
        raise QueueError("v3 raw diff evidence omits or adds inventory differences")
    if snapshot["raw_memory_parity"] is not (snapshot["portable_entries"] == snapshot["live_entries"] and not raw):
        raise QueueError("v3 raw parity misreported")
    return snapshot


def governed_memory_entries(snapshot: dict[str, Any], side: str) -> list[dict[str, Any]]:
    return [row for row in snapshot[side] if not protected_memory_path(row["path"])]


def current_memory_profile_binding(project: Path) -> dict[str, Any]:
    contract = project / "scripts/current_package_contract.py"
    source_manifest = project / "00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
    runtime_manifest = project / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    for path in (contract, source_manifest, runtime_manifest):
        if path.resolve() != path or path.is_symlink() or not path.is_file():
            raise QueueError("v3 profile source not canonical")
    raw = contract.read_bytes()
    if sha256_bytes(raw) != CURRENT_PROFILE_CONTRACT_SHA256:
        raise QueueError("v3 Current profile code drift")
    namespace = {"__name__": "verified_current_profile", "__file__": str(contract)}
    exec(compile(raw, str(contract), "exec"), namespace)
    manifest = read_json(source_manifest)
    runtime = read_json(runtime_manifest)
    rendered = namespace["render_condensed_runtime_memory"](runtime).encode("utf-8")
    rows = manifest.get("rows")
    if manifest.get("schema_version") != "paishu/current-package-source-v1" or manifest.get("profile") != "current" or manifest.get("mutation_authority") is not False or not isinstance(rows, list) or len(rows) != 1:
        raise QueueError("v3 Current source profile invalid")
    row = rows[0]
    if namespace.get("CONDENSED_MEMORY_RELATIVE_PATH") != CURRENT_MEMORY_NOTE or row != {"path": "CURRENT_PACKAGE_RUNTIME.md", "type": "file", "mode": 420, "size": len(rendered), "sha256": sha256_bytes(rendered)}:
        raise QueueError("v3 Current memory member profile drift")
    return {"contract_sha256": sha256_bytes(raw), "source_manifest_sha256": sha256_file(source_manifest), "runtime_manifest_sha256": sha256_file(runtime_manifest), "note_sha256": sha256_bytes(rendered), "note_size": len(rendered)}


def validate_current_profile_settlement(value: Any, outcome: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != V3_FIELDS or value.get("schema_version") != FRESH_MEMORY_SETTLEMENT_SCHEMA_V3:
        raise QueueError("v3 settlement shape invalid")
    if outcome != "SUCCEEDED" or value.get("agent_runtime_mutation") is not False or value.get("durable_memory_union_authorized") is not False or value.get("successor_required") is not False or value.get("actor_attribution") != "unknown" or value.get("settlement_status") != "current_profile_ready":
        raise QueueError("v3 authority or outcome invalid")
    before = validate_profile_snapshot(value["before"])
    after = validate_profile_snapshot(value["after"])
    if value["observed_changes"] is not (before != after):
        raise QueueError("v3 observed changes mismatch; actor remains unknown")
    governed = [governed_memory_entries(snap, side) for snap in (before, after) for side in ("portable_entries", "live_entries")]
    if any(rows != governed[0] for rows in governed[1:]):
        raise QueueError("v3 non-protected memory differs or changed")
    if len(_str_list(value["audit_evidence_refs"], "v3 evidence refs", nonempty=True)) < 2:
        raise QueueError("v3 requires before and after evidence")
    binding = value["profile_binding"]
    if not isinstance(binding, dict) or set(binding) != {"contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256", "note_size"}:
        raise QueueError("v3 profile binding fields invalid")
    for field in ("contract_sha256", "source_manifest_sha256", "runtime_manifest_sha256", "note_sha256"):
        if not isinstance(binding[field], str) or not SHA256.fullmatch(binding[field]):
            raise QueueError("v3 profile binding hash invalid")
    return value


def validate_current_profile_live_binding(queue: dict[str, Any], value: dict[str, Any]) -> None:
    validate_current_profile_settlement(value, "SUCCEEDED")
    if value["after"] != current_profile_memory_snapshot(queue):
        raise QueueError("v3 current raw memory evidence drift or omission")
    if value["profile_binding"] != current_memory_profile_binding(Path(queue["project_root"])):
        raise QueueError("v3 Current input profile drift")


def validate_current_profile_zip(queue: dict[str, Any], value: dict[str, Any]) -> dict[str, Any]:
    import zipfile
    validate_current_profile_live_binding(queue, value)
    archive = Path(queue["project_root"]) / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    if archive.resolve() != archive or archive.is_symlink() or not archive.is_file():
        raise QueueError("v3 rebuilt Current ZIP unavailable")
    forbidden_hashes = {row["sha256"] for side in ("portable_entries", "live_entries") for row in value["after"][side] if row["kind"] == "file" and protected_memory_path(row["path"])}
    expected = "PAISHU-Codex-Current/" + CURRENT_MEMORY_NOTE
    seen = set(); memory_members = []
    with zipfile.ZipFile(archive) as bundle:
        for item in bundle.infolist():
            name = item.filename
            parts = name.rstrip("/").split("/")
            if name in seen or "\\" in name or any(part in {"", ".", ".."} for part in parts) or parts[0] != "PAISHU-Codex-Current" or stat.S_ISLNK(item.external_attr >> 16):
                raise QueueError("v3 unsafe or duplicate package member")
            seen.add(name)
            if item.is_dir():
                continue
            payload = bundle.read(item)
            if parts[-1] in {"MEMORY.md", "memory_summary.md", "raw_memories.md"} or "rollout_summaries" in parts or sha256_bytes(payload) in forbidden_hashes:
                raise QueueError("v3 protected memory history in package, including relocated copies")
            for index in range(len(parts) - 1):
                if parts[index:index + 2] == [".codex", "memories"]:
                    memory_members.append(name)
            if name == expected and (sha256_bytes(payload) != value["profile_binding"]["note_sha256"] or len(payload) != value["profile_binding"]["note_size"]):
                raise QueueError("v3 Current note bytes drift")
    if memory_members != [expected]:
        raise QueueError("v3 package must carry exactly the one approved memory note")
    return {"zip_sha256": sha256_file(archive), "memory_members": memory_members, "all_members_checked": len(seen), "protected_history_absent": True}


def current_build_invocation(queue_path: Path, expected_prestate_file: Path) -> dict[str, Any]:
    """Read-only extraction for the external A4 owner; no claim, write or launch."""
    queue = load_queue(queue_path)
    task_id = "VERIFY-BUILD-CURRENT-PACKAGE"
    record = queue.get("tasks", {}).get(task_id, {})
    approval = record.get("approval")
    settlement = queue.get("tasks", {}).get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT", {})
    value = (settlement.get("result") or {}).get("memory_settlement")
    project = Path(queue["project_root"])
    if queue.get("current_stage") != "VERIFY" or record.get("status") != "RUNNING" or record.get("lease") is None or record.get("definition", {}).get("action_class") != "A4":
        raise QueueError("Current invocation requires an already RUNNING A4 build task")
    if not isinstance(approval, dict) or approval.get("decision") != "approved" or approval.get("task_id") != task_id:
        raise QueueError("Current invocation requires its existing approved build binding")
    for key in ("queue_id", "catalog_sha256", "target_mode", "plan_digest", "target_bindings_digest"):
        if approval.get(key) != queue.get(key):
            raise QueueError("Current invocation approval lineage drift")
    validate_remediation_approval_engine_binding(approval, queue)
    if settlement.get("status") != "SUCCEEDED" or not isinstance(value, dict) or value.get("schema_version") not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V2, FRESH_MEMORY_SETTLEMENT_SCHEMA_V3, FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}:
        raise QueueError("Current invocation requires existing successful v2/v3 settlement")
    targets = [str(project / relative) for relative in CURRENT_PACKAGE_TARGETS]
    prehashes = approval.get("current_pre_hashes")
    if approval.get("target_realpaths") != targets or not isinstance(prehashes, dict) or set(prehashes) != set(targets):
        raise QueueError("Current invocation requires the approved exact six prehashes")
    if any(not isinstance(value, str) or (value != "missing" and SHA256.fullmatch(value) is None) for value in prehashes.values()):
        raise QueueError("Current invocation approved prehash invalid")
    if not expected_prestate_file.is_absolute() or expected_prestate_file.resolve() != expected_prestate_file or expected_prestate_file.exists() or not expected_prestate_file.parent.is_dir() or project in expected_prestate_file.parents:
        raise QueueError("Current invocation requires an absent external temporary map path")
    return {"schema_version": "paishu-ceo-agent/current-build-invocation-v1", "queue_id": queue["queue_id"],
            "queue_revision": queue["revision"], "expected_prestate": dict(prehashes),
            "argv": [sys.executable, "-B", str(project / "scripts/build_current_package.py"), "--expected-prestate", str(expected_prestate_file)] + selected_build_arguments(value),
            "mutation_authority": False, "execute_performed": False,
            "next_owner_action": "Write exactly expected_prestate to the external temporary map and invoke argv only under existing platform permission; never recapture target hashes as authorization."}


def current_profile_exit_gate(queue_path: Path, project: Path) -> dict[str, Any]:
    queue = load_queue(queue_path)
    record = queue.get("tasks", {}).get("VERIFY-RUNTIME-PARITY", {})
    settlement = queue.get("tasks", {}).get("VERIFY-POST-FRESH-MEMORY-SETTLEMENT", {})
    value = (settlement.get("result") or {}).get("memory_settlement")
    build = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE", {})
    if queue.get("project_root") != str(project) or queue.get("current_stage") != "VERIFY" or record.get("status") != "RUNNING" or record.get("lease") is None or settlement.get("status") != "SUCCEEDED" or build.get("status") != "SUCCEEDED" or not isinstance(value, dict) or value.get("schema_version") not in {FRESH_MEMORY_SETTLEMENT_SCHEMA_V3,FRESH_MEMORY_SETTLEMENT_SCHEMA_V4}:
        raise QueueError("explicit Current profile requires the active post-build VERIFY task")
    package = validate_current_profile_zip(queue, value)
    return {**selected_exit_fields(queue,value), "scope": "current-profile-v4" if value.get("schema_version")==FRESH_MEMORY_SETTLEMENT_SCHEMA_V4 else "current-profile-v3", "raw_memory_parity": value["after"]["raw_memory_parity"], "raw_memory_diff": value["after"]["raw_diff"], "raw_difference_count": value["after"]["raw_difference_count"], "raw_diff_sha256": value["after"]["raw_diff_sha256"], "actor_attribution": "unknown", "package": package, "memory_mutation_authority": False}



# Additive v4: old v3 code and its fixed contract hash retain their meaning.
FRESH_MEMORY_SETTLEMENT_SCHEMA_V4 = "paishu-ceo-agent/fresh-memory-settlement-v4"
SELECTED_CONTRACT_SHA256 = "fd6298638df69be89f1c9f7dd2d90e7d869a5062f65660860bb9c6dee49b6676"
RIGHTS_SELECTION_CODE_SHA256 = "4e0738fac2c06ca93beec4cfa8cf885e5b647a3afc0909d88570306348372ffc"
V4_FIELDS = V3_FIELDS | {"source_selection"}

def selected_module(project):
    import importlib.util
    source=project/"scripts/rights_source_selection.py"
    if source.resolve()!=source or source.is_symlink() or sha256_file(source)!=RIGHTS_SELECTION_CODE_SHA256:
        raise QueueError("v4 selection implementation drift")
    spec=importlib.util.spec_from_file_location("queue_rights_selection",source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def selected_policy(project,value):
    import sys
    source=project/"scripts/current_package_contract.py"
    if source.resolve()!=source or source.is_symlink() or sha256_file(source)!=SELECTED_CONTRACT_SHA256:
        raise QueueError("v4 Current contract drift")
    if str(project/"scripts") not in sys.path:sys.path.insert(0,str(project/"scripts"))
    binding=value.get("source_selection")
    if not isinstance(binding,dict) or set(binding)!={"path","sha256","code_sha256","selected_inventory_sha256"} or binding["code_sha256"]!=RIGHTS_SELECTION_CODE_SHA256:
        raise QueueError("v4 source binding invalid")
    module=selected_module(project);policy=module.Selection(project,Path(binding["path"]),binding["sha256"])
    if policy.policy["selected_source_inventory_sha256"]!=binding["selected_inventory_sha256"]:
        raise QueueError("v4 selected inventory binding drift")
    policy.parity()
    return policy

def selected_profile_binding(project,policy):
    from current_package_contract import render_condensed_runtime_memory
    source=project/"00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json"
    runtime_path=project/"00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"
    projected=policy.project_bytes("00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json",runtime_path.read_bytes())
    runtime=json.loads(projected);note=render_condensed_runtime_memory(runtime).encode()
    manifest=json.loads(policy.project_bytes("00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json",source.read_bytes()))
    row={"path":"CURRENT_PACKAGE_RUNTIME.md","type":"file","mode":420,"size":len(note),"sha256":sha256_bytes(note)}
    source_rows_sha256=sha256_bytes(json.dumps([row],ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
    if manifest.get("rows")!=[row] or manifest.get("inventory_digest")!=source_rows_sha256 or manifest.get("mutation_authority") is not False:
        raise QueueError("v4 selected note source manifest drift")
    return {"contract_sha256":SELECTED_CONTRACT_SHA256,"source_manifest_sha256":sha256_file(source),"runtime_manifest_sha256":sha256_file(runtime_path),"note_sha256":sha256_bytes(note),"note_size":len(note)}

def validate_selected_profile_settlement(value,outcome):
    if not isinstance(value,dict) or set(value)!=V4_FIELDS:
        raise QueueError("v4 settlement shape invalid")
    if outcome!="SUCCEEDED" or value.get("agent_runtime_mutation") is not False or value.get("durable_memory_union_authorized") is not False or value.get("successor_required") is not False or value.get("actor_attribution")!="unknown" or value.get("settlement_status")!="current_profile_ready":
        raise QueueError("v4 authority or outcome invalid")
    before=validate_profile_snapshot(value["before"])
    after=validate_profile_snapshot(value["after"])
    if before!=after or value.get("observed_changes") is not False:
        raise QueueError("v4 within-settlement memory drift")
    if len(_str_list(value["audit_evidence_refs"],"v4 evidence refs",nonempty=True))<2:
        raise QueueError("v4 requires before and after evidence")
    profile=value["profile_binding"]
    if not isinstance(profile,dict) or set(profile)!={"contract_sha256","source_manifest_sha256","runtime_manifest_sha256","note_sha256","note_size"}:
        raise QueueError("v4 profile binding fields invalid")
    for field in ("contract_sha256","source_manifest_sha256","runtime_manifest_sha256","note_sha256"):
        if not isinstance(profile[field],str) or not SHA256.fullmatch(profile[field]):
            raise QueueError("v4 profile binding hash invalid")
    binding=value["source_selection"]
    if not isinstance(binding,dict) or set(binding)!={"path","sha256","code_sha256","selected_inventory_sha256"} or not all(isinstance(binding[k],str) and SHA256.fullmatch(binding[k]) for k in ("sha256","code_sha256","selected_inventory_sha256")):
        raise QueueError("v4 rights binding shape invalid")
    if value["profile_binding"]["contract_sha256"]!=SELECTED_CONTRACT_SHA256:
        raise QueueError("v4 contract binding invalid")
    return value

_v3_live_binding=validate_current_profile_live_binding
_v3_zip_validation=validate_current_profile_zip

def validate_current_profile_live_binding(queue,value):
    if value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:
        return _v3_live_binding(queue,value)
    validate_selected_profile_settlement(value,"SUCCEEDED")
    if value["after"]!=current_profile_memory_snapshot(queue):raise QueueError("v4 memory snapshot drift")
    project=Path(queue["project_root"]);policy=selected_policy(project,value)
    if value["profile_binding"]!=selected_profile_binding(project,policy):raise QueueError("v4 projection input drift")

def validate_current_profile_zip(queue,value):
    if value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:return _v3_zip_validation(queue,value)
    validate_current_profile_live_binding(queue,value)
    project=Path(queue["project_root"]);policy=selected_policy(project,value)
    from audit_asset_pack_freshness import source_contract_inventory
    from current_package_contract import validate_current_archive,scrub_package_brand_bytes
    inventory,missing=source_contract_inventory(project)
    if missing:raise QueueError("v4 source missing")
    archive=project/"输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
    forbidden=frozenset(row["sha256"] for side in ("portable_entries","live_entries") for row in value["after"][side] if row["kind"]=="file" and protected_memory_path(row["path"]))
    runtime=policy.projected_files()["00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"]
    validate_current_archive(archive,forbidden_payload_hashes=forbidden,expected_runtime_manifest=scrub_package_brand_bytes(runtime))
    return policy.validate_zip(archive,policy.expected(inventory))

def selected_build_arguments(value):
    if value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:return []
    b=value["source_selection"]
    return ["--source-selection",b["path"],"--source-selection-sha256",b["sha256"]]

def selected_exit_fields(queue,value):
    if value.get("schema_version")!=FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:return {}
    p=selected_policy(Path(queue["project_root"]),value)
    return {"selected_source":p.parity(),"source_selection_sha256":p.digest}


def healthy_current_hashes(queue):
    targets = _current_exact_six(queue)
    hashes = {}
    for target in targets:
        path = Path(target)
        if path.resolve() != path or path.is_symlink() or not path.is_file():
            raise QueueError("healthy Current exact-six target missing or unsafe")
        hashes[target] = sha256_file(path)
    return targets, hashes


def healthy_current_checksum_bindings(queue, hashes):
    project = Path(queue["project_root"])
    triples = [
        (CURRENT_PACKAGE_TARGETS[1], CURRENT_PACKAGE_TARGETS[0]),
        (CURRENT_PACKAGE_TARGETS[3], CURRENT_PACKAGE_TARGETS[2]),
        (CURRENT_PACKAGE_TARGETS[5], CURRENT_PACKAGE_TARGETS[4]),
    ]
    result = {}
    for sidecar_rel, artifact_rel in triples:
        sidecar = str((project / sidecar_rel).resolve())
        artifact = str((project / artifact_rel).resolve())
        try:
            raw = Path(sidecar).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise QueueError("healthy Current checksum sidecar unreadable") from exc
        expected = f"{hashes[artifact]}  {Path(artifact).name}\n"
        if raw != expected:
            raise QueueError("healthy Current checksum sidecar drift")
        result[sidecar] = {"artifact": artifact, "declared_sha256": hashes[artifact]}
    return result


def healthy_current_eligibility(queue, record):
    if _delegated_current_build_records(queue):
        raise QueueError("healthy Current acceptance cannot replace delegated rebuild")
    if any(
        (item.get("definition", {}).get("finding_binding") or {}).get("finding_id")
        == "G15-CURRENT-PACKAGE-FRESHNESS"
        for item in queue.get("tasks", {}).values()
    ) or any(
        (item.get("definition", {}).get("phase_slice_binding") or {}).get("parent_finding_id")
        == "G15-CURRENT-PACKAGE-FRESHNESS"
        for item in queue.get("tasks", {}).values()
    ):
        raise QueueError("healthy Current acceptance requires no G15 finding or slice")
    scope = validate_prebinding_finding_scope(queue)
    target = queue.get("tasks", {}).get("REMEDIATE-TARGET-BINDINGS", {})
    if (
        not isinstance(scope, dict)
        or scope.get("selected_finding_ids") != []
        or (target.get("result") or {}).get("finding_bindings") != []
        or queue.get("target_bindings_digest") != sha256_bytes(canonical_json([]))
        or queue.get("phase_slice_bindings") != []
        or queue.get("phase_slice_bindings_digest") != sha256_bytes(canonical_json([]))
    ):
        raise QueueError("healthy Current acceptance requires an empty no-mutation plan")
    for task_id in HEALTHY_CURRENT_EVIDENCE_TASKS:
        evidence = queue.get("tasks", {}).get(task_id, {})
        if evidence.get("status") != "SUCCEEDED" or (evidence.get("result") or {}).get("outcome") != "SUCCEEDED":
            raise QueueError(f"healthy Current evidence is incomplete: {task_id}")
    settlement = (queue["tasks"]["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"].get("result") or {}).get("memory_settlement")
    if not isinstance(settlement, dict) or settlement.get("schema_version") != FRESH_MEMORY_SETTLEMENT_SCHEMA_V4:
        raise QueueError("healthy Current acceptance requires successful v4 settlement")
    validate_current_profile_live_binding(queue, settlement)
    return settlement


def healthy_current_expected(queue, record, queue_path, queue_sha, revision):
    settlement = healthy_current_eligibility(queue, record)
    targets, hashes = healthy_current_hashes(queue)
    package = validate_current_profile_zip(queue, settlement)
    return {
        "schema_version": HEALTHY_CURRENT_ACCEPTANCE_SCHEMA,
        "operation": HEALTHY_CURRENT_ACCEPTANCE_OPERATION,
        "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
        "queue_id": queue["queue_id"], "run_id": queue["run_id"],
        "queue_path": str(queue_path), "queue_revision": revision,
        "queue_sha256": queue_sha, "catalog_sha256": queue["catalog_sha256"],
        "audit_id": queue["audit_lineage"]["audit_id"],
        "audit_artifact_set_sha256": queue["audit_lineage"]["artifact_set_sha256"],
        "post_audit_id": queue["post_audit_lineage"]["audit_id"],
        "post_audit_artifact_set_sha256": queue["post_audit_lineage"]["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        "post_finding_snapshot_sha256": queue["post_finding_snapshot_sha256"],
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "phase_slice_bindings_digest": queue["phase_slice_bindings_digest"],
        "target_realpaths": targets, "current_hashes": hashes,
        "current_surface_digest": sha256_bytes(canonical_json(hashes)),
        "profile_binding": json.loads(json.dumps(settlement["profile_binding"])),
        "source_selection": json.loads(json.dumps(settlement["source_selection"])),
        "package_validation": json.loads(json.dumps(package)),
        "checksum_bindings": healthy_current_checksum_bindings(queue, hashes),
        "evidence_task_ids": HEALTHY_CURRENT_EVIDENCE_TASKS,
        "expires_on_drift": True, "build_performed": False,
        "runtime_mutation": False, "mutation_authority": False,
        "sensitive_data_included": False, "raw_session_content_included": False,
    }


def validate_healthy_current_acceptance_receipt(value, queue, record):
    if not isinstance(value, dict) or set(value) != HEALTHY_CURRENT_ACCEPTANCE_FIELDS:
        raise QueueError("healthy Current acceptance fields mismatch")
    queue_path = Path(value.get("queue_path", ""))
    if not queue_path.is_absolute() or queue_path.resolve() != queue_path or queue_path.is_symlink():
        raise QueueError("healthy Current Queue path is unsafe")
    _int(value.get("queue_revision"), "healthy Current queue_revision", 0, 2**63 - 1)
    _sha_or_none(value.get("queue_sha256"), "healthy Current queue_sha256")
    parse_time(value.get("issued_at"), "healthy Current issued_at")
    expected = healthy_current_expected(
        queue, record, queue_path, value["queue_sha256"], value["queue_revision"],
    )
    expected["issued_at"] = value["issued_at"]
    if value != expected:
        raise QueueError("healthy Current acceptance binding drift")
    return value


def accept_healthy_current(path, packet_path, revision, expected_queue_sha256):
    with locked(path):
        queue, queue_sha = read_private_json_with_sha(path)
        validate_queue_data(queue, path=path)
        record = queue.get("tasks", {}).get("VERIFY-BUILD-CURRENT-PACKAGE", {})
        if (
            queue.get("revision") != revision
            or queue_sha != expected_queue_sha256
            or record.get("status") != "WAITING_APPROVAL"
            or record.get("approval") is not None
            or record.get("lease") is not None
            or record.get("result") is not None
            or record.get("attempts") != 0
        ):
            raise QueueError("healthy Current acceptance is outside its exact boundary")
        packet, _ = read_private_json_with_sha(packet_path)
        if (
            packet.get("queue_revision") != revision
            or packet.get("queue_sha256") != queue_sha
            or packet.get("queue_path") != str(path)
        ):
            raise QueueError("healthy Current acceptance predecessor binding drift")
        validate_healthy_current_acceptance_receipt(packet, queue, record)
        before = healthy_current_hashes(queue)[1]
        candidate = json.loads(json.dumps(queue))
        accepted = candidate["tasks"]["VERIFY-BUILD-CURRENT-PACKAGE"]
        accepted["status"] = "SUCCEEDED"
        accepted["result"] = {
            "schema_version": RESULT_SCHEMA,
            "task_id": "VERIFY-BUILD-CURRENT-PACKAGE",
            "outcome": "SUCCEEDED",
            "redacted_summary": "Accepted an already-current exact-six package without rebuilding it.",
            "evidence_refs": ["healthy-current-acceptance-v1"],
            "sensitive_data_included": False,
            "raw_session_content_included": False,
            "runtime_mutation": False,
            "healthy_current_acceptance": packet,
        }
        append_event(candidate, "HEALTHY_CURRENT_ACCEPTED", "VERIFY-BUILD-CURRENT-PACKAGE", "build_performed=false; targets=6")
        refresh(candidate)
        candidate["revision"] += 1
        candidate["updated_at"] = now()
        if healthy_current_hashes(queue)[1] != before:
            raise QueueError("healthy Current changed during acceptance")
        validate_queue_data(candidate, path=path)
        atomic_write(path, candidate)
        return candidate


if __name__ == "__main__":
    raise SystemExit(main())
