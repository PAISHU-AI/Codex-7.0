#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT / "00_RUNTIME_GOVERNANCE/manifests"
PORTABLE_SKILLS = PROJECT / "portable-runtime/.codex/skills"
INDEX = PORTABLE_SKILLS / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
SKILL_NAME_PATTERN = re.compile(r"^[a-z0-9\u4e00-\u9fff-]+$")
ACTIVE_SOURCE_ROUTE = "PAISHU Source Route"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""


def frontmatter(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8-sig", errors="ignore")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    data: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip("'\"")
    return data


def compatibility_group_map() -> dict[str, str]:
    text = read_text(INDEX)
    current = ""
    groups: dict[str, str] = {}
    for line in text.splitlines():
        heading = re.match(r"^## (.+)$", line)
        if heading:
            title = heading.group(1)
            current = title.removeprefix("Legacy Compatibility Group: ") if title.startswith("Legacy Compatibility Group: ") else ""
            continue
        if not current:
            continue
        for name in re.findall(r"`([^`]+)`", line):
            if SKILL_NAME_PATTERN.match(name):
                groups[name] = current
    return groups


def skill_dirs(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(path for path in root.iterdir() if path.is_dir() and (path / "SKILL.md").exists())


def skill_files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(path for path in root.rglob("SKILL.md") if path.is_file())


def identify_license(text: str) -> str:
    lowered = text.lower()
    if "apache license" in lowered and "version 2.0" in lowered:
        return "Apache-2.0"
    if "mit license" in lowered:
        return "MIT"
    if "mozilla public license" in lowered:
        return "MPL"
    if "bsd" in lowered and "redistribution and use" in lowered:
        return "BSD"
    return "license-file-present"


def license_evidence(skill: Path, frontmatter_license: str) -> tuple[str, str]:
    if frontmatter_license.lower() == "paishu-proprietary" and (skill / "LICENSE").is_file():
        return frontmatter_license, str((skill / "LICENSE").relative_to(PROJECT))
    if frontmatter_license:
        return frontmatter_license, str((skill / "SKILL.md").relative_to(PROJECT)) + "#frontmatter"
    candidates = sorted(
        path
        for path in skill.iterdir()
        if path.is_file() and (path.name.lower().startswith("license") or path.name.lower().startswith("copying"))
    )
    if not candidates:
        return "", ""
    evidence = candidates[0]
    return identify_license(read_text(evidence)), str(evidence.relative_to(PROJECT))


def attribution_evidence(skill: Path) -> str:
    references = skill / "references"
    if not references.is_dir():
        return ""
    candidates = sorted(
        path
        for path in references.iterdir()
        if path.is_file() and "source-attribution" in path.name.lower() and read_text(path).strip()
    )
    return str(candidates[0].relative_to(PROJECT)) if candidates else ""


def review_status(license_value: str, license_path: str, attribution_path: str) -> dict[str, str | bool]:
    if license_value.lower() == "paishu-proprietary":
        return {
            "local_use_ok": True,
            "redistribution_status": "manual-review-required",
            "license": license_value,
            "license_evidence": license_path,
            "attribution_evidence": attribution_path,
        }
    if license_value.lower() == "unspecified":
        return {
            "local_use_ok": True,
            "redistribution_status": "manual-review-required",
            "license": license_value,
            "license_evidence": license_path,
            "attribution_evidence": attribution_path,
        }
    if license_value and attribution_path:
        return {
            "local_use_ok": True,
            "redistribution_status": "reviewed-license-and-attribution",
            "license": license_value,
            "license_evidence": license_path,
            "attribution_evidence": attribution_path,
        }
    if license_value:
        return {
            "local_use_ok": True,
            "redistribution_status": "license-recorded-review-before-sharing",
            "license": license_value,
            "license_evidence": license_path,
            "attribution_evidence": "",
        }
    return {
        "local_use_ok": True,
        "redistribution_status": "manual-review-required",
        "license": "",
        "license_evidence": "",
        "attribution_evidence": attribution_path,
    }


def build_records() -> list[dict]:
    compatibility_groups = compatibility_group_map()
    records: list[dict] = []

    for skill in skill_dirs(PORTABLE_SKILLS):
        fm = frontmatter(skill / "SKILL.md")
        name = fm.get("name", skill.name)
        license_value, license_path = license_evidence(skill, fm.get("license", ""))
        attribution_path = attribution_evidence(skill)
        status = review_status(license_value, license_path, attribution_path)
        records.append(
            {
                "name": name,
                "kind": "portable-canonical-skill",
                "path": str(skill.relative_to(PROJECT)),
                "active_route": ACTIVE_SOURCE_ROUTE,
                "compatibility_group": compatibility_groups.get(name, compatibility_groups.get(skill.name, "Unassigned")),
                "origin": "portable-runtime-canonical",
                "source_review": (
                    "canonical portable runtime; adjacent license and source attribution recorded"
                    if attribution_path and license_value
                    else "canonical portable runtime; upstream license or plugin origin must be checked before redistribution"
                ),
                **status,
            }
        )
    from skill_ownership_declarations import load_ownership
    ownership = load_ownership(PROJECT, OUT / "skill-ownership-declarations.json")
    for record in records:
        record.update(ownership.get(record["name"], {}))
    return records


def manifest_payload(records: list[dict]) -> dict:
    from skill_material_ownership_supplement import load_supplement, metadata
    supplement = metadata(load_supplement(PROJECT))
    return {
        **({"material_ownership_supplement": supplement} if supplement is not None else {}),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "policy": "local use and redistribution are separate decisions",
        "active_route": ACTIVE_SOURCE_ROUTE,
        "record_count": len(records),
        "records": records,
    }


def check_manifest(records: list[dict], selection=None) -> dict[str, object]:
    manifest_path = OUT / "skill-source-review.json"
    errors: list[str] = []
    actual: dict = {}
    if not manifest_path.is_file():
        errors.append("missing-manifest")
    else:
        try:
            actual = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"invalid-manifest:{exc}")

    if not isinstance(actual, dict):
        errors.append("invalid-manifest-shape")
        actual = {}

    if selection is not None:
        from rights_source_selection import NAMES
        records=[r for r in records if r["name"] not in NAMES]
        actual=dict(actual)
        actual["records"]=[r for r in actual.get("records",[]) if r.get("name") not in NAMES]
        actual["record_count"]=len(actual["records"])
    expected_by_name = {record["name"]: record for record in records}
    actual_records = actual.get("records", []) if isinstance(actual, dict) else []
    if not isinstance(actual_records, list):
        errors.append("invalid-manifest-record-shape")
        actual_records = []
    actual_by_name = {
        record.get("name"): record
        for record in actual_records
        if isinstance(record, dict) and isinstance(record.get("name"), str)
    }
    if actual.get("active_route") != ACTIVE_SOURCE_ROUTE:
        errors.append("active-route-mismatch")
    if actual.get("record_count") != len(records):
        errors.append("record-count-mismatch")
    if set(actual_by_name) != set(expected_by_name):
        errors.append("skill-name-set-mismatch")

    compared_fields = (
        "path",
        "active_route",
        "compatibility_group",
        "redistribution_status",
        "license",
        "license_evidence",
        "attribution_evidence",
        "rights_holder",
        "ownership_basis",
        "ownership_review_status",
        "ownership_scope",
        "ownership_evidence",
        "independent_historical_authorship",
        "third_party_rights_granted",
    )
    for name in sorted(set(actual_by_name) & set(expected_by_name)):
        expected = expected_by_name[name]
        observed = actual_by_name[name]
        for field in compared_fields:
            if observed.get(field, "") != expected.get(field, ""):
                errors.append(f"record-mismatch:{name}:{field}")

    from skill_material_ownership_supplement import load_supplement, metadata
    expected_supplement = metadata(load_supplement(PROJECT))
    if actual.get("material_ownership_supplement") != expected_supplement:
        errors.append("material-ownership-supplement-mismatch")

    attribution_without_license = sorted(
        record["name"]
        for record in records
        if record.get("attribution_evidence") and not record.get("license_evidence")
    )
    if attribution_without_license:
        errors.append("attribution-without-license")

    return {
        "ok": not errors,
        "manifest": str(manifest_path),
        "record_count": len(records),
        "reviewed_license_attribution_count": sum(
            record.get("redistribution_status") == "reviewed-license-and-attribution" for record in records
        ),
        "declared_owner_count": sum(record.get("ownership_basis") == "user_declaration" and record.get("ownership_review_status") == "reviewed_user_declaration" for record in records),
        "ownership_is_independent_authorship": False,
        "attribution_without_license": attribution_without_license,
        "errors": errors,
    }



def check_internal_current(records: list[dict], policy_path: Path, policy_sha256: str) -> dict[str, object]:
    """Verify local Current source metadata without making a redistribution decision."""
    import rights_source_selection as source_base
    from rights_source_selection_v3 import Selection

    raw = check_manifest(records)
    selection = Selection(PROJECT, policy_path, policy_sha256).recheck()
    actual = source_base.decode((OUT / "skill-source-review.json").read_bytes())
    selected_roots = {row["path"].split("/", 1)[0] for row in selection.selected}
    expected = [row for row in records if Path(row["path"]).name in selected_roots]
    observed = actual.get("records", [])
    errors: list[str] = []
    if actual.get("active_route") != ACTIVE_SOURCE_ROUTE or type(actual.get("record_count")) is not int or actual.get("record_count") != len(records):
        errors.append("internal-manifest-header-mismatch")
    if not isinstance(observed, list) or any(not isinstance(row, dict) for row in observed):
        errors.append("internal-manifest-record-shape")
        observed = []
    if any(not isinstance(row.get("name"), str) for row in observed):
        errors.append("internal-manifest-name-shape")
        observed = []
    observed_names = [row.get("name") for row in observed]
    if len(set(observed_names)) != len(observed_names) or set(observed_names) != {row["name"] for row in records}:
        errors.append("internal-manifest-name-set-mismatch")
    actual_by_name = {row.get("name"): row for row in observed}
    for row in records:
        if actual_by_name.get(row["name"]) != row:
            errors.append("internal-manifest-record-mismatch:" + row["name"])
    if len(expected) != selection.selected_skill_count:
        errors.append("internal-selected-record-count-mismatch")
    for row in expected:
        if row.get("local_use_ok") is not True or actual_by_name.get(row["name"], {}).get("local_use_ok") is not True:
            errors.append("internal-local-use-unapproved:" + row["name"])
    selection.recheck()
    return {
        "ok": not errors,
        "scope": "current-internal-only-source-metadata",
        "source_selection_sha256": selection.digest,
        "selected_source_inventory_sha256": selection.policy["selected_source_inventory_sha256"],
        "source_review_manifest_sha256": selection.policy["source_review_manifest_sha256"],
        "record_count": len(expected),
        "reviewed_license_attribution_count": raw["reviewed_license_attribution_count"],
        "declared_owner_count": raw["declared_owner_count"],
        "ownership_is_independent_authorship": False,
        "attribution_without_license": raw["attribution_without_license"],
        "raw_source_review": raw,
        "rights_granted": False,
        "redistribution_authorized": False,
        "errors": errors,
    }

def md_table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    out.extend("| " + " | ".join(str(cell).replace("\n", " ") for cell in row) + " |" for row in rows)
    return "\n".join(out)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate the generated manifest without writing files.")
    parser.add_argument("--internal-current-selection", type=Path)
    parser.add_argument("--internal-current-selection-sha256")
    args = parser.parse_args()
    if bool(args.internal_current_selection) != bool(args.internal_current_selection_sha256):
        parser.error("internal Current source selection requires paired path and SHA-256")
    if args.internal_current_selection and not args.check:
        parser.error("internal Current source selection is read-only --check only")
    return args


def main() -> None:
    args = parse_args()
    records = build_records()
    if args.check and args.internal_current_selection:
        result = check_internal_current(records, args.internal_current_selection, args.internal_current_selection_sha256)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(0 if result["ok"] else 1)
    if args.check:
        result = check_manifest(records)
        from rights_source_selection import from_environment
        selection=from_environment(PROJECT)
        if selection is not None:
            raw=result
            result=check_manifest(records,selection)
            result.update(raw_source_review=raw,source_selection_sha256=selection.digest,rights_granted=False)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(0 if result["ok"] else 1)

    OUT.mkdir(parents=True, exist_ok=True)
    data = manifest_payload(records)
    (OUT / "skill-source-review.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    rows = [
        [
            record["name"],
            record["kind"],
            record.get("active_route", record.get("compatibility_group", "Unassigned")),
            record["path"],
            record["redistribution_status"],
            record.get("rights_holder", ""),
            record.get("ownership_basis", ""),
            record.get("ownership_review_status", ""),
            record.get("ownership_scope", {}).get("path", ""),
        ]
        for record in records
    ]
    md = (
        "# Skill Source Review Manifest\n\n"
        "Read When: Before installing, adapting, sharing, or packaging skills from the canonical portable runtime.\n"
        "Owner: Rule Governor.\n"
        "Update Trigger: Skill source packages, installed runtime mirrors, compatibility groups, or source-review policy changes.\n"
        "Validation: Re-run `python3 scripts/generate_skill_source_review.py`.\n\n"
        "Local use, declared ownership and redistribution are separate decisions. Reviewed user declarations identify PAISHU as holder only for the stated material scope; they do not prove independent historical authorship or change third-party licenses.\n\n"
        + md_table(["Name", "Kind", "Active Route / Compatibility Group", "Path", "Redistribution", "Declared Holder", "Ownership Basis", "Ownership Review", "Ownership Scope"], rows)
        + "\n"
    )
    (OUT / "skill-source-review.md").write_text(md, encoding="utf-8")
    print(json.dumps({"record_count": len(records), "json": str(OUT / "skill-source-review.json"), "markdown": str(OUT / "skill-source-review.md")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
