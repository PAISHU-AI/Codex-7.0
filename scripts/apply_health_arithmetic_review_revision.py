#!/usr/bin/env python3
"""Switch one health-report current review version under an exact prestate."""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_global_source_date_candidates as tables
from scripts import build_markdown_first_global_catalog as catalog_builder
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/health-arithmetic-review-prestate-v1"
KNOWLEDGE_ID = "KB-71-HEALTH-REPORT-CA061C585F1C"
ASSET_PATH = "70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026"
SOURCE_ID = "SRC-20260917-001-0533"
GLOBAL_DIR = "10_GOVERNANCE/global-markdown-first-catalog"
HASH_KEYS = (
    "old_file", "new_file", "source_file", "local_knowledge_index",
    "local_source_index", "local_version_index", "local_tag_index",
    "global_knowledge_index", "global_version_index", "global_catalog_json",
)


class RevisionError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RevisionError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_relative(value: object, prefix: str) -> str:
    require(isinstance(value, str), "relative path must be a string")
    path = PurePosixPath(value)
    require(not path.is_absolute() and ".." not in path.parts and
            len(path.parts) > 1 and path.parts[0] == prefix and
            path.as_posix() == value, "unsafe relative path: " + str(value))
    return value


def read_regular(path: Path) -> bytes:
    require(path.is_file() and not path.is_symlink(), "missing or symlinked file: " + str(path))
    return path.read_bytes()


