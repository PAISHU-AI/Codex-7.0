#!/usr/bin/env python3
"""Repair staged derived files with official semantics and branch-only deltas."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
CURRENT = PROJECT / "00_RUNTIME_GOVERNANCE/manifests"
DERIVED = ROOT / "derived/00_RUNTIME_GOVERNANCE/manifests"
INDEX_CURRENT = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"
INDEX_STAGED = ROOT / "derived/portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"
WHITE = "paishu-srt-whiteboard-animation"
WHITE_DESCRIPTION = "Plan and validate an SRT-driven whiteboard-animation workflow with scene segmentation, semantic annotation, staged rendering, and video QA. Use when a user supplies lawful local SRT content and asks for a whiteboard or hand-drawn explainer video; do not use for ordinary subtitles, generic video editing, or direct still-image generation."
DISTILL_DESCRIPTION = "Create a traceable, tested pack of multiple callable Codex skills when the user asks to turn a book, course, video or podcast transcript, long-form document set, repository, or proven workflow into reusable methods. Not for summaries, reviews, transcript cleanup, or author impersonation."


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def dump(path: Path, payload: object) -> None:
    write(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def index_candidate() -> None:
    text = INDEX_CURRENT.read_text(encoding="utf-8")
    marker = "| `paishu-social-card-skill` | `paishu-social-card-skill` |\n"
    if text.count(marker) != 1 or f"`{WHITE}`" in text:
        raise RuntimeError("compatibility-index precondition failed")
    text = text.replace(marker, marker + f"| `{WHITE}` | `{WHITE}` |\n")
    text = text.replace("## Change Log\n\n", "## Change Log\n\n- 2.27 (2026-08-27): Added `paishu-srt-whiteboard-animation` to the passive Content / Creative compatibility lookup; the active route remains unchanged.\n")
    text = re.sub(r"updated_at: .*", "updated_at: 2026-08-27T00:00+08:00", text)
    text = re.sub(r"last_verified_at: .*", "last_verified_at: 2026-08-27T00:00+08:00", text)
    write(INDEX_STAGED, text)


def installed_candidate() -> None:
    rows = json.loads((CURRENT / "installed-skills-portable.json").read_text(encoding="utf-8"))
    if any(row["name"] == WHITE for row in rows):
        raise RuntimeError("Whiteboard already present in current installed manifest")
    distill = [row for row in rows if row["name"] == "skill-distillation-pro"]
    if len(distill) != 1:
        raise RuntimeError("Distillation manifest identity mismatch")
    distill[0]["description"] = DISTILL_DESCRIPTION
    rows.append({"name": WHITE, "folder": WHITE, "compatibility_group": "Content / Creative", "path": f"portable-runtime/.codex/skills/{WHITE}", "description": WHITE_DESCRIPTION})
    rows.sort(key=lambda row: row["folder"])
    dump(DERIVED / "installed-skills-portable.json", rows)


def sources_candidate() -> list[dict[str, str]]:
    data = json.loads((CURRENT / "skill-sources.json").read_text(encoding="utf-8"))
    rows = data["portable_canonical_skills"]
    if any(row["name"] == WHITE for row in rows):
        raise RuntimeError("Whiteboard already present in current source manifest")
    rows.append({"name": WHITE, "path": f"portable-runtime/.codex/skills/{WHITE}", "active_route": "PAISHU Source Route"})
    rows.sort(key=lambda row: row["path"])
    dump(DERIVED / "skill-sources.json", data)
    return rows


def source_manifest_md(rows: list[dict[str, str]]) -> None:
    table = "\n".join(f"| {row['name']} | {row['active_route']} | {row['path']} |" for row in rows)
    body = "# Skill Sources Manifest\n\nRead When: Before reorganizing skill packages, installing from sources, or preparing a colleague/migration pack.\nOwner: Rule Governor.\nUpdate Trigger: Canonical portable runtime, staging repos, or installed runtime mirrors change.\nValidation: Canonical portable files exist and installed runtime remains flat for Codex compatibility.\n\n| Name | Active Route | Source Path |\n| --- | --- | --- |\n" + table + "\n"
    write(DERIVED / "skill-sources-manifest.md", body)


def tiers_candidate() -> None:
    data = json.loads((CURRENT / "skill-execution-tiers.json").read_text(encoding="utf-8"))
    if WHITE in data["tiers"]["intent-routed"] or WHITE in data["tiers"]["explicit-only"]:
        raise RuntimeError("Whiteboard already classified")
    data["tiers"]["intent-routed"] = sorted([*data["tiers"]["intent-routed"], WHITE])
    dump(DERIVED / "skill-execution-tiers.json", data)


def source_review_candidate() -> list[dict[str, object]]:
    data = json.loads((CURRENT / "skill-source-review.json").read_text(encoding="utf-8"))
    rows = data["records"]
    if any(row["name"] == WHITE for row in rows):
        raise RuntimeError("Whiteboard already source-reviewed")
    rows.append({
        "name": WHITE,
        "kind": "portable-canonical-skill",
        "path": f"portable-runtime/.codex/skills/{WHITE}",
        "active_route": "PAISHU Source Route",
        "compatibility_group": "Content / Creative",
        "origin": "portable-runtime-canonical",
        "source_review": "canonical portable runtime; upstream license or plugin origin must be checked before redistribution",
        "local_use_ok": True,
        "redistribution_status": "license-recorded-review-before-sharing",
        "license": "MIT",
        "license_evidence": f"portable-runtime/.codex/skills/{WHITE}/SKILL.md#frontmatter",
        "attribution_evidence": "",
    })
    rows.sort(key=lambda row: row["path"])
    data["generated_at"] = "2026-08-27T00:00:00+08:00"
    data["record_count"] = len(rows)
    dump(DERIVED / "skill-source-review.json", data)
    return rows


def source_review_md(rows: list[dict[str, object]]) -> None:
    table = "\n".join(f"| {row['name']} | {row['kind']} | {row['active_route']} | {row['path']} | {row['redistribution_status']} |" for row in rows)
    body = "# Skill Source Review Manifest\n\nRead When: Before installing, adapting, sharing, or packaging skills from the canonical portable runtime.\nOwner: Rule Governor.\nUpdate Trigger: Skill source packages, installed runtime mirrors, compatibility groups, or source-review policy changes.\nValidation: Re-run `python3 scripts/generate_skill_source_review.py`.\n\nLocal use and redistribution are separate decisions. A skill can be safe for local runtime use while still needing manual review before commercial or colleague distribution.\n\n| Name | Kind | Active Route / Compatibility Group | Path | Redistribution |\n| --- | --- | --- | --- | --- |\n" + table + "\n"
    write(DERIVED / "skill-source-review.md", body)


def main() -> None:
    index_candidate()
    installed_candidate()
    source_manifest_md(sources_candidate())
    tiers_candidate()
    source_review_md(source_review_candidate())
    print(json.dumps({"status": "repaired", "derived_file_count": 7, "runtime_governance_manifest_excluded": True, "print_image_reconciliation_excluded": True}, indent=2))


if __name__ == "__main__":
    main()
