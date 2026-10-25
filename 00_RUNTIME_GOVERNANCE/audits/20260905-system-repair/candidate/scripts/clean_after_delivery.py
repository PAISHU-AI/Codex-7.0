#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
SAFE_FILE_NAMES = {".DS_Store"}
SAFE_DIR_NAMES = {"__pycache__", ".pytest_cache", ".mypy_cache"}
SAFE_SUFFIXES = {".pyc", ".pyo"}
PROTECTED_REPORT_ROOTS = {"00_RUNTIME_GOVERNANCE", "skill_system", "docs", "scripts", "memory_staging"}
OUTPUT_AND_CACHE_ROOTS = {"输出", "缓存"}
LEGACY_OUTPUT_AND_CACHE_ROOTS = {"output", "输出/PPT与演示/outputs", "缓存/临时渲染/tmp"}
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Report legacy post-delivery residue candidates without mutation; "
            "any cleanup continuation belongs to a fresh bounded Cleaner workflow."
        )
    )
    parser.add_argument(
        "--include-output-junk",
        action="store_true",
        help="Also scan 输出/缓存 and legacy output/outputs/tmp roots for safe junk names.",
    )
    parser.add_argument("--include-runtime-junk", action="store_true", help="Also scan portable-runtime for safe junk names.")
    parser.add_argument(
        "--validate-cleaner-report",
        type=Path,
        help="Validate an exact Cleaner report as release evidence; never mutates cleanup targets.",
    )
    parser.add_argument("--report-sha256", help="Required SHA-256 binding for --validate-cleaner-report.")
    parser.add_argument("--p0-receipt", type=Path, help="Exact successful P0 deletion receipt, when P0 items exist.")
    parser.add_argument("--p0-receipt-sha256", help="Required SHA-256 binding for --p0-receipt.")
    parser.add_argument(
        "--validate-package-excluded-ds-store",
        action="store_true",
        help="Classify the current residue read-only against the bound Current ZIP/package contract.",
    )
    parser.add_argument("--current-zip", type=Path, help="Exact Current ZIP for package-exclusion proof.")
    parser.add_argument("--package-contract", type=Path, help="Exact current_package_contract.py path.")
    parser.add_argument("--package-contract-sha256", help="Required SHA-256 binding for --package-contract.")
    return parser.parse_args()


class ReleaseReportError(ValueError):
    """Fail-closed Cleaner report or receipt validation error."""


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def canonical_json_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(payload)


def require(condition: bool, code: str) -> None:
    if not condition:
        raise ReleaseReportError(code)


def read_bound_json(path: Path, expected_sha256: str | None, *, label: str) -> tuple[dict[str, Any], str]:
    require(path.is_file(), f"{label}_MISSING")
    require(bool(expected_sha256), f"{label}_HASH_REQUIRED")
    raw = path.read_bytes()
    actual = sha256_bytes(raw)
    require(actual == expected_sha256, f"{label}_HASH_DRIFT")
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ReleaseReportError(f"{label}_INVALID_JSON") from exc
    require(isinstance(value, dict), f"{label}_INVALID_ROOT")
    return value, actual


def p4_parent_path(item: dict[str, Any], p3_paths: set[str]) -> str | None:
    path = item.get("path")
    reason = item.get("reason")
    if not isinstance(path, str) or not isinstance(reason, str):
        return None
    marker = "exact parent build/cache candidate "
    if marker not in reason:
        return None
    declared = reason.split(marker, 1)[1].split(";", 1)[0]
    if declared not in p3_paths:
        return None
    try:
        Path(path).relative_to(Path(declared))
    except ValueError:
        return None
    return declared


def validate_p0_receipt(
    report: dict[str, Any],
    report_path: Path,
    report_sha256: str,
    manifest_sha256: str,
    p0_items: list[dict[str, Any]],
    receipt_path: Path | None,
    receipt_sha256: str | None,
) -> None:
    require(receipt_path is not None, "P0_RECEIPT_REQUIRED")
    receipt, _ = read_bound_json(receipt_path, receipt_sha256, label="P0_RECEIPT")
    p0_plan = report.get("p0_plan")
    require(isinstance(p0_plan, dict), "P0_PLAN_MISSING")
    require(receipt.get("schema") == "paishu-cleaner/p0-apply-receipt-v1", "P0_RECEIPT_SCHEMA_UNKNOWN")
    require(receipt.get("status") == "SUCCEEDED", "P0_RECEIPT_NOT_SUCCEEDED")
    require(receipt.get("mutation_performed") is True, "P0_RECEIPT_NO_MUTATION_EVIDENCE")
    require(receipt.get("report_path") == str(report_path.resolve()), "P0_RECEIPT_REPORT_PATH_DRIFT")
    require(receipt.get("report_sha256") == report_sha256, "P0_RECEIPT_REPORT_DRIFT")
    require(receipt.get("candidate_manifest_sha256") == manifest_sha256, "P0_RECEIPT_MANIFEST_DRIFT")
    require(receipt.get("p0_plan_sha256") == p0_plan.get("plan_sha256"), "P0_RECEIPT_PLAN_DRIFT")
    require(receipt.get("run_id") == report.get("run_id"), "P0_RECEIPT_RUN_DRIFT")
    require(receipt.get("batch_id") == report.get("batch_id"), "P0_RECEIPT_BATCH_DRIFT")

    expected = {
        item["id"]: {
            "path": item["path"],
            "fingerprint_sha256": item.get("fingerprint", {}).get("sha256"),
        }
        for item in p0_items
    }
    rows = receipt.get("deleted")
    require(isinstance(rows, list), "P0_RECEIPT_DELETED_INVALID")
    actual: dict[str, dict[str, Any]] = {}
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get("id"), str), "P0_RECEIPT_DELETED_INVALID")
        require(row["id"] not in actual, "P0_RECEIPT_DUPLICATE_ID")
        actual[row["id"]] = {
            "path": row.get("path"),
            "fingerprint_sha256": row.get("fingerprint_sha256"),
        }
    require(actual == expected, "P0_RECEIPT_TARGET_DRIFT")
    for binding in expected.values():
        require(not Path(binding["path"]).exists(), "P0_RECEIPT_STALE_TARGET_PRESENT")


