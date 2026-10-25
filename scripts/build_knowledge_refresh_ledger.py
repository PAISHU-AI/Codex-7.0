#!/usr/bin/env python3
"""Build the read-only deterministic Phase 0 knowledge refresh ledger."""
from __future__ import annotations
import argparse, datetime as dt, fnmatch, hashlib, json, os, re, sys, tempfile, unicodedata
from pathlib import Path, PurePosixPath
from typing import Any

SCHEMA = "paishu/knowledge-refresh-ledger-v1"
TEXT_SUFFIXES = {
    ".md",
    ".py",
    ".json",
    ".jsonl",
    ".yml",
    ".yaml",
    ".toml",
    ".sh",
    ".js",
    ".mjs",
    ".ts",
    ".tsx",
}
SCAN_ROOTS = ("scripts", "services", "docs/knowledge", "portable-runtime/.codex/skills")
SCAN_EXCLUDED = {
    ".git",
    "__pycache__",
    "node_modules",
    "vendor",
    "cache",
    "caches",
    "tests",
    "fixtures",
    "memory",
    "vector-publish",
    "audit",
    "audits",
    "history",
    "evidence",
    "archive",
    "archives",
}
KNOWN_FILES = {
    "README.md",
    "metadata.yml",
    "metadata.yaml",
    "governance.md",
    "GOVERNANCE.md",
}
KNOWN_DIRS = {
    "source",
    "kb",
    "governance",
    "00_知识源文件_SOURCE",
    "10_知识文档_KB",
    "20_治理索引_GOVERNANCE",
    ".git",
}
STANDARD = frozenset(
    {
        "02_SOP/client-materials-intake",
        "06_RESEARCH/building-second-brain-methodology",
        "06_RESEARCH/business-format-and-value-chain-boundary",
        "06_RESEARCH/lijigang-prompt-system",
        "06_RESEARCH/paishu-business-methodology",
        "06_RESEARCH/waic-2026-ai-industry-trends",
        "09_RAG_MATERIALS/paishu-2026-ai-content-topic-library",
        "10_GOVERNANCE/knowledge-base-architecture",
    }
)
SELF_REFERENCE_EXCEPTION = frozenset(
    {
        "02_SOP/ecommerce-operations-playbook",
        "04_PRODUCTS/ecommerce-product-intake-template",
        "05_CASES/ecommerce-simulation-case-library",
        "06_RESEARCH/ecommerce-operating-system",
        "07_POLICIES/ecommerce-compliance-reference",
        "08_TECH_INTERFACES/ecommerce-metrics-event-schema",
        "09_RAG_MATERIALS/ecommerce-operations-hub",
        "09_RAG_MATERIALS/paishu-memory",
    }
)
SOURCE_PROVENANCE_EXCEPTION = frozenset(
    {"06_RESEARCH/fde-industry-observation-practice-2026"}
)
BASELINE = {
    "assets": 91,
    "source_files": 260,
    "kb_files": 765,
    "A_simple": 46,
    "B_standard": 8,
    "C_exception": 37,
    "manifest_rows": 91,
}


class LedgerError(Exception):
    pass


def nfc(value: str) -> str:
    return unicodedata.normalize("NFC", PurePosixPath(value).as_posix())


def cjson(value: Any) -> str:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    )


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def scalar(v: str) -> Any:
    """Deliberately bounded scalar grammar; never guess complex YAML values."""
    v = v.strip()
    if not v or v.lower() in {"null", "~"}:
        return None
    if v.startswith('"'):
        try:
            return json.loads(v)
        except ValueError as exc:
            raise ValueError("unsupported_double_quoted_scalar") from exc
    if v.startswith("'"):
        if not v.endswith("'") or re.search(r"(?<!')'(?!')", v[1:-1]):
            raise ValueError("invalid_single_quote")
        return v[1:-1].replace("''", "'")
    if v.startswith("["):
        if not v.endswith("]"):
            raise ValueError("unclosed_flow_sequence")
        inner = v[1:-1].strip()
        if not inner:
            return []
        # Only flat scalar sequences: quoted commas are preserved.
        parts, start, quote, escaped = [], 0, None, False
        for i, char in enumerate(inner):
            if quote:
                if escaped:
                    escaped = False
                elif quote == '"' and char == "\\":
                    escaped = True
                elif char == quote:
                    quote = None
            elif char in "\"'":
                quote = char
            elif char in "[]{}":
                raise ValueError("nested_flow_collection")
            elif char == ",":
                parts.append(inner[start:i].strip())
                start = i + 1
        if quote:
            raise ValueError("unclosed_flow_quote")
        parts.append(inner[start:].strip())
        if any(not part for part in parts):
            raise ValueError("empty_flow_item")
        return [scalar(part) for part in parts]
    if v.startswith(("{", "|", ">", "&", "*", "!", "@", "`")) or re.search(
        r":\s|\s+#", v
    ):
        raise ValueError("unsupported_yaml_scalar_construct")
    if v.lower() in {"true", "false"}:
        return v.lower() == "true"
    return v


