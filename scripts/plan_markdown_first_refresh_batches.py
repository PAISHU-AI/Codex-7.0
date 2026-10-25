#!/usr/bin/env python3
"""Build deterministic external A/B candidates; never land or select knowledge."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import build_knowledge_refresh_ledger as ledger
from scripts import build_markdown_first_refresh_candidate as candidate
from scripts import apply_markdown_first_refresh_batch as landing

SCHEMA = "paishu/global-knowledge-semantic-mapping-v1"
MANIFEST_SCHEMA = "paishu/knowledge-refresh-batch-plan-v1"
PILOTS = frozenset({
    "01_FAQ/ecommerce-operations-faq",
    "02_SOP/agent-system-prompt-intake-sop",
    "02_SOP/ai-project-proposal-review-sop",
})
BASELINE = {"assets": 91, "source_files": 260, "kb_files": 765,
            "A_simple": 46, "B_standard": 8, "C_exception": 37, "manifest_rows": 91}


class PlanError(ValueError):
    """A mapping or filesystem precondition cannot be proved."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PlanError(message)


def digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(candidate.cjson(value).encode()).hexdigest()


def relative(value: object, label: str) -> str:
    require(isinstance(value, str) and "\\" not in value
            and all(part not in {"", ".", ".."} for part in value.split("/")),
            "invalid relative " + label)
    return candidate.safe_relative(value, label)


def valid_hash(value: object) -> bool:
    return isinstance(value, str) and bool(landing.SHA_RE.fullmatch(value))


def mapping_summary(assets: list[dict]) -> dict:
    docs = [doc for asset in assets for doc in asset["documents"]]
    return {
        "assets": len(assets), "documents": len(docs),
        "unique_knowledge_ids": len({d["final_knowledge_id"] for d in docs}),
        "unique_document_targets": len({d["target_document_path"] for d in docs}),
        "target_asset_roots": len({a["target_asset_path"] for a in assets}),
        "complexity": dict(Counter(a["complexity"] for a in assets)),
        "dispositions": dict(Counter(a["disposition"] for a in assets)),
        "jd_categories": dict(Counter(a["jd_category"] for a in assets)),
    }


def validate_mapping(mapping: object, business_date: str) -> dict:
    candidate.parse_business_date(business_date)
    require(isinstance(mapping, dict), "mapping must be an object")
    require(mapping.get("schema_version") == SCHEMA and mapping.get("mutation_authority") is False,
            "mapping schema or mutation authority invalid")
    require(mapping.get("business_date") == business_date, "mapping business date mismatch")
    require(valid_hash(mapping.get("ledger_digest")), "mapping ledger digest invalid")
    pilots = mapping.get("excluded_pilot_assets")
    require(isinstance(pilots, list) and len(pilots) == 3 and set(pilots) == PILOTS,
            "mapping must exclude exactly the three pilots")
    assets = mapping.get("assets")
    require(isinstance(assets, list) and len(assets) == 88, "mapping requires 88 assets")
    paths, ids, targets = set(), set(), set()
    for asset in assets:
        require(isinstance(asset, dict), "mapping asset must be an object")
        path = relative(asset.get("legacy_path"), "legacy_path")
        require(path not in paths and path not in PILOTS, "duplicate or pilot legacy asset")
        paths.add(path)
        require(valid_hash(asset.get("legacy_tree_sha256")), "mapping legacy digest invalid")
        relative(asset.get("target_asset_path"), "target_asset_path")
        require(asset.get("complexity") in {"A", "B", "C"}, "unsupported complexity")
        require(asset.get("disposition") in {"migrate", "merge", "source_only", "intake_only"},
                "unsupported disposition")
        require(isinstance(asset.get("jd_category"), str), "missing JD category")
        docs = asset.get("documents")
        require(isinstance(docs, list), "mapping documents missing")
        doc_paths = set()
        for doc in docs:
            require(isinstance(doc, dict), "mapping document must be an object")
            legacy_doc = relative(doc.get("legacy_kb_path"), "legacy_kb_path")
            require(legacy_doc.startswith("kb/") and legacy_doc.lower().endswith(".md")
                    and legacy_doc not in doc_paths, "unsupported or duplicate legacy document")
            doc_paths.add(legacy_doc)
            require(valid_hash(doc.get("legacy_kb_sha256")), "mapping document digest invalid")
            kid = doc.get("final_knowledge_id")
            require(isinstance(kid, str) and kid.startswith("KB-") and "CANDIDATE" not in kid
                    and bool(candidate.validator.ID_RE.fullmatch(kid)), "invalid final knowledge ID")
            require(kid not in ids, "final/candidate ID collision")
            ids.add(kid)
            filename = candidate.safe_basename(doc.get("final_filename"))
            target = relative(doc.get("target_document_path"), "target_document_path")
            require(target == asset["target_asset_path"] + "/" + candidate.validator.KNOWLEDGE_DIR + "/" + filename,
                    "document target differs from exact asset/filename mapping")
            require(target not in targets, "duplicate document target")
            targets.add(target)
    summary = mapping_summary(assets)
    require(mapping.get("summary") == summary, "mapping summary mismatch")
    require(summary["documents"] == summary["unique_knowledge_ids"] == summary["unique_document_targets"],
            "mapping document identity mismatch")
    return mapping


