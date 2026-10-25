#!/usr/bin/env python3
"""Build an isolated, review-only Markdown-first knowledge candidate."""
from __future__ import annotations

import argparse
import ctypes
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import stat
import errno
import sys
import tempfile
import unicodedata
from pathlib import Path, PurePosixPath
from typing import Any

# Support both ``python -m`` imports in tests and the documented direct-script
# CLI form without relying on the caller's PYTHONPATH.
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_knowledge_refresh_ledger as ledger
from scripts import validate_markdown_first_knowledge_assets as validator


SPEC_SCHEMA = "paishu/knowledge-refresh-candidate-spec-v1"
RECEIPT_SCHEMA = "paishu/knowledge-refresh-candidate-receipt-v1"
SHA_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
EXTERNAL_URI_RE = re.compile(r"^(?:https?|urn|doi|mailto):", re.IGNORECASE)


class CandidateError(Exception):
    """A normal input, integrity, validation, or write error."""


class PrehashDrift(CandidateError):
    """A legacy asset changed after its approved W0 digest."""


def cjson(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def nfc(value: str) -> str:
    return unicodedata.normalize("NFC", value)


def sort_paths(paths: list[Path], base: Path) -> list[Path]:
    return sorted(paths, key=lambda path: nfc(path.relative_to(base).as_posix()).encode("utf-8"))


def has_symlink_component(path: Path) -> bool:
    """Reject lexical symlink components, including a non-existent leaf's parents."""
    candidate = path.absolute()
    return any(part.is_symlink() for part in (candidate, *candidate.parents))


def reject_lexical_traversal(path: Path, label: str) -> None:
    if any(part in {".", ".."} for part in path.parts):
        raise CandidateError(f"{label} must not contain dot segments")


def cli_path(value: str) -> Path:
    raw_parts = value.replace("\\", "/").split("/")
    if any(part in {".", ".."} for part in raw_parts):
        raise argparse.ArgumentTypeError("path must not contain dot segments")
    return Path(value)


def is_within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def safe_relative(value: object, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise CandidateError(f"{field} must be a non-empty relative path")
    pure = PurePosixPath(value)
    if pure.is_absolute() or ".." in pure.parts or "." in pure.parts or any(not part for part in pure.parts):
        raise CandidateError(f"invalid {field}: {value}")
    normalized = nfc(pure.as_posix())
    if normalized != value:
        raise CandidateError(f"{field} must be NFC normalized")
    return normalized


def safe_basename(value: object) -> str:
    if not isinstance(value, str) or not value or value != nfc(value):
        raise CandidateError("filename must be a non-empty NFC basename")
    if value in {".", ".."} or Path(value).name != value or "/" in value or "\\" in value:
        raise CandidateError("filename must be a single basename")
    if any(ord(char) < 32 or ord(char) == 127 for char in value):
        raise CandidateError("filename contains a control character")
    return value


def parse_business_date(value: str) -> dt.date:
    if not DATE_RE.fullmatch(value):
        raise CandidateError("business date must be YYYY-MM-DD")
    try:
        return dt.date.fromisoformat(value)
    except ValueError as exc:
        raise CandidateError("business date is not a real calendar date") from exc


def markdown_scalar(value: object) -> str:
    if value is None:
        return "null"
    text = str(value).replace("\n", " ").replace("\r", " ")
    return json.dumps(text, ensure_ascii=False)


def markdown_list(values: list[str]) -> str:
    return "[" + ", ".join(markdown_scalar(value) for value in values) + "]"


def cell(value: object) -> str:
    if value is None:
        return "null"
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(columns: tuple[str, ...], rows: list[dict[str, object]]) -> str:
    lines = ["| " + " | ".join(columns) + " |", "| " + " | ".join("---" for _ in columns) + " |"]
    lines.extend("| " + " | ".join(cell(row.get(column)) for column in columns) + " |" for row in rows)
    return "\n".join(lines) + "\n"


def legacy_tree_digest(asset: Path, asset_roots: set[Path]) -> str:
    rows, _, links = ledger.asset_files(asset, asset_roots)
    if links:
        raise CandidateError("legacy asset contains symlink: " + asset.as_posix())
    return ledger.tree_hash(rows)


def regular_files(directory: Path, *, label: str) -> list[Path]:
    if directory.is_symlink():
        raise CandidateError(f"{label} directory is a symlink")
    if not directory.is_dir():
        return []
    files, _, links = ledger.walk(directory)
    if links:
        raise CandidateError(f"{label} contains symlink")
    return sort_paths(files, directory)


def frozen_file(path: Path) -> dict[str, object]:
    """Capture regular-file identity and hash without following a symlink."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise PrehashDrift(f"input cannot be opened without following symlink: {path}") from exc
    try:
        state = os.fstat(fd)
        if not stat.S_ISREG(state.st_mode):
            raise PrehashDrift(f"input is not a regular file: {path}")
        data = bytearray()
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            data.extend(chunk)
    finally:
        os.close(fd)
    return {"path": path, "identity": (state.st_dev, state.st_ino, state.st_size, state.st_mtime_ns), "sha256": "sha256:" + hashlib.sha256(data).hexdigest(), "bytes": bytes(data)}


def read_frozen(snapshot: dict[str, object]) -> bytes:
    current = frozen_file(snapshot["path"])
    if current["identity"] != snapshot["identity"] or current["sha256"] != snapshot["sha256"]:
        raise PrehashDrift("frozen input drift: " + str(snapshot["path"]))
    return current["bytes"]  # type: ignore[return-value]


def exact_keys(value: dict[str, Any], keys: set[str], label: str) -> None:
    missing = keys - set(value)
    extra = set(value) - keys
    if missing or extra:
        raise CandidateError(f"{label} keys invalid: missing={sorted(missing)} extra={sorted(extra)}")


def validate_spec(spec: object, business_date: dt.date) -> dict[str, Any]:
    if not isinstance(spec, dict):
        raise CandidateError("spec must be a JSON object")
    exact_keys(spec, {"schema_version", "mutation_authority", "batch_id", "assets"}, "spec")
    if spec["schema_version"] != SPEC_SCHEMA or spec["mutation_authority"] is not False:
        raise CandidateError("spec schema or mutation authority invalid")
    if not isinstance(spec["batch_id"], str) or not spec["batch_id"]:
        raise CandidateError("batch_id must be a non-empty string")
    assets = spec["assets"]
    if not isinstance(assets, list) or not assets:
        raise CandidateError("assets must be a non-empty list")
    asset_keys = {
        "legacy_asset", "expected_asset_tree_sha256", "target_relative_path", "jd_area", "jd_category", "jd_entry",
        "mapping_status", "allow_legacy_kb_as_source", "documents",
    }
    document_keys = {"legacy_kb", "knowledge_id", "title", "filename", "genre", "knowledge_types", "tags", "review_due_at"}
    targets: set[str] = set()
    ids: set[str] = set()
    filenames: set[str] = set()
    for asset_index, asset in enumerate(assets, 1):
        if not isinstance(asset, dict):
            raise CandidateError(f"assets[{asset_index}] must be an object")
        exact_keys(asset, asset_keys, f"assets[{asset_index}]")
        for field in ("legacy_asset", "target_relative_path"):
            asset[field] = safe_relative(asset[field], field)
        if asset["target_relative_path"] in targets or any(
            asset["target_relative_path"].startswith(existing + "/") or existing.startswith(asset["target_relative_path"] + "/")
            for existing in targets
        ):
            raise CandidateError("duplicate or nested target_relative_path")
        targets.add(asset["target_relative_path"])
        if not isinstance(asset["expected_asset_tree_sha256"], str) or not SHA_RE.fullmatch(asset["expected_asset_tree_sha256"]):
            raise CandidateError("expected_asset_tree_sha256 invalid")
        if asset["mapping_status"] != "proposed_pending_owner" or not isinstance(asset["allow_legacy_kb_as_source"], bool):
            raise CandidateError("mapping status or fallback authority invalid")
        if not all(isinstance(asset[field], str) and asset[field] for field in ("jd_area", "jd_category")) or (asset["jd_entry"] is not None and (not isinstance(asset["jd_entry"], str) or not asset["jd_entry"])):
            raise CandidateError("JD proposal fields invalid")
        docs = asset["documents"]
        if not isinstance(docs, list) or not docs:
            raise CandidateError("documents must be a non-empty list")
        for doc_index, doc in enumerate(docs, 1):
            if not isinstance(doc, dict):
                raise CandidateError(f"document {asset_index}/{doc_index} must be an object")
            exact_keys(doc, document_keys, f"document {asset_index}/{doc_index}")
            doc["legacy_kb"] = safe_relative(doc["legacy_kb"], "legacy_kb")
            if not doc["legacy_kb"].startswith("kb/"):
                raise CandidateError("legacy_kb must be inside the asset kb directory")
            for field in ("knowledge_id", "title", "filename", "genre", "review_due_at"):
                if not isinstance(doc[field], str) or not doc[field]:
                    raise CandidateError(f"document {field} invalid")
            doc["filename"] = safe_basename(doc["filename"])
            if doc["knowledge_id"] in ids or doc["filename"] in filenames:
                raise CandidateError("duplicate knowledge_id or filename")
            ids.add(doc["knowledge_id"]); filenames.add(doc["filename"])
            if not validator.ID_RE.fullmatch(doc["knowledge_id"]):
                raise CandidateError("knowledge_id invalid")
            match = validator.FILENAME_RE.fullmatch(doc["filename"])
            if not match or "__r" in doc["filename"] or match.group(1) != business_date.strftime("%Y%m%d"):
                raise CandidateError("filename must use the business-date contract and no unsupported revision")
            try:
                dt.date.fromisoformat(doc["review_due_at"])
            except ValueError as exc:
                raise CandidateError("review_due_at invalid") from exc
            for field in ("knowledge_types", "tags"):
                if not isinstance(doc[field], list) or not doc[field] or not all(isinstance(item, str) and item for item in doc[field]):
                    raise CandidateError(f"{field} must be a non-empty string list")
    return spec


def read_spec(path: Path, business_date: dt.date) -> dict[str, Any]:
    reject_lexical_traversal(path, "spec")
    if has_symlink_component(path) or path.is_symlink() or not path.is_file():
        raise CandidateError("spec must be a non-symlink regular file")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CandidateError("spec must be valid UTF-8 JSON") from exc
    return validate_spec(raw, business_date)


def valid_date_or_null(value: object) -> str | None:
    if not isinstance(value, str) or not DATE_RE.fullmatch(value):
        return None
    try:
        dt.date.fromisoformat(value)
    except ValueError:
        return None
    return value


def preflight(root_arg: Path, spec: dict[str, Any]) -> tuple[Path, list[dict[str, Any]]]:
    reject_lexical_traversal(root_arg, "knowledge root")
    if has_symlink_component(root_arg):
        raise CandidateError("knowledge root must not traverse symlinks")
    try:
        root, config = ledger.validate_root(root_arg.resolve())
        metadata, _ = ledger.metadata_paths(root, config)
    except ledger.LedgerError as exc:
        raise CandidateError(str(exc)) from exc
    if root.is_symlink() or has_symlink_component(root):
        raise CandidateError("knowledge root must not traverse symlinks")
    roots = {path.parent for path in metadata}
    by_path = {nfc(path.parent.relative_to(root).as_posix()): path for path in metadata}
    plans: list[dict[str, Any]] = []
    for entry in spec["assets"]:
        metadata_path = by_path.get(entry["legacy_asset"])
        if metadata_path is None:
            raise CandidateError("legacy_asset is missing a registered metadata file: " + entry["legacy_asset"])
        asset = metadata_path.parent
        try:
            actual = legacy_tree_digest(asset, roots)
        except ledger.LedgerError as exc:
            raise CandidateError(str(exc)) from exc
        if actual != entry["expected_asset_tree_sha256"]:
            raise PrehashDrift(f"asset pre-hash drift: {entry['legacy_asset']}")
        parsed, state = ledger.parse_yaml_subset(metadata_path.read_text(encoding="utf-8"), "metadata")
        if state["parse_status"] != "supported":
            raise CandidateError("legacy metadata parser refused unsupported syntax: " + entry["legacy_asset"])
        try:
            source_files = regular_files(asset / "source", label="legacy source")
            kb_files = regular_files(asset / "kb", label="legacy kb")
        except ledger.LedgerError as exc:
            raise CandidateError(str(exc)) from exc
        if any(path.suffix.lower() != ".md" for path in kb_files):
            raise CandidateError("non-Markdown legacy KB input: " + entry["legacy_asset"])
        edge_rows = ledger.edges(root, asset, parsed.get("source_ref"))
        for edge in edge_rows:
            state_name = edge["resolution_state"]
            if state_name in {"cross_asset", "missing"} or edge.get("reason") in {"outside_registered_root", "symlink_not_followed"}:
                raise CandidateError("legacy metadata source_ref crosses asset, is missing, or traverses a symlink")
            if state_name == "external_unresolved" and not EXTERNAL_URI_RE.match(str(edge["reference"])):
                raise CandidateError("legacy metadata source_ref must be same-asset or a supported external URI")
        selected: list[tuple[dict[str, Any], Path]] = []
        for doc in entry["documents"]:
            path = asset / doc["legacy_kb"]
            if not is_within(path, asset / "kb") or path.is_symlink() or not path.is_file() or path.suffix.lower() != ".md":
                raise CandidateError("selected legacy_kb missing, cross-asset, symlinked, or non-Markdown")
            selected.append((doc, path))
        if not source_files and not entry["allow_legacy_kb_as_source"]:
            raise CandidateError("asset has no independent source and fallback was not authorized")
        plans.append({"entry": entry, "asset": asset, "root": root, "tree_hash": actual, "metadata": parsed, "source_files": [(path, frozen_file(path)) for path in source_files], "selected": [(doc, path, frozen_file(path)) for doc, path in selected], "edges": edge_rows, "asset_roots": roots})
    return root, plans


def private_path(root: Path, path: Path) -> None:
    if not is_within(path, root) or path.exists() or path.is_symlink():
        raise CandidateError("builder write escaped or would overwrite private temporary path")


def write_private(root: Path, path: Path, data: bytes) -> None:
    private_path(root, path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if any(parent.is_symlink() for parent in path.parents if is_within(parent, root)):
        raise CandidateError("symlink parent in private temporary path")
    with path.open("xb") as handle:
        handle.write(data)


def write_text(root: Path, path: Path, text: str) -> None:
    write_private(root, path, text.replace("\r\n", "\n").encode("utf-8"))


def build_asset(plan: dict[str, Any], temporary_root: Path, business_date: str) -> dict[str, Any]:
    entry, asset, metadata = plan["entry"], plan["asset"], plan["metadata"]
    target = temporary_root / entry["target_relative_path"]
    source_root = target / validator.SOURCE_DIR
    knowledge_root = target / validator.KNOWLEDGE_DIR
    governance_root = target / validator.GOVERNANCE_DIR
    source_batch = source_root / f"SRC-{business_date.replace('-', '')}-001"
    source_rows: list[dict[str, object]] = []
    document_sources: dict[str, tuple[str, str]] = {}
    if plan["source_files"]:
        for index, (source, snapshot) in enumerate(plan["source_files"], 1):
            relative = nfc(source.relative_to(asset / "source").as_posix())
            destination = source_batch / relative
            write_private(temporary_root, destination, read_frozen(snapshot))
            source_id = f"SRC-{business_date.replace('-', '')}-001-{index:02d}"
            output_relative = nfc(destination.relative_to(target).as_posix())
            source_rows.append({"source_id": source_id, "relative_path": output_relative, "sha256": sha256_file(destination), "source_date": None, "registered_at": business_date, "access_tier": metadata.get("access_tier") or "internal", "linked_knowledge_ids": ", ".join(doc["knowledge_id"] for doc, _, _ in plan["selected"]), "status": "review; proposed_asset_level_mapping"})
        confirmed_edges = [edge for edge in plan["edges"] if edge["resolution_state"] == "same_asset_source"]
        if confirmed_edges:
            root_path = plan["root"] / str(confirmed_edges[0]["resolved_path"])
            try:
                source_relative = root_path.relative_to(asset / "source")
            except ValueError as exc:
                raise CandidateError("confirmed same-asset source reference has invalid ownership") from exc
            source_ref_relative = nfc((source_batch / source_relative).relative_to(target).as_posix())
            matching = next((row for row in source_rows if row["relative_path"] == source_ref_relative), None)
            if matching is None:
                raise CandidateError("confirmed same-asset source reference was not copied")
        else:
            matching = source_rows[0]
        for doc, _, _ in plan["selected"]:
            document_sources[doc["knowledge_id"]] = (", ".join(str(row["source_id"]) for row in source_rows), str(matching["relative_path"]))
    else:
        for index, (doc, legacy_kb, snapshot) in enumerate(sorted(plan["selected"], key=lambda item: nfc(item[1].relative_to(asset).as_posix()).encode("utf-8")), 1):
            destination = source_batch / "legacy_knowledge_artifact" / nfc(legacy_kb.relative_to(asset).as_posix())
            write_private(temporary_root, destination, read_frozen(snapshot))
            source_id = f"SRC-{business_date.replace('-', '')}-001-{index:02d}"
            output_relative = nfc(destination.relative_to(target).as_posix())
            source_rows.append({"source_id": source_id, "relative_path": output_relative, "sha256": sha256_file(destination), "source_date": None, "registered_at": business_date, "access_tier": metadata.get("access_tier") or "internal", "linked_knowledge_ids": doc["knowledge_id"], "status": "review (legacy_knowledge_artifact; not original external source)"})
            document_sources[doc["knowledge_id"]] = (source_id, output_relative)

    docs: list[dict[str, object]] = []
    owner_value = metadata.get("owner")
    owner = owner_value if isinstance(owner_value, str) else ", ".join(owner_value) if isinstance(owner_value, list) and all(isinstance(item, str) for item in owner_value) else None
    access = metadata.get("access_tier") if isinstance(metadata.get("access_tier"), str) else "internal"
    verified = valid_date_or_null(metadata.get("last_verified_at"))
    reviewed = valid_date_or_null(metadata.get("last_reviewed"))
    for doc, legacy_kb, snapshot in plan["selected"]:
        source_id, source_ref = document_sources[doc["knowledge_id"]]
        legacy_body = read_frozen(snapshot).decode("utf-8")
        output = knowledge_root / doc["filename"]
        frontmatter = {
            "schema_version": validator.DOCUMENT_SCHEMA, "id": doc["knowledge_id"], "knowledge_id": doc["knowledge_id"],
            "title": doc["title"], "version": "1.0", "status": "review", "freshness_status": "pending_review",
            "knowledge_types": markdown_list(doc["knowledge_types"]), "owner": owner, "access_tier": access,
            "source_ids": markdown_list([item.strip() for item in source_id.split(",")]), "source_ref": source_ref, "source_date": None, "effective_from": None,
            "generated_at": business_date, "updated_at": business_date, "last_verified_at": verified, "last_reviewed": reviewed,
            "review_due_at": doc["review_due_at"], "effective_until": None, "tags": markdown_list(doc["tags"]),
            "supersedes": None, "superseded_by": None,
        }
        lines = ["---"] + [f"{key}: {value if key in {'knowledge_types', 'source_ids', 'tags'} else markdown_scalar(value)}" for key, value in frontmatter.items()] + ["---", "", f"# {doc['title']}", "", "## Applicable scope", "", f"- Proposed mapping: `{entry['target_relative_path']}`", "- Mechanical candidate conversion only; owner review and acceptance are pending.", "", "## Core knowledge", "", legacy_body.rstrip("\n"), "", "## Evidence and source mapping", "", f"- Legacy KB: `{doc['legacy_kb']}`", f"- Candidate source: `{source_id}` at `{source_ref}`", "", "## Conflicts, uncertainty, and missing information", "", "- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.", "", "## Usage boundary", "", "- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.", "", "## Review record", "", f"- Generated mechanically on `{business_date}`; legacy verification evidence is preserved without refresh.", ""]
        write_text(temporary_root, output, "\n".join(lines))
        docs.append({"knowledge_id": doc["knowledge_id"], "title": doc["title"], "file": nfc(output.relative_to(target).as_posix()), "sha256": sha256_file(output), "source_id": source_id, "source_ref": source_ref, "tags": doc["tags"]})

    relationships: list[str] = []
    for edge in plan["edges"]:
        if edge["resolution_state"] == "same_asset_kb_self_reference":
            relationships.append(f"- `proposed_typed_relationship`: legacy self-reference `{edge['reference']}`; it is not an independent source.")
    write_text(temporary_root, target / "README.md", "# Markdown-First Refresh Candidate\n\n- Status: `review_only`\n- Current selection in registered corpus: `not_authorized`\n- This isolated candidate requires owner acceptance.\n")
    write_text(temporary_root, governance_root / "GOVERNANCE.md", "# Candidate Governance\n\n" + "\n".join([
        f"- legacy_asset: `{entry['legacy_asset']}`", f"- legacy_asset_tree_sha256: `{plan['tree_hash']}`", f"- legacy_status_evidence: `{metadata.get('status') if isinstance(metadata.get('status'), str) else 'unknown'}`", f"- legacy_owner_evidence: `{cjson(owner_value).strip()}`", f"- legacy_last_verified_at: `{verified or 'null'}`", f"- mapping_status: `{entry['mapping_status']}`", f"- jd_area_proposal: `{entry['jd_area']}`", f"- jd_category_proposal: `{entry['jd_category']}`", f"- jd_entry_proposal: `{entry['jd_entry'] if entry['jd_entry'] is not None else 'null'}`", f"- target_mapping_proposal: `{entry['target_relative_path']}`", "- source_copy_parity: `frozen_byte_identical`", "- document_source_mapping: `proposed_asset_level; all independent source IDs retained`", "- projection_status: `not_requested`", "- current_selection: `not_authorized`", "- mutation_authority: `false`", "- owner_acceptance: `pending`", "- candidate_scope: `isolated_non_current`", "- fallback_source_note: `legacy_knowledge_artifact is not an original external source`" if not plan["source_files"] else "- fallback_source_note: `not_used`",
    ] + relationships) + "\n")
    knowledge_rows = [{"knowledge_id": doc["knowledge_id"], "title": doc["title"], "scope": entry["target_relative_path"], "current_version": "1.0", "current_file": doc["file"], "status": "review", "freshness_status": "pending_review", "source_ids": doc["source_id"], "last_verified_at": verified, "review_due_at": next(source_doc[0]["review_due_at"] for source_doc in plan["selected"] if source_doc[0]["knowledge_id"] == doc["knowledge_id"]), "owner": owner} for doc in docs]
    version_rows = [{"knowledge_id": doc["knowledge_id"], "version": "1.0", "file": doc["file"], "generated_at": business_date, "updated_at": business_date, "supersedes": None, "superseded_by": None, "is_current": "true"} for doc in docs]
    tag_rows = []
    for tag in sorted({tag for doc in docs for tag in doc["tags"]}, key=lambda item: nfc(item).encode("utf-8")):
        selected_docs = [doc for doc in docs if tag in doc["tags"]]
        tag_rows.append({"tag": tag, "knowledge_ids": ", ".join(doc["knowledge_id"] for doc in selected_docs), "current_files": ", ".join(doc["file"] for doc in selected_docs), "updated_at": business_date})
    write_text(temporary_root, governance_root / "SOURCE_INDEX.md", "# Source Index\n\n" + table(validator.INDEX_COLUMNS["SOURCE_INDEX.md"], source_rows))
    write_text(temporary_root, governance_root / "KNOWLEDGE_INDEX.md", "# Knowledge Index\n\n" + table(validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"], knowledge_rows))
    write_text(temporary_root, governance_root / "VERSION_INDEX.md", "# Version Index\n\n" + table(validator.INDEX_COLUMNS["VERSION_INDEX.md"], version_rows))
    write_text(temporary_root, governance_root / "TAG_INDEX.md", "# Tag Index\n\n" + table(validator.INDEX_COLUMNS["TAG_INDEX.md"], tag_rows))
    return {"target_relative_path": entry["target_relative_path"], "legacy_asset": entry["legacy_asset"], "prestate_hash": plan["tree_hash"], "sources": source_rows, "documents": docs}


def validate_candidate(temp_root: Path, business_date: dt.date) -> dict[str, object]:
    errors: list[str] = []
    totals = {"sources": 0, "knowledge_documents": 0, "indexes": 0}
    for asset in validator.discover_assets(temp_root):
        asset_errors, counts = validator.validate_asset(asset, temp_root, business_date)
        errors.extend(asset_errors)
        for key, value in counts.items(): totals[key] += value
    if errors:
        raise CandidateError("candidate validator failed: " + "; ".join(errors))
    return {"ok": True, "validator": "paishu/markdown-first-knowledge-assets-v1", **totals}


def verify_frozen_plans(plans: list[dict[str, Any]]) -> None:
    for plan in plans:
        actual = legacy_tree_digest(plan["asset"], plan["asset_roots"])
        if actual != plan["tree_hash"]:
            raise PrehashDrift("asset pre-hash drift before publication: " + plan["entry"]["legacy_asset"])
        for _, snapshot in plan["source_files"]:
            read_frozen(snapshot)
        for _, _, snapshot in plan["selected"]:
            read_frozen(snapshot)


def atomic_commit_no_replace(temporary: Path, output: Path) -> None:
    """Use Darwin's atomic RENAME_EXCL; fail closed on platforms without it."""
    if output.exists():
        raise CandidateError("output appeared during candidate construction")
    libc = ctypes.CDLL(None, use_errno=True)
    rename_exclusive = getattr(libc, "renameatx_np", None)
    if rename_exclusive is None:
        raise CandidateError("atomic no-replace output commit is unavailable on this platform")
    rename_exclusive.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    rename_exclusive.restype = ctypes.c_int
    result = rename_exclusive(-2, os.fsencode(temporary), -2, os.fsencode(output), 0x0004)
    if result != 0:
        err = ctypes.get_errno()
        if err in {errno.EEXIST, errno.ENOTEMPTY}:
            raise CandidateError("output appeared during candidate construction")
        raise OSError(err, os.strerror(err), str(output))


def markdown_receipt(receipt: dict[str, Any]) -> str:
    return "# Markdown-First Refresh Candidate Receipt\n\n```json\n" + json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n```"


def build(root_arg: Path, spec_path: Path, output: Path, business_date: str) -> dict[str, Any]:
    date_value = parse_business_date(business_date)
    spec = read_spec(spec_path, date_value)
    root, plans = preflight(root_arg, spec)
    reject_lexical_traversal(output, "output")
    output = output.absolute()
    if has_symlink_component(output):
        raise CandidateError("output must be a new non-symlink path outside the knowledge root")
    resolved_output = output.resolve(strict=False)
    if output.exists() or is_within(resolved_output, root):
        raise CandidateError("output must be a new non-symlink path outside the knowledge root")
    output = resolved_output
    if not output.parent.is_dir() or output.parent.is_symlink() or has_symlink_component(output.parent):
        raise CandidateError("output parent must be an existing non-symlink directory")
    temporary = Path(tempfile.mkdtemp(prefix=output.name + ".candidate-", dir=output.parent))
    try:
        records = [build_asset(plan, temporary, business_date) for plan in sorted(plans, key=lambda plan: plan["entry"]["target_relative_path"].encode("utf-8"))]
        verify_frozen_plans(plans)
        validation = validate_candidate(temporary, date_value)
        all_sources = [row for record in records for row in record["sources"]]
        all_docs = [doc for record in records for doc in record["documents"]]
        receipt = {"schema_version": RECEIPT_SCHEMA, "batch_id": spec["batch_id"], "business_date": business_date, "mutation_authority": False, "asset_count": len(records), "document_count": len(all_docs), "source_count": len(all_sources), "target_paths": [record["target_relative_path"] for record in records], "targets": records, "source_hashes": [{"target_relative_path": record["target_relative_path"], "source_id": row["source_id"], "relative_path": row["relative_path"], "sha256": row["sha256"]} for record in records for row in record["sources"]], "output_markdown_hashes": [{"target_relative_path": record["target_relative_path"], "relative_path": nfc(path.relative_to(temporary / record["target_relative_path"]).as_posix()), "sha256": sha256_file(path)} for record in records for path in sort_paths([p for p in (temporary / record["target_relative_path"]).rglob("*.md") if p.is_file()], temporary / record["target_relative_path"])], "validation": validation, "prestate_hashes": [{"legacy_asset": record["legacy_asset"], "expected_asset_tree_sha256": next(plan["entry"]["expected_asset_tree_sha256"] for plan in plans if plan["entry"]["legacy_asset"] == record["legacy_asset"]), "actual_asset_tree_sha256": record["prestate_hash"]} for record in records]}
        write_text(temporary, temporary / "RECEIPT.json", cjson(receipt))
        verify_frozen_plans(plans)
        atomic_commit_no_replace(temporary, output)
        return receipt
    except Exception:
        if temporary.exists(): shutil.rmtree(temporary)
        raise


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=cli_path, required=True)
    parser.add_argument("--spec", type=cli_path, required=True)
    parser.add_argument("--output", type=cli_path, required=True)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)
    try:
        receipt = build(args.root, args.spec, args.output, args.business_date)
    except PrehashDrift as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 3
    except CandidateError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    except OSError as exc:
        print(json.dumps({"ok": False, "error": f"write failure: {exc}"}, ensure_ascii=False), file=sys.stderr)
        return 1
    if args.format == "markdown":
        print(markdown_receipt(receipt))
    else:
        print(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
