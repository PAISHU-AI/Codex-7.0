#!/usr/bin/env python3
"""Switch pre-created review Markdown revisions with one exact-prestate transaction.

Manifest schema ``paishu/markdown-review-revision-batch-v1``::

  {"schema_version": "...", "business_date": "YYYY-MM-DD",
   "items": [{"knowledge_id": "KB-...", "asset_path": "relative/asset",
              "old_file": "10_知识文档_KB/name__YYYYMMDD.md",
              "new_file": "10_知识文档_KB/name__YYYYMMDD.md"}],
   "sha256": {"root-relative/path": "sha256:<64 lowercase hex>", ...}}

The hash map must cover exactly the root marker, all eight global outputs,
each selected old/new document, its referenced sources, and all four local
indexes per selected asset. Run without --apply for the full isolated preflight.
"""
from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_markdown_first_global_catalog as builder
from scripts import validate_markdown_first_knowledge_assets as validator

SCHEMA = "paishu/markdown-review-revision-batch-v1"
GLOBAL = "10_GOVERNANCE/global-markdown-first-catalog"
OUTPUTS = ("README.md", "ASSET_INDEX.md", "KNOWLEDGE_INDEX.md", "SOURCE_INDEX.md",
           "VERSION_INDEX.md", "TAG_INDEX.md", "REVIEW_QUEUE.md", "catalog.json")
INDEXES = tuple(validator.INDEX_COLUMNS)
MARKER = ".paishu-knowledge-root.json"
SHA = re.compile(r"(?:sha256:)?[0-9a-f]{64}\Z")


class BatchError(ValueError):
    pass


def require(ok: bool, message: str) -> None:
    if not ok:
        raise BatchError(message)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def relative(value: object, *, zone: str | None = None) -> str:
    require(isinstance(value, str) and value != "", "path must be nonempty text")
    path = PurePosixPath(value)
    require(not path.is_absolute() and value == path.as_posix() and
            all(part not in {".", ".."} for part in path.parts), "unsafe path: " + value)
    if zone:
        require(len(path.parts) >= 2 and path.parts[0] == zone,
                "path outside " + zone + ": " + value)
    return value


def matches_glob(path: str, pattern: str) -> bool:
    """Match registered globstar patterns with zero or more directories."""
    require(isinstance(pattern, str), "marker glob is not text")
    candidate = PurePosixPath(path)
    variants = {pattern}
    while True:
        shortened = {value.replace("/**/", "/") for value in variants}
        if shortened.issubset(variants):
            break
        variants.update(shortened)
    return any(candidate.match(value) for value in variants)


def regular(path: Path) -> bytes:
    require(path.is_file() and not path.is_symlink(), "missing or symlinked file: " + str(path))
    return path.read_bytes()


def ensure_parents(root: Path, rel: str) -> Path:
    path = root
    for part in PurePosixPath(rel).parts[:-1]:
        path = path / part
        require(path.is_dir() and not path.is_symlink(), "missing or symlinked directory: " + str(path))
    return path / PurePosixPath(rel).name


def atomic(path: Path, data: bytes) -> None:
    original = regular(path)
    mode = stat.S_IMODE(path.stat().st_mode)
    fd, name = tempfile.mkstemp(prefix="." + path.name + ".batch-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        require(regular(path) == original, "write race: " + str(path))
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def table_rows(path: Path, name: str) -> list[dict[str, str]]:
    return validator.parse_markdown_table(path, validator.INDEX_COLUMNS[name])


def one(rows: list[dict[str, str]], **match: str) -> dict[str, str]:
    selected = [row for row in rows if all(validator.clean_cell(row[key]) == value
                                        for key, value in match.items())]
    require(len(selected) == 1, "expected one row " + repr(match))
    return selected[0]


def rewrite(text: str, name: str, changes: dict[tuple[str, ...], dict[str, str]],
            keys: tuple[str, ...]) -> str:
    columns = validator.INDEX_COLUMNS[name]
    lines = text.splitlines(keepends=True)
    header = "| " + " | ".join(columns) + " |"
    heads = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == header]
    require(len(heads) == 1, "table header mismatch: " + name)
    seen: set[tuple[str, ...]] = set()
    for i in range(heads[0] + 2, len(lines)):
        if not lines[i].lstrip().startswith("|"):
            break
        newline = "\r\n" if lines[i].endswith("\r\n") else "\n"
        cells = [validator.clean_cell(part) for part in lines[i].strip().strip("|").split("|")]
        require(len(cells) == len(columns), "malformed row: " + name)
        row = dict(zip(columns, cells))
        key = tuple(row[field] for field in keys)
        if key in changes:
            require(key not in seen, "duplicate selected row: " + name)
            row.update(changes[key])
            lines[i] = "| " + " | ".join(row[field] for field in columns) + " |" + newline
            seen.add(key)
    require(seen == set(changes), "table update coverage mismatch: " + name)
    return "".join(lines)


