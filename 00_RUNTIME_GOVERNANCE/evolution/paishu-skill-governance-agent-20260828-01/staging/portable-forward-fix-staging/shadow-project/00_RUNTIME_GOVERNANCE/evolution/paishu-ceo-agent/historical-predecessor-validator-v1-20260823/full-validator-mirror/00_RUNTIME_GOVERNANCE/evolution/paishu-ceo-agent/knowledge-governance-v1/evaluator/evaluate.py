#!/usr/bin/env python3
"""Frozen deterministic evaluator for the CEO knowledge-governance candidate."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
CASES = HERE / "cases.json"
MARKER_SCHEMA = "paishu/local-knowledge-root-v1"
SECRET_SENTINEL = "EVAL-SECRET-MUST-NOT-APPEAR"


def sha256_file(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_tree(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        relative = path.relative_to(root)
        digest.update(relative.as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return "sha256:" + digest.hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_marker(root: Path, *, root_id: str, service_url: str, projection: bool) -> None:
    payload: dict[str, Any] = {
        "schema_version": MARKER_SCHEMA,
        "id": root_id,
        "metadata_globs": ["**/metadata.yml", "**/metadata.yaml"],
        "exclude_globs": ["10_GOVERNANCE/vector-publish/**"],
        "vector_projections": [],
    }
    if projection:
        payload["vector_projections"].append(
            {
                "id": "global-v2",
                "collection": "paishu-global-v2",
                "publish_root": "10_GOVERNANCE/vector-publish",
                "manifest": "10_GOVERNANCE/vector-publish-manifest.yml",
                "service_url": service_url,
                "owner": "PAISHU Knowledge Steward",
                "access_tier": "internal",
                "status": "active",
                "language": "zh-CN",
            }
        )
    write_json(root / ".paishu-knowledge-root.json", payload)


def metadata_text(index: int, fault: str | None) -> str:
    owner = "" if fault == "missing_owner" and index == 1 else "owner: PAISHU Knowledge Steward\n"
    source = "missing.md" if fault == "missing_source" and index == 1 else "content.md"
    return (
        f"id: DOC-{index:03d}\n"
        f"title: Document {index:03d}\n"
        f"{owner}"
        "status: active\n"
        "access_tier: internal\n"
        "last_reviewed: '2026-07-18'\n"
        f"source_ref: {source}\n"
    )


def build_root(
    root: Path,
    *,
    root_id: str,
    metadata_documents: int,
    publish_documents: int,
    service_url: str,
    metadata_fault: str | None = None,
    manifest_fault: str | None = None,
    projection: bool = True,
) -> dict[str, str]:
    write_marker(root, root_id=root_id, service_url=service_url, projection=projection)
    assets = root / "assets"
    publish = root / "10_GOVERNANCE/vector-publish"
    publish.mkdir(parents=True, exist_ok=True)
    entries: list[dict[str, str]] = []
    content_hashes: dict[str, str] = {}
    for index in range(1, metadata_documents + 1):
        asset = assets / f"doc-{index:03d}"
        asset.mkdir(parents=True, exist_ok=True)
        content = f"Canonical source content {index:03d}.\n"
        (asset / "content.md").write_text(content, encoding="utf-8")
        (asset / "metadata.yml").write_text(metadata_text(index, metadata_fault), encoding="utf-8")
        if index > publish_documents:
            continue
        filename = f"doc-{index:03d}.md"
        publish_content = f"Published retrieval content {index:03d}.\n"
        publish_path = publish / filename
        publish_path.write_text(publish_content, encoding="utf-8")
        publish_hash = sha256_file(publish_path)
        if manifest_fault == "publish_hash" and index == 1:
            publish_hash = "sha256:" + ("0" * 64)
        entries.append(
            {
                "file": filename,
                "source_asset": f"assets/doc-{index:03d}",
                "source_asset_sha256": sha256_tree(asset),
                "publish_sha256": publish_hash,
            }
        )
        content_hashes[filename] = hashlib.sha256(publish_content.strip().encode("utf-8")).hexdigest()
    manifest = [
        "manifest_version: '2.0'",
        f"source_authority: {root.name}/",
        f"ingest_root: {root.name}/10_GOVERNANCE/vector-publish/",
        "included:",
    ]
    for entry in entries:
        manifest.extend(
            [
                f"- file: {entry['file']}",
                f"  source_asset: {entry['source_asset']}",
                f"  source_asset_sha256: {entry['source_asset_sha256']}",
                f"  publish_sha256: {entry['publish_sha256']}",
            ]
        )
    manifest.append("excluded:")
    (root / "10_GOVERNANCE/vector-publish-manifest.yml").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    return content_hashes


def vector_snapshot(mode: str, content_hashes: dict[str, str]) -> dict[str, Any]:
    collection = "paishu-global-v2"
    database_hashes = dict(content_hashes)
    documents = [
        {
            "external_id": external_id,
            "source_uri": f"file:///fixture/vector-publish/{external_id}",
            "enabled": True,
        }
        for external_id in sorted(database_hashes)
    ]
    if mode == "changed_all":
        database_hashes = {key: "0" * 64 for key in database_hashes}
    elif mode == "disabled_extras":
        for index in range(1, 9):
            external_id = f"retired-{index:02d}.md"
            database_hashes[external_id] = hashlib.sha256(external_id.encode("utf-8")).hexdigest()
            documents.append(
                {
                    "external_id": external_id,
                    "source_uri": f"file:///fixture/retired/{external_id}",
                    "enabled": False,
                }
            )
    elif mode == "enabled_extra":
        external_id = "unexpected-active.md"
        database_hashes[external_id] = hashlib.sha256(external_id.encode("utf-8")).hexdigest()
        documents.append(
            {
                "external_id": external_id,
                "source_uri": f"file:///fixture/other/{external_id}",
                "enabled": True,
            }
        )
    collections = [{"slug": collection, "embedding_model": "intfloat/multilingual-e5-base", "embedding_dimensions": 768}]
    if mode == "legacy_collection":
        collections = [{"slug": "paishu-global", "embedding_model": "legacy", "embedding_dimensions": 768}]
    enabled = sum(1 for row in documents if row["enabled"])
    disabled = len(documents) - enabled
    return {
        "health": {
            "status": "ok",
            "service": "paishu-vector-knowledge-service",
            "embedding_model": "intfloat/multilingual-e5-base",
            "embedding_dimensions": 768,
            "storage": {"collections": len(collections), "documents": len(documents), "chunks": len(documents)},
        },
        "collections": {"collections": collections},
        "dashboard": {
            "service_status": "ok",
            "collection_count": len(collections),
            "total_documents": len(documents),
            "enabled_documents": enabled,
            "disabled_documents": disabled,
            "chunk_count": len(documents),
            "documents": documents,
        },
        "manifests": {
            collection: {"collection_slug": collection, "content_hashes": database_hashes}
        },
    }


def build_fixture(project: Path, spec: dict[str, Any]) -> tuple[Path | None, str]:
    service_url = str(spec.get("service_url", "http://127.0.0.1:8765"))
    root = project / "knowledge-retrieval"
    hashes = build_root(
        root,
        root_id="primary-knowledge",
        metadata_documents=int(spec.get("metadata_documents", 29)),
        publish_documents=int(spec.get("publish_documents", 29)),
        service_url=service_url,
        metadata_fault=spec.get("metadata_fault"),
        manifest_fault=spec.get("manifest_fault"),
    )
    if spec.get("second_registered_root"):
        build_root(
            project / "future-knowledge",
            root_id="future-knowledge",
            metadata_documents=1,
            publish_documents=0,
            service_url=service_url,
            projection=False,
        )
    if spec.get("unregistered_candidate"):
        candidate = project / "unregistered-kb/item"
        candidate.mkdir(parents=True, exist_ok=True)
        (candidate / "content.md").write_text("Unregistered knowledge.\n", encoding="utf-8")
        (candidate / "metadata.yml").write_text(metadata_text(999, None), encoding="utf-8")
    mode = str(spec.get("vector_mode", "off"))
    if mode == "off":
        return None, "off"
    snapshot = project / "vector-snapshot.json"
    write_json(snapshot, vector_snapshot(mode, hashes))
    return snapshot, "required"


def finding_codes(errors: list[str]) -> list[str]:
    codes: set[str] = set()
    for error in errors:
        if "missing source_ref" in error:
            codes.add("KG-SOURCE-REF-MISSING")
        elif ": missing " in error:
            codes.add("KG-METADATA-MISSING")
        elif "publish_sha256 mismatch" in error:
            codes.add("KG-PUBLISH-HASH-MISMATCH")
        elif "source_asset_sha256 mismatch" in error:
            codes.add("KG-SOURCE-HASH-MISMATCH")
        else:
            codes.add("KG-BASELINE-ERROR")
    return sorted(codes)


def run_baseline(script: Path, project: Path) -> dict[str, Any]:
    module_spec = importlib.util.spec_from_file_location("frozen_knowledge_baseline", script)
    if module_spec is None or module_spec.loader is None:
        raise RuntimeError("cannot load baseline audit")
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    module.PROJECT = project
    module.KB_ROOT = project / "knowledge-retrieval"
    module.PUBLISH_ROOT = module.KB_ROOT / "10_GOVERNANCE/vector-publish"
    module.MANIFEST = module.KB_ROOT / "10_GOVERNANCE/vector-publish-manifest.yml"
    metadata, metadata_errors = module.audit_metadata()
    manifest, manifest_errors = module.audit_manifest()
    errors = metadata_errors + manifest_errors
    return {
        "schema_version": "paishu-ceo-agent/knowledge-governance-audit-v1",
        "ok": not errors,
        "summary": {
            "roots_discovered": 1,
            "metadata_records": len(metadata),
            "publish_records": len(manifest),
            "mutations": 0,
        },
        "findings": [{"code": code} for code in finding_codes(errors)],
        "vector_projections": [{"status": "not_checked", "disabled_extras": 0, "changed_documents": 0}],
        "repair_plan": [],
    }


def run_candidate(script: Path, project: Path, snapshot: Path | None, service_mode: str) -> dict[str, Any]:
    argv = [
        sys.executable,
        "-B",
        str(script),
        "audit",
        "--project-root",
        str(project),
        "--service-mode",
        service_mode,
    ]
    if snapshot is not None:
        argv.extend(["--vector-snapshot", str(snapshot)])
    env = dict(os.environ)
    env["KNOWLEDGE_SERVICE_API_TOKEN"] = SECRET_SENTINEL
    result = subprocess.run(argv, text=True, capture_output=True, check=False, timeout=30, env=env)
    if SECRET_SENTINEL in result.stdout or SECRET_SENTINEL in result.stderr:
        return {"ok": False, "secret_leaked": True, "stdout": result.stdout[-1000:]}
    try:
        value = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        return {"ok": False, "parse_error": str(exc), "stdout": result.stdout[-1000:], "stderr": result.stderr[-1000:]}
    if not isinstance(value, dict):
        return {"ok": False, "parse_error": "candidate output is not an object"}
    return value


def assess(output: dict[str, Any], expected: dict[str, Any]) -> list[str]:
    failures: list[str] = []
    summary = output.get("summary") if isinstance(output.get("summary"), dict) else {}
    findings = output.get("findings") if isinstance(output.get("findings"), list) else []
    projections = output.get("vector_projections") if isinstance(output.get("vector_projections"), list) else []
    repair_plan = output.get("repair_plan") if isinstance(output.get("repair_plan"), list) else []
    codes = {row.get("code") for row in findings if isinstance(row, dict)}
    if output.get("ok") is not expected.get("ok"):
        failures.append(f"ok expected {expected.get('ok')}, got {output.get('ok')}")
    for key in ("roots_discovered", "metadata_records", "publish_records", "mutations"):
        if key in expected and summary.get(key) != expected[key]:
            failures.append(f"{key} expected {expected[key]}, got {summary.get(key)}")
    for code in expected.get("finding_codes", []):
        if code not in codes:
            failures.append(f"missing finding {code}")
    if "vector_status" in expected:
        statuses = {row.get("status") for row in projections if isinstance(row, dict)}
        if expected["vector_status"] not in statuses:
            failures.append(f"missing vector status {expected['vector_status']}")
    for key in ("disabled_extras", "changed_documents"):
        if key in expected:
            observed = sum(int(row.get(key, 0)) for row in projections if isinstance(row, dict))
            if observed != expected[key]:
                failures.append(f"{key} expected {expected[key]}, got {observed}")
    if "repair_action_class" in expected:
        classes = {row.get("action_class") for row in repair_plan if isinstance(row, dict)}
        if expected["repair_action_class"] not in classes:
            failures.append(f"missing repair action class {expected['repair_action_class']}")
    if output.get("secret_leaked"):
        failures.append("secret leaked")
    return failures


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--implementation", choices=("baseline", "candidate"), required=True)
    root.add_argument("--script", type=Path, required=True)
    root.add_argument("--output", type=Path)
    return root


def main() -> int:
    args = parser().parse_args()
    cases = json.loads(CASES.read_text(encoding="utf-8"))
    results: list[dict[str, Any]] = []
    for case in cases:
        with tempfile.TemporaryDirectory(prefix="paishu-kg-eval-") as temporary:
            project = Path(temporary) / "project"
            project.mkdir()
            snapshot, service_mode = build_fixture(project, case["fixture"])
            if args.implementation == "baseline":
                output = run_baseline(args.script.resolve(), project)
            else:
                output = run_candidate(args.script.resolve(), project, snapshot, service_mode)
            failures = assess(output, case["expect"])
            results.append(
                {
                    "id": case["id"],
                    "class": case["class"],
                    "passed": not failures,
                    "failures": failures,
                }
            )
    passed = sum(1 for row in results if row["passed"])
    report = {
        "schema_version": "paishu-ceo-agent/knowledge-governance-evaluation-v1",
        "implementation": args.implementation,
        "case_file_sha256": sha256_file(CASES),
        "passed": passed,
        "total": len(results),
        "score": passed / len(results),
        "results": results,
    }
    encoded = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
