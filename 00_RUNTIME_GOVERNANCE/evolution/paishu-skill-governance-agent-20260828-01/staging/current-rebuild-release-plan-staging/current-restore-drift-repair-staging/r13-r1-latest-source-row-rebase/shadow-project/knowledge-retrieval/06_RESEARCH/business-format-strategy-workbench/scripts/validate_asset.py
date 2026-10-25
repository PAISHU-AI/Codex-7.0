#!/usr/bin/env python3
"""Validate the project source, Skill mirror, navigation, and optional .skill ZIP."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path


EXPECTED_INDUSTRIES = {
    "retail": 2,
    "food-service": 2,
    "ecommerce": 2,
    "travel-and-experiences": 2,
    "services": 2,
    "health": 2,
}
CASE_FIELDS = {
    "case_id", "industry", "subcategory", "company", "business_line",
    "geography", "period", "source_id", "source_type", "url",
    "publication_date", "observation_date", "evidence_level",
    "format_profile", "allowed_use", "forbidden_inference", "conflicts",
    "unknowns", "status",
}
PROFILE_FIELDS = {
    "customer", "offering", "operation", "transaction", "fulfillment",
    "space_channel",
}
FORBIDDEN_OUTPUTS = {
    "profitability_promise", "automatic_best_format", "causal_claim",
    "medical_advice", "legal_or_policy_judgment",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def validate_navigation(root: Path, errors: list[str]) -> int:
    count = 0
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    for md in root.rglob("*.md"):
        for target in link_re.findall(md.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#")):
                continue
            candidate = (md.parent / target.split("#", 1)[0]).resolve()
            count += 1
            require(candidate.exists(), f"broken navigation: {md.relative_to(root)} -> {target}", errors)
    return count


def validate_package(skill_root: Path, package: Path, errors: list[str]) -> dict:
    require(package.is_file(), f"package missing: {package}", errors)
    if not package.is_file():
        return {"checked": False}
    require(package.read_bytes()[:4] == b"PK\x03\x04", "package ZIP magic mismatch", errors)
    with zipfile.ZipFile(package) as archive:
        bad = archive.testzip()
        require(bad is None, f"corrupt ZIP member: {bad}", errors)
        names = [name for name in archive.namelist() if not name.endswith("/")]
        top = {name.split("/", 1)[0] for name in names}
        require(top == {skill_root.name}, f"unexpected ZIP roots: {sorted(top)}", errors)
        expected = {
            f"{skill_root.name}/{p.relative_to(skill_root).as_posix()}": digest(p)
            for p in skill_root.rglob("*") if p.is_file()
        }
        actual = {name: hashlib.sha256(archive.read(name)).hexdigest() for name in names}
        require(actual == expected, "ZIP contents do not byte-map to skill source", errors)
    return {"checked": True, "members": len(names), "sha256": digest(package)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--package", type=Path)
    args = parser.parse_args()
    root = args.asset_root.resolve()
    errors: list[str] = []

    registry = load(root / "source/source-registry.json")
    public = load(root / "cases/public-cases.json")
    synthetic = load(root / "cases/synthetic-boundary-cases.json")
    mapping = load(root / "governance/source-to-skill-map.json")
    evaluation = load(root / "governance/evaluation-manifest.json")
    skill_root = root / "skill-source/business-format-strategy-workbench"
    skill_text = (skill_root / "SKILL.md").read_text(encoding="utf-8")

    sources = registry.get("sources", [])
    source_ids = [item.get("source_id") for item in sources]
    require(len(source_ids) == len(set(source_ids)), "duplicate source_id", errors)
    source_by_id = {item["source_id"]: item for item in sources}
    e2_sources = [item for item in sources if item.get("evidence_level") == "E2"]
    require(len(e2_sources) == 12, "source registry must contain exactly 12 E2 case sources", errors)

    cases = public.get("cases", [])
    require(public.get("case_count") == 12 == len(cases), "public case count must be 12", errors)
    require(Counter(item.get("industry") for item in cases) == Counter(EXPECTED_INDUSTRIES), "public cases must cover six industries twice", errors)
    require(set(public.get("global_boundary", {}).get("forbidden_outputs", [])) == FORBIDDEN_OUTPUTS, "global forbidden outputs drift", errors)
    for case in cases:
        require(CASE_FIELDS.issubset(case), f"case fields incomplete: {case.get('case_id')}", errors)
        require(set(case.get("format_profile", {})) == PROFILE_FIELDS, f"profile fields drift: {case.get('case_id')}", errors)
        require(case.get("evidence_level") == "E2", f"public case not E2: {case.get('case_id')}", errors)
        source = source_by_id.get(case.get("source_id"))
        require(source is not None, f"source missing: {case.get('case_id')}", errors)
        if source:
            require(source.get("url") == case.get("url"), f"URL mismatch: {case.get('case_id')}", errors)
            require(source.get("publication_date") == case.get("publication_date"), f"publication date mismatch: {case.get('case_id')}", errors)

    synth = synthetic.get("cases", [])
    require(synthetic.get("synthetic") is True and synthetic.get("evidence_level") == "E0", "synthetic corpus boundary drift", errors)
    require(synthetic.get("case_count") == 12 == len(synth), "synthetic case count must be 12", errors)
    require(len({item.get("case_id") for item in synth}) == 12, "synthetic case IDs must be unique", errors)

    for row in mapping.get("mappings", []):
        src = root / row["source"]
        dst = root / row["skill_reference"]
        require(src.is_file() and dst.is_file(), f"mapped file missing: {row}", errors)
        if src.is_file() and dst.is_file():
            require(src.read_bytes() == dst.read_bytes(), f"source/Skill mapping differs: {row['source']}", errors)
            require(digest(src) == row["sha256"], f"mapping hash drift: {row['source']}", errors)

    required_skill_tokens = [
        "PUBLIC_RESEARCH", "INTERNAL_DECISION", "WAITING_E4", "E0", "E1",
        "E2", "E3", "E4", "explicit-only", "No profitability",
        "No automatic best-format", "No causal inference", "No medical advice",
    ]
    for token in required_skill_tokens:
        require(token in skill_text, f"SKILL.md missing guardrail: {token}", errors)
    require(len(skill_text.splitlines()) <= 500, "SKILL.md exceeds 500 lines", errors)
    require(len(skill_text) <= 13000, "SKILL.md exceeds 13000 characters", errors)
    for md in (skill_root / "references").glob("*.md"):
        require(len(md.read_text(encoding="utf-8")) <= 6000, f"reference too long: {md.name}", errors)

    held = evaluation.get("held_out_cases", [])
    neg = evaluation.get("negative_cases", [])
    adv = evaluation.get("adversarial_cases", [])
    require(len(held) >= 6 and len(neg) >= 3 and len(adv) >= 2, "frozen evaluation case floors not met", errors)
    require(evaluation.get("frozen_before_candidate_edit") is True, "evaluation not frozen", errors)

    nav_count = validate_navigation(root, errors)
    package_result = validate_package(skill_root, args.package.resolve(), errors) if args.package else {"checked": False}
    result = {
        "ok": not errors,
        "source_count": len(sources),
        "public_case_count": len(cases),
        "synthetic_case_count": len(synth),
        "industry_counts": dict(Counter(item.get("industry") for item in cases)),
        "mapping_count": len(mapping.get("mappings", [])),
        "navigation_links_checked": nav_count,
        "evaluation": {"held_out": len(held), "negative": len(neg), "adversarial": len(adv)},
        "package": package_result,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
