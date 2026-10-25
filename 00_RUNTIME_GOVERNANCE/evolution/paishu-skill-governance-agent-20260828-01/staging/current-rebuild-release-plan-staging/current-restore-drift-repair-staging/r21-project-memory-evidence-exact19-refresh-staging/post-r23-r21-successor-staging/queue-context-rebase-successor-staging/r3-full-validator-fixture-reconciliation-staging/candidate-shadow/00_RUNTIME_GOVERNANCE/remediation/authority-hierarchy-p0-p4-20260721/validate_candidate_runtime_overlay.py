#!/usr/bin/env python3
"""Run the real portable audit against an isolated candidate/live overlay."""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import runpy
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--live-home", required=True, type=Path)
    args = parser.parse_args()
    project = args.project_root.resolve()
    live = args.live_home.resolve()
    script = project / "scripts/audit_portable_runtime.py"
    namespace = runpy.run_path(str(script))
    audit_main = namespace["main"]
    audit_globals = audit_main.__globals__
    audit_globals.update({
        "HOME": live,
        "LIVE_CODEX_SKILLS": live / ".codex/skills",
        "LIVE_CODEX_MEMORIES": live / ".codex/memories",
        "LIVE_CUSTOM_AGENTS": live / ".codex/agents",
        "LIVE_GLOBAL_AGENTS": live / ".codex/AGENTS.md",
        "LIVE_AGENT_SKILLS": live / ".agents/skills",
    })

    role_namespace = runpy.run_path(
        str(project / "scripts/audit_role_activation_contract.py")
    )
    role_main = role_namespace["main"]
    role_globals = role_main.__globals__
    portable_role_root = (
        project
        / "portable-runtime/.codex/skills/yonghu-preferences/user-skills"
    )
    role_globals["ROLE_ROOTS"] = {
        "live": live / ".codex/skills/yonghu-preferences/user-skills",
        "portable": portable_role_root,
        "package_portable": portable_role_root,
    }
    active_prompts = role_globals["ACTIVE_PROMPTS"]
    role_globals["PROMPTS"] = {
        "runtime": project / "skill_system/codex-v5" / active_prompts["runtime"],
        "full": project / "skill_system/codex-v5" / active_prompts["full"],
        "package_runtime": project / "skill_system/codex-v5" / active_prompts["runtime"],
        "package_full": project / "skill_system/codex-v5" / active_prompts["full"],
    }

    def candidate_role_audit() -> dict[str, object]:
        role_output = io.StringIO()
        try:
            with contextlib.redirect_stdout(role_output):
                role_main()
        except SystemExit:
            pass
        return json.loads(role_output.getvalue())

    audit_globals["audit_role_activation_contract"] = candidate_role_audit
    output = io.StringIO()
    exit_code = 0
    try:
        with contextlib.redirect_stdout(output):
            audit_main()
    except SystemExit as exc:
        exit_code = int(exc.code or 0)
    payload = json.loads(output.getvalue())
    prompt = payload.get("prompt_constants", {})
    routing = payload.get("routing", {})
    summary = {
        "ok": payload.get("ok") is True,
        "exit_code": exit_code,
        "diff_counts": {
            key: len(value) for key, value in payload.get("diffs", {}).items()
        },
        "prompt_false": sorted(
            key for key, value in prompt.items()
            if key != "missing_prompt_files" and value is not True
        ),
        "missing_prompt_files": prompt.get("missing_prompt_files", []),
        "validator_failure_count": len(
            payload.get("skill_validation", {}).get("validator_failures", [])
        ),
        "frontmatter_error_count": len(
            payload.get("skill_validation", {}).get("frontmatter_errors", {})
        ),
        "active_route": payload.get("routing", {}).get("active_route"),
        "active_route_count": payload.get("routing", {}).get("active_route_count"),
        "custom_agent_ok": payload.get("custom_agent_validation", {}).get("ok"),
        "agent_skill_ok": payload.get("agent_skill_validation", {}).get("ok"),
        "managed_system_boundary_ok": payload.get("managed_system_boundary", {}).get("ok"),
        "vendor_agent_routing_ok": payload.get("vendor_agent_routing", {}).get("ok"),
        "role_activation_contract_ok": payload.get("role_activation_contract", {}).get("ok"),
        "routing_failures": {
            "missing_routed_skills": routing.get("missing_routed_skills", []),
            "unassigned_skills": routing.get("unassigned_skills", []),
            "duplicate_compatibility_mappings": routing.get("duplicate_compatibility_mappings", []),
            "unknown_compatibility_mappings": routing.get("unknown_compatibility_mappings", []),
            "compatibility_index_complete": routing.get("compatibility_index_complete"),
            "active_route_ok": routing.get("active_route_ok"),
            "legacy_compatibility_groups_ok": routing.get("legacy_compatibility_groups_ok"),
            "legacy_groups_are_not_routes": routing.get("legacy_groups_are_not_routes"),
        },
        "duplicate_frontmatter_names": payload.get("skill_validation", {}).get("duplicate_frontmatter_names", []),
        "sensitive_content_hit_count": len(payload.get("sensitive_content_hits", [])),
        "mirror_mode": "isolated-candidate-simulation-only",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if summary["ok"] and exit_code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
