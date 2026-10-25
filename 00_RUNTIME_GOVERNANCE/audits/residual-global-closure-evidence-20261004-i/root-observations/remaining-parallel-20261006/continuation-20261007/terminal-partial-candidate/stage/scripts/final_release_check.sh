#!/usr/bin/env bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

PACKAGE_NAME="PAISHU-Codex-Current"
if [[ $# -eq 1 && "$1" == "--source-only" ]]; then
  PACKAGE_NAME=""
elif [[ $# -gt 0 ]]; then
  if [[ $# -ne 2 || "$1" != "--package" ]]; then
    echo "usage: $0 [--source-only | --package PAISHU-Codex-Current]" >&2
    exit 2
  fi
  PACKAGE_NAME="$2"
fi

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

# BEGIN EARLY INTERNAL CURRENT SOURCE SCOPE
if [[ "${PAISHU_RIGHTS_SELECTION_SCOPE:-}" == "current-internal-only" ]]; then
  [[ "$PACKAGE_NAME" == "PAISHU-Codex-Current" && -n "${PAISHU_CURRENT_PROFILE_QUEUE:-}" ]] || fail "internal source review requires Current package and Queue"
fi
# END EARLY INTERNAL CURRENT SOURCE SCOPE

RUNTIME_VERSION="$(python3 -c 'import json; print(json.load(open("00_RUNTIME_GOVERNANCE/state/runtime-version.json", encoding="utf-8"))["runtime_version"])')"
echo "== PAISHU Codex V${RUNTIME_VERSION} final release check =="

AUDIT_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-runtime-audit.XXXXXX")"
LIFECYCLE_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-skill-lifecycle.XXXXXX")"
COMMERCIAL_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-commercial-content.XXXXXX")"
EVIDENCE_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-memory-evidence.XXXXXX")"
KNOWLEDGE_GOVERNANCE_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-knowledge-governance.XXXXXX")"
KNOWLEDGE_CLOSED_LOOP_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-knowledge-closed-loop.XXXXXX")"
PORTABLE_ROUTE_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-portable-route.XXXXXX")"
FRESHNESS_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-pack-freshness.XXXXXX")"
ROLE_ACTIVATION_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-role-activation.XXXXXX")"
VERSION_CONTRACT_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-version-contract.XXXXXX")"
SKILL_TIERS_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-skill-tiers.XXXXXX")"
SOURCE_REVIEW_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-source-review.XXXXXX")"
ECOMMERCE_SIX_BLADES_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-ecommerce-six-blades.XXXXXX")"
CONTENT_OFFICE_P0_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-content-office-p0.XXXXXX")"
CONTENT_OFFICE_P1_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-content-office-p1.XXXXXX")"
CONTENT_OFFICE_P2_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-content-office-p2.XXXXXX")"
SOP_RUNBOOK_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-sop-runbook.XXXXXX")"
PAISHU_CEO_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-ceo-agent.XXXXXX")"
PAISHU_CLEANER_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-cleaner-agent.XXXXXX")"
PAISHU_EXECUTIVE_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-executive-agents.XXXXXX")"
PAISHU_FDE_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-fde-agent.XXXXXX")"
GPT_IMAGE_JSON="$(mktemp "${TMPDIR:-/tmp}/paishu-gpt-image.XXXXXX")"
trap 'rm -f "$AUDIT_JSON" "$LIFECYCLE_JSON" "$COMMERCIAL_JSON" "$EVIDENCE_JSON" "$KNOWLEDGE_GOVERNANCE_JSON" "$KNOWLEDGE_CLOSED_LOOP_JSON" "$PORTABLE_ROUTE_JSON" "$FRESHNESS_JSON" "$ROLE_ACTIVATION_JSON" "$VERSION_CONTRACT_JSON" "$SKILL_TIERS_JSON" "$SOURCE_REVIEW_JSON" "$ECOMMERCE_SIX_BLADES_JSON" "$CONTENT_OFFICE_P0_JSON" "$CONTENT_OFFICE_P1_JSON" "$CONTENT_OFFICE_P2_JSON" "$SOP_RUNBOOK_JSON" "$PAISHU_CEO_JSON" "$PAISHU_CLEANER_JSON" "$PAISHU_EXECUTIVE_JSON" "$PAISHU_FDE_JSON" "$GPT_IMAGE_JSON"' EXIT
env -u PAISHU_RIGHTS_SELECTION -u PAISHU_RIGHTS_SELECTION_SHA256 -u PAISHU_RIGHTS_SELECTION_SCOPE -u PAISHU_POSTBUILD_ROOT_CONTEXT -u PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256 -u PAISHU_POSTBUILD_CONSUMER_VIEW python3 -B -m unittest \
  tests.test_package_excluded_ds_store_gate \
  tests.test_current_package_contract \
  tests.test_audit_asset_pack_freshness \
  tests.test_restore_readiness \
  tests.test_current_only_asset_policy \
  tests.test_active_consumer_docs_contract \
  tests.test_asset_pack_restore_contract \
  tests.test_post_delivery_closeout_contract >/dev/null
env -u PAISHU_POSTBUILD_ROOT_CONTEXT -u PAISHU_POSTBUILD_ROOT_CONTEXT_SHA256 -u PAISHU_POSTBUILD_CONSUMER_VIEW python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_durable_memory_union.py >/dev/null
bash scripts/verify_restored_runtime.sh --portable-authority-guard-only >/dev/null
echo "release_boundary_regressions_ok=1 active_consumer_docs=pass portable_authority_memory=pass"
python3 scripts/audit_runtime_version_contract.py > "$VERSION_CONTRACT_JSON"
python3 scripts/audit_skill_execution_tiers.py > "$SKILL_TIERS_JSON"
if [[ -n "${PAISHU_CURRENT_PROFILE_QUEUE:-}" ]]; then
  RAW_AUDIT_EXIT=0
  python3 scripts/audit_portable_runtime.py > "$AUDIT_JSON" || RAW_AUDIT_EXIT=$?
  [[ "$RAW_AUDIT_EXIT" -eq 0 || "$RAW_AUDIT_EXIT" -eq 1 ]] || fail "raw runtime audit could not complete"
else
  python3 scripts/audit_portable_runtime.py > "$AUDIT_JSON"
fi
python3 scripts/audit_role_activation_contract.py > "$ROLE_ACTIVATION_JSON"
python3 scripts/validate_asset_package_delivery_surfaces.py >/dev/null
python3 scripts/audit_skill_lifecycle.py > "$LIFECYCLE_JSON"
python3 scripts/audit_commercial_pack_content.py > "$COMMERCIAL_JSON"
if ! python3 scripts/audit_project_memory_evidence.py > "$EVIDENCE_JSON"; then
  cat "$EVIDENCE_JSON" >&2
  fail "project memory evidence audit failed; original findings above"
fi
python3 scripts/audit_knowledge_governance.py > "$KNOWLEDGE_GOVERNANCE_JSON"
python3 scripts/validate_knowledge_skill_closed_loop.py > "$KNOWLEDGE_CLOSED_LOOP_JSON"
# BEGIN INTERNAL CURRENT SOURCE REVIEW
if [[ "${PAISHU_RIGHTS_SELECTION_SCOPE:-}" == "current-internal-only" ]]; then
  [[ "$PACKAGE_NAME" == "PAISHU-Codex-Current" && -n "${PAISHU_CURRENT_PROFILE_QUEUE:-}" ]] || fail "internal source review requires Current package and Queue"
  [[ -n "${PAISHU_RIGHTS_SELECTION:-}" && -n "${PAISHU_RIGHTS_SELECTION_SHA256:-}" ]] || fail "internal source review requires paired policy"
  python3 scripts/generate_skill_source_review.py --check \
    --internal-current-selection "$PAISHU_RIGHTS_SELECTION" \
    --internal-current-selection-sha256 "$PAISHU_RIGHTS_SELECTION_SHA256" > "$SOURCE_REVIEW_JSON"
else
  python3 scripts/generate_skill_source_review.py --check > "$SOURCE_REVIEW_JSON"
fi
# END INTERNAL CURRENT SOURCE REVIEW
python3 -B scripts/validate_ecommerce_six_blades.py > "$ECOMMERCE_SIX_BLADES_JSON"
python3 -B scripts/validate_content_office_p0_skills.py > "$CONTENT_OFFICE_P0_JSON"
python3 -B scripts/validate_content_office_p1_skills.py > "$CONTENT_OFFICE_P1_JSON"
python3 -B scripts/validate_content_office_p2_skills.py > "$CONTENT_OFFICE_P2_JSON"
python3 -B scripts/validate_sop_runbook_builder.py > "$SOP_RUNBOOK_JSON"
python3 -B scripts/validate_paishu_ceo_agent.py > "$PAISHU_CEO_JSON"
python3 -B scripts/validate_paishu_cleaner_agent.py > "$PAISHU_CLEANER_JSON"
python3 -B scripts/validate_paishu_executive_agents.py > "$PAISHU_EXECUTIVE_JSON"
python3 -B scripts/validate_paishu_fde_agent.py > "$PAISHU_FDE_JSON"
python3 -B scripts/validate_gpt_image_skill_system.py --run-tests > "$GPT_IMAGE_JSON"
node portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs > "$PORTABLE_ROUTE_JSON"

python3 - "$AUDIT_JSON" "$PACKAGE_NAME" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

import os
# Only this foreground release process imports Root-bound project consumers.
sys.path.insert(0, str(Path.cwd() / "scripts"))

# BEGIN CURRENT PROFILE RELEASE GUARD

def release_current_profile(project, queue_path, package_name, engine=None):
    """Read-only release scope; loader is injectable only for isolated tests."""
    import datetime as dt
    import importlib.util
    if package_name != "PAISHU-Codex-Current":
        raise ValueError("release_profile_requires_current_package")
    if not queue_path.is_absolute() or queue_path.resolve() != queue_path or queue_path.is_symlink() or queue_path.parent != project / "00_RUNTIME_GOVERNANCE/queues":
        raise ValueError("release_profile_queue_path_invalid")
    if engine is None:
        source = project / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
        if source.resolve() != source or source.is_symlink() or not source.is_file():
            raise ValueError("release_profile_engine_path_invalid")
        spec = importlib.util.spec_from_file_location("release_profile_engine", source)
        engine = importlib.util.module_from_spec(spec)
        import sys
        sys.path.insert(0, str(source.parent))
        sys.modules[spec.name] = engine
        spec.loader.exec_module(engine)
    queue = engine.load_queue(queue_path)
    if queue.get("project_root") != str(project) or queue.get("target_mode") != "REMEDIATE" or queue.get("current_stage") != "VERIFY":
        raise ValueError("release_profile_queue_scope_invalid")
    records = queue.get("tasks", {})
    release = records.get("VERIFY-RELEASE", {})
    lease = release.get("lease")
    if release.get("status") != "RUNNING" or not isinstance(lease, dict) or set(lease) != {"worker", "token", "claimed_at", "expires_at"} or not lease["worker"] or not lease["token"]:
        raise ValueError("release_profile_active_lease_required")
    now = dt.datetime.now(dt.timezone.utc)
    claimed = engine.parse_time(lease["claimed_at"], "release lease claimed_at")
    expires = engine.parse_time(lease["expires_at"], "release lease expires_at")
    if not claimed <= now < expires:
        raise ValueError("release_profile_lease_expired_or_future")
    for task in ("VERIFY-RUNTIME-PARITY", "VERIFY-BUILD-CURRENT-PACKAGE", "VERIFY-POST-FRESH-MEMORY-SETTLEMENT"):
        record = records.get(task, {})
        if record.get("status") != "SUCCEEDED" or (record.get("result") or {}).get("outcome") != "SUCCEEDED":
            raise ValueError("release_profile_prerequisite_not_succeeded")
    settlement = records["VERIFY-POST-FRESH-MEMORY-SETTLEMENT"]["result"].get("memory_settlement")
    supported_schemas = {
        engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V3: "current-profile-v3",
        engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V4: "current-profile-v4",
        engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V5: "current-profile-v5",
        engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V6: "current-profile-v6",
        engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V7: "current-profile-v7",
    }
    if hasattr(engine, "FRESH_MEMORY_SETTLEMENT_SCHEMA_V8"):
        supported_schemas[engine.FRESH_MEMORY_SETTLEMENT_SCHEMA_V8] = "current-profile-v8"
    if not isinstance(settlement, dict) or settlement.get("schema_version") not in supported_schemas:
        raise ValueError("release_profile_selected_schema_required")
    engine.validate_current_profile_live_binding(queue, settlement)
    package = engine.validate_current_profile_zip(queue, settlement)
    return {**engine.selected_exit_fields(queue,settlement), "scope": supported_schemas[settlement["schema_version"]], "queue_id": queue["queue_id"],
            "raw_memory_parity": settlement["after"]["raw_memory_parity"],
            "raw_difference_count": settlement["after"]["raw_difference_count"],
            "raw_memory_diff": settlement["after"]["raw_diff"],
            "raw_diff_sha256": settlement["after"]["raw_diff_sha256"],
            "actor_attribution": "unknown", "managed_memory_parity": True,
            "package": package, "memory_mutation_authority": False}

# END CURRENT PROFILE RELEASE GUARD

data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
errors: list[str] = []
current_profile = None
if os.environ.get("PAISHU_CURRENT_PROFILE_QUEUE"):
    current_profile = release_current_profile(Path.cwd(), Path(os.environ["PAISHU_CURRENT_PROFILE_QUEUE"]), sys.argv[2])
    if current_profile.get("scope") in {"current-profile-v4", "current-profile-v5"}:
        from rights_source_selection import from_environment
        rights=from_environment(Path.cwd())
        if rights is None or rights.digest!=current_profile["source_selection_sha256"]:raise ValueError("release_rights_policy_binding")
    elif current_profile.get("scope") in {"current-profile-v6", "current-profile-v7"}:
        from rights_source_selection_v3 import Selection
        path=os.environ.get("PAISHU_RIGHTS_SELECTION")
        digest=os.environ.get("PAISHU_RIGHTS_SELECTION_SHA256")
        if os.environ.get("PAISHU_RIGHTS_SELECTION_SCOPE")!="current-internal-only" or not path or not digest:
            raise ValueError("release_internal_rights_selection_required")
        rights=Selection(Path.cwd(),Path(path),digest)
        rights.recheck();rights.parity()
        if rights.digest!=current_profile["source_selection_sha256"]:raise ValueError("release_internal_rights_policy_binding")
    summary = data.get("diff_summary", {}).get("codex_memories", {})
    if summary.get("total") != current_profile["raw_difference_count"]:
        raise SystemExit("release_profile_raw_audit_count_changed")
    print(json.dumps({"current_profile_release": current_profile, "raw_audit_ok": data.get("ok")}, sort_keys=True))

if data.get("managed_system_boundary", {}).get("ok") is not True:
    errors.append("portable canonical authority contains Codex-managed .system skills")

for name, diff_lines in data.get("diffs", {}).items():
    if diff_lines and not (current_profile is not None and (name == "codex_memories" or (current_profile.get("scope") in {"current-profile-v4", "current-profile-v5"} and name=="codex_skills"))):
        errors.append(f"runtime diff is not empty: {name}")

validation = data.get("skill_validation", {})
for key in ("validator_failures", "frontmatter_errors", "duplicate_frontmatter_names"):
    if validation.get(key):
        errors.append(f"skill validation issue: {key}")

agent_validation = data.get("agent_skill_validation", {})
if agent_validation.get("ok") is not True:
    errors.append("agent skill validation or explicit-invocation policy is not ok")

custom_agent_validation = data.get("custom_agent_validation", {})
if custom_agent_validation.get("ok") is not True:
    errors.append("personal custom Agent validation or Portable/Live parity is not ok")
else:
    manifest_root = Path("00_RUNTIME_GOVERNANCE/manifests")
    try:
        portable_manifest = json.loads(
            (manifest_root / "custom-agents-portable.json").read_text(encoding="utf-8")
        )
        live_manifest = json.loads(
            (manifest_root / "custom-agents-live.json").read_text(encoding="utf-8")
        )
        runtime_manifest = json.loads(
            (manifest_root / "runtime-governance-manifest.json").read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"custom-Agent governance manifests are unreadable: {exc}")
    else:
        portable_names = sorted(
            row.get("name") for row in custom_agent_validation.get("portable", {}).get("definitions", [])
        )
        live_names = sorted(
            row.get("name") for row in custom_agent_validation.get("live", {}).get("definitions", [])
        )
        if sorted(row.get("name") for row in portable_manifest) != portable_names:
            errors.append("portable custom-Agent manifest is stale")
        if sorted(row.get("name") for row in live_manifest) != live_names:
            errors.append("live custom-Agent manifest is stale")
        counts = runtime_manifest.get("counts", {})
        if counts.get("portable_custom_agents") != len(portable_names):
            errors.append("runtime manifest portable custom-Agent count is stale")
        if counts.get("live_custom_agents") != len(live_names):
            errors.append("runtime manifest live custom-Agent count is stale")

vendor_routing = data.get("vendor_agent_routing", {})
if vendor_routing.get("ok") is not True:
    errors.append("vendor Agent routing evaluation or source-freshness gate is not ok")

routing = data.get("routing", {})
if routing.get("missing_routed_skills"):
    errors.append("routing.missing_routed_skills is not empty")
if routing.get("unassigned_skills"):
    errors.append("routing.unassigned_skills is not empty")
if routing.get("duplicate_compatibility_mappings"):
    errors.append("routing.duplicate_compatibility_mappings is not empty")
if routing.get("unknown_compatibility_mappings"):
    errors.append("routing.unknown_compatibility_mappings is not empty")
if routing.get("compatibility_index_complete") is not True:
    errors.append("routing.compatibility_index_complete is not true")
if routing.get("active_route") != "PAISHU Source Route":
    errors.append("routing.active_route is not PAISHU Source Route")
if routing.get("active_route_count") != 1 or routing.get("active_route_ok") is not True:
    errors.append("routing must expose exactly one active route")
if routing.get("legacy_compatibility_groups_ok") is not True:
    errors.append("routing.legacy_compatibility_groups_ok is not true")
if routing.get("legacy_groups_are_not_routes") is not True:
    errors.append("routing legacy groups are not explicitly non-route")

role_library = data.get("role_library", {})
if role_library.get("missing_live_files") or role_library.get("missing_portable_files"):
    errors.append("role_library has missing live or portable role files")

if data.get("role_activation_contract", {}).get("ok") is not True:
    errors.append("role activation contract is not ok")

if data.get("sensitive_content_hits"):
    errors.append("sensitive_content_hits is not empty")

prompt_constants = data.get("prompt_constants", {})
required_prompt_flags = (
    "prompt_files_ok",
    "runtime_bootstrap_contract",
    "full_reference_contract",
    "manifest_version_identity",
    "manifest_gate_policy_contract",
    "manifest_source_hash_contract",
    "role_activation_source_contract",
    "routing_behavior_validator_registered",
)
if not prompt_constants or any(prompt_constants.get(name) is not True for name in required_prompt_flags):
    errors.append("prompt_constants are not all true")

if current_profile is not None and (
    prompt_constants.get("missing_prompt_files") or
    any(value is not True for key, value in prompt_constants.items() if key != "missing_prompt_files")
):
    errors.append("non-memory prompt guard failed in explicit Current profile")

if errors:
    print("audit_failed=1")
    for error in errors:
        print(f"- {error}")
    sys.exit(1)

counts = data.get("live_counts", {})
portable = data.get("portable_counts", {})
print(
    ("audit_ok=1 " if current_profile is None else "current_profile_audit_ok=1 raw_divergence_reported=1 ") +
    f"live_codex_skills={counts.get('codex_skills')} "
    f"portable_codex_skills={portable.get('codex_skills')} "
    f"live_memory_files={counts.get('memory_files')} "
    f"portable_memory_files={portable.get('memory_files')}"
)
PY

python3 - "$LIFECYCLE_JSON" "$COMMERCIAL_JSON" "$EVIDENCE_JSON" "$KNOWLEDGE_GOVERNANCE_JSON" "$KNOWLEDGE_CLOSED_LOOP_JSON" "$PORTABLE_ROUTE_JSON" "$SOURCE_REVIEW_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

lifecycle = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
commercial = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
evidence = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
knowledge_governance = json.loads(Path(sys.argv[4]).read_text(encoding="utf-8"))
knowledge_closed_loop = json.loads(Path(sys.argv[5]).read_text(encoding="utf-8"))
portable_routes = json.loads(Path(sys.argv[6]).read_text(encoding="utf-8"))
source_review = json.loads(Path(sys.argv[7]).read_text(encoding="utf-8"))

errors: list[str] = []
if not lifecycle.get("ok"):
    errors.append("skill lifecycle audit is not ok")
if not commercial.get("ok"):
    errors.append("commercial content audit is not ok")
if not evidence.get("ok"):
    errors.append("project evidence audit is not ok")
if knowledge_governance.get("ok") is not True:
    errors.append("knowledge governance audit is not ok")
if knowledge_closed_loop.get("ok") is not True:
    errors.append("knowledge skill closed-loop validation is not ok")
if not portable_routes.get("ok"):
    errors.append("portable route verification is not ok")
if not source_review.get("ok"):
    errors.append("skill source-review manifest is stale or incomplete")

print(
    "asset_audits_ok="
    + ("1" if not errors else "0")
    + f" lifecycle_blocking={lifecycle.get('blocking_count')} "
    + f"lifecycle_warnings={lifecycle.get('warning_count')} "
    + f"commercial_errors={commercial.get('error_count')} "
    + f"commercial_warnings={commercial.get('warning_count')} "
    + f"evidence_errors={evidence.get('error_count')} "
    + f"evidence_warnings={evidence.get('warning_count')} "
    + f"knowledge_findings={knowledge_governance.get('summary', {}).get('finding_count')} "
    + f"knowledge_roots={knowledge_governance.get('summary', {}).get('roots_discovered')} "
    + f"knowledge_closed_loop_errors={len(knowledge_closed_loop.get('errors', []))} "
    + f"knowledge_closed_loop_validator={knowledge_closed_loop.get('validator')} "
    + f"portable_route_skill_names={portable_routes.get('skillNameCount')}"
    + f" source_review_errors={len(source_review.get('errors', []))}"
    + f" source_reviewed_attributions={source_review.get('reviewed_license_attribution_count')}"
)

if errors:
    for error in errors:
        print(f"- {error}")
    sys.exit(1)
PY

python3 - "$ECOMMERCE_SIX_BLADES_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("ecommerce six blades validation is not ok")

print(
    "ecommerce_six_blades_ok=1 "
    f"business_skills={payload.get('business_skill_count')} "
    f"orchestrator_skills={payload.get('orchestrator_skill_count')} "
    f"orchestration_contracts={payload.get('orchestration_contract_count')} "
    f"unit_tests={payload.get('unit_test_count')} "
    f"compiled_skills={payload.get('compiled_skill_count')}"
)
PY

python3 - "$CONTENT_OFFICE_P0_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("content and office P0 skill validation is not ok")

print(
    "content_office_p0_ok=1 "
    f"skills={payload.get('skill_count')} "
    f"unit_tests={payload.get('unit_test_count')}"
)
PY

python3 - "$CONTENT_OFFICE_P1_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("content and office P1 skill validation is not ok")

print(
    "content_office_p1_ok=1 "
    f"skills={payload.get('skill_count')} "
    f"unit_tests={payload.get('unit_test_count')}"
)
PY

python3 - "$CONTENT_OFFICE_P2_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("content and office P2 skill validation is not ok")

print(
    "content_office_p2_ok=1 "
    f"skills={payload.get('skill_count')} "
    f"unit_tests={payload.get('unit_test_count')}"
)
PY

python3 - "$SOP_RUNBOOK_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("SOP Runbook Builder validation is not ok")

print(
    "sop_runbook_builder_ok=1 "
    f"unit_tests={payload.get('unit_test_count')} "
    f"eval_cases={payload.get('eval_case_count')}"
)
PY

python3 - "$PAISHU_CEO_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("PAISHU CEO Agent validation is not ok")

print(
    "paishu_ceo_agent_ok=1 "
    f"carrier={payload.get('carrier')} "
    f"live_parity={payload.get('live_parity')} "
    f"legacy_skill_absent={payload.get('legacy_skill_absent')} "
    f"g_domains={payload.get('g_domain_count')} "
    f"unit_tests={payload.get('unit_test_count')} "
    f"eval_cases={payload.get('eval_case_count')} "
    f"negative_evals={payload.get('negative_eval_count')}"
)
PY

python3 - "$PAISHU_CLEANER_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("PAISHU Cleaner Agent validation is not ok")

print(
    "paishu_cleaner_agent_ok=1 "
    f"carrier={payload.get('carrier')} "
    f"live_parity={payload.get('live_parity')} "
    f"high_risk_review_only={payload.get('high_risk_review_only')} "
    f"unit_tests={payload.get('unit_test_count')} "
    f"eval_cases={payload.get('eval_case_count')} "
    f"negative_evals={payload.get('negative_eval_count')}"
)
PY

python3 - "$PAISHU_EXECUTIVE_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("PAISHU executive Agent validation is not ok")

print(
    "paishu_executive_agents_ok=1 "
    f"agents={len(payload.get('agents', []))} "
    f"live_status={payload.get('live_status')} "
    f"authority_audit_ok={payload.get('authority_audit_ok')}"
)
PY

python3 - "$PAISHU_FDE_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("ok") is not True:
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("PAISHU FDE Agent validation is not ok")

print(
    "paishu_fde_agent_ok=1 "
    f"carrier={payload.get('carrier')} "
    f"explicit_only={payload.get('explicit_only')} "
    f"primary_owner={payload.get('primary_owner')} "
    f"live_parity={payload.get('live_parity')} "
    f"unit_tests={payload.get('unit_test_count')} "
    f"eval_cases={payload.get('eval_case_count')} "
    f"negative_evals={payload.get('negative_eval_count')}"
)
PY

python3 - "$GPT_IMAGE_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if payload.get("status") != "pass":
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("GPT-Image Skill system validation is not ok")

evaluation = payload.get("evaluation", {})
print(
    "gpt_image_skill_system_ok=1 "
    f"engine={payload.get('engine')} "
    f"verticals={payload.get('registered_vertical_count')} "
    f"checks={payload.get('checks_passed')} "
    f"eval_cases={evaluation.get('passed')}/{evaluation.get('total')} "
    f"focused_tests={payload.get('tests', {}).get('returncode') == 0}"
)
PY

PROMPT_FILES="$(find skill_system/codex -maxdepth 1 -type f -exec basename {} \; | sort)"
EXPECTED_PROMPTS="$(python3 -c 'import json; print(chr(10).join(sorted(json.load(open("00_RUNTIME_GOVERNANCE/state/runtime-version.json", encoding="utf-8"))["active_prompt_files"].values())))')"
if [[ "$PROMPT_FILES" != "$EXPECTED_PROMPTS" ]]; then
  echo "prompt_files_found:"
  printf '%s\n' "$PROMPT_FILES"
  fail "skill_system/codex must contain only the two active markdown prompt files"
fi

CHECK_PATHS=(
  AGENTS.md
  .ai_project.md
  README.md
  START_HERE.md
  RESTORE_ON_NEW_MAC.md
  docs/CURRENT_OPERATING_STATE.md
  docs/knowledge
  docs/migration/portable-runtime-migration.md
  docs/operations/post-delivery-automation.md
  docs/release
  scripts
  portable-runtime/MANIFEST.md
  00_RUNTIME_GOVERNANCE/manifests
  skill_system/codex
  knowledge-retrieval
)

OLD_PATTERN='codex-prompt-v5\.0|codex-prompt-v5\.1|codex-prompt-v5\.2|SECURITY_AUDIT_V5\.0|SECURITY_AUDIT_V5\.1|SECURITY_AUDIT_V5\.2|GLOBAL_AUDIT_V5\.1|GLOBAL_AUDIT_V5\.2|Codex V5\.1 PAISHU Runtime Prompt|Codex V5\.0 Runtime Prompt|Codex V5\.2 PAISHU Runtime Prompt|Codex V5\.2 Skill|V5\.0 prompt|V5\.1 prompt|V5\.2 prompt|V5\.2 markdown prompt files|skill_system/codex-v5/codex-v5\.0-skill-pack|codex-v5\.0-skill-pack|<PROJECT_ROOT>/精品skill|GPT Codex PAISHU HONE /精品skill'
if rg -n --hidden --glob '!scripts/final_release_check.sh' "$OLD_PATTERN" "${CHECK_PATHS[@]}"; then
  fail "old prompt, old source-path, or old audit references remain in current governance files"
fi

RETIRED_PATHS=(archive skill_system/backups portable-runtime/.codex/skill-archives skill_staging 00_RUNTIME_GOVERNANCE/backups)
for retired_path in "${RETIRED_PATHS[@]}"; do
  if [[ -e "$retired_path" ]]; then
    fail "retired asset remains: $retired_path"
  fi
done

for package_candidate in PAISHU-Codex-*; do
  [[ -e "$package_candidate" ]] || continue
  fail "root-level package deliverable remains; publish only under 输出/资产包工作区/Current, 输出/资产包工作区/Mac, or 输出/资产包工作区/Win: $package_candidate"
done

if [[ -n "${PAISHU_CLEANER_REPORT_PATH:-}" ]]; then
  [[ -n "${PAISHU_CLEANER_REPORT_SHA256:-}" ]] \
    || fail "PAISHU_CLEANER_REPORT_SHA256 is required with PAISHU_CLEANER_REPORT_PATH"
  CLEANER_REPORT_CMD=(
    python3 scripts/clean_after_delivery.py
    --validate-cleaner-report "$PAISHU_CLEANER_REPORT_PATH"
    --report-sha256 "$PAISHU_CLEANER_REPORT_SHA256"
  )
  if [[ -n "${PAISHU_CLEANER_P0_RECEIPT_PATH:-}" || -n "${PAISHU_CLEANER_P0_RECEIPT_SHA256:-}" ]]; then
    [[ -n "${PAISHU_CLEANER_P0_RECEIPT_PATH:-}" && -n "${PAISHU_CLEANER_P0_RECEIPT_SHA256:-}" ]] \
      || fail "P0 receipt path and SHA-256 must be supplied together"
    CLEANER_REPORT_CMD+=(
      --p0-receipt "$PAISHU_CLEANER_P0_RECEIPT_PATH"
      --p0-receipt-sha256 "$PAISHU_CLEANER_P0_RECEIPT_SHA256"
    )
  fi
  CLEAN_OUTPUT="$("${CLEANER_REPORT_CMD[@]}")" \
    || fail "Cleaner report gate blocked release"
  printf '%s\n' "$CLEAN_OUTPUT"
fi

if [[ -n "$PACKAGE_NAME" ]]; then
  if CLEAN_OUTPUT="$(python3 -B scripts/clean_after_delivery.py \
    --include-output-junk \
    --include-runtime-junk \
    --validate-package-excluded-ds-store \
    --current-zip "输出/资产包工作区/Current/PAISHU-Codex-Current.zip" \
    --package-contract scripts/current_package_contract.py \
    --package-contract-sha256 d953333cc93a717f8d570231158d6bdff3dc0d319a187ed87d6a2f2d820368fa 2>&1)"; then
    :
  elif grep -q '^package_excluded_ds_store_gate=blocked error_code=RESIDUE_NOT_DS_STORE$' <<< "$CLEAN_OUTPUT"; then
    echo "package_non_ds_store_residue_report_only=1 cleanup_continuation_requires_fresh_cleaner_scan=1"
  else
    printf '%s\n' "$CLEAN_OUTPUT" >&2
    fail "package-excluded .DS_Store residue gate blocked release"
  fi
  printf '%s\n' "$CLEAN_OUTPUT"
else
  CLEAN_OUTPUT="$(python3 scripts/clean_after_delivery.py --include-output-junk --include-runtime-junk)"
  printf '%s\n' "$CLEAN_OUTPUT"
  if [[ "$CLEAN_OUTPUT" != "cleanup_targets=0" ]]; then
    echo "residue_report_only=1 cleanup_continuation_requires_fresh_cleaner_scan=1"
  fi
fi

if [[ -n "$PACKAGE_NAME" ]]; then
  FRESHNESS_CMD=(python3 scripts/audit_asset_pack_freshness.py --package "输出/资产包工作区/Current")
  if [[ "${PAISHU_RIGHTS_SELECTION_SCOPE:-}" == "current-internal-only" ]]; then
    [[ -n "${PAISHU_CURRENT_PROFILE_QUEUE:-}" && -n "${PAISHU_RIGHTS_SELECTION:-}" && -n "${PAISHU_RIGHTS_SELECTION_SHA256:-}" ]] || fail "internal Current release requires Queue and paired source selection"
    FRESHNESS_CMD+=(--internal-current-selection "$PAISHU_RIGHTS_SELECTION" --internal-current-selection-sha256 "$PAISHU_RIGHTS_SELECTION_SHA256")
  fi
  if [[ -n "${PAISHU_PACKAGE_PROFILE_RECEIPT:-}" ]]; then
    FRESHNESS_CMD+=(--profile-receipt "$PAISHU_PACKAGE_PROFILE_RECEIPT")
  fi
  "${FRESHNESS_CMD[@]}" > "$FRESHNESS_JSON"
  python3 - "$FRESHNESS_JSON" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if not payload.get("ok"):
    print(json.dumps(payload, ensure_ascii=False, indent=2), file=sys.stderr)
    raise SystemExit("package freshness audit is not ok")

directory = payload["portable_to_package_dir"]
archive = payload["portable_to_package_zip"]
print(
    "package_freshness_ok=1 "
    f"portable_to_package_dir={directory['status']} "
    f"portable_to_package_zip={archive['status']} "
    f"source_to_package_dir={payload['source_to_package_dir']['status']} "
    f"source_to_package_zip={payload['source_to_package_zip']['status']}"
)
PY
fi

if [[ -n "${PAISHU_CURRENT_PROFILE_QUEUE:-}" ]]; then
  echo "PASS: PAISHU Codex V${RUNTIME_VERSION} Current-profile release checks passed; raw memory divergence is reported separately."
else
  echo "PASS: PAISHU Codex V${RUNTIME_VERSION} release checks are clean."
fi
