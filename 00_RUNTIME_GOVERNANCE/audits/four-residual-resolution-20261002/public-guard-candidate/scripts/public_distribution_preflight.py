"""Read-only, exact-source eligibility gate for public Skill distribution.

An externally reviewed policy digest is required. This validates the binding of
that decision; neither a license label nor this module grants distribution rights.
Internal Current selection is deliberately a separate contract.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
from pathlib import Path

import rights_source_selection as source


ROOTS = ("portable-runtime/.codex/skills", "portable-runtime/.agents/skills")
POLICY_FIELDS = {"schema", "project_root", "scope", "issued_at", "expires_at",
                 "source_review_sha256", "selected", "mutation_authority"}
ENTRY_FIELDS = {"path", "record_sha256", "inventory", "components", "eligibility"}
COMPONENT_FIELDS = {"path", "sha256", "source", "license", "notice"}
REVIEW_FIELDS = {"generated_at", "policy", "active_route", "record_count", "records"}
RECORD_FIELDS = {"name", "kind", "path", "active_route", "compatibility_group",
                 "origin", "source_review", "local_use_ok", "redistribution_status",
                 "license", "license_evidence", "attribution_evidence"}


def evidence(project: Path, value: object) -> None:
    source.exact(value, {"path", "sha256"})
    relative = value["path"]
    source.need(isinstance(relative, str) and relative and
                not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                "public_evidence_path")
    raw = source.read(project / relative, project)
    source.need(raw and source.sha(raw) == value["sha256"], "public_evidence_drift")


def review_records(project: Path, expected: str) -> dict[str, dict]:
    raw = source.read(project / source.REVIEW, project)
    source.need(source.sha(raw) == expected, "public_review_drift")
    value = source.decode(raw)
    source.exact(value, REVIEW_FIELDS)
    records = value["records"]
    source.need(isinstance(records, list) and type(value["record_count"]) is int and
                value["record_count"] == len(records) and
                value["active_route"] == "PAISHU Source Route", "public_review_shape")
    result = {}
    names = set()
    for record in records:
        source.exact(record, RECORD_FIELDS)
        source.need(all(isinstance(record[k], str) for k in RECORD_FIELDS - {"local_use_ok"})
                    and type(record["local_use_ok"]) is bool, "public_record_shape")
        path = record["path"]
        source.need(path not in result and record["name"] not in names, "public_duplicate_record")
        result[path] = record
        names.add(record["name"])
    return result


class Selection:
    def __init__(self, project: Path, policy_path: Path, digest: str, scope: str):
        self.project = Path(project)
        source.need(self.project.is_absolute() and self.project.resolve() == self.project,
                    "public_project")
        source.pathcheck(self.project, self.project, True)
        self.path, self.digest, self.scope = Path(policy_path), digest, scope
        raw = source.read(self.path, self.project)
        source.need(source.sha(raw) == digest, "public_untrusted_policy")
        policy = source.decode(raw)
        source.exact(policy, POLICY_FIELDS)
        source.need(policy["schema"] == "paishu/public-distribution-selection-v1" and
                    policy["project_root"] == str(self.project) and scope in {"public", "colleague"}
                    and policy["scope"] == scope and policy["mutation_authority"] is False,
                    "public_scope")
        source.need(source.utc(policy["issued_at"]) <= dt.datetime.now(dt.timezone.utc) <
                    source.utc(policy["expires_at"]), "public_expiry")
        records = review_records(self.project, policy["source_review_sha256"])
        selected = policy["selected"]
        source.need(isinstance(selected, list) and selected, "public_empty_selection")
        self.selected = {}
        for entry in selected:
            source.exact(entry, ENTRY_FIELDS)
            relative = entry["path"]
            source.need(isinstance(relative, str) and any(
                relative.startswith(root + "/") and len(Path(relative).parts) == len(Path(root).parts) + 1
                for root in ROOTS) and relative not in self.selected, "public_skill_path")
            record = records.get(relative)
            source.need(record is not None and source.sha(source.packed(record)) == entry["record_sha256"]
                        and record["local_use_ok"] is True and
                        record["active_route"] == "PAISHU Source Route" and
                        record["license"].strip(), "public_record_binding")
            source.need(entry["eligibility"] == "reviewed-distribution-eligible" and
                        record["redistribution_status"] == "reviewed-license-and-attribution" and
                        record["license_evidence"] and "#" not in record["license_evidence"] and
                        record["attribution_evidence"],
                        "public_unproven_rights")
            rows = source.inventory(self.project / relative)
            source.need(rows and any(row["path"] == "SKILL.md" for row in rows) and
                        rows == entry["inventory"], "public_tree_drift")
            components = entry["components"]
            source.need(isinstance(components, list) and len(components) == len(rows),
                        "public_component_coverage")
            bindings = {}
            for component in components:
                source.exact(component, COMPONENT_FIELDS)
                path = component["path"]
                source.need(isinstance(path, str) and path not in bindings, "public_component_duplicate")
                bindings[path] = component["sha256"]
                for kind in ("source", "license", "notice"):
                    evidence(self.project, component[kind])
                source.need(component["source"]["sha256"] == component["sha256"] and
                            component["license"]["path"] == record["license_evidence"] and
                            component["notice"]["path"] == record["attribution_evidence"],
                            "public_source_license_binding")
            source.need(bindings == {row["path"]: row["sha256"] for row in rows},
                        "public_component_binding")
            self.selected[relative] = rows

    def recheck(self) -> "Selection":
        return type(self)(self.project, self.path, self.digest, self.scope)

    def require_skills(self, names: tuple[str, ...]) -> None:
        source.need(all(f"{ROOTS[0]}/{name}" in self.selected for name in names),
                    "public_required_skill_excluded")

    def copy_runtime(self, destination: Path, copy_tree) -> None:
        self.recheck()
        for root in ROOTS:
            (destination / Path(root).relative_to("portable-runtime")).mkdir(parents=True, exist_ok=True)
        runtime = self.project / "portable-runtime"
        for folder in sorted(runtime.iterdir()):
            if folder.name in {".codex", ".agents"}:
                for child in sorted(folder.iterdir()):
                    if child.name != "skills":
                        target = destination / folder.name / child.name
                        if child.is_dir():
                            copy_tree(child, target)
                        else:
                            target.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy2(child, target)
            else:
                target = destination / folder.name
                if folder.is_dir():
                    copy_tree(folder, target)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(folder, target)
        for relative in self.selected:
            target = destination / Path(relative).relative_to("portable-runtime")
            copy_tree(self.project / relative, target)
            source.need(source.inventory(target) == self.selected[relative], "public_copy_drift")
        self.recheck()


def public_preflight(project: Path, scope: str = "colleague") -> Selection:
    path = os.environ.get("PAISHU_PUBLIC_SELECTION")
    digest = os.environ.get("PAISHU_PUBLIC_SELECTION_SHA256")
    source.need(bool(path) and bool(digest), "public_policy_required")
    return Selection(Path(project), Path(path), digest, scope).recheck()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--scope", choices=("public", "colleague"), required=True)
    args = parser.parse_args()
    selection = public_preflight(args.project, args.scope)
    print(source.packed({"scope": selection.scope, "selected_skills": len(selection.selected),
                         "policy_sha256": selection.digest, "mutation_authority": False}).decode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
