#!/usr/bin/env python3
"""Read-only PAISHU runtime health dashboard.

The dashboard summarizes current local evidence without running validators,
creating queues, syncing Live, rebuilding Current, deleting files, or changing
permissions. Release gates remain separate A-level evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from current_package_contract import CURRENT_DELIVERY_DIR, PACKAGE_NAME


PROJECT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Print a read-only PAISHU runtime health dashboard.")
    parser.add_argument("--root", type=Path, default=PROJECT, help="Project root. Defaults to this script's project.")
    parser.add_argument("--home", type=Path, default=Path.home(), help="Home directory used to inspect Live mirrors.")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    return parser.parse_args()


def read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    try:
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
    except OSError:
        return None
    return digest.hexdigest()


def file_set(root: Path) -> set[str]:
    if not root.exists():
        return set()
    result: set[str] = set()
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.relative_to(root).parts)
        if ".git" in parts or "__pycache__" in parts:
            continue
        result.add(path.relative_to(root).as_posix())
    return result


def skill_names(root: Path) -> set[str]:
    if not root.exists():
        return set()
    names: set[str] = set()
    for skill in root.iterdir():
        if skill.is_dir() and (skill / "SKILL.md").is_file():
            names.add(skill.name)
    return names


def agent_names(root: Path) -> set[str]:
    if not root.exists():
        return set()
    names = {path.stem for path in root.glob("*.toml")}
    names.update(path.name for path in root.iterdir() if path.is_dir())
    return names


def parity(name: str, portable_items: set[str], live_items: set[str]) -> dict[str, Any]:
    portable_only = sorted(portable_items - live_items)
    live_only = sorted(live_items - portable_items)
    status = "PASS" if not portable_only and not live_only else "FAIL"
    return {
        "name": name,
        "status": status,
        "portable_count": len(portable_items),
        "live_count": len(live_items),
        "portable_only_count": len(portable_only),
        "live_only_count": len(live_only),
        "portable_only_sample": portable_only[:10],
        "live_only_sample": live_only[:10],
    }


def latest_queue(root: Path) -> dict[str, Any]:
    queue_root = root / "00_RUNTIME_GOVERNANCE" / "queues"
    if not queue_root.is_dir():
        return {"status": "UNKNOWN", "path": None, "state": None, "queue_id": None}
    candidates = [path for path in queue_root.glob("queue-*.json") if path.is_file()]
    if not candidates:
        return {"status": "UNKNOWN", "path": None, "state": None, "queue_id": None}
    latest = max(candidates, key=lambda path: path.stat().st_mtime)
    payload = read_json(latest)
    state = payload.get("state") or payload.get("status") or "UNKNOWN"
    queue_id = payload.get("queue_id") or payload.get("id") or latest.stem
    return {
        "status": "OBSERVED",
        "path": latest.relative_to(root).as_posix(),
        "state": state,
        "queue_id": queue_id,
    }


def current_package(root: Path) -> dict[str, Any]:
    root_package_dir = root / PACKAGE_NAME
    root_package_zip = root / f"{PACKAGE_NAME}.zip"
    root_checksum_file = root / f"{PACKAGE_NAME}.SHA256.txt"
    delivery = root / CURRENT_DELIVERY_DIR
    delivery_package_dir = delivery / PACKAGE_NAME
    delivery_package_zip = delivery / f"{PACKAGE_NAME}.zip"
    delivery_checksum_file = delivery / f"{PACKAGE_NAME}.SHA256.txt"

    if delivery_package_zip.is_file() or delivery_checksum_file.is_file() or delivery_package_dir.is_dir():
        package_dir = delivery_package_dir
        package_zip = delivery_package_zip
        checksum_file = delivery_checksum_file
        location = delivery
    else:
        package_dir = root_package_dir
        package_zip = root_package_zip
        checksum_file = root_checksum_file
        location = root

    actual = sha256_file(package_zip)
    expected = None
    if checksum_file.is_file():
        text = checksum_file.read_text(encoding="utf-8", errors="replace").strip()
        expected = text.split()[0] if text else None
    checksum_status = "PASS" if actual and expected and actual == expected else "FAIL"
    if not package_zip.is_file() or not checksum_file.is_file():
        checksum_status = "UNKNOWN"
    return {
        "location": str(location),
        "directory_exists": package_dir.is_dir(),
        "zip_exists": package_zip.is_file(),
        "checksum_file_exists": checksum_file.is_file(),
        "checksum_status": checksum_status,
        "expected_sha256": expected,
        "actual_sha256": actual,
        "freshness_status": "NOT_RUN_BY_HEALTH",
        "release_gate_status": "NOT_RUN_BY_HEALTH",
    }


def build_report(root: Path, home: Path) -> dict[str, Any]:
    root = root.resolve()
    home = home.resolve()
    version = read_json(root / "00_RUNTIME_GOVERNANCE" / "state" / "runtime-version.json")
    portable_skills = root / "portable-runtime" / ".codex" / "skills"
    portable_memories = root / "portable-runtime" / ".codex" / "memories"
    portable_agents = root / "portable-runtime" / ".codex" / "agents"
    portable_agent_skills = root / "portable-runtime" / ".agents" / "skills"
    live_skills = home / ".codex" / "skills"
    live_memories = home / ".codex" / "memories"
    live_agents = home / ".codex" / "agents"
    live_agent_skills = home / ".agents" / "skills"
    parities = [
        parity("codex_skills", skill_names(portable_skills), skill_names(live_skills)),
        parity("codex_memories", file_set(portable_memories), file_set(live_memories)),
        parity("custom_agents", agent_names(portable_agents), agent_names(live_agents)),
        parity("agent_skills", skill_names(portable_agent_skills), skill_names(live_agent_skills)),
    ]
    package = current_package(root)
    queue = latest_queue(root)
    blocking = [
        item["name"]
        for item in parities
        if item["status"] != "PASS"
    ]
    if package["checksum_status"] not in {"PASS", "UNKNOWN"}:
        blocking.append("current_checksum")
    overall = "PASS" if not blocking and package["checksum_status"] == "PASS" else "REVIEW"
    return {
        "schema": "paishu-runtime-health/v1",
        "mutation_authority": False,
        "direct_dispatch": False,
        "root": str(root),
        "home": str(home),
        "runtime_version": version.get("runtime_version", "unknown"),
        "runtime_authority_domain": version.get("runtime_authority_domain", "unknown"),
        "portable_authority": version.get("portable_runtime_authority", "portable-runtime"),
        "active_prompt_files": version.get("active_prompt_files", {}),
        "parity": parities,
        "current_package": package,
        "queue": queue,
        "overall_status": overall,
        "blocking_or_review_items": blocking,
        "not_run_by_design": [
            "scripts/audit_portable_runtime.py",
            "scripts/validate_paishu_ceo_agent.py",
            "scripts/validate_paishu_cleaner_agent.py",
            f"scripts/audit_asset_pack_freshness.py --package '{CURRENT_DELIVERY_DIR.as_posix()}'",
            "scripts/verify_restored_runtime.sh",
            "scripts/final_release_check.sh --package PAISHU-Codex-Current",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# PAISHU Runtime Health",
        "",
        f"Runtime: V{report['runtime_version']}",
        f"Authority: {report['runtime_authority_domain']} / {report['portable_authority']}",
        f"Overall: {report['overall_status']}",
        "",
        "## Parity",
        "| Surface | Status | Portable | Live | Portable-only | Live-only |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for item in report["parity"]:
        lines.append(
            f"| {item['name']} | {item['status']} | {item['portable_count']} | {item['live_count']} | {item['portable_only_count']} | {item['live_only_count']} |"
        )
    package = report["current_package"]
    lines.extend(
        [
            "",
            "## Current Package",
            f"- location: {package['location']}",
            f"- directory_exists: {str(package['directory_exists']).lower()}",
            f"- zip_exists: {str(package['zip_exists']).lower()}",
            f"- checksum_status: {package['checksum_status']}",
            f"- freshness_status: {package['freshness_status']}",
            f"- release_gate_status: {package['release_gate_status']}",
            "",
            "## Queue",
            f"- status: {report['queue']['status']}",
            f"- state: {report['queue']['state']}",
            f"- path: {report['queue']['path']}",
            "",
            "## Not Run By Design",
        ]
    )
    lines.extend(f"- {item}" for item in report["not_run_by_design"])
    if report["blocking_or_review_items"]:
        lines.extend(["", "## Review Items"])
        lines.extend(f"- {item}" for item in report["blocking_or_review_items"])
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    report = build_report(args.root, args.home)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