def validate_release_report(
    report_path: Path,
    report_sha256: str | None,
    receipt_path: Path | None = None,
    receipt_sha256: str | None = None,
) -> dict[str, Any]:
    report, actual_report_sha256 = read_bound_json(report_path, report_sha256, label="CLEANER_REPORT")
    require(report.get("schema") == "paishu-cleaner/scan-report-v2", "CLEANER_REPORT_SCHEMA_UNKNOWN")
    require(report.get("mode") == "SCAN", "CLEANER_REPORT_MODE_INVALID")
    require(report.get("status") == "complete", "CLEANER_REPORT_INCOMPLETE")
    require(report.get("scan_tier") == "S1_FAST", "CLEANER_REPORT_TIER_INVALID")
    require(report.get("mutation_authority") is False, "CLEANER_REPORT_AUTHORITY_INVALID")
    require(report.get("priority_is_authority") is False, "CLEANER_REPORT_PRIORITY_AUTHORITY_INVALID")
    require(report.get("cleanup_writes_performed") is False, "CLEANER_REPORT_ALREADY_MUTATED")
    require(report.get("writes_performed") is False, "CLEANER_REPORT_ALREADY_MUTATED")
    require(report.get("scan_errors") == [], "CLEANER_REPORT_SCAN_ERRORS")

    scope = report.get("scope_binding")
    items = report.get("items")
    require(isinstance(scope, dict), "CLEANER_REPORT_SCOPE_MISSING")
    require(isinstance(items, list), "CLEANER_REPORT_ITEMS_INVALID")
    require(scope.get("kind") == "exact_candidate_manifest", "CLEANER_REPORT_SCOPE_KIND_INVALID")
    require(scope.get("scope_expansion") is False, "CLEANER_REPORT_SCOPE_EXPANDED")
    require(scope.get("source_command") == "python3 scripts/clean_after_delivery.py --include-output-junk --include-runtime-junk", "CLEANER_REPORT_SOURCE_COMMAND_DRIFT")
    exact_paths = scope.get("exact_paths")
    require(isinstance(exact_paths, list) and all(isinstance(path, str) for path in exact_paths), "CLEANER_REPORT_PATHS_INVALID")
    item_paths = [item.get("path") for item in items if isinstance(item, dict)]
    require(len(item_paths) == len(items) and all(isinstance(path, str) for path in item_paths), "CLEANER_REPORT_ITEM_PATH_INVALID")
    require(len(set(item_paths)) == len(item_paths), "CLEANER_REPORT_DUPLICATE_PATH")
    require(exact_paths == sorted(item_paths), "CLEANER_REPORT_SCOPE_PATH_DRIFT")
    manifest_sha256 = canonical_json_sha256(exact_paths)
    require(scope.get("candidate_count") == len(items), "CLEANER_REPORT_COUNT_DRIFT")
    require(scope.get("candidate_manifest_sha256") == manifest_sha256, "CLEANER_REPORT_MANIFEST_DRIFT")

    allowed = {"P0", "P1", "P2", "P3", "P4"}
    priorities = [item.get("priority") for item in items]
    require(all(priority in allowed for priority in priorities), "CLEANER_REPORT_PRIORITY_UNKNOWN")
    p0_items = [item for item in items if item.get("priority") == "P0"]
    p1_p2 = [item for item in items if item.get("priority") in {"P1", "P2"}]
    p3_items = [item for item in items if item.get("priority") == "P3"]
    p4_items = [item for item in items if item.get("priority") == "P4"]

    if p0_items:
        validate_p0_receipt(
            report,
            report_path,
            actual_report_sha256,
            manifest_sha256,
            p0_items,
            receipt_path,
            receipt_sha256,
        )
    require(not p1_p2, "CLEANER_REPORT_P1_P2_BLOCK")
    p3_paths = {item["path"] for item in p3_items}
    undeduplicated_p4 = [item for item in p4_items if p4_parent_path(item, p3_paths) is None]
    require(not p3_items, "CLEANER_REPORT_P3_BLOCK")
    require(not undeduplicated_p4, "CLEANER_REPORT_P4_WITHOUT_PARENT_PROOF")

    return {
        "schema": "paishu-release/cleaner-report-gate-result-v1",
        "ok": True,
        "report_path": str(report_path.resolve()),
        "report_sha256": actual_report_sha256,
        "candidate_manifest_sha256": manifest_sha256,
        "candidate_count": len(items),
        "p0_receipt_verified": bool(p0_items),
        "p4_parent_overlap_deduplicated": len(p4_items),
        "actionable_count": 0,
        "cleanup_authority": False,
        "mutation_performed": False,
    }