def parse_yaml_subset(text: str, kind: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Read bounded block maps/lists, including manifest mapping rows explicitly.

    Unsupported lines invalidate their entire top-level field. Nested maps and
    indentless sequences are supported; aliases, tags, multiline/flow maps,
    duplicate keys, tabs and unrecognized syntax are reported with line evidence.
    """
    if kind not in {"metadata", "manifest"}:
        raise ValueError("unknown YAML kind")
    warnings = []
    tokens = []
    top = None
    invalid = set()
    for no, raw in enumerate(text.lstrip("\ufeff").splitlines(), 1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        body = raw.strip()
        if indent == 0 and re.match(r"[\w.-]+:", body):
            top = body.split(":", 1)[0]
        if "\t" in raw:
            warnings.append({"line": no, "field": top, "construct": "tab_indentation"})
            invalid.add(top)
            continue
        tokens.append((indent, body, no, top))

    def warn(token, reason):
        warnings.append({"line": token[2], "field": token[3], "construct": reason})
        invalid.add(token[3])

    def value(s, t):
        try:
            return scalar(s)
        except ValueError as exc:
            warn(t, str(exc))
            return None

    def mapping_pair(s, t):
        m = re.fullmatch(r"([\w.-]+):(?:\s+(.*))?", s)
        if not m:
            warn(t, "unsupported_mapping_syntax")
            return None, None
        return m[1], m[2] or ""

    def parse_block(i, level, depth=0):
        if depth > 12:
            raise LedgerError("YAML nesting exceeds bounded depth")
        is_list = tokens[i][1].startswith("- ")
        out = [] if is_list else {}
        while i < len(tokens):
            t = tokens[i]
            indent, body, _, _ = t
            if indent < level:
                break
            if indent != level:
                warn(t, "unexpected_indentation")
                i += 1
                continue
            if body.startswith("- ") != is_list:
                break
            if is_list:
                body = body[2:].strip()
                if re.match(r"[\w.-]+:(?:\s|$)", body):
                    key, v = mapping_pair(body, t)
                    item = {key: value(v, t)} if key else {}
                    i += 1
                    if i < len(tokens) and tokens[i][0] > level:
                        rest, i = parse_block(i, tokens[i][0], depth + 1)
                        if not v:
                            warn(t, "unsupported_list_item_nested_mapping")
                        elif not isinstance(rest, dict):
                            warn(t, "manifest_row_continuation_not_mapping")
                        else:
                            for k, val in rest.items():
                                if k in item:
                                    warn(t, "duplicate_manifest_field")
                                item[k] = val
                    out.append(item)
                    continue
                out.append(value(body, t))
                i += 1
                continue
            key, v = mapping_pair(body, t)
            i += 1
            if key is None:
                continue
            if key in out:
                warn(t, "duplicate_key")
            if v:
                out[key] = value(v, t)
            elif i < len(tokens) and (
                tokens[i][0] > level
                or (tokens[i][0] == level and tokens[i][1].startswith("- "))
            ):
                out[key], i = parse_block(i, tokens[i][0], depth + 1)
            else:
                out[key] = None
        return out, i

    if tokens:
        result, end = parse_block(0, 0)
        for t in tokens[end:]:
            warn(t, "unparsed_yaml")
        if not isinstance(result, dict):
            result = {}
            warn(tokens[0], "top_level_not_mapping")
    else:
        result = {}
    for key in invalid:
        result.pop(key, None)
    if kind == "metadata":
        scalar_fields = {
            "id",
            "title",
            "category",
            "genre",
            "status",
            "access_tier",
            "owner",
            "last_reviewed",
        }
        for key in scalar_fields | {"source_ref"}:
            value = result.get(key)
            valid = value is None or isinstance(value, str)
            if key in {"source_ref", "owner"} and isinstance(value, list):
                valid = all(isinstance(item, str) for item in value)
            if not valid:
                token = next(t for t in tokens if t[3] == key)
                warn(token, "unsupported_required_field_type")
                result.pop(key, None)
    warnings.sort(key=lambda r: (r["line"], str(r["field"]), r["construct"]))
    return result, {
        "parse_status": "unsupported" if warnings else "supported",
        "unsupported_yaml_constructs": warnings,
    }


def walk(root: Path) -> tuple[list[Path], list[str], list[str]]:
    files = []
    ignored = []
    links = []

    def fail_on_walk_error(error: OSError) -> None:
        location = getattr(error, "filename", None) or str(root)
        raise LedgerError(f"cannot inventory path: {location}: {error}") from error

    for base, dirs, names in os.walk(
        root, followlinks=False, onerror=fail_on_walk_error
    ):
        here = Path(base)
        keep = []
        for name in sorted(dirs):
            p = here / name
            if p.is_symlink():
                links.append(nfc(p.relative_to(root).as_posix()) + "/")
            else:
                keep.append(name)
        dirs[:] = keep
        for name in sorted(names):
            p = here / name
            rel = nfc(p.relative_to(root).as_posix())
            if p.is_symlink():
                links.append(rel)
            elif name == ".DS_Store":
                ignored.append(rel)
            elif p.is_file():
                files.append(p)
    return (
        files,
        sorted(ignored, key=lambda value: value.encode()),
        sorted(links, key=lambda value: value.encode()),
    )


def within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def has_symlink(path: Path) -> bool:
    """Check lexical components before resolving; includes dangling symlinks."""
    return any(p.is_symlink() for p in (path, *path.parents))


def bounded_path(root: Path, relative: str) -> Path:
    if Path(relative).is_absolute():
        raise LedgerError("absolute path in root configuration")
    path = Path(os.path.abspath(root / relative))
    if not within(path, root) or has_symlink(path):
        raise LedgerError("path escapes root or traverses symlink: " + relative)
    return path


def validate_root(arg: Path) -> tuple[Path, dict[str, Any]]:
    raw = arg.expanduser()
    if has_symlink(raw.absolute()):
        raise LedgerError("knowledge root cannot traverse a symlink")
    try:
        root = raw.resolve(strict=True)
    except OSError as e:
        raise LedgerError("knowledge root must exist") from e
    marker = root / ".paishu-knowledge-root.json"
    if not root.is_dir() or marker.is_symlink() or not marker.is_file():
        raise LedgerError("root and non-symlink marker are required")
    try:
        config = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise LedgerError("root marker must be JSON") from e
    if (
        not isinstance(config, dict)
        or not isinstance(config.get("metadata_globs"), list)
        or not config["metadata_globs"]
        or not isinstance(config.get("exclude_globs", []), list)
    ):
        raise LedgerError("root marker metadata globs invalid")
    if (
        config.get("schema_version") != "paishu/local-knowledge-root-v1"
        or not isinstance(config.get("id"), str)
        or not config["id"]
    ):
        raise LedgerError("root marker identity/schema invalid")
    for glob in config["metadata_globs"] + config.get("exclude_globs", []):
        if (
            not isinstance(glob, str)
            or not glob
            or Path(glob).is_absolute()
            or ".." in Path(glob).parts
        ):
            raise LedgerError("invalid marker glob")
    if not isinstance(config.get("vector_projections", []), list):
        raise LedgerError("vector projections must be list")
    return root, config


def match(path: str, glob: str) -> bool:
    return PurePosixPath(path).match(glob) or fnmatch.fnmatchcase(path, glob)


def metadata_paths(
    root: Path, config: dict[str, Any]
) -> tuple[list[Path], dict[str, list[str]]]:
    files, ignored, links = walk(root)
    out = []
    for p in files:
        rel = nfc(p.relative_to(root).as_posix())
        if (
            p.name in {"metadata.yml", "metadata.yaml"}
            and "10_知识文档_KB" not in p.relative_to(root).parts
            and not any(match(rel, g) for g in config.get("exclude_globs", []))
            and any(match(rel, g) for g in config["metadata_globs"])
        ):
            out.append(p)
    if len({p.parent for p in out}) != len(out):
        raise LedgerError("multiple legacy metadata files for one asset")
    return sorted(out, key=lambda p: nfc(p.relative_to(root).as_posix()).encode()), {
        "ignored_ds_store": ignored,
        "symlink_findings": links,
    }


def files_in(asset: Path, name: str) -> tuple[list[Path], list[str], list[str]]:
    p = asset / name
    if p.is_symlink():
        return [], [], [name + "/"]
    return walk(p) if p.is_dir() else ([], [], [])


def record(path: Path, asset: Path, role: str) -> dict[str, Any]:
    return {
        "relative_path": nfc(path.relative_to(asset).as_posix()),
        "role": role,
        "byte_size": path.stat().st_size,
        "sha256": sha(path),
    }


def tree_hash(rows: list[dict[str, Any]]) -> str:
    payload = [
        {k: r[k] for k in ("role", "relative_path", "byte_size", "sha256")}
        for r in rows
    ]
    payload.sort(key=lambda r: r["relative_path"].encode())
    return "sha256:" + hashlib.sha256(cjson(payload).encode()).hexdigest()


def sidecars(asset: Path) -> dict[str, list[str]]:
    dirs = []
    files = []
    for p in sorted(asset.iterdir(), key=lambda p: nfc(p.name).encode()):
        if p.is_symlink():
            files.append(nfc(p.name) + " [symlink]")
        elif p.is_dir() and p.name not in KNOWN_DIRS:
            dirs.append(nfc(p.name) + "/")
        elif p.is_file() and p.name not in KNOWN_FILES and p.name != ".DS_Store":
            files.append(nfc(p.name))
    return {"directories": dirs, "files": files}


def ext_counts(paths: list[Path]) -> dict[str, int]:
    x = {}
    for p in paths:
        x[p.suffix.lower() or "[no_extension]"] = (
            x.get(p.suffix.lower() or "[no_extension]", 0) + 1
        )
    return dict(sorted(x.items()))


def os2(metadata: dict[str, Any]) -> dict[str, bool]:
    present = lambda v: v not in (None, "", [], {})
    return {
        "knowledge_types": present(metadata.get("knowledge_types")),
        "effective_from": present(metadata.get("effective_from")),
        "effective_to_or_effective_until": present(metadata.get("effective_to"))
        or present(metadata.get("effective_until")),
        "related_ids": present(metadata.get("related_ids")),
    }


def vector_rows(
    root: Path, config: dict[str, Any]
) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    indexed = {}
    evidence = []
    for projection in config.get("vector_projections", []):
        if (
            not isinstance(projection, dict)
            or not isinstance(projection.get("manifest"), str)
            or not isinstance(projection.get("publish_root"), str)
        ):
            raise LedgerError("invalid vector projection")
        manifest = bounded_path(root, projection["manifest"])
        if manifest.is_symlink() or not manifest.is_file():
            raise LedgerError("vector manifest missing or symlink")
        parsed, status = parse_yaml_subset(
            manifest.read_text(encoding="utf-8"), "manifest"
        )
        status["path"] = nfc(manifest.relative_to(root).as_posix())
        evidence.append(status)
        if not isinstance(parsed.get("included", []), list):
            raise LedgerError("manifest included must be list")
        for idx, row in enumerate(parsed.get("included", []), 1):
            if (
                not isinstance(row, dict)
                or not isinstance(row.get("source_asset"), str)
                or not isinstance(row.get("file"), str)
            ):
                raise LedgerError(f"manifest row {idx} invalid")
            publish_root = bounded_path(root, projection["publish_root"])
            p = bounded_path(publish_root, row["file"])
            exists = p.is_file()
            actual = sha(p) if exists else None
            expected = row.get("publish_sha256")
            r = {
                "projection_id": projection.get("id"),
                "source_asset": nfc(row["source_asset"]),
                "status": row.get("status"),
                "retrieval_policy": row.get("retrieval_policy"),
                "publish_file": row["file"],
                "source_asset_sha256": row.get("source_asset_sha256"),
                "manifest_publish_sha256": expected,
                "actual_publish_sha256": actual,
                "publish_exists": exists,
                "publish_hash_matches_manifest": (
                    actual == expected if isinstance(expected, str) else False
                ),
            }
            indexed.setdefault(nfc(row["source_asset"]), []).append(r)
    for rows in indexed.values():
        rows.sort(key=lambda r: (str(r["projection_id"]), str(r["publish_file"])))
    return dict(sorted(indexed.items())), evidence


def source_refs(v: Any) -> list[str]:
    return (
        [x for x in v if isinstance(x, str)]
        if isinstance(v, list)
        else [v] if isinstance(v, str) else []
    )


def edges(root: Path, asset: Path, value: Any) -> list[dict[str, Any]]:
    out = []
    for original in source_refs(value):
        for raw in re.split(r";\s+", original):
            raw = raw.strip()
            edge = {
                "reference": raw,
                "original_reference": original,
                "resolution_state": "external_unresolved",
                "resolved_path": None,
            }
            if (
                not raw
                or "://" in raw
                or raw.startswith(("urn:", "doi:", "mailto:"))
                or Path(raw).is_absolute()
            ):
                out.append(edge)
                continue
            candidate = Path(os.path.abspath(asset / raw))
            if not within(candidate, root):
                edge["reason"] = "outside_registered_root"
            elif has_symlink(candidate):
                edge["reason"] = "symlink_not_followed"
            else:
                edge["resolved_path"] = nfc(candidate.relative_to(root).as_posix())
                rel = (
                    candidate.relative_to(asset).parts
                    if within(candidate, asset)
                    else ()
                )
                edge["resolution_state"] = (
                    "missing"
                    if not candidate.exists()
                    else (
                        "cross_asset"
                        if not rel
                        else (
                            "same_asset_source"
                            if rel[0] == "source"
                            else (
                                "same_asset_kb_self_reference"
                                if rel[0] == "kb"
                                else "external_unresolved"
                            )
                        )
                    )
                )
            out.append(edge)
    return out


def flags(
    path: str,
    sc: int,
    kc: int,
    nonmd: list[str],
    side: dict[str, list[str]],
    parse: str,
    has_self_reference: bool,
) -> list[str]:
    f = []
    if not sc:
        f.append("missing_independent_source")
    if not kc:
        f.append("missing_legacy_kb")
    if nonmd:
        f.append("non_markdown_kb")
    if side["directories"] or side["files"]:
        f.append("sidecar_carrier")
    if sc > 10 or kc > 10:
        f.append("large_corpus")
    if parse != "supported":
        f.append("unsupported_yaml")
    if path in {
        "06_RESEARCH/zk-skills-methods-20260809",
        "10_GOVERNANCE/zk-skills-intake-20260809",
    }:
        f.append("cross_asset_relationship")
    if path == "09_RAG_MATERIALS/ai-self-media":
        f.append("shared_source_family")
    if has_self_reference and path in SELF_REFERENCE_EXCEPTION:
        f.append("legacy_kb_self_reference_requires_split")
    if path in SOURCE_PROVENANCE_EXCEPTION:
        f.append("derived_source_provenance_requires_review")
    return f


def classify(path: str, sc: int, kc: int, f: list[str]) -> tuple[str, str]:
    if set(f) - {"sidecar_carrier", "legacy_kb_self_reference_requires_split"}:
        return "C_exception", "exception flags require isolated migration design"
    if path in STANDARD and sc >= 1 and 1 <= kc <= 10:
        return (
            "B_standard",
            "frozen-plan bounded multi-source or multi-document work unit",
        )
    if f:
        return "C_exception", "exception flags require isolated migration design"
    if 1 <= sc <= 2 and 1 <= kc <= 2:
        return "A_simple", "bounded 1:1, 1:2, 2:1, or 2:2 legacy layout"
    return "C_exception", "outside frozen simple and standard criteria"


def jd(category: str | None, genre: str | None, title: str | None) -> dict[str, Any]:
    # Legacy category and all path/publish numbers are intentionally unused.
    text = ((genre or "") + " " + (title or "")).casefold()
    rules = [
        (
            "JD-INTERFACE-91",
            "90",
            "91",
            (
                "事件口径",
                "事件模式",
                "指标字典",
                "数据契约",
                "event-schema",
                "technical-contract",
            ),
        ),
        (
            "JD-KNOWLEDGE-GOV-92",
            "90",
            "92",
            (
                "知识库架构",
                "知识库治理",
                "knowledge-governance",
                "knowledge-base-architecture",
            ),
        ),
        (
            "JD-RUNTIME-GOV-93",
            "90",
            "93",
            (
                "agent 与 skill",
                "agent和skill",
                "agent/skill",
                "skill 架构",
                "skill生命周期",
                "agent-skill-governance",
            ),
        ),
        (
            "JD-PROJECTION-95",
            "90",
            "95",
            ("向量发布", "检索投影", "vector-publish", "retrieval-projection"),
        ),
        (
            "JD-PRODUCT-12",
            "10",
            "12",
            (
                "产品资料模板",
                "产品资料与卖点",
                "product-intake-template",
                "product-service-offer",
            ),
        ),
        (
            "JD-SERVICE-53",
            "50",
            "53",
            ("学员支持", "服务常见问题", "learner-support", "service-faq"),
        ),
    ]
    hits = [r for r in rules if any(word in text for word in r[3])]
    reason = (
        "no unambiguous content-owner semantic rule"
        if not hits
        else "multiple semantic homes match; owner review required"
    )
    result = {
        "jd_area": None,
        "jd_category": None,
        "jd_entry": None,
        "genre": genre or None,
        "mapping_confidence": "manual_review",
        "rule_id": None,
        "rule_ids": [r[0] for r in hits],
        "mapping_basis": reason,
        "manual_review_reason": reason,
        "rule_references": [
            "docs/knowledge/ip-personal-knowledge-architecture-v2.md",
            "docs/knowledge/existing-knowledge-markdown-first-refresh-plan.md",
        ],
    }
    if len(hits) == 1:
        rule = hits[0]
        matched = [word for word in rule[3] if word in text]
        result.update(
            jd_area=rule[1],
            jd_category=rule[2],
            mapping_confidence="medium",
            rule_id=rule[0],
            mapping_basis="explicit title/genre semantics: " + ", ".join(matched),
            manual_review_reason=None,
        )
    return result


def proposal(path: str, complexity: str, dep: list[dict[str, Any]]) -> dict[str, Any]:
    rel = []
    for edge in dep:
        if edge["resolution_state"] == "same_asset_kb_self_reference":
            rel.append(
                {
                    "type": "legacy_kb_self_reference",
                    "reference": edge["reference"],
                    "status": "manual_review",
                }
            )
        if edge["resolution_state"] == "cross_asset":
            rel.append(
                {
                    "type": "cross_asset_source_provenance",
                    "reference": edge["reference"],
                    "status": "manual_review",
                }
            )
    return {
        "proposed_knowledge_id": None,
        "proposed_record_id": None,
        "id_status": "manual_review",
        "id_reason": "stable IDs require reviewed topic and scope",
        "typed_relationship_proposals": rel,
        "migration_batch_id": "W0-"
        + complexity.split("_")[0]
        + "-"
        + hashlib.sha256(path.encode()).hexdigest()[:12],
    }


def consumer_inventory(
    project: Path, root: Path
) -> tuple[list[tuple[str, list[str]]], list[str]]:
    """Read the fixed, small active-consumer scope once per ledger."""
    rows = []
    excluded = []
    for rr in SCAN_ROOTS:
        base = project / rr
        if not base.is_dir() or has_symlink(base):
            continue
        for p in walk(base)[0]:
            rel = nfc(p.relative_to(project).as_posix())
            parts = set(p.relative_to(project).parts)
            if (
                parts & SCAN_EXCLUDED
                or any(
                    re.search(
                        r"(?:^|[-_])(audit|history|evidence|cache|vendor)(?:[-_]|$)",
                        part,
                        re.I,
                    )
                    for part in parts
                )
                or p.suffix.lower() not in TEXT_SUFFIXES
                or within(p, root)
            ):
                excluded.append(rel)
                continue
            try:
                lines = unicodedata.normalize(
                    "NFC", p.read_text(encoding="utf-8")
                ).splitlines()
            except UnicodeDecodeError:
                excluded.append(rel + " [non_utf8]")
                continue
            if any("\x00" in line for line in lines):
                excluded.append(rel + " [binary]")
                continue
            rows.append((rel, lines))
    return sorted(rows, key=lambda r: r[0].encode()), sorted(
        set(excluded), key=lambda s: s.encode()
    )


def consumers(
    path: str,
    dep: list[dict[str, Any]],
    inventory: list[tuple[str, list[str]]],
    excluded: list[str],
) -> dict[str, Any]:
    terms = sorted({path, *[x["resolved_path"] for x in dep if x.get("resolved_path")]})
    hits = []
    patterns = {
        term: re.compile(r"(?<![\w.\-])" + re.escape(term) + r"(?![\w.\-/])")
        for term in terms
    }
    for rel, lines in inventory:
        for no, line in enumerate(lines, 1):
            for term in terms:
                if term in line and patterns[term].search(line):
                    hits.append(
                        {"consumer_file": rel, "line": no, "matched_value": term}
                    )
    return {"matches": hits, "scan_summary_ref": "active_consumer_scan"}


def algorithm() -> dict[str, str]:
    return {
        "file_digest": "sha256 of real file bytes",
        "path_normalization": "Unicode NFC POSIX paths sorted by UTF-8 byte order",
        "tree_digest": "sha256 of canonical JSON newline-terminated rows: role, relative_path, byte_size, sha256",
        "canonical_json": "sorted keys, UTF-8, compact separators, allow_nan=false, one terminal newline",
        "ledger_digest": "sha256 of canonical JSON with ledger_digest omitted",
        "symlinks": "reported and never followed",
        "ds_store": "excluded from counts/digests and reported as ignored",
    }


def asset_files(
    asset: Path, asset_roots: set[Path]
) -> tuple[list[dict[str, Any]], list[str], list[str]]:
    """Every asset-owned file, including README/governance/sidecars.

    Independently registered descendant assets are inventoried in their own rows.
    """
    files, ignored, links = walk(asset)
    children = [p for p in asset_roots if p != asset and within(p, asset)]

    def owned(p):
        return not any(within(p, child) for child in children)

    rows = []
    for p in files:
        if not owned(p):
            continue
        rel = p.relative_to(asset)
        first = rel.parts[0]
        if first == "source":
            role = "source"
        elif first == "kb":
            role = "kb_markdown" if p.suffix.lower() == ".md" else "kb_non_markdown"
        elif p.name in {"metadata.yml", "metadata.yaml"} and p.parent == asset:
            role = "metadata"
        elif rel.as_posix() == "README.md":
            role = "readme"
        elif first in {"governance", "20_治理索引_GOVERNANCE"} or p.name in {
            "governance.md",
            "GOVERNANCE.md",
        }:
            role = "governance"
        else:
            role = "sidecar"
        rows.append(record(p, asset, role))
    rows.sort(key=lambda row: row["relative_path"].encode())
    if len({r["relative_path"] for r in rows}) != len(rows):
        raise LedgerError("Unicode normalization collision in asset: " + asset.name)
    return (
        rows,
        sorted(ignored, key=lambda x: x.encode()),
        sorted(links, key=lambda x: x.encode()),
    )


def build_ledger(root_arg: Path, business_date: str) -> dict[str, Any]:
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", business_date):
            raise ValueError()
        dt.date.fromisoformat(business_date)
    except ValueError as e:
        raise LedgerError("business date must be YYYY-MM-DD") from e
    root, config = validate_root(root_arg)
    project = root.parent
    vectors, vec_parse = vector_rows(root, config)
    meta, root_find = metadata_paths(root, config)
    inventory, scan_excluded = consumer_inventory(project, root)
    assets = []
    asset_roots = {mp.parent for mp in meta}
    for mp in meta:
        asset = mp.parent
        path = nfc(asset.relative_to(root).as_posix())
        md, parse = parse_yaml_subset(mp.read_text(encoding="utf-8"), "metadata")
        parse["path"] = nfc(mp.relative_to(root).as_posix())
        src, _, _ = files_in(asset, "source")
        kb, _, _ = files_in(asset, "kb")
        nonmd = [
            nfc(p.relative_to(asset).as_posix())
            for p in kb
            if p.suffix.lower() != ".md"
        ]
        side = sidecars(asset)
        dep = edges(root, asset, md.get("source_ref"))
        f = flags(
            path,
            len(src),
            len(kb),
            nonmd,
            side,
            parse["parse_status"],
            any(e["resolution_state"] == "same_asset_kb_self_reference" for e in dep),
        )
        cls, why = classify(path, len(src), len(kb), f)
        rows, ignored, links = asset_files(asset, asset_roots)
        for warning in parse["unsupported_yaml_constructs"]:
            warning["file"] = parse["path"]
        if links:
            f.append("symlink_not_followed")
            cls, why = classify(path, len(src), len(kb), f)
        assets.append(
            {
                "asset_path": path,
                "project_relative_path": nfc(
                    root.relative_to(project).as_posix() + "/" + path
                ),
                "metadata": {
                    key: md.get(key)
                    for key in (
                        "id",
                        "title",
                        "status",
                        "access_tier",
                        "owner",
                        "last_reviewed",
                        "source_ref",
                    )
                },
                "metadata_parse": parse,
                "counts": {
                    "source_files": len(src),
                    "kb_files": len(kb),
                    "kb_markdown_files": len(kb) - len(nonmd),
                },
                "files": rows,
                "asset_tree_sha256": tree_hash(rows),
                "source_extension_counts": ext_counts(src),
                "non_markdown_kb_files": sorted(nonmd, key=lambda x: x.encode()),
                "missing_source": not src,
                "missing_kb": not kb,
                "sidecars": side,
                "knowledge_os_2_field_presence": os2(md),
                "ignored_ds_store": ignored,
                "symlink_findings": links,
                "dependency_edges": dep,
                "vector_publish_rows": vectors.get(path, []),
                "complexity": {"class": cls, "flags": f, "rationale": why},
                "jd_mapping": jd(md.get("category"), md.get("genre"), md.get("title")),
                "proposals": proposal(path, cls, dep),
                "active_consumer_references": consumers(
                    path, dep, inventory, scan_excluded
                ),
            }
        )
    assets.sort(key=lambda x: x["asset_path"].encode())
    known = {x["asset_path"] for x in assets}
    summary = {
        "assets": len(assets),
        "source_files": sum(x["counts"]["source_files"] for x in assets),
        "kb_files": sum(x["counts"]["kb_files"] for x in assets),
        "A_simple": sum(x["complexity"]["class"] == "A_simple" for x in assets),
        "B_standard": sum(x["complexity"]["class"] == "B_standard" for x in assets),
        "C_exception": sum(x["complexity"]["class"] == "C_exception" for x in assets),
        "manifest_rows": sum(len(v) for v in vectors.values()),
    }
    drift = [
        {"metric": k, "expected": v, "actual": summary[k]}
        for k, v in BASELINE.items()
        if summary[k] != v
    ]
    if len(known) != len(assets):
        raise LedgerError("Unicode-normalized asset path collision")
    missing = [x["asset_path"] for x in assets if not x["vector_publish_rows"]]
    orphan = [
        {"source_asset": k, "rows": v} for k, v in vectors.items() if k not in known
    ]
    failures = []
    for a in assets:
        if a["metadata_parse"]["parse_status"] != "supported":
            failures.append(
                {"kind": "metadata_parse_failure", "path": a["metadata_parse"]["path"]}
            )
    for status in vec_parse:
        for warning in status["unsupported_yaml_constructs"]:
            warning["file"] = status["path"]
        if status["parse_status"] != "supported":
            failures.append({"kind": "manifest_parse_failure", "path": status["path"]})
    for path, rows in vectors.items():
        for row in rows:
            if not row["publish_hash_matches_manifest"]:
                failures.append(
                    {
                        "kind": "publish_hash_mismatch",
                        "source_asset": path,
                        "publish_file": row["publish_file"],
                    }
                )
    if config.get("vector_projections") and (missing or orphan):
        failures.append({"kind": "vector_mapping_incomplete"})
    ledger = {
        "schema_version": SCHEMA,
        "business_date": business_date,
        "planning_references": [
            "docs/knowledge/existing-knowledge-markdown-first-refresh-plan.md",
            "docs/knowledge/ip-personal-knowledge-architecture-v2.md",
        ],
        "mutation_authority": False,
        "boundaries": [
            "no_migration",
            "no_provider_or_network",
            "no_vector_mutation",
            "no_cleanup_or_delete",
        ],
        "hash_algorithms": algorithm(),
        "root_findings": root_find,
        "vector_manifest_parse": vec_parse,
        "summary": summary,
        "baseline": {
            "expected": BASELINE,
            "baseline_match": not drift,
            "baseline_drift": drift,
        },
        "vector_reconciliation": {
            "asset_without_manifest_rows": missing,
            "manifest_rows_without_asset": orphan,
            "source_asset_hash_comparison": "reported only: legacy manifest tree algorithm is not asserted equal to the new ledger algorithm",
        },
        "active_consumer_scan": {
            "scan_scope": list(SCAN_ROOTS),
            "allowed_text_extensions": sorted(TEXT_SUFFIXES),
            "excluded_directory_names": sorted(SCAN_EXCLUDED),
            "scanned_files": [row[0] for row in inventory],
            "excluded_files": scan_excluded,
        },
        "integrity_failures": failures,
        "assets": assets,
    }
    ledger["ledger_digest"] = (
        "sha256:" + hashlib.sha256(cjson(ledger).encode()).hexdigest()
    )
    return ledger


def markdown(ledger: dict[str, Any]) -> str:
    s = ledger["summary"]
    lines = (
        [
            "# PAISHU Knowledge Refresh Ledger",
            "",
            f"- Schema: `{ledger['schema_version']}`",
            f"- Business date: `{ledger['business_date']}`",
            "- Mutation authority: `false`",
            "- Boundary: no migration, provider/network, vector mutation, cleanup, delete, move, or rename.",
            "",
            "## Deterministic algorithms",
            "",
        ]
        + [f"- `{k}`: {v}" for k, v in ledger["hash_algorithms"].items()]
        + [
            "",
            "## Summary",
            "",
            f"- Assets/source/KB: {s['assets']} / {s['source_files']} / {s['kb_files']}",
            f"- Complexity A/B/C: {s['A_simple']} / {s['B_standard']} / {s['C_exception']}",
            f"- Manifest rows: {s['manifest_rows']}",
            f"- Baseline match: `{ledger['baseline']['baseline_match']}`",
            "",
            "## Assets",
            "",
            "| Asset | ID | Source | KB | Class | JD rule |",
            "|---|---|---:|---:|---|---|",
        ]
    )
    lines[7:7] = [
        "- References: "
        + ", ".join(f"`{ref}`" for ref in ledger["planning_references"])
    ]

    def safe(value):
        return str(value).replace("|", "&#124;").replace("\n", " ")

    for a in ledger["assets"]:
        lines.append(
            f"| `{safe(a['asset_path'])}` | `{safe(a['metadata']['id'])}` | {a['counts']['source_files']} | {a['counts']['kb_files']} | `{a['complexity']['class']}` | `{a['jd_mapping']['rule_id'] or 'manual_review'}` |"
        )
    for a in ledger["assets"]:
        lines += [
            "",
            f"## `{a['asset_path']}`",
            "",
            f"- Tree SHA-256: `{a['asset_tree_sha256']}`",
            f"- Complexity: `{a['complexity']['class']}` — {a['complexity']['rationale']}",
            f"- Flags: {', '.join(a['complexity']['flags']) or 'none'}",
            f"- Dependency edges: `{cjson(a['dependency_edges']).strip()}`",
            f"- Proposals: `{cjson(a['proposals']).strip()}`",
            f"- Vector rows: `{cjson(a['vector_publish_rows']).strip()}`",
            "",
            "| File | Role | Bytes | SHA-256 |",
            "|---|---|---:|---|",
        ] + [
            f"| `{r['relative_path']}` | `{r['role']}` | {r['byte_size']} | `{r['sha256']}` |"
            for r in a["files"]
        ]
        details = {
            k: v
            for k, v in a.items()
            if k
            not in {"files", "dependency_edges", "proposals", "vector_publish_rows"}
        }
        lines += [
            "",
            "### Metadata, mapping and findings",
            "",
            "```json",
            cjson(details).rstrip(),
            "```",
        ]
    lines += [
        "",
        "## Reconciliation and scan scope",
        "",
        "```json",
        cjson(
            {
                k: ledger[k]
                for k in (
                    "baseline",
                    "vector_reconciliation",
                    "vector_manifest_parse",
                    "root_findings",
                    "active_consumer_scan",
                    "integrity_failures",
                )
            }
        ).rstrip(),
        "```",
    ]
    return "\n".join(lines + ["", f"Ledger SHA-256: `{ledger['ledger_digest']}`", ""])


def output_path(path: Path, root: Path) -> Path:
    p = path if path.is_absolute() else Path.cwd() / path
    if within(p.resolve(strict=False), root):
        raise LedgerError("output inside knowledge root is forbidden")
    q = p.parent
    while q != q.parent:
        if q.exists() and q.is_symlink():
            raise LedgerError("output symlink parent is forbidden")
        q = q.parent
    if p.is_symlink():
        raise LedgerError("output symlink target is forbidden")
    if not p.parent.is_dir() or p.parent.is_symlink():
        raise LedgerError("output parent must exist and not be symlink")
    return p


def atomic(path: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(
        prefix="." + path.name + ".", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--format", choices=("json", "markdown"), required=True)
    p.add_argument("--output", type=Path)
    p.add_argument("--business-date", required=True)
    args = p.parse_args()
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.business_date):
            raise ValueError()
        dt.date.fromisoformat(args.business_date)
    except ValueError:
        p.error("--business-date must be YYYY-MM-DD")
    try:
        ledger = build_ledger(args.root, args.business_date)
        text = cjson(ledger) if args.format == "json" else markdown(ledger)
        if args.output:
            atomic(output_path(args.output, validate_root(args.root)[0]), text)
        else:
            print(text, end="")
        if ledger["integrity_failures"]:
            return 1
        return 0 if ledger["baseline"]["baseline_match"] else 3
    except (LedgerError, OSError, UnicodeError) as e:
        print("error: " + str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