def output_path(output: Path, root: Path) -> Path:
    candidate.reject_lexical_traversal(output, "output")
    require(not candidate.has_symlink_component(output), "output traverses a symlink")
    output = output.absolute()
    require(not output.exists(), "output already exists")
    require(output.parent.is_dir(), "output parent must already exist")
    output = output.resolve()
    require(not candidate.is_within(output, root) and not candidate.is_within(root, output),
            "output overlaps registered root")
    require(not any((parent / ".paishu-knowledge-root.json").exists() for parent in output.parents),
            "output is inside a registered knowledge root")
    return output


def existing_ids(root: Path) -> set[str]:
    ids = set()
    for asset in candidate.validator.discover_assets(root):
        for path in (asset / candidate.validator.KNOWLEDGE_DIR).rglob("*.md"):
            require(not candidate.has_symlink_component(path), "existing knowledge document is symlinked")
            metadata = candidate.validator.parse_frontmatter(path)
            ids.update(str(metadata[key]) for key in ("id", "knowledge_id") if metadata.get(key))
    return ids


def plan(root_arg: Path, mapping: dict, business_date: str,
         classes: tuple[str, ...] = ("A", "B"), max_targets: int = 5,
         include_legacy: frozenset[str] | None = None) -> dict:
    validate_mapping(mapping, business_date)
    require(bool(classes) and len(set(classes)) == len(classes) and set(classes) <= {"A", "B", "C"},
            "classes must contain A, B and/or C exactly once")
    include_legacy = frozenset() if include_legacy is None else include_legacy
    require(all(isinstance(path, str) for path in include_legacy), "include-legacy entries must be strings")
    if "C" in classes:
        require(bool(include_legacy), "class C requires an explicit include-legacy allowlist")
    elif include_legacy:
        require(False, "include-legacy is only supported when class C is selected")
    require(type(max_targets) is int and 1 <= max_targets <= 5, "max-targets must be 1–5")
    candidate.reject_lexical_traversal(root_arg, "root")
    require(not candidate.has_symlink_component(root_arg), "root traverses a symlink")
    root, config = ledger.validate_root(root_arg)
    current = ledger.build_ledger(root, business_date)
    require(current.get("schema_version") == ledger.SCHEMA
            and current.get("business_date") == business_date
            and current.get("mutation_authority") is False, "current ledger identity mismatch")
    require(current.get("summary") == BASELINE and current.get("baseline", {}).get("baseline_match") is True
            and not current["baseline"].get("baseline_drift"), "complete W0 baseline mismatch")
    require(valid_hash(current.get("ledger_digest")), "current ledger digest invalid")
    rows = {a["asset_path"]: a for a in current["assets"]}
    require(len(rows) == 91 and len(current["assets"]) == 91
            and set(rows) == {a["legacy_path"] for a in mapping["assets"]} | PILOTS,
            "mapping/ledger asset set mismatch")
    if "C" in classes:
        eligible_c = {asset["legacy_path"] for asset in mapping["assets"]
                      if asset["complexity"] == "C" and asset["disposition"] == "migrate"}
        require(include_legacy <= eligible_c,
                "C include-legacy contains unknown, non-C or non-migrate assets")
    selected, excluded = [], []
    for asset in sorted(mapping["assets"], key=lambda a: a["legacy_path"].encode("utf-8")):
        row = rows[asset["legacy_path"]]
        require(row["complexity"]["class"] == {"A": "A_simple", "B": "B_standard", "C": "C_exception"}[asset["complexity"]],
                "mapping/ledger complexity mismatch: " + asset["legacy_path"])
        allowed_by_scope = asset["complexity"] in classes and (
            asset["complexity"] != "C" or asset["legacy_path"] in include_legacy)
        if not allowed_by_scope or asset["disposition"] != "migrate":
            excluded.append({"legacy_path": asset["legacy_path"], "complexity": asset["complexity"],
                             "disposition": asset["disposition"]})
            continue
        require(asset.get("merge_target") is None, "merge targets are unsupported")
        require(row["asset_tree_sha256"] == asset["legacy_tree_sha256"],
                "selected legacy tree drift: " + asset["legacy_path"])
        selected.append(asset)
    require(bool(selected), "no eligible migrate assets")
    if "C" in classes:
        selected_paths = {asset["legacy_path"] for asset in selected}
        require(selected_paths == include_legacy,
                "C include-legacy contains unknown, non-C or non-migrate assets")
    occupied = existing_ids(root)
    target_paths, candidate_assets = set(), []
    for asset in selected:
        path = asset["target_asset_path"]
        landing.require_landing_target(root, path, config)
        final = root / path
        require(not any(candidate.is_within(final, root / legacy)
                        or candidate.is_within(root / legacy, final) for legacy in rows),
                "target overlaps a legacy asset: " + path)
        require(not candidate.has_symlink_component(root / path), "target traverses a symlink")
        require(not (root / path).exists(), "target already exists: " + path)
        require(all(not parent.exists() or parent.is_dir()
                    for parent in (root / path).parents if candidate.is_within(parent, root)),
                "target ancestor is not a directory")
        require(not any(path == other or path.startswith(other + "/") or other.startswith(path + "/")
                        for other in target_paths), "nested/shared targets are unsupported")
        target_paths.add(path)
        row = rows[asset["legacy_path"]]
        documents = asset["documents"]
        require(bool(documents), "selected asset has no documents")
        files = {f["relative_path"]: f for f in row["files"] if f["role"] in {"kb_markdown", "kb_non_markdown"}}
        require(set(files) == {d["legacy_kb_path"] for d in documents},
                "selected mapping missing or unsupported documents")
        metadata, parse = ledger.parse_yaml_subset((root / asset["legacy_path"] / "metadata.yml").read_text(encoding="utf-8"), "metadata")
        require(parse["parse_status"] == "supported", "unsupported legacy metadata")
        spec_docs = []
        for doc in documents:
            require(files[doc["legacy_kb_path"]]["sha256"] == doc["legacy_kb_sha256"], "mapping/document digest mismatch")
            require(doc.get("disposition") == "migrate", "non-migrate document refused")
            require(all(doc.get(key) == asset.get(key) for key in ("jd_area", "jd_category", "jd_entry")),
                    "document JD mapping differs from asset")
            final_id = doc["final_knowledge_id"]
            candidate_id = "KB-CANDIDATE-" + final_id[3:]
            require(final_id not in occupied and candidate_id not in occupied, "existing final/candidate ID collision")
            spec_docs.append({"legacy_kb": doc["legacy_kb_path"], "knowledge_id": candidate_id,
                              "title": doc["title"], "filename": doc["final_filename"],
                              "genre": doc.get("genre") or metadata.get("genre") or "knowledge",
                              "knowledge_types": doc["knowledge_types"], "tags": doc["tags"],
                              "review_due_at": doc["review_due_at"]})
        candidate_assets.append({"legacy_asset": asset["legacy_path"],
                                 "expected_asset_tree_sha256": asset["legacy_tree_sha256"],
                                 "target_relative_path": path, "jd_area": asset["jd_area"],
                                 "jd_category": asset["jd_category"], "jd_entry": asset["jd_entry"],
                                 "mapping_status": "proposed_pending_owner",
                                 "allow_legacy_kb_as_source": row["counts"]["source_files"] == 0,
                                 "documents": spec_docs})
    batches = []
    for offset in range(0, len(candidate_assets), max_targets):
        assets = candidate_assets[offset:offset + max_targets]
        class_label = "".join(sorted(classes))
        batch_id = f"{class_label}-{business_date.replace('-', '')}-{offset // max_targets + 1:03d}-{digest(assets)[7:19]}"
        spec = {"schema_version": candidate.SPEC_SCHEMA, "mutation_authority": False,
                "batch_id": batch_id, "assets": assets}
        candidate.validate_spec(spec, candidate.parse_business_date(business_date))
        candidate.preflight(root, spec)
        batches.append(spec)
    return {"schema_version": MANIFEST_SCHEMA, "business_date": business_date,
            "mutation_authority": False, "mapping_sha256": digest(mapping),
            "classes": sorted(classes), "include_legacy": sorted(include_legacy),
            "max_targets": max_targets, "asset_count": len(selected),
            "document_count": sum(len(a["documents"]) for a in selected), "batch_count": len(batches),
            "ledger_binding": {"mapping_ledger_digest": mapping["ledger_digest"],
                               "current_ledger_digest": current["ledger_digest"],
                               "digest_changed": mapping["ledger_digest"] != current["ledger_digest"],
                               "rebind_basis": "complete_baseline_and_selected_legacy_trees_verified",
                               "baseline": BASELINE},
            "excluded_assets": excluded, "batches": batches}


