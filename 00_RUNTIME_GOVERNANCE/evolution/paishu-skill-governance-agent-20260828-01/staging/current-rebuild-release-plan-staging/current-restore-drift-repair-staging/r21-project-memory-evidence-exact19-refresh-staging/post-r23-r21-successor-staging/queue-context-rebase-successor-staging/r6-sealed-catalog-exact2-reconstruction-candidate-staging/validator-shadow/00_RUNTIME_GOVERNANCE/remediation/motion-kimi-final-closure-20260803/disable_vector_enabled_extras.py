#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote, urlparse
from urllib.request import Request, urlopen


PROJECT = Path(__file__).resolve().parents[3]
KG_SCRIPT = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"
OUT_DIR = PROJECT / "00_RUNTIME_GOVERNANCE/remediation/motion-kimi-final-closure-20260803"
PLAN_PATH = OUT_DIR / "G10-A4-DISABLE-VECTOR-ENABLED-EXTRAS-PLAN.json"
AUTH_PATH = OUT_DIR / "G10-A4-DISABLE-VECTOR-ENABLED-EXTRAS-AUTHORIZATION.json"
RECEIPT_PATH = OUT_DIR / "G10-A4-DISABLE-VECTOR-ENABLED-EXTRAS-RECEIPT.json"


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8")


def sha256(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def plan_digest(plan: dict[str, Any]) -> str:
    value = copy.deepcopy(plan)
    value.pop("plan_sha256", None)
    return sha256(canonical_json(value))


def load_kg_module() -> Any:
    spec = importlib.util.spec_from_file_location("paishu_knowledge_governance", KG_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load knowledge governance module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def request_json(base: str, path: str, token: str | None, method: str = "GET", payload: Any = None) -> Any:
    body = None if payload is None else canonical_json(payload)
    headers = {"Accept": "application/json"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["X-PAISHU-KB-Token"] = token
    request = Request(base + path, data=body, method=method, headers=headers)
    with urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def document_for_external_id(documents: list[dict[str, Any]], external_id: str) -> dict[str, Any]:
    direct = [row for row in documents if row.get("external_id") == external_id]
    if len(direct) == 1:
        return direct[0]
    suffix = "/" + external_id.lstrip("/")
    suffix_matches = []
    for row in documents:
        source_uri = row.get("source_uri")
        if isinstance(source_uri, str) and unquote(urlparse(source_uri).path).endswith(suffix):
            suffix_matches.append(row)
    if len(suffix_matches) == 1:
        return suffix_matches[0]
    raise RuntimeError(f"cannot bind exactly one dashboard document for {external_id}")


def current_state() -> dict[str, Any]:
    kg = load_kg_module()
    roots, root_findings = kg.discover_roots(PROJECT)
    if root_findings:
        raise RuntimeError(f"knowledge root findings block vector state plan: {root_findings}")
    root = next((item for item in roots if item["id"] == "paishu-project-knowledge"), None)
    if root is None:
        raise RuntimeError("paishu-project-knowledge root is missing")
    projection = next((item for item in root["vector_projections"] if item["id"] == "paishu-global-v2"), None)
    if projection is None:
        raise RuntimeError("paishu-global-v2 projection is missing")
    source_hashes, manifest_findings, manifest_count = kg.audit_manifest(root, projection, PROJECT)
    if manifest_findings:
        raise RuntimeError(f"publish manifest findings block vector state plan: {manifest_findings}")
    base = kg.loopback_service_url(projection["service_url"])
    token = kg.dotenv_token(None)
    health = request_json(base, "/health", None)
    dashboard = request_json(base, "/v1/dashboard", token)
    manifest = request_json(
        base,
        f"/v1/documents/manifest?collection_slug={quote(projection['collection'])}",
        token,
    )
    database_hashes = manifest.get("content_hashes")
    if not isinstance(database_hashes, dict):
        raise RuntimeError("service manifest did not return content_hashes")
    documents = dashboard.get("documents")
    if not isinstance(documents, list):
        raise RuntimeError("dashboard did not return documents")
    extras = sorted(set(str(key) for key in database_hashes).difference(source_hashes))
    enabled: list[dict[str, Any]] = []
    disabled: list[str] = []
    for external_id in extras:
        row = document_for_external_id([item for item in documents if isinstance(item, dict)], external_id)
        item = {
            "id": str(row.get("id")),
            "external_id": external_id,
            "title": str(row.get("title", "")),
            "source_uri": str(row.get("source_uri", "")),
            "content_hash": str(row.get("content_hash", "")),
            "status": str(row.get("status", "")),
            "enabled": bool(row.get("enabled")),
        }
        if item["enabled"]:
            enabled.append(item)
        else:
            disabled.append(external_id)
    return {
        "base": base,
        "token": token,
        "root_id": root["id"],
        "projection_id": projection["id"],
        "collection": projection["collection"],
        "health": health,
        "source_hashes": source_hashes,
        "database_hashes": {str(key): str(value) for key, value in database_hashes.items()},
        "manifest_count": manifest_count,
        "enabled_extras": enabled,
        "disabled_extras": disabled,
        "dashboard_summary": {
            "total_documents": dashboard.get("total_documents"),
            "enabled_documents": dashboard.get("enabled_documents"),
            "disabled_documents": dashboard.get("disabled_documents"),
            "chunk_count": dashboard.get("chunk_count"),
        },
    }


def build_plan() -> dict[str, Any]:
    state = current_state()
    plan = {
        "schema_version": "paishu/vector-enabled-extra-disable-plan-v1",
        "plan_id": "g10-disable-enabled-vector-extras-20260803",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "action_class": "A4",
        "operation": "disable-enabled-database-only-vector-extras",
        "root_id": state["root_id"],
        "projection_id": state["projection_id"],
        "collection": state["collection"],
        "source_document_count": len(state["source_hashes"]),
        "database_document_count": len(state["database_hashes"]),
        "enabled_extra_count": len(state["enabled_extras"]),
        "disabled_extra_count": len(state["disabled_extras"]),
        "source_manifest_digest": sha256(canonical_json(state["source_hashes"])),
        "database_manifest_digest": sha256(canonical_json(state["database_hashes"])),
        "pre_dashboard_summary": state["dashboard_summary"],
        "documents": state["enabled_extras"],
        "required_result": {
            "missing_documents": 0,
            "changed_documents": 0,
            "enabled_extras": 0,
            "unknown_extras": 0,
        },
        "forbidden_operations": [
            "delete_document",
            "delete_revision",
            "delete_vector_chunk",
            "upsert_document",
            "create_collection",
            "delete_collection",
            "enable_database_only_extra",
        ],
    }
    plan["plan_sha256"] = plan_digest(plan)
    return plan


def write_plan(_: argparse.Namespace) -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    plan = build_plan()
    PLAN_PATH.write_text(json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "plan": str(PLAN_PATH.relative_to(PROJECT)), "plan_sha256": plan["plan_sha256"], "enabled_extra_count": plan["enabled_extra_count"]}, ensure_ascii=False, indent=2))
    return 0


def write_authorization(args: argparse.Namespace) -> int:
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    digest = plan_digest(plan)
    if digest != plan.get("plan_sha256"):
        raise RuntimeError("plan digest mismatch")
    auth = {
        "schema_version": "paishu/vector-enabled-extra-disable-authorization-v1",
        "authorization_id": "g10-a4-vector-extra-disable-20260803",
        "authorized_at": datetime.now(timezone.utc).isoformat(),
        "approved": True,
        "approval_source": args.approval_source,
        "authorized_operation": plan["operation"],
        "plan_id": plan["plan_id"],
        "plan_sha256": digest,
        "collection": plan["collection"],
        "document_ids": sorted(row["id"] for row in plan["documents"]),
        "document_count": len(plan["documents"]),
        "mutation_boundary": "PATCH /v1/documents/{document_id}/enabled with enabled=false only",
        "forbidden_operations": plan["forbidden_operations"],
    }
    AUTH_PATH.write_text(json.dumps(auth, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "authorization": str(AUTH_PATH.relative_to(PROJECT)), "plan_sha256": digest, "document_count": auth["document_count"]}, ensure_ascii=False, indent=2))
    return 0


