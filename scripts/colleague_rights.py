"""Bounded rights notices for the user-approved colleague package derivative."""

from __future__ import annotations

import re
from functools import lru_cache
import hashlib
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
SKILL_PREFIX = ("portable-runtime", ".codex", "skills")
COVERED_SKILLS = frozenset(
    {
        "agent-workflow-navigator",
        "color-adjustment-pro",
        "creative-content-production",
        "llm-whisperer-pro",
        "omnichannel-gmv-marketing-expert",
        "professional-cutout",
        "realistic-human-doll-swap",
        "script-to-seedance-production",
        "seedance-boyfriend-pov-prompter",
        "socrates",
        "verifying-information-sources",
        "visual-asset-card",
        "visual-corrector",
    }
)
RIGHTS_NOTICE_NAME = "RIGHTS-NOTICE.md"
RIGHTS_MODULE_PATH = Path("scripts/colleague_rights.py")
RETIRED_BRAND_LICENSE = Path("portable-runtime/.codex/skills/prototype-distiller/LICENSE")
RETIRED_BRAND_LICENSE_SOURCE_SHA256 = "5ee53d4dd67b4b7a8df9a99d4b139580339cda36f47697ebab4ab430f8582827"
RETIRED_BRAND_LICENSE_DERIVED_SHA256 = "348c29ce192bfeaa41b33911de93eacb80a3ac2cfe016cb3f4f362af18b07cf9"
RETIRED_BRAND_HOLDER_SUFFIX = " (光核云启智能信息（广州）有限公司 ｜ 光核智能 · 深澜智能)"
RIGHTS_NOTICE = """# PAISHU colleague package rights notice

Copyright (c) 2026 PAISHU. PAISHU retains ownership of the original material it owns in this package. Original third-party names, citations, licenses, and notices retain their respective rights.

For the PAISHU-owned or PAISHU-licensable portions of only the Skills listed below, PAISHU grants an authorized recipient of the Codex-HONE-Colleague-Mac or Codex-HONE-Colleague-Windows package a nonexclusive, nontransferable permission to install, run, make necessary backup copies, and adapt those portions for the recipient's own internal use. This is the prior written permission referenced in those Skills' PAISHU Proprietary LICENSE files, limited to these uses. It grants no right to redistribute, publicly upload, sell, sublicense, or commercially exploit the package or its contents. The recipient must keep existing copyright and third-party notices. No right is granted over material owned by a third party; its own terms continue to apply.

Covered Skill folders: agent-workflow-navigator, color-adjustment-pro, creative-content-production, llm-whisperer-pro, omnichannel-gmv-marketing-expert, professional-cutout, realistic-human-doll-swap, script-to-seedance-production, seedance-boyfriend-pov-prompter, socrates, verifying-information-sources, visual-asset-card, visual-corrector.

This notice applies only to these colleague packages and these 13 Skill folders. It does not change Canonical Portable, Live, Current, or the terms of other Skills.
"""

LEGAL_LINE = re.compile(
    r"(?:\b(?:copyright|licen[sc]e|author)\s*:|\bCopyright\b|©).*(?:PAISHU)|(?:PAISHU).*(?:\bCopyright\b|©)",
    re.IGNORECASE,
)


def skill_name(relative: Path) -> str | None:
    parts = relative.parts
    if len(parts) < 5 or parts[:3] != SKILL_PREFIX:
        return None
    return parts[3]


def is_skill_license(relative: Path) -> bool:
    return skill_name(relative) is not None and len(relative.parts) == 5 and relative.name == "LICENSE"


def colleague_license_text(relative: Path, canonical_content: str) -> str:
    if relative != RETIRED_BRAND_LICENSE:
        return canonical_content
    digest = hashlib.sha256(canonical_content.encode("utf-8")).hexdigest()
    if digest == RETIRED_BRAND_LICENSE_DERIVED_SHA256:
        return canonical_content
    if digest != RETIRED_BRAND_LICENSE_SOURCE_SHA256:
        raise ValueError("retired_brand_license_source_drift")
    if canonical_content.count(RETIRED_BRAND_HOLDER_SUFFIX) != 1:
        raise ValueError("retired_brand_license_phrase_drift")
    return canonical_content.replace(RETIRED_BRAND_HOLDER_SUFFIX, "")


@lru_cache(maxsize=1)
def canonical_skill_names() -> dict[str, str]:
    root = PROJECT / "portable-runtime/.codex/skills"
    result: dict[str, str] = {}
    for path in root.iterdir():
        if not path.is_dir() or not (path / "SKILL.md").is_file():
            continue
        derivative = path.name.replace("PAISHU", "PAIHANG").replace("Paishu", "Paihang").replace("paishu", "paihang")
        if derivative in result and result[derivative] != path.name:
            raise ValueError(f"ambiguous_colleague_skill_name={derivative}")
        result[derivative] = path.name
        result[path.name] = path.name
    return result


def canonical_skill_file(relative: Path) -> Path | None:
    name = skill_name(relative)
    canonical_name = canonical_skill_names().get(name or "")
    if canonical_name is None:
        return None
    return PROJECT.joinpath(*SKILL_PREFIX, canonical_name, *relative.parts[4:])


def is_covered_attribution(relative: Path) -> bool:
    return (
        skill_name(relative) in COVERED_SKILLS
        and len(relative.parts) == 6
        and relative.parts[-2:] == ("references", "source-attribution.md")
    )


def is_legal_line(relative: Path, line: str) -> bool:
    return skill_name(relative) is not None and bool(LEGAL_LINE.search(line))


def transform_preserving_legal_lines(relative: Path, content: str, transform) -> str:
    if skill_name(relative) is None:
        return transform(content)
    return "".join(
        line if is_legal_line(relative, line) else transform(line)
        for line in content.splitlines(keepends=True)
    )


def approved_paishu_content(relative: Path, content: str) -> bool:
    if relative == Path(RIGHTS_NOTICE_NAME):
        return content == RIGHTS_NOTICE
    if relative == RIGHTS_MODULE_PATH:
        return content == (PROJECT / relative).read_text(encoding="utf-8")
    canonical = canonical_skill_file(relative)
    if is_skill_license(relative):
        return (
            canonical is not None
            and canonical.is_file()
            and content == colleague_license_text(relative, canonical.read_text(encoding="utf-8"))
        )
    if canonical is None or not canonical.is_file():
        return False
    canonical_legal_lines = {
        line for line in canonical.read_text(encoding="utf-8").splitlines()
        if is_legal_line(relative, line)
    }
    return all(
        line in canonical_legal_lines and is_legal_line(relative, line)
        for line in content.splitlines()
        if "paishu" in line.casefold()
    )