def read_mapping(path: Path) -> tuple[dict, dict]:
    landing.nonlink(path, "mapping", False)
    snapshot = candidate.frozen_file(path)
    return json.loads(bytes(snapshot["bytes"]).decode("utf-8")), snapshot


def build(root: Path, mapping_path: Path, output: Path, business_date: str,
          classes: tuple[str, ...] = ("A", "B"), max_targets: int = 5,
          *, accept_mapping: bool = False,
          include_legacy: frozenset[str] | None = None) -> dict:
    mapping, snapshot = read_mapping(mapping_path)
    planned = plan(root, mapping, business_date, classes, max_targets, include_legacy)
    output = output_path(output, root.resolve())
    if not accept_mapping:
        return dict(planned, status="mapping_acceptance_required", writes_performed=False)
    temporary = Path(tempfile.mkdtemp(prefix="." + output.name + ".planning-", dir=output.parent))
    try:
        manifest = {key: value for key, value in planned.items() if key != "batches"}
        manifest.update(status="external_candidates_validated", writes_performed=True, batches=[])
        for spec in planned["batches"]:
            batch_id = spec["batch_id"]
            batch_dir = temporary / batch_id
            batch_dir.mkdir()
            spec_path = batch_dir / "candidate-spec.json"
            spec_path.write_text(candidate.cjson(spec), encoding="utf-8")
            receipt = candidate.build(root, spec_path, batch_dir / "candidate", business_date)
            require(receipt.get("validation", {}).get("ok") is True, "candidate validation did not pass")
            landing.validate_assets(batch_dir / "candidate", business_date,
                                    [a["target_relative_path"] for a in spec["assets"]])
            landing_spec = {
                "schema_version": landing.SPEC_SCHEMA, "authorization_class": "A2",
                "authorization_id": "global-continue-20260917-" + batch_id,
                "scope": landing.SCOPE, "business_date": business_date, "batch_id": batch_id,
                "expected_ledger_digest": planned["ledger_binding"]["current_ledger_digest"],
                "expected_candidate_tree_sha256": landing.tree_digest(batch_dir / "candidate"),
                "expected_candidate_file_count": len(landing.file_rows(batch_dir / "candidate")),
                "targets": [{"legacy_asset": a["legacy_asset"],
                             "expected_legacy_tree_sha256": a["expected_asset_tree_sha256"],
                             "candidate_relative_path": a["target_relative_path"],
                             "target_relative_path": a["target_relative_path"],
                             "id_map": {d["knowledge_id"]: "KB-" + d["knowledge_id"][13:]
                                        for d in a["documents"]}} for a in spec["assets"]],
            }
            landing_path = batch_dir / "landing-spec.json"
            landing_path.write_text(candidate.cjson(landing_spec), encoding="utf-8")
            landing.read_spec_snapshot(landing_path, landing_spec["authorization_id"])
            (batch_dir / "receipt.json").write_text(candidate.cjson(receipt), encoding="utf-8")
            (batch_dir / "README.md").write_text(
                f"# {batch_id}\n\nExternal transaction artifacts only. Candidate validation passed.\n"
                "Landing is a separate exact-spec operation; no landing was performed.\n"
                "Current selection, vectors, providers and runtime remain outside this transaction.\n",
                encoding="utf-8")
            manifest["batches"].append({"batch_id": batch_id, "directory": batch_id,
                                        "asset_count": len(spec["assets"]),
                                        "candidate_spec_sha256": candidate.sha256_file(spec_path),
                                        "landing_spec_sha256": candidate.sha256_file(landing_path),
                                        "candidate_tree_sha256": landing_spec["expected_candidate_tree_sha256"],
                                        "candidate_file_count": landing_spec["expected_candidate_file_count"]})
        candidate.read_frozen(snapshot)
        # Recompute, rather than silently bind to any mid-build ledger/tree changes.
        require(plan(root, mapping, business_date, classes, max_targets, include_legacy) == planned,
                "mapping/root/ledger changed during candidate construction")
        (temporary / "manifest.json").write_text(candidate.cjson(manifest), encoding="utf-8")
        (temporary / "MANIFEST.md").write_text(
            "# External A/B Refresh Batches\n\n"
            f"- Assets: {manifest['asset_count']}\n- Documents: {manifest['document_count']}\n"
            f"- Batches: {manifest['batch_count']}\n- Registered-root mutation: false\n"
            f"- Mapping ledger: `{manifest['ledger_binding']['mapping_ledger_digest']}`\n"
            f"- Bound current ledger: `{manifest['ledger_binding']['current_ledger_digest']}`\n\n"
            "No current-selection, vector, provider or runtime action is included.\n",
            encoding="utf-8")
        output_path(output, root.resolve())
        candidate.atomic_commit_no_replace(temporary, output)
        return manifest
    except Exception:
        # Only the fresh, external, unpublished transaction directory is owned.
        if temporary.exists():
            shutil.rmtree(temporary)
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "mapping", "output"):
        parser.add_argument("--" + key, required=True, type=candidate.cli_path)
    parser.add_argument("--business-date", required=True)
    parser.add_argument("--classes", default="A,B")
    parser.add_argument("--include-legacy", action="append", default=[])
    parser.add_argument("--max-targets", type=int, default=5)
    parser.add_argument("--accept-mapping", action="store_true")
    parser.add_argument("--format", choices=("json", "text"), default="json")
    try:
        args = parser.parse_args(argv)
        result = build(args.root, args.mapping, args.output, args.business_date,
                       tuple(args.classes.split(",")), args.max_targets,
                       accept_mapping=args.accept_mapping,
                       include_legacy=frozenset(args.include_legacy))
        if args.format == "json":
            print(candidate.cjson(result), end="")
        else:
            print(f"{result['status']}: {result['asset_count']} assets / {result['batch_count']} batches")
        return 0 if args.accept_mapping else 2
    except (PlanError, candidate.CandidateError, ledger.LedgerError, landing.LandingError,
            OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        print("batch planning refused: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
