#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_POLICY = PROJECT / "docs/release/commercial-pack-marker-policy.json"
TEXT_SUFFIXES = {
    ".css",
    ".html",
    ".js",
    ".json",
    ".jsonl",
    ".md",
    ".mjs",
    ".ps1",
    ".py",
    ".sh",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit a project or package for blocking commercial-share content markers."
    )
    parser.add_argument("--root", default=str(PROJECT), help="Project or package root to scan.")
    parser.add_argument("--policy", default=str(DEFAULT_POLICY), help="JSON policy file.")
    parser.add_argument(
        "--fail-on",
        choices=["error", "warning"],
        default="error",
        help="Exit non-zero on this severity or higher.",
    )
    return parser.parse_args()


def load_policy(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(f"policy_load_failed={path}: {exc}") from exc


def is_allowed(rel: Path, allow_paths: set[str]) -> bool:
    parts = rel.parts
    return any(
        allowed == str(rel)
        or (allowed in parts)
        or str(rel).startswith(allowed.rstrip("/") + "/")
        for allowed in allow_paths
    )


def collect_files(root: Path, scan_roots: list[str], allow_paths: set[str]) -> list[Path]:
    files: list[Path] = []
    for item in scan_roots:
        target = root / item
        if not target.exists():
            continue
        if target.is_file():
            files.append(target)
            continue
        for path in target.rglob("*"):
            rel = path.relative_to(root)
            if is_allowed(rel, allow_paths):
                continue
            if path.is_file() and path.suffix.lower() in TEXT_SUFFIXES:
                files.append(path)
    return sorted(set(files))


def compile_rules(raw_rules: list[dict], severity: str) -> tuple[list[dict], list[dict]]:
    compiled: list[dict] = []
    errors: list[dict] = []
    for rule in raw_rules:
        try:
            compiled.append(
                {
                    "id": str(rule["id"]),
                    "severity": severity,
                    "regex": re.compile(str(rule["pattern"]), re.IGNORECASE | re.MULTILINE),
                }
            )
        except Exception as exc:  # noqa: BLE001
            errors.append({"severity": "error", "rule": rule.get("id", "<unknown>"), "error": str(exc)})
    return compiled, errors


def scan_file(root: Path, path: Path, rules: list[dict]) -> list[dict]:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception as exc:  # noqa: BLE001
        return [{"severity": "warning", "file": str(path.relative_to(root)), "rule": "read-failed", "error": str(exc)}]

    findings: list[dict] = []
    rel = str(path.relative_to(root))
    for rule in rules:
        if rule["regex"].search(text):
            findings.append({"severity": rule["severity"], "file": rel, "rule": rule["id"]})
    return findings


def load_severity_allowlist(
    policy: dict,
    key: str,
    rule_ids: set[str],
    severity: str,
) -> tuple[set[tuple[str, str]], list[dict]]:
    allowed: set[tuple[str, str]] = set()
    errors: list[dict] = []
    for index, item in enumerate(policy.get(key, []), start=1):
        file = str(item.get("file", ""))
        rule = str(item.get("rule", ""))
        reason = str(item.get("reason", "")).strip()
        owner = str(item.get("owner", "")).strip()
        expires = str(item.get("expires", "")).strip()
        identity = {"severity": "error", "rule": f"invalid-{severity}-allow", "entry": index}

        if not file or Path(file).is_absolute() or ".." in Path(file).parts:
            errors.append({**identity, "error": "file must be a project-relative path"})
            continue
        if not rule or rule not in rule_ids:
            errors.append({**identity, "error": f"rule must match a {severity} pattern"})
            continue
        if not reason or not owner or not expires:
            errors.append({**identity, "error": "reason, owner, and expires are required"})
            continue
        try:
            expiry = date.fromisoformat(expires)
        except ValueError:
            errors.append({**identity, "error": "expires must use YYYY-MM-DD"})
            continue
        if expiry < date.today():
            errors.append({**identity, "error": "allowlist entry has expired"})
            continue
        if (file, rule) in allowed:
            errors.append({**identity, "error": "duplicate file and rule"})
            continue
        allowed.add((file, rule))
    return allowed, errors


def main() -> int:
    args = parse_args()
    root = Path(args.root).resolve()
    policy = load_policy(Path(args.policy))
    allow_paths = set(policy.get("allow_paths", []))
    scan_roots = list(policy.get("scan_roots", []))

    error_rules, rule_errors = compile_rules(policy.get("error_patterns", []), "error")
    warning_rules, warning_rule_errors = compile_rules(policy.get("warning_patterns", []), "warning")
    error_allow, error_allowlist_errors = load_severity_allowlist(
        policy, "error_allow", {rule["id"] for rule in error_rules}, "error"
    )
    warning_allow, warning_allowlist_errors = load_severity_allowlist(
        policy, "warning_allow", {rule["id"] for rule in warning_rules}, "warning"
    )
    files = collect_files(root, scan_roots, allow_paths)

    findings: list[dict] = []
    findings.extend(rule_errors)
    findings.extend(warning_rule_errors)
    findings.extend(error_allowlist_errors)
    findings.extend(warning_allowlist_errors)
    for file in files:
        for finding in scan_file(root, file, error_rules + warning_rules):
            identity = (str(finding.get("file", "")), str(finding.get("rule", "")))
            if finding.get("severity") == "error" and identity in error_allow:
                continue
            if finding.get("severity") == "warning" and identity in warning_allow:
                continue
            findings.append(finding)

    error_count = sum(1 for finding in findings if finding.get("severity") == "error")
    warning_count = sum(1 for finding in findings if finding.get("severity") == "warning")
    result = {
        "ok": error_count == 0 and (args.fail_on != "warning" or warning_count == 0),
        "root": str(root),
        "policy": str(Path(args.policy).resolve()),
        "scanned_files": len(files),
        "error_count": error_count,
        "warning_count": warning_count,
        "findings": findings,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