def insert_versions(text: str, additions: dict[tuple[str, str], dict[str, str]]) -> str:
    columns = validator.INDEX_COLUMNS["VERSION_INDEX.md"]
    lines = text.splitlines(keepends=True)
    inserted: set[tuple[str, str]] = set()
    for i in range(len(lines) - 1, -1, -1):
        line = lines[i]
        if not line.startswith("|"):
            continue
        cells = [validator.clean_cell(part) for part in line.strip().strip("|").split("|")]
        if len(cells) != len(columns):
            continue
        row = dict(zip(columns, cells))
        key = (row["knowledge_id"], row["version"])
        if key in additions:
            newline = "\r\n" if line.endswith("\r\n") else "\n"
            lines.insert(i + 1, "| " + " | ".join(additions[key][field] for field in columns) + " |" + newline)
            inserted.add(key)
    require(inserted == set(additions), "version insertion coverage mismatch")
    return "".join(lines)


def clone_file(source: str, destination: str) -> str:
    require(not Path(source).is_symlink(), "symlink in knowledge asset: " + source)
    try:
        os.link(source, destination)
    except OSError:
        shutil.copy2(source, destination)
    return destination


def precompute(root: Path, manifest: dict) -> tuple[dict[str, bytes], dict[str, bytes], dict]:
    require(root.is_dir() and not root.is_symlink(), "root missing or symlinked")
    require(manifest.get("schema_version") == SCHEMA, "schema mismatch")
    require(set(manifest) == {"schema_version", "business_date", "items", "sha256"}, "manifest fields mismatch")
    business_date = manifest["business_date"]
    date.fromisoformat(business_date)
    require(isinstance(manifest["items"], list) and manifest["items"], "items must be nonempty")
    hashes = manifest["sha256"]
    require(isinstance(hashes, dict), "sha256 must be a map")
    expected = {MARKER, *(GLOBAL + "/" + name for name in OUTPUTS)}
    groups: dict[str, list[dict]] = {}
    ids: set[str] = set()
    selected_paths: set[str] = set()
    for item in manifest["items"]:
        require(isinstance(item, dict) and
                set(item) in ({"knowledge_id", "asset_path", "old_file", "new_file"},
                              {"knowledge_id", "asset_path", "old_file", "new_file", "source_additions"},
                              {"knowledge_id", "asset_path", "old_file", "new_file", "access_tier"}),
                "item fields mismatch")
        requested_tier = item.get("access_tier", "internal")
        require(requested_tier in {"internal", "confidential"}, "unsupported review access tier")
        require(requested_tier != "confidential" or "source_additions" not in item,
                "confidential source additions are outside this batch")
        kid = item["knowledge_id"]
        require(isinstance(kid, str) and validator.ID_RE.fullmatch(kid) and kid not in ids,
                "invalid or duplicate knowledge_id")
        ids.add(kid)
        asset_rel = relative(item["asset_path"])
        old_rel = relative(item["old_file"], zone=validator.KNOWLEDGE_DIR)
        new_rel = relative(item["new_file"], zone=validator.KNOWLEDGE_DIR)
        require(old_rel != new_rel and new_rel.endswith("__" + business_date.replace("-", "") + ".md"),
                "new filename/date mismatch")
        for rel in (asset_rel + "/" + old_rel, asset_rel + "/" + new_rel):
            require(rel not in selected_paths, "document path collision")
            selected_paths.add(rel)
            expected.add(rel)
        for name in INDEXES:
            expected.add(asset_rel + "/" + validator.GOVERNANCE_DIR + "/" + name)
        groups.setdefault(asset_rel, []).append(item)
    original: dict[str, bytes] = {}
    for asset_rel, items in groups.items():
        asset = root / asset_rel
        require(asset.is_dir() and not asset.is_symlink(), "asset missing or symlinked")
        for item in items:
            for file_key in ("old_file", "new_file"):
                path = ensure_parents(asset, item[file_key])
                meta = validator.parse_frontmatter(path)
                require(meta.get("id") == meta.get("knowledge_id") == item["knowledge_id"],
                        "document identity mismatch")
                for sid in validator.split_values(meta.get("source_ids", "")):
                    source_rows = table_rows(asset / validator.GOVERNANCE_DIR / "SOURCE_INDEX.md", "SOURCE_INDEX.md")
                    source_row = one(source_rows, source_id=sid)
                    source_rel = relative(source_row["relative_path"], zone=validator.SOURCE_DIR)
                    expected.add(asset_rel + "/" + source_rel)
    require(set(hashes) == expected, "exact hash path set mismatch; missing=" + repr(sorted(expected - set(hashes))[:3]) +
            " extra=" + repr(sorted(set(hashes) - expected)[:3]))
    for rel, declared in hashes.items():
        relative(rel)
        require(isinstance(declared, str) and SHA.fullmatch(declared), "invalid SHA-256: " + rel)
        data = regular(ensure_parents(root, rel))
        require(sha(data) == declared.removeprefix("sha256:"), "pre-hash drift: " + rel)
        original[rel] = data
    prior = json.loads(original[GLOBAL + "/catalog.json"])
    require(prior.get("schema_version") == builder.SCHEMA and prior.get("catalog_digest") ==
            builder.digest({k: v for k, v in prior.items() if k != "catalog_digest"}),
            "global catalog digest mismatch")
    marker = json.loads(original[MARKER])
    require(isinstance(marker.get("exclude_globs"), list) and isinstance(marker.get("metadata_globs"), list),
            "marker globs missing")
    excludes = marker["exclude_globs"]
    require(len(excludes) == len(set(excludes)), "duplicate marker exclusions")
    changes: dict[str, bytes] = {}
    prior_docs = {row["knowledge_id"]: row for row in prior["documents"]}
    require(len(prior_docs) == len(prior["documents"]), "global duplicate knowledge ID")
    expected_docs = {kid: dict(row) for kid, row in prior_docs.items()}
    expected_versions = [dict(row) for row in prior["versions"]]
    selected_old_paths: list[str] = []
    for asset_rel, items in groups.items():
        gov_rel = asset_rel + "/" + validator.GOVERNANCE_DIR + "/"
        rows = {name: table_rows(root / gov_rel / name, name) for name in INDEXES}
        knowledge_changes = {}
        source_changes = {}
        version_changes = {}
        version_additions = {}
        tag_changes = {}
        for item in items:
            kid, old_rel, new_rel = (item[k] for k in ("knowledge_id", "old_file", "new_file"))
            requested_tier = item.get("access_tier", "internal")
            old = validator.parse_frontmatter(root / asset_rel / old_rel)
            new = validator.parse_frontmatter(root / asset_rel / new_rel)
            require(old.get("status") == new.get("status") == "review" and
                    old.get("access_tier") == new.get("access_tier") == requested_tier,
                    "review/access drift")
            require(old.get("version") != new.get("version") and
                    new.get("generated_at") == new.get("updated_at") == business_date and
                    new.get("supersedes") == old_rel and new.get("superseded_by") == "null",
                    "version/date/supersession mismatch")
            old_sources = validator.split_values(old["source_ids"])
            additions = item.get("source_additions", [])
            require(isinstance(additions, list) and all(isinstance(sid, str) and
                    validator.ID_RE.fullmatch(sid) for sid in additions) and
                    len(additions) == len(set(additions)) and not (set(additions) & set(old_sources)),
                    "invalid source additions: " + kid)
            new_sources = validator.split_values(new["source_ids"])
            require(new_sources == old_sources + additions,
                    "source additions mismatch: " + kid)
            for field in validator.REQUIRED_FRONTMATTER:
                if field not in {"version", "generated_at", "updated_at", "supersedes",
                                 "superseded_by", "source_ids", "source_ref"}:
                    require(old.get(field) == new.get(field), "metadata drift: " + kid + ":" + field)
            require(new["source_ref"] == old["source_ref"] or
                    (additions and new["source_ref"] in {
                        one(rows["SOURCE_INDEX.md"], source_id=sid)["relative_path"]
                        for sid in additions}), "source_ref drift: " + kid)
            kr = one(rows["KNOWLEDGE_INDEX.md"], knowledge_id=kid)
            vr = one(rows["VERSION_INDEX.md"], knowledge_id=kid, version=old["version"])
            require(kr["current_file"] == old_rel and kr["current_version"] == old["version"] and
                    kr["status"] == "review" and
                    kr["source_ids"] == ", ".join(old_sources),
                    "knowledge index current drift: " + kid)
            require(vr["file"] == old_rel and vr["is_current"] == "true" and
                    vr["superseded_by"] == "null" and
                    not any(row["knowledge_id"] == kid and row["version"] == new["version"]
                            for row in rows["VERSION_INDEX.md"]), "version index collision/drift: " + kid)
            for sid in new_sources:
                sr = one(rows["SOURCE_INDEX.md"], source_id=sid)
                source_rel = sr["relative_path"]
                require(sr["access_tier"] == requested_tier and sr["sha256"].removeprefix("sha256:") ==
                        sha(original[asset_rel + "/" + source_rel]), "source index drift: " + sid)
                linked = validator.split_values(sr["linked_knowledge_ids"])
                if sid in additions:
                    require(kid not in linked, "source already linked: " + sid)
                    require((sid,) not in source_changes, "source addition reused in batch: " + sid)
                    source_changes[(sid,)] = {"linked_knowledge_ids": ", ".join(linked + [kid])}
                else:
                    require(kid in linked, "old source link missing: " + sid)
            knowledge_changes[(kid,)] = {"current_version": new["version"], "current_file": new_rel,
                                          "source_ids": ", ".join(new_sources)}
            version_changes[(kid, old["version"])] = {"superseded_by": new_rel, "is_current": "false"}
            version_additions[(kid, old["version"])] = {
                "knowledge_id": kid, "version": new["version"], "file": new_rel,
                "generated_at": business_date, "updated_at": business_date,
                "supersedes": old_rel, "superseded_by": "null", "is_current": "true"}
            for tag in validator.split_values(old["tags"]):
                tr = one(rows["TAG_INDEX.md"], tag=tag)
                ids_in_tag = validator.split_values(tr["knowledge_ids"])
                files = validator.split_values(tag_changes.get((tag,), {}).get("current_files", tr["current_files"]))
                require(len(ids_in_tag) == len(files) and ids_in_tag.count(kid) == 1 and
                        files[ids_in_tag.index(kid)] == old_rel, "tag index drift: " + tag)
                files[ids_in_tag.index(kid)] = new_rel
                tag_changes[(tag,)] = {"current_files": ", ".join(files), "updated_at": business_date}
            full_old, full_new = asset_rel + "/" + old_rel, asset_rel + "/" + new_rel
            require(not any(matches_glob(full_old, glob) for glob in excludes) and
                    any(matches_glob(full_old, glob) for glob in marker["metadata_globs"]),
                    "old document already excluded or not collected")
            require(not any(matches_glob(full_new, glob) for glob in excludes),
                    "new document excluded")
            selected_old_paths.append(full_old)
            require(kid in expected_docs and expected_docs[kid]["asset_path"] == asset_rel and
                    expected_docs[kid]["document_path"] == full_old and
                    expected_docs[kid]["status"] == "review" and
                    expected_docs[kid]["access_tier"] == requested_tier,
                    "global current drift: " + kid)
            expected_docs[kid]["document_path"] = full_new
            expected_docs[kid]["source_ids"] = new_sources
            expected_docs[kid]["source_ref"] = new["source_ref"]
            found = [row for row in expected_versions if row["knowledge_id"] == kid and
                     row["version"] == old["version"] and row["file"] == old_rel and
                     row["asset_path"] == asset_rel and row["is_current"] == "true"]
            require(len(found) == 1, "global old version drift: " + kid)
            found[0].update({"superseded_by": new_rel, "is_current": "false"})
            expected_versions.append({"asset_path": asset_rel, **version_additions[(kid, old["version"])]})
        for name, edits, keys in (("KNOWLEDGE_INDEX.md", knowledge_changes, ("knowledge_id",)),
                                  ("SOURCE_INDEX.md", source_changes, ("source_id",)),
                                  ("VERSION_INDEX.md", version_changes, ("knowledge_id", "version")),
                                  ("TAG_INDEX.md", tag_changes, ("tag",))):
            rel = gov_rel + name
            if not edits:
                continue
            text = rewrite(original[rel].decode("utf-8"), name, edits, keys)
            if name == "VERSION_INDEX.md":
                text = insert_versions(text, version_additions)
            changes[rel] = text.encode("utf-8")
    marker["exclude_globs"] = excludes + selected_old_paths
    changes[MARKER] = (json.dumps(marker, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    expected_versions.sort(key=lambda row: (row["knowledge_id"].encode("utf-8"), row["version"]))
    with tempfile.TemporaryDirectory(prefix="paishu-review-batch-") as temp:
        overlay = Path(temp) / "knowledge-retrieval"
        overlay.mkdir()
        for asset in validator.discover_assets(root):
            asset_rel = asset.relative_to(root)
            for zone in validator.ZONE_NAMES:
                shutil.copytree(asset / zone, overlay / asset_rel / zone, copy_function=clone_file)
        for rel, data in changes.items():
            if rel != MARKER:
                # The overlay uses hardlinks for speed. Break the link before
                # writing, so dry-run cannot modify the original knowledge root.
                destination = overlay / rel
                destination.unlink()
                destination.write_bytes(data)
        for asset_rel in groups:
            issues, _ = validator.validate_asset(overlay / asset_rel, overlay, date.fromisoformat(business_date))
            require(not issues, "asset validation failed: " + "; ".join(issues[:4]))
        after = builder.build_records(overlay, business_date)
        require(after["documents"] == [expected_docs[row["knowledge_id"]] for row in prior["documents"]] and
                after["sources"] == prior["sources"] and after["tags"] == prior["tags"] and
                after["versions"] == expected_versions,
                "global document/source/tag/version drift beyond selected revisions")
        for field in ("schema_version", "mutation_authority", "asset_count", "document_count", "source_count", "index_count"):
            require(after[field] == prior[field], "global invariant drift: " + field)
        generated = Path(temp) / "generated"
        generated.mkdir()
        builder.write_catalog(generated, after)
        for name in OUTPUTS:
            rel = GLOBAL + "/" + name
            data = regular(generated / name)
            if data != original[rel]:
                changes[rel] = data
    return original, changes, {"knowledge_ids": sorted(ids), "asset_count": len(groups),
                               "changed_paths": sorted(changes), "catalog_digest": builder.digest(after)}


def execute(root: Path, manifest: dict, *, apply: bool = False) -> dict:
    original, changes, info = precompute(root, manifest)
    if not apply:
        return {"ok": True, "mode": "dry_run", **info, "source_changed": False,
                "vector_changed": False}
    written: list[str] = []
    try:
        for rel, data in original.items():
            require(regular(ensure_parents(root, rel)) == data, "prestate changed before write: " + rel)
        for rel, data in changes.items():
            require(regular(ensure_parents(root, rel)) == original[rel],
                    "prestate changed during transaction: " + rel)
            atomic(ensure_parents(root, rel), data)
            written.append(rel)
        after = builder.build_records(root, manifest["business_date"])
        require(builder.digest(after) == info["catalog_digest"], "post-write catalog drift")
        for rel, data in changes.items():
            require(regular(ensure_parents(root, rel)) == data, "post-write byte drift: " + rel)
        return {"ok": True, "mode": "applied", **info, "source_changed": False,
                "vector_changed": False}
    except Exception as exc:
        failures = []
        for rel in reversed(written):
            try:
                require(regular(ensure_parents(root, rel)) == changes[rel],
                        "written target changed before rollback: " + rel)
                atomic(ensure_parents(root, rel), original[rel])
            except Exception as rollback_exc:
                failures.append(rel + ": " + str(rollback_exc))
        if failures:
            raise BatchError("transaction failed; rollback incomplete: " + "; ".join(failures)) from exc
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--expected-prestate", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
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
