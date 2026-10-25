#!/usr/bin/env python3
"""Verify visible domain-expert role activation across runtime asset layers."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


DEFAULT_PROJECT = Path(__file__).resolve().parents[1]
HOME = Path.home()
args = list(sys.argv[1:])
SOURCE_ONLY = "--source-only" in args
if SOURCE_ONLY:
    args.remove("--source-only")


def consume_path_flag(name: str) -> Path | None:
    if name not in args:
        return None
    index = args.index(name)
    try:
        value = args[index + 1]
    except IndexError:
        return Path("__missing_argument__")
    del args[index:index + 2]
    return Path(value).resolve()


PROJECT = consume_path_flag("--root") or DEFAULT_PROJECT
CANDIDATE = consume_path_flag("--candidate-root")
UNKNOWN_ARGS = sorted(args)
CURRENT_PACKAGE = PROJECT / "PAISHU-Codex-Current"
RUNTIME_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
RUNTIME_MANIFEST_RELATIVE = Path(
    "portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json"
)

# The same audit ships inside the current package.  When run from an extracted
# package there is no nested `PAISHU-Codex-Current/` directory, so use the
# package root itself for its package-layer checks.
PACKAGE_ROOT = CURRENT_PACKAGE if CURRENT_PACKAGE.is_dir() else PROJECT
ROLE_REGISTRY = {
    "Visible Assistant": ("任务入口与路由专家刘亦菲", "刘亦菲", "role-visible-assistant-style.md", "任务入口与路由专家刘亦菲"),
    "Host": ("任务编排与交付专家彼得·德鲁克", "编排专家彼得", "role-host-style.md", "任务编排与交付专家彼得·德鲁克"),
    "Architect": ("系统架构专家马丁·福勒", "架构专家马丁", "role-architect-style.md", "系统架构专家马丁·福勒"),
    "Coder": ("软件实现专家林纳斯·托瓦兹", "实现专家林纳斯", "role-coder-style.md", "软件实现专家林纳斯·托瓦兹"),
    "Debugger": ("故障诊断专家布兰登·格雷格", "诊断专家布兰登", "role-debugger-style.md", "故障诊断专家布兰登·格雷格"),
    "Project Assistant": ("项目知识与状态专家蒂亚戈·福特", "项目专家蒂亚戈", "role-project-assistant-style.md", "项目知识与状态专家蒂亚戈·福特"),
    "Rule Governor": ("运行时治理专家吉恩·金", "治理专家吉恩", "role-rule-governor-style.md", "运行时治理专家吉恩·金"),
    "Information Expert": ("研究与事实核验专家卡尔·萨根", "核验专家卡尔", "role-information-expert-style.md", "研究与事实核验专家卡尔·萨根"),
    "Content Expert": ("内容策略与文案专家大卫·奥格威", "内容专家大卫", "role-copywriting-expert-style.md", "内容策略与文案专家大卫·奥格威"),
    "Office Expert": ("文档与办公交付专家爱德华·塔夫特", "办公专家爱德华", "role-office-expert-style.md", "文档与办公交付专家爱德华·塔夫特"),
    "Product Expert": ("产品与需求专家马蒂·卡根", "产品专家马蒂", "role-product-expert-style.md", "产品与需求专家马蒂·卡根"),
    "Design Expert": ("UI/UX 与视觉设计专家唐·诺曼", "设计专家唐", "role-design-expert-style.md", "UI/UX 与视觉设计专家唐·诺曼"),
    "Security Expert": ("安全与权限专家布鲁斯·施奈尔", "安全专家布鲁斯", "role-security-expert-style.md", "安全与权限专家布鲁斯·施奈尔"),
    "Automation Expert": ("自动化与发布专家杰兹·亨布尔", "自动化专家杰兹", "role-automation-expert-style.md", "自动化与发布专家杰兹·亨布尔"),
    "Runtime Agent Expert": ("Agent 与工具集成专家安德烈·卡帕西", "Agent专家安德烈", "role-agent-runtime-expert-style.md", "Agent 与工具集成专家安德烈·卡帕西"),
    "Multimedia Expert": ("多媒体与生成媒体专家雷菲克·阿纳多尔", "多媒体专家雷菲克", "role-multimedia-expert-style.md", "多媒体与生成媒体专家雷菲克·阿纳多尔"),
}

def pick(relative: str | Path) -> Path:
    relative = Path(relative)
    staged = CANDIDATE / relative if CANDIDATE else None
    return staged if staged and staged.is_file() else PROJECT / relative


ROLE_ROOTS = {
    "portable": PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills",
}
if not SOURCE_ONLY:
    ROLE_ROOTS["live"] = HOME / ".codex/skills/yonghu-preferences/user-skills"
    ROLE_ROOTS["package_portable"] = PACKAGE_ROOT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills"

try:
    runtime_contract = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))
    ACTIVE_PROMPTS = runtime_contract["active_prompt_files"]
except (OSError, json.JSONDecodeError, KeyError):
    runtime_contract = {}
    ACTIVE_PROMPTS = {"runtime": "runtime-contract-invalid.md", "full": "full-contract-invalid.md"}

PROMPTS = {
    "runtime": pick("skill_system/codex-v5/" + ACTIVE_PROMPTS["runtime"]),
    "full": pick("skill_system/codex-v5/" + ACTIVE_PROMPTS["full"]),
}
if not SOURCE_ONLY:
    PROMPTS["package_runtime"] = PACKAGE_ROOT / "skill_system/codex-v5" / ACTIVE_PROMPTS["runtime"]
    PROMPTS["package_full"] = PACKAGE_ROOT / "skill_system/codex-v5" / ACTIVE_PROMPTS["full"]


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_role_root(name: str, root: Path) -> dict[str, object]:
    mesh = root / "role-mesh-style.md"
    mesh_text = read_text(mesh)
    missing_registry_rows = [
        role
        for role, (full_display, dialogue_display, _, _) in ROLE_REGISTRY.items()
        if f"| {role} | {full_display} | {dialogue_display} |" not in mesh_text
    ]
    owner_mismatches = []
    for role, (_, _, filename, owner) in ROLE_REGISTRY.items():
        text = read_text(root / filename)
        if f"| Owner | {owner} |" not in text:
            owner_mismatches.append(role)
    return {
        "mesh_sha256": sha256(mesh),
        "missing_registry_rows": missing_registry_rows,
        "owner_mismatches": owner_mismatches,
        "ok": bool(mesh_text) and not missing_registry_rows and not owner_mismatches,
    }


def audit_prompt(name: str, path: Path, runtime_version: str) -> dict[str, object]:
    text = read_text(path)
    required = (
        ("Prompt Revision 7.0.0", "runtime-manifest.json")
        if runtime_version.startswith("7.")
        else (
            "专家化角色激活", "最小角色激活", "刘亦菲",
            "dialogue title display", "编排专家彼得", "架构专家马丁",
            "role-mesh-style.md",
        )
    )
    missing_markers = [marker for marker in required if marker not in text]
    return {"path": str(path), "missing_markers": missing_markers, "ok": bool(text) and not missing_markers}


def audit_manifest() -> dict[str, object]:
    path = pick(RUNTIME_MANIFEST_RELATIVE)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"path": str(path), "ok": False, "errors": ["manifest_unreadable"]}
    errors: list[str] = []
    runtime_version = runtime_contract.get("runtime_version")
    for field in ("runtime_version", "compatibility_version", "display_version"):
        if data.get(field) != runtime_contract.get(field):
            errors.append("manifest_version_mismatch:" + field)
    role_mesh_relative = "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
    gate_paths = data.get("gate_policy_entrypoints")
    evidence = data.get("source_evidence_sha256")
    expected_paths = {role_mesh_relative}
    if isinstance(gate_paths, dict):
        for paths in gate_paths.values():
            if isinstance(paths, list):
                expected_paths.update(path for path in paths if isinstance(path, str))
    else:
        errors.append("gate_policy_entrypoints_invalid")
    if not isinstance(evidence, dict) or set(evidence) != expected_paths:
        errors.append("source_evidence_paths_invalid")
        evidence = {}
    hashes: dict[str, str | None] = {}
    for relative in sorted(expected_paths):
        source = pick(relative)
        actual = sha256(source)
        hashes[relative] = actual
        if actual is None:
            errors.append("source_evidence_missing:" + relative)
        elif evidence.get(relative) != actual:
            errors.append("source_evidence_hash_mismatch:" + relative)
    return {"path": str(path), "source_hashes": hashes, "errors": errors, "ok": not errors}


def main() -> None:
    if UNKNOWN_ARGS:
        print(json.dumps({"ok": False, "errors": [f"unknown-args:{','.join(UNKNOWN_ARGS)}"]}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    roots = {name: audit_role_root(name, root) for name, root in ROLE_ROOTS.items()}
    runtime_version = str(runtime_contract.get("runtime_version", ""))
    prompts = {name: audit_prompt(name, path, runtime_version) for name, path in PROMPTS.items()}
    manifest = audit_manifest()
    authority_hash = roots["portable"]["mesh_sha256"]
    mirror_drift = [
        name for name, payload in roots.items()
        if name != "portable" and payload["mesh_sha256"] != authority_hash
    ]
    errors = []
    if not roots["portable"]["ok"]:
        errors.append("role-root-invalid:portable")
    for name, payload in prompts.items():
        if name.startswith("package_"):
            continue
        if not payload["ok"]:
            errors.append(f"prompt-contract-missing:{name}")
    if not manifest["ok"]:
        errors.extend("manifest:" + item for item in manifest["errors"])

    result = {
        "ok": not errors,
        "scope": "source-only" if SOURCE_ONLY else "source-plus-current-package",
        "role_count": len(ROLE_REGISTRY),
        "dialogue_title_displays": {
            role: dialogue_display for role, (_, dialogue_display, _, _) in ROLE_REGISTRY.items()
        },
        "role_roots": roots,
        "prompts": prompts,
        "canonical_manifest": manifest,
        "mirror_drift": mirror_drift,
        "mirror_drift_report_only": bool(mirror_drift),
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