def atomic_write_preserving_mode(path: Path, data: bytes) -> None:
    """Replace a governed index atomically without changing its Unix mode."""
    require(path.is_file() and not path.is_symlink(), "write target missing or symlinked: " + str(path))
    mode = stat.S_IMODE(path.stat().st_mode)
    descriptor, temporary_name = tempfile.mkstemp(prefix="." + path.name + ".revision-", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            os.fchmod(handle.fileno(), mode)
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def rows(path: Path, name: str) -> list[dict[str, str]]:
    return validator.parse_markdown_table(path, validator.INDEX_COLUMNS[name])


def one_row(items: list[dict[str, str]], key: str, value: str) -> dict[str, str]:
    matches = [row for row in items if validator.clean_cell(row[key]) == value]
    require(len(matches) == 1, f"expected one {key}={value}; found {len(matches)}")
    return matches[0]


def normalized_hash(value: object) -> str:
    require(isinstance(value, str), "sha256 must be a string")
    raw = value.removeprefix("sha256:")
    require(len(raw) == 64 and all(c in "0123456789abcdef" for c in raw), "invalid sha256")
    return raw


def preflight(root: Path, manifest: dict) -> tuple[Path, dict[str, Path], dict[str, bytes], dict]:
    require(root.is_dir() and not root.is_symlink(), "knowledge root missing or symlinked")
    require(manifest.get("schema_version") == SCHEMA, "prestate schema mismatch")
    require(manifest.get("knowledge_id") == KNOWLEDGE_ID, "knowledge ID mismatch")
    require(manifest.get("asset_path") == ASSET_PATH, "asset path mismatch")
    require(manifest.get("source_id") == SOURCE_ID, "source ID mismatch")
    business_date = manifest.get("business_date")
    require(business_date == "2026-09-28", "business date mismatch")
    date.fromisoformat(business_date)
    previous_business_date = manifest.get("previous_business_date")
    require(previous_business_date == "2026-09-25", "previous business date mismatch")
    old_rel = safe_relative(manifest.get("old_file"), validator.KNOWLEDGE_DIR)
    new_rel = safe_relative(manifest.get("new_file"), validator.KNOWLEDGE_DIR)
    source_rel = safe_relative(manifest.get("source_file"), validator.SOURCE_DIR)
    require(old_rel.endswith("__20260917.md") and
            new_rel == old_rel.removesuffix("__20260917.md") + "__20260928.md",
            "revision filename mismatch")
    asset = root / ASSET_PATH
    require(asset.is_dir() and not asset.is_symlink(), "asset missing or symlinked")
    gov = asset / validator.GOVERNANCE_DIR
    global_dir = root / GLOBAL_DIR
    paths = {
        "old_file": asset / old_rel,
        "new_file": asset / new_rel,
        "source_file": asset / source_rel,
        "local_knowledge_index": gov / "KNOWLEDGE_INDEX.md",
        "local_source_index": gov / "SOURCE_INDEX.md",
        "local_version_index": gov / "VERSION_INDEX.md",
        "local_tag_index": gov / "TAG_INDEX.md",
        "global_knowledge_index": global_dir / "KNOWLEDGE_INDEX.md",
        "global_version_index": global_dir / "VERSION_INDEX.md",
        "global_catalog_json": global_dir / "catalog.json",
    }
    expected = manifest.get("sha256")
    require(isinstance(expected, dict) and set(expected) == set(HASH_KEYS), "prestate hash set mismatch")
    originals = {key: read_regular(path) for key, path in paths.items()}
    for key in HASH_KEYS:
        require(digest(originals[key]) == normalized_hash(expected[key]), "pre-hash drift: " + key)
    old = validator.parse_frontmatter(paths["old_file"])
    new = validator.parse_frontmatter(paths["new_file"])
    require(old.get("knowledge_id") == KNOWLEDGE_ID and new.get("knowledge_id") == KNOWLEDGE_ID
            and old.get("id") == KNOWLEDGE_ID and new.get("id") == KNOWLEDGE_ID,
            "document identity mismatch")
    require(old.get("version") == "1.0" and new.get("version") == "1.1", "version mismatch")
    require(old.get("status") == new.get("status") == "review" and
            old.get("access_tier") == new.get("access_tier") == "internal" and
            old.get("last_verified_at") == new.get("last_verified_at") == "null",
            "review, access, or verification status drift")
    require(new.get("generated_at") == business_date and new.get("updated_at") == business_date,
            "new revision date mismatch")
    for field in ("title", "owner", "freshness_status", "source_ref", "source_date",
                  "review_due_at", "effective_from", "effective_until", "knowledge_types"):
        require(old.get(field) == new.get(field), "new metadata drift: " + field)
    require(validator.split_values(old.get("source_ids", "")) ==
            validator.split_values(new.get("source_ids", "")) == [SOURCE_ID], "source IDs drift")
    require(validator.split_values(old.get("tags", "")) == validator.split_values(new.get("tags", "")),
            "tag membership drift")
    require(new.get("supersedes") == old_rel and
            new.get("superseded_by") == "null", "revision linkage mismatch")
    knowledge = one_row(rows(paths["local_knowledge_index"], "KNOWLEDGE_INDEX.md"),
                        "knowledge_id", KNOWLEDGE_ID)
    require(knowledge["current_file"] == old_rel and knowledge["current_version"] == "1.0" and
            knowledge["status"] == "review" and knowledge["source_ids"] == SOURCE_ID,
            "current knowledge row drift")
    versions = rows(paths["local_version_index"], "VERSION_INDEX.md")
    old_version = one_row([row for row in versions if row["knowledge_id"] == KNOWLEDGE_ID],
                          "version", "1.0")
    require(old_version["file"] == old_rel and old_version["is_current"] == "true" and
            old_version["superseded_by"] == "null", "old version row drift")
    require(not any(row["knowledge_id"] == KNOWLEDGE_ID and row["version"] == "1.1"
                    for row in versions), "version 1.1 already indexed")
    source = one_row(rows(paths["local_source_index"], "SOURCE_INDEX.md"),
                     "source_id", SOURCE_ID)
    require(source["relative_path"] == source_rel and
            normalized_hash(source["sha256"]) == digest(originals["source_file"]) and
            source["access_tier"] == "internal", "source registration drift")
    prior = json.loads(originals["global_catalog_json"])
    require(prior.get("schema_version") == catalog_builder.SCHEMA and
            prior.get("business_date") == previous_business_date,
            "global catalog business date drift")
    global_row = one_row(prior["documents"], "knowledge_id", KNOWLEDGE_ID)
    require(global_row["document_path"] == ASSET_PATH + "/" + old_rel and
            global_row["status"] == "review" and global_row["access_tier"] == "internal",
            "global current row drift")
    return asset, paths, originals, prior


def rewrite_tag(text: str, tags: list[str], old_rel: str, new_rel: str,
                business_date: str) -> str:
    # The shared rewriter preserves all untargeted lines byte for byte.
    lines = text.splitlines()
    required = validator.INDEX_COLUMNS["TAG_INDEX.md"]
    header_index = next((i for i, line in enumerate(lines)
                         if line.lstrip().startswith("|") and
                         tuple(validator.clean_cell(cell) for cell in line.strip().strip("|").split("|"))
                         == required), None)
    require(header_index is not None, "tag table header missing")
    tag_rows = []
    for line in lines[header_index + 2:]:
        if not line.lstrip().startswith("|"):
            break
        cells = [validator.clean_cell(cell) for cell in line.strip().strip("|").split("|")]
        require(len(cells) == len(required), "tag table row malformed")
        tag_rows.append(dict(zip(required, cells)))
    updates = {}
    for tag in tags:
        row = one_row(tag_rows, "tag", tag)
        ids = validator.split_values(row["knowledge_ids"])
        files = validator.split_values(row["current_files"])
        require(len(ids) == len(files) and ids.count(KNOWLEDGE_ID) == 1, "tag membership drift: " + tag)
        index = ids.index(KNOWLEDGE_ID)
        require(files[index] == old_rel and files.count(old_rel) == 1, "tag file drift: " + tag)
        files[index] = new_rel
        updates[tag] = {"current_files": ", ".join(files), "updated_at": business_date}
    rewritten, count = tables.rewrite_table(text, validator.INDEX_COLUMNS["TAG_INDEX.md"],
                                            "tag", updates)
    require(count == len(tags), "tag update coverage mismatch")
    return rewritten


def compare_catalog(prior: dict, after: dict, old_full: str, new_full: str,
                    old_rel: str, new_rel: str) -> None:
    before_docs = {row["knowledge_id"]: row for row in prior["documents"]}
    after_docs = {row["knowledge_id"]: row for row in after["documents"]}
    require(before_docs.keys() == after_docs.keys(), "global document set changed")
    for key in before_docs:
        expected = dict(before_docs[key])
        if key == KNOWLEDGE_ID:
            require(expected["document_path"] == old_full, "old global path drift")
            expected["document_path"] = new_full
        require(after_docs[key] == expected, "global document drift: " + key)
    require(prior["sources"] == after["sources"] and prior["tags"] == after["tags"],
            "global sources or tags changed")
    expected_versions = [dict(row) for row in prior["versions"]]
    old = [row for row in expected_versions if row["knowledge_id"] == KNOWLEDGE_ID and
           row["version"] == "1.0" and row["file"] == old_rel]
    require(len(old) == 1, "old global version missing")
    old[0]["superseded_by"] = new_rel
    old[0]["is_current"] = "false"
    expected_versions.append({"asset_path": ASSET_PATH, "knowledge_id": KNOWLEDGE_ID,
                              "version": "1.1", "file": new_rel, "generated_at": "2026-09-28",
                              "updated_at": "2026-09-28", "supersedes": old_rel,
                              "superseded_by": "null", "is_current": "true"})
    expected_versions.sort(key=lambda row: (row["knowledge_id"].encode("utf-8"), row["version"]))
    require(after["versions"] == expected_versions, "global version drift")
    require(after["business_date"] == "2026-09-28", "new global business date mismatch")
    for key in ("schema_version", "mutation_authority", "asset_count",
                "document_count", "source_count", "index_count"):
        require(prior[key] == after[key], "global invariant drift: " + key)


def require_unchanged_global_outputs(global_dir: Path, generated: Path) -> None:
    for filename in ("README.md", "ASSET_INDEX.md", "SOURCE_INDEX.md",
                     "TAG_INDEX.md", "REVIEW_QUEUE.md"):
        require(read_regular(global_dir / filename) == read_regular(generated / filename),
                "unselected global output drift: " + filename)


def execute(root: Path, manifest: dict, *, apply: bool = False) -> dict:
    asset, paths, originals, prior = preflight(root, manifest)
    old_rel, new_rel = manifest["old_file"], manifest["new_file"]
    old_full, new_full = ASSET_PATH + "/" + old_rel, ASSET_PATH + "/" + new_rel
    knowledge_text = originals["local_knowledge_index"].decode("utf-8")
    knowledge_new, count = tables.rewrite_table(
        knowledge_text, validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"], "knowledge_id",
        {KNOWLEDGE_ID: {"current_version": "1.1", "current_file": new_rel}})
    require(count == 1, "knowledge update coverage mismatch")
    version_text = originals["local_version_index"].decode("utf-8")
    version_old, count = tables.rewrite_table(
        version_text, validator.INDEX_COLUMNS["VERSION_INDEX.md"], "knowledge_id",
        {KNOWLEDGE_ID: {"superseded_by": new_rel, "is_current": "false"}})
    require(count == 1, "version update coverage mismatch")
    new_row = (f"| {KNOWLEDGE_ID} | 1.1 | {new_rel} | 2026-09-28 | 2026-09-28 | "
               f"{old_rel} | null | true |\n")
    anchor = f"| {KNOWLEDGE_ID} | 1.0 | {old_rel} |"
    lines = version_old.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if line.startswith(anchor)]
    require(len(matches) == 1, "old version insertion anchor mismatch")
    lines.insert(matches[0] + 1, new_row)
    version_new = "".join(lines)
    tags = validator.split_values(validator.parse_frontmatter(paths["new_file"])["tags"])
    tag_new = rewrite_tag(originals["local_tag_index"].decode("utf-8"), tags,
                          old_rel, new_rel, manifest["business_date"])
    replacements = {
        "local_knowledge_index": knowledge_new.encode("utf-8"),
        "local_version_index": version_new.encode("utf-8"),
        "local_tag_index": tag_new.encode("utf-8"),
    }
    if not apply:
        return {"ok": True, "mode": "dry_run", "knowledge_id": KNOWLEDGE_ID,
                "business_date": manifest["business_date"], "write_targets":
                [str(paths[key]) for key in (*replacements, "global_knowledge_index",
                                            "global_version_index", "global_catalog_json")],
                "source_changed": False, "vector_changed": False}
    written: list[str] = []
    try:
        # Check hashes again immediately before the first write.
        for key, path in paths.items():
            require(read_regular(path) == originals[key], "prestate changed before write: " + key)
        for key, data in replacements.items():
            atomic_write_preserving_mode(paths[key], data)
            written.append(key)
        issues, _ = validator.validate_asset(asset, root, date.fromisoformat(manifest["business_date"]))
        require(not issues, "asset validation failed: " + "; ".join(issues[:3]))
        after = catalog_builder.build_records(root, manifest["business_date"])
        compare_catalog(prior, after, old_full, new_full, old_rel, new_rel)
        with tempfile.TemporaryDirectory(prefix="health-review-catalog-") as directory:
            output = Path(directory)
            catalog_builder.write_catalog(output, after)
            require_unchanged_global_outputs(paths["global_catalog_json"].parent, output)
            for key, filename in (("global_knowledge_index", "KNOWLEDGE_INDEX.md"),
                                  ("global_version_index", "VERSION_INDEX.md"),
                                  ("global_catalog_json", "catalog.json")):
                atomic_write_preserving_mode(paths[key], (output / filename).read_bytes())
                written.append(key)
        require(read_regular(paths["source_file"]) == originals["source_file"] and
                read_regular(paths["local_source_index"]) == originals["local_source_index"],
                "source changed during transaction")
        require(json.loads(read_regular(paths["global_catalog_json"]))["catalog_digest"] ==
                catalog_builder.digest(after), "global catalog digest mismatch")
        return {"ok": True, "mode": "applied", "knowledge_id": KNOWLEDGE_ID,
                "business_date": manifest["business_date"], "files_changed": len(written),
                "source_changed": False, "vector_changed": False}
    except Exception:
        rollback_errors = []
        for key in reversed(written):
            try:
                atomic_write_preserving_mode(paths[key], originals[key])
            except Exception as exc:  # pragma: no cover - catastrophic filesystem failure
                rollback_errors.append(f"{key}: {exc}")
        if rollback_errors:
            raise RevisionError("transaction failed; rollback incomplete: " + "; ".join(rollback_errors))
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="registered knowledge root")
    parser.add_argument("--expected-prestate", type=Path, required=True, help="exact hash manifest JSON")
    parser.add_argument("--apply", action="store_true", help="switch the current review version in six index files")
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(args.expected_prestate.read_text(encoding="utf-8"))
        result = execute(args.root.resolve(), manifest, apply=args.apply)
    except (OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