def is_under(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def should_skip_dir(path: Path, include_output_junk: bool, include_runtime_junk: bool) -> bool:
    rel = path.relative_to(PROJECT)
    if not rel.parts:
        return False
    top = rel.parts[0]
    if top == ".git" or top in PROTECTED_REPORT_ROOTS:
        return True
    if top == "portable-runtime" and not include_runtime_junk:
        return True
    if top in OUTPUT_AND_CACHE_ROOTS | LEGACY_OUTPUT_AND_CACHE_ROOTS and not include_output_junk:
        return True
    return False


def collect_targets(include_output_junk: bool, include_runtime_junk: bool) -> list[Path]:
    targets: list[Path] = []
    def raise_walk_error(error):
        raise error
    for directory, directories, files in os.walk(PROJECT, followlinks=False, onerror=raise_walk_error):
        current = Path(directory)
        for name in directories + files:
            path = current / name
            rel = path.relative_to(PROJECT)
            if rel.parts[0] in OUTPUT_AND_CACHE_ROOTS | LEGACY_OUTPUT_AND_CACHE_ROOTS and not include_output_junk:
                continue
            if path.name in SAFE_FILE_NAMES or path.suffix in SAFE_SUFFIXES:
                targets.append(path)
            elif path.is_dir() and not should_skip_dir(path, include_output_junk, include_runtime_junk):
                if path.name in SAFE_DIR_NAMES:
                    targets.append(path)
        directories[:] = [
            name for name in directories
            if name != ".git"
            and (name != "portable-runtime" or include_runtime_junk)
            and not should_skip_dir(current / name, include_output_junk, include_runtime_junk)
        ]
    return sorted(set(targets), key=lambda p: (len(p.parts), str(p)), reverse=True)


def validate_package_excluded_residue(
    targets: list[Path],
    *,
    contract_path: Path | None,
    contract_sha256: str | None,
    zip_path: Path | None,
) -> dict[str, object]:
    require(contract_path is not None, "PACKAGE_CONTRACT_PATH_REQUIRED")
    require(bool(contract_sha256), "PACKAGE_CONTRACT_HASH_REQUIRED")
    require(zip_path is not None, "CURRENT_ZIP_PATH_REQUIRED")
    module_path = Path(__file__).resolve().with_name("package_excluded_ds_store_gate.py")
    import importlib.util

    spec = importlib.util.spec_from_file_location("package_excluded_ds_store_gate", module_path)
    require(spec is not None and spec.loader is not None, "PACKAGE_DS_STORE_GATE_LOAD_FAILURE")
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    try:
        return gate.evaluate(
            targets,
            contract_path=contract_path,
            contract_sha256=contract_sha256,
            zip_path=zip_path,
        )
    except gate.GateBlocked as exc:
        raise ReleaseReportError(str(exc)) from exc


def main() -> None:
    args = parse_args()
    if args.validate_cleaner_report is not None:
        try:
            result = validate_release_report(
                args.validate_cleaner_report,
                args.report_sha256,
                args.p0_receipt,
                args.p0_receipt_sha256,
            )
        except ReleaseReportError as exc:
            print(f"cleaner_report_gate=blocked error_code={exc}", file=sys.stderr)
            raise SystemExit(1) from exc
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return
    if args.report_sha256 or args.p0_receipt or args.p0_receipt_sha256:
        raise SystemExit("report/receipt bindings require --validate-cleaner-report")
    targets = collect_targets(args.include_output_junk, args.include_runtime_junk)

    package_bindings = (args.current_zip, args.package_contract, args.package_contract_sha256)
    if args.validate_package_excluded_ds_store:
        try:
            result = validate_package_excluded_residue(
                targets,
                contract_path=args.package_contract,
                contract_sha256=args.package_contract_sha256,
                zip_path=args.current_zip,
            )
        except ReleaseReportError as exc:
            print(f"package_excluded_ds_store_gate=blocked error_code={exc}", file=sys.stderr)
            raise SystemExit(1) from exc
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return
    if any(value is not None for value in package_bindings):
        raise SystemExit("package bindings require --validate-package-excluded-ds-store")

    if not targets:
        print("cleanup_targets=0")
        return

    for target in targets:
        print("cleanup_candidate=" + str(target.relative_to(PROJECT)))
    print("mutation_authority=false")
    print("cleanup_owner=paishu-cleaner-agent")
    print(f"cleanup_targets={len(targets)}")


if __name__ == "__main__":
    main()