def apply_plan(_: argparse.Namespace) -> int:
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    auth = json.loads(AUTH_PATH.read_text(encoding="utf-8"))
    digest = plan_digest(plan)
    if digest != plan.get("plan_sha256") or digest != auth.get("plan_sha256"):
        raise RuntimeError("plan authorization digest mismatch")
    if auth.get("approved") is not True:
        raise RuntimeError("authorization is not approved")
    if sorted(row["id"] for row in plan["documents"]) != sorted(auth.get("document_ids", [])):
        raise RuntimeError("authorization document IDs do not match plan")
    state = current_state()
    current_enabled = {row["id"]: row for row in state["enabled_extras"]}
    for planned in plan["documents"]:
        row = current_enabled.get(planned["id"])
        if row is None:
            raise RuntimeError(f"planned document is not currently enabled extra: {planned['id']}")
        checks = {
            "external_id": row["external_id"] == planned["external_id"],
            "source_uri": row["source_uri"] == planned["source_uri"],
            "content_hash": row["content_hash"] == planned["content_hash"],
            "status": row["status"] == planned["status"],
        }
        if not all(checks.values()):
            raise RuntimeError(f"current document binding mismatch: {planned['id']} {checks}")
    kg = load_kg_module()
    token = kg.dotenv_token(None)
    disabled_ids: list[str] = []
    for planned in plan["documents"]:
        request_json(
            state["base"],
            f"/v1/documents/{planned['id']}/enabled",
            token,
            method="PATCH",
            payload={"enabled": False},
        )
        disabled_ids.append(planned["id"])
    post = current_state()
    receipt = {
        "schema_version": "paishu/vector-enabled-extra-disable-receipt-v1",
        "applied_at": datetime.now(timezone.utc).isoformat(),
        "ok": len(post["enabled_extras"]) == 0,
        "plan": str(PLAN_PATH.relative_to(PROJECT)),
        "authorization": str(AUTH_PATH.relative_to(PROJECT)),
        "plan_sha256": digest,
        "mutation_performed": bool(disabled_ids),
        "disabled_document_ids": disabled_ids,
        "disabled_document_count": len(disabled_ids),
        "post_enabled_extra_count": len(post["enabled_extras"]),
        "post_disabled_extra_count": len(post["disabled_extras"]),
        "post_dashboard_summary": post["dashboard_summary"],
    }
    RECEIPT_PATH.write_text(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if receipt["ok"] else 1


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description="Disable enabled database-only vector extras under an exact A4 plan.")
    sub = value.add_subparsers(dest="command", required=True)
    sub.add_parser("plan").set_defaults(func=write_plan)
    authorize = sub.add_parser("authorize")
    authorize.add_argument("--approval-source", required=True)
    authorize.set_defaults(func=write_authorization)
    sub.add_parser("apply").set_defaults(func=apply_plan)
    return value


def main() -> int:
    args = parser().parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
