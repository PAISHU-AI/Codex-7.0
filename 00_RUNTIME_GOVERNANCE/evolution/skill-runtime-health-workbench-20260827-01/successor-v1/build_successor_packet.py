#!/usr/bin/env python3
"""Build the non-applying successor packet in an isolated deterministic shadow."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
from pathlib import Path

import handler.successor_transaction as handler

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
SHADOW = ROOT / "shadow-freeze-2"
SHADOW_PROJECT = SHADOW / "project"
SHADOW_HOME = SHADOW / "home"
CANDIDATE = ROOT / "candidate/skill-runtime-health-workbench"
PREIMAGES = ROOT / "preimages-freeze-2"
POSTIMAGES = ROOT / "postimages-freeze-2"
ARTIFACTS = ROOT / "artifacts-freeze-2"
SOURCE_DATE_EPOCH = "1787875200"
GENERATOR_NAMES = (
    "generate_runtime_governance_manifests.py",
    "generate_skill_execution_tiers.py",
    "generate_skill_source_review.py",
)


class BuildError(RuntimeError):
    pass


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mode(path: Path) -> str:
    return f"0o{stat.S_IMODE(path.stat(follow_symlinks=False).st_mode):03o}"


def write_json(path: Path, value: object, file_mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    path.chmod(file_mode)


def reject_symlinks(root: Path) -> None:
    if root.is_symlink():
        raise BuildError(f"symlink root rejected: {root}")
    for path in root.rglob("*"):
        if path.is_symlink():
            raise BuildError(f"symlink rejected: {path}")


def snapshot_inventory(root: Path) -> tuple[int, str]:
    """Hash an isolated read-only runtime snapshot without applying publish-tree rules."""
    reject_symlinks(root)
    rows: list[dict[str, object]] = []
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        if not path.is_file():
            raise BuildError(f"special snapshot entry rejected: {path}")
        rows.append({
            "path": path.relative_to(root).as_posix(),
            "sha256": sha(path),
            "bytes": path.stat().st_size,
            "mode": mode(path),
        })
    return len(rows), "sha256:" + hashlib.sha256(handler.canonical(rows)).hexdigest()


def copy_tree(source: Path, target: Path) -> None:
    reject_symlinks(source)
    shutil.copytree(source, target, copy_function=shutil.copy2)


def copy_file(source: Path, target: Path) -> None:
    if source.is_symlink() or not source.is_file():
        raise BuildError(f"file source rejected: {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)


def patch_generator(name: str, text: str) -> str:
    if name == "generate_runtime_governance_manifests.py":
        text = text.replace("import hashlib\n", "import hashlib\nimport os\n", 1)
        text = text.replace("from datetime import datetime\n", "from datetime import datetime, timezone\n", 1)
        old = 'generated_at = datetime.now().isoformat(timespec="seconds")'
        new = 'generated_at = datetime.fromtimestamp(int(os.environ["SOURCE_DATE_EPOCH"]), timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds")'
    elif name == "generate_skill_source_review.py":
        text = text.replace("import argparse\n", "import argparse\nimport os\n", 1)
        text = text.replace("from datetime import datetime\n", "from datetime import datetime, timezone\n", 1)
        old = '"generated_at": datetime.now().isoformat(timespec="seconds"),'
        new = '"generated_at": datetime.fromtimestamp(int(os.environ["SOURCE_DATE_EPOCH"]), timezone.utc).replace(tzinfo=None).isoformat(timespec="seconds"),'
    else:
        return text
    if text.count(old) != 1:
        raise BuildError(f"controlled timestamp patch drift: {name}")
    return text.replace(old, new, 1)


def run_generator(argv: tuple[str, ...], env: dict[str, str]) -> dict[str, object]:
    completed = subprocess.run(argv, cwd=SHADOW_PROJECT, env=env, capture_output=True, timeout=240, check=False)
    output = completed.stdout + completed.stderr
    if completed.returncode:
        raise BuildError(f"generator failed: {argv[2]}")
    return {
        "argv": list(argv),
        "cwd_realpath": str(SHADOW_PROJECT.resolve(strict=True)),
        "returncode": completed.returncode,
        "output_sha256": hashlib.sha256(output).hexdigest(),
        "output_bytes": len(output),
    }


def file_binding(relative: str) -> dict[str, object]:
    current = PROJECT / relative
    preimage = PREIMAGES / relative
    postimage = POSTIMAGES / relative
    copy_file(current, preimage)
    copy_file(SHADOW_PROJECT / relative, postimage)
    pre_hash = sha(preimage)
    post_hash = sha(postimage)
    return {
        "kind": "file",
        "target": relative,
        "target_realpath": str(current.resolve(strict=True)),
        "target_parent_realpath": str(current.parent.resolve(strict=True)),
        "preimage": preimage.relative_to(ROOT).as_posix(),
        "postimage": postimage.relative_to(ROOT).as_posix(),
        "pre_sha256": pre_hash,
        "pre_bytes": preimage.stat().st_size,
        "pre_mode": mode(preimage),
        "pre_realpath": str(preimage.resolve(strict=True)),
        "post_sha256": post_hash,
        "post_bytes": postimage.stat().st_size,
        "post_mode": mode(postimage),
        "post_realpath": str(postimage.resolve(strict=True)),
        "target_pre_sha256": pre_hash,
        "target_pre_bytes": current.stat().st_size,
        "target_pre_mode": mode(current),
        "target_pre_realpath": str(current.resolve(strict=True)),
        "target_post_sha256": post_hash,
        "target_post_bytes": postimage.stat().st_size,
        "target_post_mode": mode(postimage),
        "target_post_realpath": str(current.resolve(strict=True)),
        "mutates": pre_hash != post_hash or mode(preimage) != mode(postimage),
        "mutation_authority": False,
    }


def main() -> int:
    if SHADOW.exists() or PREIMAGES.exists() or POSTIMAGES.exists() or ARTIFACTS.exists() or (ROOT / "successor-plan.json").exists():
        raise BuildError("successor packet output already exists; refusing overwrite")
    for directory in (SHADOW_PROJECT, SHADOW_HOME, PREIMAGES, POSTIMAGES, ARTIFACTS):
        directory.mkdir(parents=True, exist_ok=True)

    copy_tree(PROJECT / "portable-runtime", SHADOW_PROJECT / "portable-runtime")
    copy_tree(PROJECT / "skill_system/codex-v5", SHADOW_PROJECT / "skill_system/codex-v5")
    copy_file(PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json", SHADOW_PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json")
    for relative in handler.DERIVED_TARGETS:
        copy_file(PROJECT / relative, SHADOW_PROJECT / relative)
    shutil.rmtree(SHADOW_PROJECT / handler.TREE_TARGET)
    copy_tree(CANDIDATE, SHADOW_PROJECT / handler.TREE_TARGET)

    live_roots = (
        (Path("/Users/hinchamtsang/.codex/skills"), SHADOW_HOME / ".codex/skills"),
        (Path("/Users/hinchamtsang/.codex/memories"), SHADOW_HOME / ".codex/memories"),
        (Path("/Users/hinchamtsang/.codex/agents"), SHADOW_HOME / ".codex/agents"),
        (Path("/Users/hinchamtsang/.agents/skills"), SHADOW_HOME / ".agents/skills"),
    )
    live_snapshot: list[dict[str, object]] = []
    for source, target in live_roots:
        copy_tree(source, target)
        file_count, tree_sha256 = snapshot_inventory(target)
        live_snapshot.append({"source_realpath": str(source.resolve()), "shadow_realpath": str(target.resolve()), "file_count": file_count, "tree_sha256": tree_sha256})

    generator_receipts: list[dict[str, object]] = []
    staged_generators: list[dict[str, str]] = []
    for name in GENERATOR_NAMES:
        source = PROJECT / "scripts" / name
        staged = SHADOW_PROJECT / "scripts" / name
        staged.parent.mkdir(parents=True, exist_ok=True)
        staged.write_text(patch_generator(name, source.read_text(encoding="utf-8")), encoding="utf-8")
        staged.chmod(0o644)
        staged_generators.append({"name": name, "source_sha256": sha(source), "staged_sha256": sha(staged), "staged_realpath": str(staged.resolve())})

    env = {**os.environ, "HOME": str(SHADOW_HOME.resolve()), "SOURCE_DATE_EPOCH": SOURCE_DATE_EPOCH, "PYTHONDONTWRITEBYTECODE": "1"}
    argvs = tuple(("python3", "-B", f"scripts/{name}") for name in GENERATOR_NAMES)
    for argv in argvs:
        generator_receipts.append(run_generator(argv, env))
    first_hashes = {relative: sha(SHADOW_PROJECT / relative) for relative in handler.DERIVED_TARGETS[1:]}
    for argv in argvs:
        run_generator(argv, env)
    second_hashes = {relative: sha(SHADOW_PROJECT / relative) for relative in handler.DERIVED_TARGETS[1:]}
    if first_hashes != second_hashes:
        raise BuildError("generator outputs are not deterministic")

    installed = json.loads((SHADOW_PROJECT / "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json").read_text(encoding="utf-8"))
    sources = json.loads((SHADOW_PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json").read_text(encoding="utf-8"))
    tiers = json.loads((SHADOW_PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json").read_text(encoding="utf-8"))
    review = json.loads((SHADOW_PROJECT / "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json").read_text(encoding="utf-8"))
    runtime = json.loads((SHADOW_PROJECT / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json").read_text(encoding="utf-8"))
    candidate_rows = [row for row in installed if row.get("name") == "skill-runtime-health-workbench"]
    source_rows = [row for row in sources["portable_canonical_skills"] if row.get("name") == "skill-runtime-health-workbench"]
    review_rows = [row for row in review["records"] if row.get("name") == "skill-runtime-health-workbench"]
    if len(installed) != 337 or len(candidate_rows) != 1 or len(source_rows) != 1 or source_rows[0].get("active_route") != "PAISHU Source Route":
        raise BuildError("337 installed/source invariant failed")
    if runtime.get("counts", {}).get("portable_codex_skills") != 337 or runtime.get("active_route") != "PAISHU Source Route" or runtime.get("active_route_count") != 1:
        raise BuildError("runtime governance count/route invariant failed")
    if len(review_rows) != 1 or review.get("record_count") != 337:
        raise BuildError("source review count invariant failed")
    explicit = tiers.get("tiers", {}).get("explicit-only", [])
    if "skill-runtime-health-workbench" not in explicit:
        raise BuildError("execution tier is not explicit-only")
    index_text = (SHADOW_PROJECT / handler.DERIVED_TARGETS[0]).read_text(encoding="utf-8")
    if index_text.count("`skill-runtime-health-workbench`") != 1:
        raise BuildError("installed index entry count failed")

    current_tree = PROJECT / handler.TREE_TARGET
    pre_tree = PREIMAGES / handler.TREE_TARGET
    post_tree = POSTIMAGES / handler.TREE_TARGET
    copy_tree(current_tree, pre_tree)
    copy_tree(CANDIDATE, post_tree)
    pre_inventory = handler.tree_inventory(pre_tree)
    post_inventory = handler.tree_inventory(post_tree)
    tree_binding = {
        "kind": "tree",
        "target": handler.TREE_TARGET,
        "target_realpath": str(current_tree.resolve(strict=True)),
        "target_parent_realpath": str(current_tree.parent.resolve(strict=True)),
        "preimage": pre_tree.relative_to(ROOT).as_posix(),
        "postimage": post_tree.relative_to(ROOT).as_posix(),
        "pre_tree_sha256": handler.tree_hash(pre_tree),
        "pre_inventory": pre_inventory,
        "post_tree_sha256": handler.tree_hash(post_tree),
        "post_inventory": post_inventory,
        "mutates": handler.tree_hash(pre_tree) != handler.tree_hash(post_tree),
        "mutation_authority": False,
    }
    targets = [tree_binding, *(file_binding(relative) for relative in handler.DERIVED_TARGETS)]

    historical: list[dict[str, str]] = []
    history_root = PROJECT / "00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01"
    successor_root = history_root / "successor-v1"
    for path in sorted(history_root.rglob("*")):
        if not path.is_file() or path.is_relative_to(successor_root):
            continue
        lower = path.name.lower()
        if "s2b" in lower or "plan" in lower or "receipt" in lower or "target-bindings" in lower or "authorization" in lower:
            historical.append({"path": path.relative_to(PROJECT).as_posix(), "sha256": sha(path), "mode": mode(path)})
    historical_snapshot = {"schema": "paishu-skill-runtime-health-historical-snapshot/v1", "file_count": len(historical), "files": historical, "mutation_authority": False}
    write_json(ARTIFACTS / "historical-s2b-hash-snapshot.json", historical_snapshot)

    generation_receipt = {
        "schema": "paishu-skill-runtime-health-shadow-generation-receipt/v1",
        "source_date_epoch": SOURCE_DATE_EPOCH,
        "shadow_project_realpath": str(SHADOW_PROJECT.resolve()),
        "shadow_home_realpath": str(SHADOW_HOME.resolve()),
        "network_allowed": False,
        "generator_sources_read_before_execution": True,
        "write_capable_generator_help_or_version_used": False,
        "generators": staged_generators,
        "executions": generator_receipts,
        "deterministic_second_pass": True,
        "generated_output_hashes": second_hashes,
        "live_snapshot": live_snapshot,
        "portable_skill_count": len(installed),
        "installed_index_entry_count": 1,
        "source_route": "PAISHU Source Route",
        "source_review_record_count": review["record_count"],
        "candidate_source_review": review_rows[0],
        "candidate_execution_tier": "explicit-only",
        "mutation_authority": False,
        "apply_performed": False,
    }
    write_json(ARTIFACTS / "shadow-generation-receipt.json", generation_receipt)

    plan = {
        "schema": handler.PLAN_SCHEMA,
        "plan_id": "skill-runtime-health-successor-repair-20260828-v1",
        "status": "waiting_approval",
        "supersedes_unapproved_slices": ["S2B-2", "S2B-3", "S2B-4"],
        "supersedes_reason": "the unapproved per-slice path is terminated by one frozen repair-plus-derived-assets transaction",
        "logical_target_count": len(targets),
        "targets": targets,
        "target_set_sha256": handler.sha_bytes(handler.canonical(targets)),
        "handler": {"path": "handler/successor_transaction.py", "sha256": sha(ROOT / "handler/successor_transaction.py"), "mode": mode(ROOT / "handler/successor_transaction.py")},
        "authorization_schema": {"path": "handler/authorization.schema.json", "sha256": sha(ROOT / "handler/authorization.schema.json")},
        "generation_receipt": {"path": "artifacts-freeze-2/shadow-generation-receipt.json", "sha256": sha(ARTIFACTS / "shadow-generation-receipt.json")},
        "historical_snapshot": {"path": "artifacts-freeze-2/historical-s2b-hash-snapshot.json", "sha256": sha(ARTIFACTS / "historical-s2b-hash-snapshot.json")},
        "postgates": [list(argv) for argv in handler.POSTGATES],
        "exclusions": list(handler.EXCLUSIONS),
        "mutation_authority": False,
        "apply_performed": False,
        "approved": False,
    }
    plan["plan_sha256"] = handler.sha_bytes(handler.canonical(plan))
    write_json(ROOT / "successor-plan.json", plan)
    flag = handler.confirmation_token(plan["plan_sha256"])
    template = {
        "schema": handler.AUTH_SCHEMA,
        "approved": False,
        "apply": False,
        "plan_id": plan["plan_id"],
        "plan_file_sha256": sha(ROOT / "successor-plan.json"),
        "plan_sha256": plan["plan_sha256"],
        "handler_sha256": sha(ROOT / "handler/successor_transaction.py"),
        "target_set_sha256": plan["target_set_sha256"],
        "targets": list(handler.TARGETS),
        "exclusions": list(handler.EXCLUSIONS),
        "project_root_realpath": str(PROJECT.resolve()),
        "authorization_flag": flag,
        "mutation_authority": False,
        "template_only": True,
    }
    write_json(ROOT / "AUTHORIZATION.template.json", template, 0o600)
    waiting = {
        "schema": "paishu-skill-runtime-health-successor-waiting-approval/v1",
        "status": "waiting_approval",
        "approved": False,
        "apply_performed": False,
        "mutation_authority": False,
        "plan_sha256": plan["plan_sha256"],
        "plan_file_sha256": sha(ROOT / "successor-plan.json"),
        "target_set_sha256": plan["target_set_sha256"],
        "handler_sha256": sha(ROOT / "handler/successor_transaction.py"),
        "authorization_template_sha256": sha(ROOT / "AUTHORIZATION.template.json"),
        "authorization_mode": "0600",
        "approval_string": f"批准按 successor plan sha256:{plan['plan_sha256']}、target set sha256:{plan['target_set_sha256']}、handler sha256:{sha(ROOT / 'handler/successor_transaction.py')}，仅执行 skill-runtime-health-workbench successor 19-target Portable repair transaction；authorization 必须 mode 0600 且逐字段绑定 exact targets/exclusions/project realpath/confirmation flag。不得执行 Live、Current、cleanup、provider、permission change、background/daemon，也不得修改历史 S2B receipts。",
    }
    write_json(ROOT / "WAITING-APPROVAL.json", waiting)
    print(json.dumps({"plan_sha256": plan["plan_sha256"], "target_set_sha256": plan["target_set_sha256"], "logical_target_count": len(targets), "mutating_target_count": sum(row["mutates"] for row in targets), "portable_skill_count": len(installed)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
