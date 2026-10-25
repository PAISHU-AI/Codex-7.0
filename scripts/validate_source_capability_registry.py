#!/usr/bin/env python3
"""Build and validate the 88-source lookup-only capability registry.

The registry is deliberately not a second router: source aliases resolve only when
the user explicitly writes ``source:<source_slug>``.  It records which canonical
Portable Skill owns each reviewed source capability and preserves the distinction
between a real fusion, existing coverage, and an explicit-only adapter.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from typing import Any


FINAL_SOURCE_MANIFEST_SHA256 = "35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88"
# The 2026-08 source matrix is historical intake evidence. Current canonical
# owners can supersede its target without rewriting that historical row.
CURRENT_TARGET_OVERRIDES = {
    "skill-creator": "professional-skill-factory",
    "critique": "design-review",
    "pm-design-review": "design-review",
    "executing-plans": "incremental-implementation",
    "baoyu-article-illustrator": "gpt-image-knowledge-visualizer",
    "baoyu-infographic": "gpt-image-knowledge-visualizer",
    "ecom-amazon-baby-care-pdp-renderer": "gpt-image-ecommerce-visual-studio",
    "ecom-jd-consumer-electronics-selling-point-renderer": "gpt-image-ecommerce-visual-studio",
    "ecom-taobao-tmall-haircare-hero-renderer": "gpt-image-ecommerce-visual-studio",
    "ecom-taobao-tmall-skincare-hero-renderer": "gpt-image-ecommerce-visual-studio",
    "ecom-xiaohongshu-shop-cosmetics-hero-renderer": "gpt-image-ecommerce-visual-studio",
    "ecom-xiaohongshu-shop-pet-care-campaign-renderer": "gpt-image-ecommerce-visual-studio",
    "image2-ecommerce-detail-pages": "gpt-image-ecommerce-visual-studio",
}
CURRENT_DIGEST_OVERRIDES = {"image2-ecommerce-detail-pages": "GPT-Image 电商详情页叙事"}
CHANGED_OR_NEW_TARGETS = {
    "ai-video-generation",
    "business-strategy-commander",
    "content-strategy-master",
    "design-contract-workbench",
    "gpt-image-ecommerce-visual-studio",
    "gpt-image-knowledge-visualizer",
    "group-daily-newspaper",
    "paishu-ant-design-workbench",
    "paishu-app-store-listing-workbench",
    "paishu-chart-visualization-workbench",
    "paishu-evidence-driven-recovery",
    "paishu-feishu-workbench",
    "paishu-figma-handoff-adapter",
    "paishu-mobile-design-provider-adapter",
    "paishu-motion-visual-system",
    "paishu-product-page-prd-workbench",
    "paishu-short-video-content-workbench",
    "paishu-social-card-skill",
    "paishu-video-postproduction-workbench",
    "paishu-web-media-acquisition-adapter",
    "paishu-website-audit-workbench",
    "paishu-wechat-draft-publishing-adapter",
    "search-content-optimizer",
    "user-insight-commander",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def parse_manifest(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "sha256\tzip":
        raise ValueError(f"invalid source manifest header: {path}")
    result: dict[str, str] = {}
    for line in lines[1:]:
        digest, zip_name = line.split("\t", 1)
        if zip_name in result:
            raise ValueError(f"duplicate ZIP in source manifest: {zip_name}")
        result[zip_name] = digest
    return result


def parse_matrix(path: Path) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| "):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 5 or not cells[0].isdigit():
            continue
        records.append(
            {
                "number": cells[0],
                "source_slug": cells[1],
                "canonical_skill_name": cells[2],
                "source_form": cells[3],
                "capability_digest": cells[4],
            }
        )
    if len(records) != 88:
        raise ValueError(f"capability matrix must contain 88 source records, found {len(records)}")
    if len({record['source_slug'] for record in records}) != 88:
        raise ValueError("capability matrix contains duplicate source slugs")
    return records


def parse_frontmatter_name(path: Path) -> str | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end < 0:
        return None
    for line in text[4:end].splitlines():
        if line.startswith("name:"):
            return line.split(":", 1)[1].strip().strip('"\'')
    return None


def discover_skills(root: Path) -> dict[str, Path]:
    discovered: dict[str, Path] = {}
    for skill_file in sorted(root.glob("*/SKILL.md")):
        name = parse_frontmatter_name(skill_file)
        if not name:
            continue
        if name in discovered:
            raise ValueError(f"duplicate Portable frontmatter name: {name}")
        discovered[name] = skill_file.parent
    return discovered


def implementation_state(record: dict[str, str]) -> tuple[str, str]:
    if record["source_form"] == "显式适配器":
        return "explicit_only_adapter", "explicit_only_no_login_upload_download_publish"
    if record["canonical_skill_name"] in CHANGED_OR_NEW_TARGETS:
        return "fused_into_canonical_skill", "canonical_skill_only"
    return "covered_by_existing_canonical_skill", "canonical_skill_only"


def build_registry(
    matrix: list[dict[str, str]],
    manifest: dict[str, str],
    manifest_hash: str,
    portable_skills: dict[str, Path],
    skills_root: Path,
) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    for matrix_record in matrix:
        source_slug = matrix_record["source_slug"]
        zip_name = f"{source_slug}.zip"
        if zip_name not in manifest:
            raise ValueError(f"matrix source missing from manifest: {zip_name}")
        canonical_name = matrix_record["canonical_skill_name"]
        folder = portable_skills.get(canonical_name)
        if folder is None:
            raise ValueError(f"canonical Skill missing from Portable: {canonical_name}")
        state, adapter_policy = implementation_state(matrix_record)
        folder_rel = folder.relative_to(skills_root).as_posix()
        records.append(
            {
                "source_slug": source_slug,
                "source_alias": f"source:{source_slug}",
                "source_zip": zip_name,
                "source_zip_sha256": manifest[zip_name],
                "canonical_skill_name": canonical_name,
                "canonical_folder": folder_rel,
                "capability_digest": matrix_record["capability_digest"],
                "source_form": matrix_record["source_form"],
                "implementation_state": state,
                "adapter_policy": adapter_policy,
                "evidence_paths": [
                    f"{folder_rel}/SKILL.md",
                    "yonghu-preferences/references/paishu-source-capability-catalog.md"
                    f"#source-{source_slug}",
                ],
                "acceptance_cases": [
                    f"exact {f'source:{source_slug}'} resolves lookup-only to {canonical_name}",
                    "does not create a second active route or a duplicate Skill folder",
                    (
                        "requires an explicit, separately authorized adapter request; never auto-login, upload, download, publish, or install tooling"
                        if state == "explicit_only_adapter"
                        else "canonical Skill remains subject to its normal owner, intent, and safety gates"
                    ),
                ],
            }
        )
    return {
        "schema": "paishu/source-capability-registry/v1",
        "source_alias_syntax": "source:<source_slug>",
        "lookup_policy": "explicit-prefix-only; lookup-only; no auto-route; no second active route",
        "source_manifest_sha256": manifest_hash,
        "source_manifest_entry_count": len(manifest),
        "registry_record_count": len(records),
        "canonical_skill_count": len({record["canonical_skill_name"] for record in records}),
        "records": records,
    }


def build_catalog(registry: dict[str, Any]) -> str:
    lines = [
        "# PAISHU 88-source Capability Catalog",
        "",
        "Read When: The user explicitly names `source:<source_slug>` from the reviewed 88-source intake.",
        "Owner: Rule Governor.",
        "Update Trigger: The source manifest, capability matrix, or canonical target changes.",
        "Validation: `python3 scripts/validate_source_capability_registry.py`.",
        "",
        "This is a lookup-only compatibility catalog. It does not create a second route, a duplicate source Skill, or automatic provider execution.",
        "",
        "| Source alias | ZIP | Canonical Skill | State | Capability digest | Adapter policy |",
        "|---|---|---|---|---|---|",
    ]
    for record in registry["records"]:
        lines.append(
            "| `{source_alias}` | `{source_zip}` | `{canonical_skill_name}` | `{implementation_state}` | {capability_digest} | `{adapter_policy}` |".format(
                **record
            )
        )
    lines.extend(
        [
            "",
            "Use an alias only when it is deliberately named, for example `source:copywriting`. Resolve it to the canonical Skill and then apply that Skill's ordinary owner, intent, and safety gates. Direct names without `source:` retain their normal meaning.",
            "",
            f"<!-- PAISHU_META created_at=2026-08-09T00:00+08:00 updated_at=2026-09-25T00:00+08:00 last_verified_at=2026-09-25T00:00+08:00 authority_scope=canonical-portable source_hash=sha256:{registry['source_manifest_sha256']} freshness_status=current supersedes=source:skill-creator@skill-forge -->",
            "",
        ]
    )
    return "\n".join(lines)


def validate_registry(registry: dict[str, Any], manifest: dict[str, str], manifest_hash: str, skills_root: Path, catalog: Path) -> dict[str, Any]:
    errors: list[str] = []
    records = registry.get("records", [])
    if registry.get("schema") != "paishu/source-capability-registry/v1":
        errors.append("unexpected registry schema")
    if registry.get("source_alias_syntax") != "source:<source_slug>":
        errors.append("unexpected source alias syntax")
    if registry.get("source_manifest_sha256") != manifest_hash:
        errors.append("registry source-manifest hash mismatch")
    if manifest_hash != FINAL_SOURCE_MANIFEST_SHA256:
        errors.append("unexpected final source-manifest hash")
    if len(records) != 88:
        errors.append(f"registry record count is {len(records)}, expected 88")
    discovered = discover_skills(skills_root)
    seen_aliases: set[str] = set()
    seen_zips: set[str] = set()
    states = Counter()
    catalog_text = catalog.read_text(encoding="utf-8") if catalog.exists() else ""
    for record in records:
        alias = record.get("source_alias", "")
        zip_name = record.get("source_zip", "")
        source_slug = record.get("source_slug", "")
        target = record.get("canonical_skill_name", "")
        expected_folder = record.get("canonical_folder", "")
        if alias != f"source:{source_slug}" or alias in seen_aliases:
            errors.append(f"invalid or duplicate alias: {alias}")
        seen_aliases.add(alias)
        if zip_name not in manifest or zip_name in seen_zips:
            errors.append(f"unknown or duplicate source ZIP: {zip_name}")
        seen_zips.add(zip_name)
        if record.get("source_zip_sha256") != manifest.get(zip_name):
            errors.append(f"source hash mismatch: {zip_name}")
        actual_folder = discovered.get(target)
        if actual_folder is None:
            errors.append(f"missing canonical skill: {target}")
        elif actual_folder.relative_to(skills_root).as_posix() != expected_folder:
            errors.append(f"canonical folder mismatch: {target}")
        state = record.get("implementation_state")
        if state not in {"fused_into_canonical_skill", "covered_by_existing_canonical_skill", "explicit_only_adapter"}:
            errors.append(f"invalid implementation state: {source_slug}")
        states[state] += 1
        if state == "explicit_only_adapter" and record.get("adapter_policy") != "explicit_only_no_login_upload_download_publish":
            errors.append(f"adapter policy mismatch: {source_slug}")
        for evidence_path in record.get("evidence_paths", []):
            relative_path = evidence_path.split("#", 1)[0]
            if not (skills_root / relative_path).is_file():
                errors.append(f"missing evidence path: {evidence_path}")
        if alias not in catalog_text:
            errors.append(f"catalog entry missing: {alias}")
    if set(manifest) != seen_zips:
        errors.append("registry ZIP set does not exactly match source manifest")
    if states["explicit_only_adapter"] != 9:
        errors.append(f"explicit-only adapter count is {states['explicit_only_adapter']}, expected 9")
    for source_slug, target_name in CURRENT_TARGET_OVERRIDES.items():
        matches = [record for record in records if record.get("source_slug") == source_slug]
        if len(matches) != 1 or matches[0].get("canonical_skill_name") != target_name:
            errors.append(f"current target override mismatch: {source_slug} -> {target_name}")
    return {
        "ok": not errors,
        "errors": errors,
        "source_records": len(records),
        "canonical_skill_count": len({record.get("canonical_skill_name") for record in records}),
        "implementation_states": dict(sorted(states.items())),
        "explicit_only_adapter_count": states["explicit_only_adapter"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="build the registry and catalog in Canonical Portable")
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    project_root = args.project_root.resolve()
    intake = project_root / "00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809"
    skills_root = project_root / "portable-runtime/.codex/skills"
    manifest_path = intake / "SOURCE-MANIFEST.tsv"
    matrix_path = intake / "CAPABILITY-MATRIX.md"
    registry_path = skills_root / "yonghu-preferences/references/paishu-source-capability-registry.json"
    catalog_path = skills_root / "yonghu-preferences/references/paishu-source-capability-catalog.md"
    manifest = parse_manifest(manifest_path)
    manifest_hash = sha256_file(manifest_path)
    matrix = parse_matrix(matrix_path)
    for record in matrix:
        replacement = CURRENT_TARGET_OVERRIDES.get(record["source_slug"])
        if replacement:
            record["canonical_skill_name"] = replacement
        digest_replacement = CURRENT_DIGEST_OVERRIDES.get(record["source_slug"])
        if digest_replacement:
            record["capability_digest"] = digest_replacement
    portable_skills = discover_skills(skills_root)
    if args.write:
        registry = build_registry(matrix, manifest, manifest_hash, portable_skills, skills_root)
        atomic_write(registry_path, json.dumps(registry, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        atomic_write(catalog_path, build_catalog(registry))
    if not registry_path.exists() or not catalog_path.exists():
        raise SystemExit("registry and catalog do not exist; run with --write")
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    report = validate_registry(registry, manifest, manifest_hash, skills_root, catalog_path)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
