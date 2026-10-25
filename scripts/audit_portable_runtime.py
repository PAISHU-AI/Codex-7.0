"""CLI and report assembly for the PAISHU portable runtime audit."""

from __future__ import annotations

import sys
from pathlib import Path

_SCRIPT_DIRECTORY = Path(__file__).resolve().parent
if str(_SCRIPT_DIRECTORY) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIRECTORY))

from audit_portable_runtime_core import *  # noqa: F401,F403


def classify_live_quark_runtime_state(lines: list[str]) -> tuple[list[str], list[str]]:
    """Keep Quark's local account/search state out of Skill source parity."""
    live_state = LIVE_CODEX_SKILLS / "quarkclouddrive/codex"
    portable_state = PORTABLE_CODEX_SKILLS / "quarkclouddrive/codex"
    expected = f"Only in {LIVE_CODEX_SKILLS / 'quarkclouddrive'}: codex"
    if expected not in lines or portable_state.exists() or not live_state.is_dir() or live_state.is_symlink():
        return lines, []
    if {path.name for path in live_state.iterdir()} != {"config.json", "search", "storage"}:
        return lines, []
    for path in live_state.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or (path.is_file() and path.suffix in {".json", ".jsonl"})):
            return lines, []
    return [line for line in lines if line != expected], [expected]

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--current-memory-profile-queue", type=Path)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--candidate-root", type=Path)
    args = parser.parse_args()
    candidate_root = args.candidate_root.resolve() if args.candidate_root else None
    portable_system_root = PORTABLE_CODEX_SKILLS / ".system"
    portable_system_entries = sorted(
        str(path.relative_to(PORTABLE_CODEX_SKILLS))
        for path in portable_system_root.rglob("SKILL.md")
        if path.is_file()
    ) if portable_system_root.exists() else []
    portable_skill_dirs = sorted(p for p in PORTABLE_CODEX_SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").exists())
    frontmatters = {p.name: load_frontmatter(p / "SKILL.md") for p in portable_skill_dirs}
    names = [fm.get("name") for fm in frontmatters.values() if "__error__" not in fm]
    duplicate_names = sorted(name for name, count in Counter(names).items() if name and count > 1)
    frontmatter_errors = {name: fm["__error__"] for name, fm in frontmatters.items() if "__error__" in fm}

    validator_failures = []
    for skill_dir in portable_skill_dirs:
        ok, output = validate_skill(skill_dir)
        if not ok:
            validator_failures.append({"skill": skill_dir.name, "output": output})

    portable_agent_skill_dirs = sorted(
        p for p in PORTABLE_AGENT_SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").exists()
    )
    agent_frontmatters = {p.name: load_frontmatter(p / "SKILL.md") for p in portable_agent_skill_dirs}
    agent_names = [fm.get("name") for fm in agent_frontmatters.values() if "__error__" not in fm]
    agent_duplicate_names = sorted(name for name, count in Counter(agent_names).items() if name and count > 1)
    agent_frontmatter_errors = {
        name: fm["__error__"] for name, fm in agent_frontmatters.items() if "__error__" in fm
    }
    agent_validator_failures = []
    for skill_dir in portable_agent_skill_dirs:
        ok, output = validate_skill(skill_dir)
        if not ok:
            agent_validator_failures.append({"skill": skill_dir.name, "output": output})

    agent_policy, agent_policy_errors = load_agent_skills_policy()
    agent_policy_rows = agent_policy.get("skills", []) if isinstance(agent_policy.get("skills"), list) else []
    policy_names = [row.get("name") for row in agent_policy_rows if isinstance(row, dict)]
    duplicate_policy_names = sorted(name for name, count in Counter(policy_names).items() if name and count > 1)
    installed_agent_names = {name for name in agent_names if isinstance(name, str)}
    declared_agent_names = {name for name in policy_names if isinstance(name, str)}
    missing_declared_agent_skills = sorted(declared_agent_names - installed_agent_names)
    unlisted_agent_skills = sorted(installed_agent_names - declared_agent_names)
    provider_policy_errors = []
    for row in agent_policy_rows:
        if not isinstance(row, dict):
            provider_policy_errors.append("provider_policy_row_invalid")
            continue
        name = row.get("name")
        if not isinstance(name, str):
            provider_policy_errors.append("provider_policy_name_invalid")
            continue
        if row.get("activation") != "explicit-or-paishu-selected":
            provider_policy_errors.append(f"{name}: activation_invalid")
        if not isinstance(row.get("capability_domain"), str) or not row.get("capability_domain"):
            provider_policy_errors.append(f"{name}: capability_domain_missing")
        owner = row.get("paishu_owner")
        owner_exists = isinstance(owner, str) and (
            owner in ALLOWED_ROLE_OWNERS or (PORTABLE_CODEX_SKILLS / owner / "SKILL.md").exists()
        )
        if not owner_exists:
            provider_policy_errors.append(f"{name}: paishu_owner_invalid")
        if row.get("setup_policy") != "report-only-unless-authorized":
            provider_policy_errors.append(f"{name}: setup_policy_invalid")
        skill_dir = PORTABLE_AGENT_SKILLS / name
        openai_yaml = skill_dir / "agents/openai.yaml"
        if not openai_yaml.exists():
            provider_policy_errors.append(f"{name}: openai_yaml_missing")
            continue
        openai_text = openai_yaml.read_text(encoding="utf-8")
        if "allow_implicit_invocation: false" not in openai_text:
            provider_policy_errors.append(f"{name}: implicit_invocation_not_disabled")
        if f"${name}" not in openai_text:
            provider_policy_errors.append(f"{name}: default_prompt_missing_skill_token")
        skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8") if (skill_dir / "SKILL.md").exists() else ""
        if "PAISHU" not in skill_text:
            provider_policy_errors.append(f"{name}: paishu_ownership_boundary_missing")

    nested_agent_skill_entries = sorted(
        str(path.relative_to(PORTABLE_AGENT_SKILLS))
        for path in PORTABLE_AGENT_SKILLS.glob("*/*/SKILL.md")
    )
    if nested_agent_skill_entries:
        provider_policy_errors.extend(f"nested_agent_skill:{path}" for path in nested_agent_skill_entries)
    if (PORTABLE_CODEX_SKILLS / "workctl").exists():
        provider_policy_errors.append("workctl_duplicate_codex_skill_present")
    if not PROVIDER_ADAPTER_STYLE.exists():
        provider_policy_errors.append("provider_adapter_style_missing")

    agent_validation_ok = not any(
        (
            agent_validator_failures,
            agent_frontmatter_errors,
            agent_duplicate_names,
            agent_policy_errors,
            duplicate_policy_names,
            missing_declared_agent_skills,
            unlisted_agent_skills,
            provider_policy_errors,
        )
    )

    portable_custom_agent_validation = validate_custom_agent_root(PORTABLE_CUSTOM_AGENTS)
    live_custom_agent_validation = validate_custom_agent_root(LIVE_CUSTOM_AGENTS)
    raw_custom_agent_diffs = run_diff(
        LIVE_CUSTOM_AGENTS,
        PORTABLE_CUSTOM_AGENTS,
        exclude=DIFF_EXCLUDES,
    )
    preservation_contract = load_runtime_preservation_contract()
    custom_agent_diffs, accepted_custom_agent_diffs, preservation_errors = filter_preserved_custom_agent_diffs(
        raw_custom_agent_diffs,
        preservation_contract,
    )
    if preservation_errors:
        preservation_contract["errors"] = list(preservation_contract.get("errors") or []) + preservation_errors
        preservation_contract["ok"] = False
    custom_agent_validation_ok = (
        portable_custom_agent_validation["ok"] is True
        and live_custom_agent_validation["ok"] is True
        and preservation_contract["ok"] is True
        and not custom_agent_diffs
    )

    index_text = INDEX.read_text(encoding="utf-8")
    router_text = ROUTER.read_text(encoding="utf-8")
    compatibility_rows = compatibility_index_rows(index_text)
    routed_name_counts = Counter(name for _, _, name in compatibility_rows)
    routed = set(routed_name_counts)
    installed_names = set(names)
    installed_dirs = set(frontmatters)
    missing_routed = sorted(name for name in routed if name not in installed_names and name not in installed_dirs)
    unassigned_skills = sorted(installed_names - routed)
    duplicate_compatibility_mappings = sorted(
        name for name, count in routed_name_counts.items() if count != 1
    )
    unknown_compatibility_mappings = sorted(routed - installed_names)
    active_routes = re.findall(r"^\| Active route \| `([^`]+)` \|$", index_text, flags=re.MULTILINE)
    legacy_compatibility_groups = re.findall(
        r"^## Legacy Compatibility Group: (Engineering|Content / Creative)$",
        index_text,
        flags=re.MULTILINE,
    )

    # A missing prompt is a release-blocking audit finding, not a reason for
    # this diagnostic script to crash before it can report the remaining state.
    runtime_text = RUNTIME_PROMPT.read_text(encoding="utf-8") if RUNTIME_PROMPT.exists() else ""
    full_text = FULL_PROMPT.read_text(encoding="utf-8") if FULL_PROMPT.exists() else ""
    missing_prompt_files = [
        str(path.relative_to(PROJECT))
        for path in (RUNTIME_PROMPT, FULL_PROMPT)
        if not path.exists()
    ]
    portable_role_root = PORTABLE_CODEX_SKILLS / "yonghu-preferences/user-skills"
    live_role_root = LIVE_CODEX_SKILLS / "yonghu-preferences/user-skills"
    missing_portable_role_files = [name for name in ROLE_LIBRARY_FILES if not (portable_role_root / name).exists()]
    missing_live_role_files = [name for name in ROLE_LIBRARY_FILES if not (live_role_root / name).exists()]
    role_activation_contract = audit_role_activation_contract(candidate_root)

    skill_diffs, accepted_quark_state = classify_live_quark_runtime_state(
        run_diff(LIVE_CODEX_SKILLS, PORTABLE_CODEX_SKILLS, exclude=DIFF_EXCLUDES)
    )
    full_diffs = {
        "codex_skills": skill_diffs,
        "codex_memories": run_diff(LIVE_CODEX_MEMORIES, PORTABLE_CODEX_MEMORIES, exclude=DIFF_EXCLUDES),
        "custom_agents": custom_agent_diffs,
        "agent_skills": run_diff(LIVE_AGENT_SKILLS, PORTABLE_AGENT_SKILLS, exclude=DIFF_EXCLUDES),
    }


    result = {
        "managed_system_boundary": {
            "authority": "live Codex-managed .system only",
            "portable_system_root": str(portable_system_root),
            "portable_system_entries": portable_system_entries,
            "ok": not portable_system_entries,
        },
        "portable_counts": {
            "codex_skills": count_skill_files(PORTABLE_CODEX_SKILLS),
            "custom_agents": len(custom_agent_files(PORTABLE_CUSTOM_AGENTS)),
            "agent_skills": count_skill_files(PORTABLE_AGENT_SKILLS),
            "memory_files": count_files(PORTABLE_CODEX_MEMORIES, exclude_dirs={".git"}),
        },
        "live_counts": {
            "codex_skills": count_skill_files(LIVE_CODEX_SKILLS),
            "custom_agents": len(custom_agent_files(LIVE_CUSTOM_AGENTS)),
            "agent_skills": count_skill_files(LIVE_AGENT_SKILLS),
            "memory_files": count_files(LIVE_CODEX_MEMORIES, exclude_dirs={".git"}),
        },
        "diffs": {name: lines[:50] for name, lines in full_diffs.items()},
        "diff_summary": {
            name: {"total": len(lines), "returned": min(len(lines), 50), "truncated": len(lines) > 50}
            for name, lines in full_diffs.items()
        },
        "accepted_live_runtime_state": accepted_quark_state,
        "skill_content_parity": {
            "live_vs_portable": skill_content_parity(LIVE_CODEX_SKILLS, PORTABLE_CODEX_SKILLS),
            "authority": "portable-runtime/.codex/skills",
        },
        "skill_validation": {
            "portable_skill_dirs": len(portable_skill_dirs),
            "validator_failures": validator_failures,
            "frontmatter_errors": frontmatter_errors,
            "duplicate_frontmatter_names": duplicate_names,
        },
        "agent_skill_validation": {
            "portable_skill_dirs": len(portable_agent_skill_dirs),
            "validator_failures": agent_validator_failures,
            "frontmatter_errors": agent_frontmatter_errors,
            "duplicate_frontmatter_names": agent_duplicate_names,
            "policy_errors": agent_policy_errors,
            "duplicate_policy_names": duplicate_policy_names,
            "missing_declared_skills": missing_declared_agent_skills,
            "unlisted_skills": unlisted_agent_skills,
            "provider_policy_errors": provider_policy_errors,
            "explicit_policy_errors": provider_policy_errors,
            "ok": agent_validation_ok,
        },
        "custom_agent_validation": {
            "authority": "portable-runtime/.codex/agents",
            "live_mirror": "$HOME/.codex/agents",
            "portable": portable_custom_agent_validation,
            "live": live_custom_agent_validation,
            "parity_diffs": custom_agent_diffs,
            "accepted_preserved_live_only_diffs": accepted_custom_agent_diffs,
            "preservation_contract": preservation_contract,
            "ok": custom_agent_validation_ok,
        },
        "vendor_agent_routing": audit_vendor_routing_eval(),
        "routing": {
            "routed_skill_count": len(routed),
            "missing_routed_skills": missing_routed,
            "unassigned_skills": unassigned_skills,
            "duplicate_compatibility_mappings": duplicate_compatibility_mappings,
            "unknown_compatibility_mappings": unknown_compatibility_mappings,
            "compatibility_index_complete": not any(
                (unassigned_skills, duplicate_compatibility_mappings, unknown_compatibility_mappings)
            ),
            "active_route": active_routes[0] if len(active_routes) == 1 else None,
            "active_route_count": len(active_routes),
            "active_route_ok": active_routes == [ACTIVE_SOURCE_ROUTE],
            "legacy_compatibility_groups": legacy_compatibility_groups,
            "legacy_compatibility_groups_ok": legacy_compatibility_groups == list(LEGACY_COMPATIBILITY_GROUPS),
            "legacy_groups_are_not_routes": "They are not active routes." in index_text,
        },
        "role_library": {
            "expected_files": len(ROLE_LIBRARY_FILES),
            "missing_live_files": missing_live_role_files,
            "missing_portable_files": missing_portable_role_files,
        },
        "role_activation_contract": role_activation_contract,
        "special_assets": {
            "brand_visual_skill": (PORTABLE_CODEX_SKILLS / "brand-visual-asset-system/SKILL.md").exists(),
            "gpt_image_skill": (PORTABLE_CODEX_SKILLS / "gpt-image-visual-engine/SKILL.md").exists(),
            "paishu_content_skill": (PORTABLE_CODEX_SKILLS / "paishu-content-file-design/SKILL.md").exists(),
            "agently_mail_skill": (PORTABLE_AGENT_SKILLS / "agently-mail/SKILL.md").exists(),
            "paishu_ceo_custom_agent": (PORTABLE_CUSTOM_AGENTS / "paishu-ceo-agent.toml").is_file(),
            "paishu_cleaner_custom_agent": (PORTABLE_CUSTOM_AGENTS / "paishu-cleaner-agent.toml").is_file(),
        },
        "prompt_constants": {
            "missing_prompt_files": missing_prompt_files,
            "prompt_files_ok": not missing_prompt_files,
            "runtime_has_portable_runtime": "PORTABLE_RUNTIME_ROOT" in runtime_text,
            "runtime_has_custom_agents": (
                "PORTABLE_CODEX_AGENTS" in runtime_text and "$CODEX_HOME/agents" in runtime_text
            ),
            "runtime_has_restore_rule": (
                "restore `portable-runtime/.codex/skills`" in runtime_text
                or ("portable-runtime/.codex/skills" in runtime_text and "$HOME/.codex/skills" in runtime_text)
            ),
            "runtime_has_local_knowledge": "LOCAL_KNOWLEDGE_ROOT" in runtime_text and "LOCAL_KNOWLEDGE_RULES" in runtime_text,
            "runtime_has_passive_trigger_rule": "Passive trigger rule" in runtime_text or "被动触发规则" in runtime_text,
            "runtime_has_content_knowledge_gate": "content-knowledge-gate-style.md" in runtime_text,
            "runtime_has_role_mesh": "role-mesh-style.md" in runtime_text and "KG0-KG3" in runtime_text,
            "runtime_has_minimal_role_activation": "最小角色激活" in runtime_text,
            "runtime_has_dependency_version_gate": "运行时依赖一致性" in runtime_text,
            "runtime_has_ceo_scope_auto_delegation": (
                "CEO_SCOPE_V1" in runtime_text and "paishu-ceo-agent" in runtime_text and "自动派出" in runtime_text
            ),
            "runtime_has_exact_ceo_handoff_schema": has_exact_ceo_handoff_doc_contract(
                runtime_text
            ),
            "runtime_has_cleaner_scope_auto_delegation": (
                "CLEANER_SCOPE_V1" in runtime_text
                and "paishu-cleaner-agent" in runtime_text
                and "CEO_SCOPE_V1" in runtime_text
                and "只读 `SCAN`" in runtime_text
            ),
            "runtime_has_cleaner_priority_contract": all(
                marker in runtime_text
                for marker in (
                    "paishu-cleaner/scan-report-v2",
                    "P0 是最高优先级、证据完备的固定 OS 垃圾类别",
                    "P1 是分组合并或移动预览",
                    "P2 逐项复核",
                    "P3 是延后、未知或证据不完整",
                    "P4 是保护、禁止或明确保留",
                    "P0-P4 只是清理优先级",
                )
            ),
            "runtime_has_cleaner_high_risk_contract": all(
                marker in runtime_text
                for marker in (
                    "AUDIT_HIGH_RISK",
                    "REVIEW_HIGH_RISK_SELECTION",
                    "paishu-cleaner/high-risk-audit-report-v1",
                    "paishu-cleaner/high-risk-review-intake-v1",
                    "【PAISHU 高风险治理资产选择单 v1】",
                    "长记忆",
                    "Live",
                    "Current",
                    "mutation_authority=false",
                )
            ),
            "runtime_has_governance_master_scope_auto_delegation": all(
                marker in runtime_text
                for marker in (
                    "GOVERNANCE_MASTER_SCOPE_V1",
                    "GOVERNANCE_MASTER",
                    "paishu-ceo-agent",
                    "mutation_authority=false",
                    "direct_dispatch=false",
                )
            ),
            "runtime_has_content_design_scope_auto_delegation": all(
                marker in runtime_text
                for marker in (
                    "CONTENT_DESIGN_SCOPE_V1",
                    "paishu-content-design-agent",
                    "content brief",
                    "knowledge-gate receipt",
                    "mutation_authority=false",
                    "waiting_input",
                )
            ),
            "runtime_has_executive_owner_dispatch": all(
                marker in runtime_text
                for marker in (
                    "EXECUTIVE_OWNER_DISPATCH_V1",
                    "Host -> Owner Agent -> Skill",
                    "executive-skill-capability-map.json",
                    "恰好一个 primary Owner",
                )
            ),
            "runtime_has_patch_action_bridge": all(
                marker in runtime_text
                for marker in (
                    ACTIVE_PROMPT_REVISION_MARKER,
                    "A1 -> legacy/internal A3",
                    "A2 -> legacy/internal A4",
                )
            ),
            "live_global_agents_matches_runtime": (
                LIVE_GLOBAL_AGENTS.is_file()
                and RUNTIME_PROMPT.is_file()
                and LIVE_GLOBAL_AGENTS.read_bytes() == RUNTIME_PROMPT.read_bytes()
            ),
            "full_has_portable_runtime": (
                "Portable runtime mirror" in full_text or "Canonical portable runtime" in full_text
            ),
            "full_has_custom_agents": (
                "Canonical personal custom agents" in full_text and "$CODEX_HOME/agents" in full_text
            ),
            "full_has_passive_trigger_note": (
                "passive routing capabilities" in full_text
                or "passive trigger discipline" in full_text
                or "被动路由能力" in full_text
            ),
            "full_has_content_knowledge_gate": "content-knowledge-gate-style.md" in full_text,
            "full_has_role_mesh": "role-mesh-style.md" in full_text and "Role Mesh" in full_text,
            "full_has_minimal_role_activation": "最小角色激活" in full_text,
            "full_has_dependency_version_gate": "运行时依赖一致性" in full_text,
            "full_has_ceo_scope_auto_delegation": (
                "CEO_SCOPE_V1" in full_text and "paishu-ceo-agent" in full_text and "自动派出" in full_text
            ),
            "full_has_exact_ceo_handoff_schema": has_exact_ceo_handoff_doc_contract(
                full_text
            ),
            "full_has_cleaner_scope_auto_delegation": (
                "CLEANER_SCOPE_V1" in full_text
                and "paishu-cleaner-agent" in full_text
                and "CEO_SCOPE_V1" in full_text
                and "P0-P4" in full_text
            ),
            "full_has_cleaner_priority_contract": all(
                marker in full_text
                for marker in (
                    "paishu-cleaner/scan-report-v2",
                    "P0 是最高优先级、证据完备的固定 OS 垃圾类别",
                    "P1 是分组合并或移动预览",
                    "P2 逐项复核",
                    "P3 延后/未知/证据不完整",
                    "P4 保护/禁止/明确保留",
                    "P0-P4 只是清理优先级",
                )
            ),
            "full_has_cleaner_high_risk_contract": all(
                marker in full_text
                for marker in (
                    "AUDIT_HIGH_RISK",
                    "REVIEW_HIGH_RISK_SELECTION",
                    "paishu-cleaner/high-risk-audit-report-v1",
                    "paishu-cleaner/high-risk-review-intake-v1",
                    "【PAISHU 高风险治理资产选择单 v1】",
                    "长记忆",
                    "Live",
                    "Current",
                    "mutation_authority=false",
                )
            ),
            "full_has_governance_master_scope_auto_delegation": all(
                marker in full_text
                for marker in (
                    "GOVERNANCE_MASTER_SCOPE_V1",
                    "GOVERNANCE_MASTER",
                    "paishu-ceo-agent",
                    "mutation_authority=false",
                    "direct_dispatch=false",
                )
            ),
            "full_has_content_design_scope_auto_delegation": all(
                marker in full_text
                for marker in (
                    "CONTENT_DESIGN_SCOPE_V1",
                    "paishu-content-design-agent",
                    "content brief",
                    "knowledge-gate receipt",
                    "mutation_authority=false",
                    "waiting_input",
                )
            ),
            "full_has_executive_owner_dispatch": all(
                marker in full_text
                for marker in (
                    "EXECUTIVE_OWNER_DISPATCH_V1",
                    "Host -> Owner Agent -> Skill",
                    "executive-skill-capability-map.json",
                    "恰好一个 primary Owner",
                )
            ),
            "full_has_patch_action_bridge": all(
                marker in full_text
                for marker in (
                    ACTIVE_PROMPT_REVISION_MARKER,
                    "A1 -> legacy/internal A3",
                    "A2 -> legacy/internal A4",
                )
            ),
            "portable_has_content_knowledge_gate": CONTENT_GATE.exists(),
            "portable_has_role_mesh": ROLE_MESH.exists(),
            "portable_has_ceo_scope_routing": (
                ROUTING_CORE.is_file()
                and "CEO_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-ceo-agent" in ROUTING_CORE.read_text(encoding="utf-8")
            ),
            "portable_has_exact_ceo_handoff_schema": (
                ROUTING_CORE.is_file()
                and has_exact_ceo_handoff_doc_contract(
                    ROUTING_CORE.read_text(encoding="utf-8")
                )
                and CEO_AGENT_RUNTIME.is_file()
                and has_exact_ceo_handoff_doc_contract(
                    CEO_AGENT_RUNTIME.read_text(encoding="utf-8")
                )
                and CEO_ROUTING_POLICY.is_file()
                and has_exact_ceo_routing_policy_handoff(
                    CEO_ROUTING_POLICY.read_text(encoding="utf-8")
                )
                and CEO_CONTROL_PLANE_CONTRACT.is_file()
                and all(
                    marker in CEO_CONTROL_PLANE_CONTRACT.read_text(encoding="utf-8")
                    for marker in (
                        '"route_contract": "CEO_SCOPE_V1"',
                        '"mode": "<selected mode>"',
                        '"match_reason": "<policy reason>"',
                        '"scope": "<bounded scope>"',
                        "handoff.match_reason",
                        "handoff=null",
                    )
                )
            ),
            "portable_has_cleaner_scope_routing": (
                ROUTING_CORE.is_file()
                and "CLEANER_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-cleaner-agent" in ROUTING_CORE.read_text(encoding="utf-8")
                and ROUTING_CORE.read_text(encoding="utf-8").find("CEO_SCOPE_V1 Automatic")
                < ROUTING_CORE.read_text(encoding="utf-8").find("CLEANER_SCOPE_V1 Automatic")
            ),
            "portable_has_cleaner_priority_contract": (
                ROUTING_CORE.is_file()
                and has_portable_cleaner_priority_contract(
                    ROUTING_CORE.read_text(encoding="utf-8")
                )
            ),
            "portable_has_cleaner_high_risk_contract": (
                ROUTING_CORE.is_file()
                and all(
                    marker in ROUTING_CORE.read_text(encoding="utf-8")
                    for marker in (
                        "AUDIT_HIGH_RISK",
                        "REVIEW_HIGH_RISK_SELECTION",
                        "paishu-cleaner/high-risk-audit-report-v1",
                        "paishu-cleaner/high-risk-review-intake-v1",
                        "【PAISHU 高风险治理资产选择单 v1】",
                        "platform/long memory",
                        "Live runtime",
                        "Current package artifacts",
                        "mutation_authority=false",
                    )
                )
            ),
            "portable_has_governance_master_scope_routing": (
                ROUTING_CORE.is_file()
                and "GOVERNANCE_MASTER_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-ceo-agent" in ROUTING_CORE.read_text(encoding="utf-8")
                and ROUTING_CORE.read_text(encoding="utf-8").find("CLEANER_SCOPE_V1 Automatic")
                < ROUTING_CORE.read_text(encoding="utf-8").find("GOVERNANCE_MASTER_SCOPE_V1 Post-Gate")
            ),
            "portable_has_content_design_scope_routing": (
                ROUTING_CORE.is_file()
                and "CONTENT_DESIGN_SCOPE_V1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-content-design-agent" in ROUTING_CORE.read_text(encoding="utf-8")
                and "paishu-content-design-agent/routing-signals-v1" in ROUTING_CORE.read_text(encoding="utf-8")
                and "content_asset_package_requires_content_design_control_plane" in ROUTING_CORE.read_text(encoding="utf-8")
                and ROUTING_CORE.read_text(encoding="utf-8").find("GOVERNANCE_MASTER_SCOPE_V1 Post-Gate")
                < ROUTING_CORE.read_text(encoding="utf-8").find("CONTENT_DESIGN_SCOPE_V1 Automatic")
            ),
            "portable_has_executive_owner_dispatch": (
                ROUTING_CORE.is_file()
                and all(
                    marker in ROUTING_CORE.read_text(encoding="utf-8")
                    for marker in (
                        "EXECUTIVE_OWNER_DISPATCH_V1 Post-Gate Owner Dispatch",
                        "Host -> Owner Agent -> Skill",
                        "executive-skill-capability-map.json",
                        "exactly one primary Owner",
                    )
                )
                and ROUTING_CORE.read_text(encoding="utf-8").find("CONTENT_DESIGN_SCOPE_V1 Automatic")
                < ROUTING_CORE.read_text(encoding="utf-8").find("EXECUTIVE_OWNER_DISPATCH_V1 Post-Gate")
            ),
            "portable_has_governance_master_read_only_contract": (
                ROUTING_CORE.is_file()
                and all(
                    marker in ROUTING_CORE.read_text(encoding="utf-8")
                    for marker in (
                        "governance-master/route-plan-v1",
                        "mutation_authority=false",
                        "direct_dispatch=false",
                        "cannot create",
                        "two governance domains",
                    )
                )
            ),
            "role_activation_contract_ok": role_activation_contract.get("ok") is True,
        },
        "sensitive_name_hits": scan_for_sensitive_names(PORTABLE, exclude_dirs={".git"}),
        "sensitive_content_hits": scan_for_sensitive_content(PORTABLE, exclude_dirs={".git"}),
    }

    result["prompt_constants"] = prompt_evidence_contract(
        runtime_text, full_text, role_activation_contract, candidate_root
    )
    validation = result.get("skill_validation", {})
    routing_state = result.get("routing", {})
    prompt_state = result.get("prompt_constants", {})
    source_ok = bool(
        result.get("managed_system_boundary", {}).get("ok") is True
        and not validation.get("validator_failures")
        and not validation.get("frontmatter_errors")
        and not validation.get("duplicate_frontmatter_names")
        and result.get("agent_skill_validation", {}).get("ok") is True
        and result.get("custom_agent_validation", {}).get("ok") is True
        and result.get("vendor_agent_routing", {}).get("ok") is True
        and not routing_state.get("missing_routed_skills")
        and not routing_state.get("unassigned_skills")
        and not routing_state.get("duplicate_compatibility_mappings")
        and not routing_state.get("unknown_compatibility_mappings")
        and routing_state.get("compatibility_index_complete") is True
        and routing_state.get("active_route") == ACTIVE_SOURCE_ROUTE
        and routing_state.get("active_route_count") == 1
        and routing_state.get("active_route_ok") is True
        and routing_state.get("legacy_compatibility_groups_ok") is True
        and routing_state.get("legacy_groups_are_not_routes") is True
        and result.get("role_activation_contract", {}).get("ok") is True
        and not result.get("sensitive_content_hits")
        and bool(prompt_state)
        and not prompt_state.get("missing_prompt_files")
        and all(
            value is True
            for key, value in prompt_state.items()
            if key != "missing_prompt_files"
        )
    )
    result["source_ok"] = source_ok
    result["mirror_ok"] = not any(result.get("diffs", {}).values())
    result["ok"] = source_ok and result["mirror_ok"]
    exit_ok = source_ok if args.source_only else result["ok"]
    if args.current_memory_profile_queue is not None:
        spec = importlib.util.spec_from_file_location("current_profile_queue_gate", PORTABLE_CEO_AGENT / "scripts/task_queue.py")
        engine = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = engine
        spec.loader.exec_module(engine)
        profile = engine.current_profile_exit_gate(args.current_memory_profile_queue, PROJECT)
        v8_selected_ok = (
            profile.get("scope") == "current-profile-v8"
            and profile.get("selected_source", {}).get("code_source_parity") is True
            and profile.get("selected_source", {}).get("selected_code_source_parity") is True
            and profile.get("selected_source", {}).get("runtime_state_content_read") is False
        )
        non_memory_ok = bool(
            result.get("managed_system_boundary", {}).get("ok") is True
            and not any(lines for name, lines in result.get("diffs", {}).items() if name != "codex_memories" and not ((profile.get("scope") in {"current-profile-v4", "current-profile-v6", "current-profile-v7"} or v8_selected_ok) and name=="codex_skills"))
            and not validation.get("validator_failures")
            and not validation.get("frontmatter_errors")
            and not validation.get("duplicate_frontmatter_names")
            and result.get("agent_skill_validation", {}).get("ok") is True
            and result.get("custom_agent_validation", {}).get("ok") is True
            and result.get("vendor_agent_routing", {}).get("ok") is True
            and not routing_state.get("missing_routed_skills")
            and not routing_state.get("unassigned_skills")
            and not routing_state.get("duplicate_compatibility_mappings")
            and not routing_state.get("unknown_compatibility_mappings")
            and routing_state.get("compatibility_index_complete") is True
            and routing_state.get("active_route") == ACTIVE_SOURCE_ROUTE
            and routing_state.get("active_route_count") == 1
            and routing_state.get("active_route_ok") is True
            and routing_state.get("legacy_compatibility_groups_ok") is True
            and routing_state.get("legacy_groups_are_not_routes") is True
            and result.get("role_activation_contract", {}).get("ok") is True
            and not result.get("sensitive_content_hits")
            and bool(prompt_state)
            and not prompt_state.get("missing_prompt_files")
            and all(
                value is True
                for key, value in prompt_state.items()
                if key != "missing_prompt_files"
            )
        )
        result["raw_audit_ok"] = result["ok"]
        result["current_profile"] = profile
        result["current_profile_ok"] = bool(non_memory_ok)
        result["exit_contract"] = (
            "explicit-current-profile-v8" if profile.get("scope") == "current-profile-v8"
            else "explicit-current-profile-v7" if profile.get("scope") == "current-profile-v7"
            else "explicit-current-profile-v6" if profile.get("scope") == "current-profile-v6"
            else "explicit-current-profile-v4" if profile.get("scope") == "current-profile-v4"
            else "explicit-current-profile-v3"
        )
        exit_ok = result["current_profile_ok"]
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if exit_ok is not True:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
