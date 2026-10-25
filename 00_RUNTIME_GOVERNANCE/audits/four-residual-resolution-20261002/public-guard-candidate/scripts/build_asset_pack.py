#!/usr/bin/env python3
"""Build a complete personal migration pack or a sanitized colleague derivative."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tomllib
import zipfile
from datetime import date
from pathlib import Path

from current_package_contract import ASSET_PACKAGE_WORKSPACE_ROOT
from colleague_rights import (
    RIGHTS_NOTICE,
    RIGHTS_NOTICE_NAME,
    RIGHTS_MODULE_PATH,
    colleague_license_text,
    is_covered_attribution,
    is_skill_license,
    transform_preserving_legal_lines,
)


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE_RUNTIME = PROJECT / "portable-runtime"
EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".git"}
COLLEAGUE_POLICY_VERSION = "depersonalized-commercial-sensitive-redaction-v2"
CUSTOM_AGENT_REQUIRED_FIELDS = ("name", "description", "developer_instructions")
VECTOR_KNOWLEDGE_KIT = Path("tools/vector-knowledge-service-kit")
COLLEAGUE_FULL_FRAMEWORK_KIT = Path("tools/colleague-full-framework")
VECTOR_KNOWLEDGE_SKILLS = (
    "knowledge-base-architect",
    "structured-text-pipeline",
    "paishu-vector-knowledge-service",
)
VECTOR_SERVICE_SOURCE = PROJECT / "services/paishu-vector-knowledge-service"
COLLEAGUE_FRAMEWORK_AGENTS = (
    ("ceo", "Personal CEO", "cross-domain coordination and final integration"),
    ("cto", "Personal CTO", "software architecture and technical delivery"),
    ("cfo", "Personal CFO", "finance, pricing, and budget review"),
    ("cio", "Personal CIO", "systems, tooling, data flow, and integrations"),
    ("coo", "Personal COO", "operations, runbooks, and execution cadence"),
    ("cro", "Personal CRO", "revenue, sales, partnerships, and retention"),
    ("cmo", "Personal CMO", "marketing, positioning, channels, and campaigns"),
    ("cdo", "Personal CDO", "data, analytics, knowledge, and measurement"),
    ("cco", "Personal CCO", "customer communication and support quality"),
    ("cbo", "Personal CBO", "brand system and offer narrative"),
    ("cno", "Personal CNO", "network, ecosystem, and collaboration growth"),
    ("cqo", "Personal CQO", "quality standards, audits, and release readiness"),
    ("cgo", "Personal CGO", "growth experiments and measurable learning"),
    ("cleaner", "Personal Cleaner", "read-only cleanup scans and exact cleanup plans"),
    ("content-design", "Personal Content Design", "content brief, carrier plan, and QA"),
    ("fde", "Personal Field Delivery Engineer", "field implementation and productization handoff"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("personal", "colleague"), required=True)
    parser.add_argument("--output-root", default=str(ASSET_PACKAGE_WORKSPACE_ROOT))
    parser.add_argument("--date", default=date.today().strftime("%Y%m%d"), help="YYYYMMDD delivery suffix.")
    parser.add_argument("--replace", action="store_true", help="Replace only this profile/date delivery directory.")
    return parser.parse_args()


def ignore_copy(_: str, names: list[str]) -> set[str]:
    return {
        name
        for name in names
        if name in EXCLUDED_NAMES
        or ".bak-" in name
        or name.endswith((".pyc", ".pyo", ".swp"))
    }


def copy_tree(source: Path, destination: Path) -> None:
    shutil.copytree(source, destination, ignore=ignore_copy, dirs_exist_ok=True)


def ignore_vector_service_copy(_: str, names: list[str]) -> set[str]:
    return {
        name
        for name in names
        if name in {".DS_Store", "__pycache__", ".pytest_cache", ".git", ".venv", "data", "build"}
        or name == ".env"
        or name.startswith(".env.")
        or name.endswith((".pyc", ".pyo", ".swp", ".egg-info"))
    }


def copy_item(source: Path, payload: Path) -> None:
    destination = payload / source.relative_to(PROJECT)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        copy_tree(source, destination)
    else:
        shutil.copy2(source, destination)


def remove_path(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def validate_personal_custom_agents(root: Path) -> list[Path]:
    definitions = sorted(path for path in root.glob("*.toml") if path.is_file()) if root.is_dir() else []
    if not definitions:
        raise SystemExit(f"missing_personal_custom_agents={root}")
    names: list[str] = []
    for path in definitions:
        try:
            payload = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            raise SystemExit(f"invalid_custom_agent_toml={path}:{exc}") from exc
        for field in CUSTOM_AGENT_REQUIRED_FIELDS:
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip():
                raise SystemExit(f"invalid_custom_agent_field={path}:{field}")
        names.append(str(payload["name"]).strip())
    if len(names) != len(set(names)):
        raise SystemExit("duplicate_custom_agent_names=1")
    return definitions


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_fingerprint(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in EXCLUDED_NAMES or part.startswith("._") for part in path.relative_to(root).parts):
            continue
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(sha256_file(path).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def write_checksum_inventory(root: Path, checksum_name: str = "CHECKSUMS.sha256") -> None:
    lines: list[str] = []
    checksum_path = root / checksum_name
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path == checksum_path:
            continue
        if any(part in EXCLUDED_NAMES or part.startswith("._") for part in path.relative_to(root).parts):
            continue
        lines.append(f"{sha256_file(path)}  {path.relative_to(root).as_posix()}\n")
    write_text(checksum_path, "".join(lines))


def decodable_text(path: Path) -> str | None:
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    if b"\0" in raw:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def sanitize_identifier(value: str) -> str:
    replacements = (
        ("PAI总牛逼！", "PAIHANG Cool Job"),
        ("PAI总牛逼!", "PAIHANG Cool Job"),
        ("PAI总牛逼", "PAIHANG Cool Job"),
        ("PAI总", "PAIHANG"),
        ("PAI-zong-NB", "PAIHANG"),
        ("PAI-zong", "PAIHANG"),
        ("SHENLAN", "PAIHANG"),
        ("shenlan", "PAIHANG"),
        ("深澜智能", "PAIHANG"),
        ("深澜", "PAIHANG"),
        ("PAISHU", "PAIHANG"),
        ("Paishu", "Paihang"),
        ("paishu", "paihang"),
        ("/Users/hinchamtsang", "$HOME"),
        ("hinchamtsang", "PAIHANG-user"),
        ("GPT Codex PAISHU HONE", "PAIHANG Codex Runtime"),
        ("刘亦菲", "PAIHANG assistant"),
    )
    for before, after in replacements:
        value = value.replace(before, after)
    return value


def sanitize_colleague_copy(payload: Path) -> None:
    """Transform only the staging derivative; never touch source/live/portable roots."""
    for path in sorted(payload.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(payload)
        if relative == RIGHTS_MODULE_PATH:
            continue
        if is_covered_attribution(relative):
            path.unlink()
            continue
        if is_skill_license(relative):
            original = decodable_text(path)
            if original is None:
                raise SystemExit(f"skill_license_not_utf8={relative}")
            transformed = colleague_license_text(relative, original)
            if transformed != original:
                path.write_text(transformed, encoding="utf-8")
            continue
        original = decodable_text(path)
        if original is None:
            continue
        transformed = transform_preserving_legal_lines(relative, original, sanitize_identifier)
        if transformed != original:
            path.write_text(transformed, encoding="utf-8")
    for path in sorted(payload.rglob("*"), key=lambda item: len(item.parts), reverse=True):
        replacement = sanitize_identifier(path.name)
        if replacement == path.name:
            continue
        target = path.with_name(replacement)
        if target.exists():
            raise SystemExit(f"sanitized_path_collision={target}")
        path.rename(target)
    (payload / RIGHTS_NOTICE_NAME).write_text(RIGHTS_NOTICE, encoding="utf-8")


def build_vector_knowledge_install_kit(payload: Path) -> None:
    kit = payload / VECTOR_KNOWLEDGE_KIT
    required_files = (
        VECTOR_SERVICE_SOURCE / "pyproject.toml",
        VECTOR_SERVICE_SOURCE / "scripts/install_local_service.sh",
        VECTOR_SERVICE_SOURCE / "migration-kit/INSTALL-macOS.sh",
        VECTOR_SERVICE_SOURCE / "migration-kit/INGEST-KNOWLEDGE.sh",
        VECTOR_SERVICE_SOURCE / "migration-kit/INSTALL-Windows.ps1",
        VECTOR_SERVICE_SOURCE / "migration-kit/INGEST-KNOWLEDGE.ps1",
        VECTOR_SERVICE_SOURCE / "migration-kit/README-CrossPlatform.md",
        *(
            PROJECT / f"portable-runtime/.codex/skills/{skill_name}/SKILL.md"
            for skill_name in VECTOR_KNOWLEDGE_SKILLS
        ),
    )
    for source in required_files:
        if not source.is_file():
            raise SystemExit(f"missing_vector_knowledge_kit_source={source.relative_to(PROJECT)}")

    shutil.copytree(
        VECTOR_SERVICE_SOURCE,
        kit / "service-source",
        ignore=ignore_vector_service_copy,
        dirs_exist_ok=True,
    )
    for skill_name in VECTOR_KNOWLEDGE_SKILLS:
        copy_tree(
            PROJECT / f"portable-runtime/.codex/skills/{skill_name}",
            kit / "skills" / skill_name,
        )
    for source_name, target_name in (
        ("INSTALL-macOS.sh", "INSTALL-macOS.sh"),
        ("INGEST-KNOWLEDGE.sh", "INGEST-KNOWLEDGE.sh"),
        ("INSTALL-Windows.ps1", "INSTALL-Windows.ps1"),
        ("INGEST-KNOWLEDGE.ps1", "INGEST-KNOWLEDGE.ps1"),
        ("README-CrossPlatform.md", "README.md"),
    ):
        shutil.copy2(VECTOR_SERVICE_SOURCE / "migration-kit" / source_name, kit / target_name)
    for script_name in ("INSTALL-macOS.sh", "INGEST-KNOWLEDGE.sh"):
        (kit / script_name).chmod(0o700)
    write_text(
        kit / "BUILD-METADATA.txt",
        "\n".join(
            (
                "PAIHANG Vector Knowledge cross-platform installation kit",
                f"Generated: {date.today().isoformat()}",
                "Canonical skill authority: portable-runtime/.codex/skills/",
                "Platforms: macOS Homebrew PostgreSQL 17 with pgvector; Windows Docker Desktop pgvector image",
                "Included skills: knowledge-base-architect, structured-text-pipeline, paishu-vector-knowledge-service",
                "Excluded: current knowledge corpus, PostgreSQL data/backups, model cache, credentials, OAuth state, browser profiles, plugin caches",
                "Installers are dry-run by default. Apply requires the target user's own SILICONFLOW_API_KEY and separate knowledge-root ingestion.",
            )
        )
        + "\n",
    )


def colleague_visual_layout_rules() -> str:
    return """# Visual And Layout Rules

Read When: Before UI design, document design, slide design, visual QA, or any
formal HTML/PDF/DOCX/PPTX/Web Deck output in the target user's workspace.
Owner: Target user.
Update Trigger: The target user's visual taste, brand rules, carrier
requirements, or quality bar changes.
Validation: Inspect the rendered artifact or carrier-specific preview; confirm
hierarchy, typography, spacing, contrast, responsiveness or pagination, and no
source-owner private material.

## Source Boundary

This is a white-label rule template. It preserves reusable visual and layout
standards, but it does not include source-owner raw memories, private examples,
project evidence, knowledge corpus, databases, provider credentials, or
historical proof files. The target user should replace or extend it only with
their own approved examples and preferences.

## Core Standard

- Avoid generic template UI and plain block-stacked final files. Design must
  show intentional hierarchy, rhythm, and usable structure.
- Prioritize readability, workflow fit, maintainability, and information
  density before decoration.
- Use a small color system: primary, accent, neutral, and semantic roles. Keep
  contrast readable, avoid high-saturation backgrounds, and do not rely on one
  dominant blue-purple gradient style.
- Use CJK-complete font stacks when Chinese text may appear. Avoid missing
  glyphs. Bind typography to hierarchy: title, section, body, caption, table,
  number, and control labels should have stable sizes and weights.
- Use spacing as the first hierarchy tool. Prefer an 8-point grid, clear safe
  areas, and visible separation between background, live area, and internal
  padding.
- Keep card radius, border, shadow, and icon styles consistent. Shadows should
  indicate elevation, not decorate every block.
- Reserve motion, gradients, masks, and translucent overlays for hierarchy or
  visual integration. Do not add them when they make scanning harder.
- UI and tool surfaces need real states: loading, empty, error, disabled,
  success, permission, and long-content overflow.
- Images and icons must have stable dimensions, clear aspect ratios, and a
  consistent icon family or stroke style.
- For deliverables that render visually, run a preview check. Use screenshots,
  browser inspection, PDF preview, slideshow preview, or document pagination
  checks according to the carrier.

## Forbidden Defaults

- Do not treat a previous successful style as the default skin for every future
  artifact.
- Do not flatten editable text, tables, charts, or slide layers into screenshots
  unless the user explicitly asks for a static image.
- Do not invent business data, visual proof, customer quotes, or case results to
  make a page look stronger.
- Do not store private examples, credentials, raw chats, or source-owner memory
  in this rules file.
"""


def colleague_content_file_output_rules() -> str:
    return """# Content File Output Rules

Read When: Before producing or QA-checking final or near-final HTML, PDF, DOCX,
PPTX, Web Deck, XLSX, Markdown, long image, poster, card, report, proposal, or
courseware output.
Owner: Target user.
Update Trigger: The target user's carrier plan, visual rules, brand style,
document requirements, or QA standard changes.
Validation: Confirm the selected carrier set, design source, frozen visual
contract, native carrier generation, and final preview checks.

## Source Boundary

This template gives the target user a clean content-file standard without
copying source-owner memory, source materials, project governance evidence,
database, or private examples. User-specific facts must come from the target
user's own approved source material.

## Carrier Contract

- Choose output carriers from the actual request and accepted work plan. Do not
  automatically produce every format.
- Formal file packages should preserve a design/source file alongside delivery
  outputs when practical.
- Multi-carrier packages share one content source and one visual/semantic
  contract, but each carrier must be built natively: HTML for web/reading/design
  source, PDF for fixed print/reading, DOCX for native Word editing, PPTX for
  editable slides, XLSX for real workbook tables.
- HTML may be a PDF print source, but it is not a universal layout master for
  DOCX or PPTX.
- PPTX or PPT work defaults to 16:9 unless the user asks otherwise. A complete
  deck should define cover, table-of-contents, section divider, body, and
  closing page patterns.
- Web Deck output should behave like a browser-based horizontal presentation
  when it is part of a slide package.

## Preflight

Before formal design or export, freeze:

- content source and fact boundary;
- requested carriers and their purpose;
- visual direction, theme, color system, background approach, and chart/table
  style;
- typography scale, safe area, page/grid system, and responsive or pagination
  rules;
- image strategy, including no-text visual backgrounds when polished slide or
  proposal work needs them;
- QA evidence expected for each carrier.

## Data And Claims

- Use data only when it materially supports the conclusion, priority, risk,
  comparison, cost, benefit, or assumption.
- Keep data sparse and high signal.
- If reliable data is missing, mark it as pending source instead of inventing
  ROI, percentages, market size, platform rules, quotes, or case outcomes.

## External Providers

External providers may help with drafting, rendering, or media only when the
user explicitly approves the data transfer and provider action. Do not send
private knowledge roots, secrets, credentials, browser state, or database files
to a provider by default.

## Final QA

- No placeholders, internal notes, tool labels, fake headers/footers, broken
  page breaks, missing glyphs, overlapped text, orphan labels, or stale version
  residue.
- Fonts, spacing, colors, headers/footers, page numbers, tables, charts, and
  image positions are checked in the real carrier.
- Editable deliverables remain editable unless a static artifact was explicitly
  requested.
"""


def build_colleague_full_framework_kit(payload: Path) -> None:
    kit = payload / COLLEAGUE_FULL_FRAMEWORK_KIT
    agent_registry = {
        "schema": "colleague-full-capability-framework-template/v1",
        "template_agent_count": len(COLLEAGUE_FRAMEWORK_AGENTS),
        "install_time_agent_name_pattern": "<prefix>-<agent-key>-agent",
        "payload_custom_agent_files": 0,
        "source_owner_private_assets_included": False,
        "agents": [
            {
                "key": key,
                "display_name": display,
                "authority": authority,
                "generated_toml": f"$HOME/.codex/agents/<prefix>-{key}-agent.toml",
                "generated_runtime": f"$HOME/.codex/agents/<prefix>-{key}-agent/AGENT_RUNTIME.md",
            }
            for key, display, authority in COLLEAGUE_FRAMEWORK_AGENTS
        ],
    }
    write_text(kit / "agents/template-registry.json", json.dumps(agent_registry, ensure_ascii=False, indent=2) + "\n")
    write_text(
        kit / "agents/templates/agent-definition-template.toml",
        '''name = "user-prefix-example-agent"
description = "Template personal Codex Custom Agent owned by the target user. It is generated on the target machine and is not copied from another owner."
developer_instructions = """
Read the matching AGENT_RUNTIME.md before work. Use only the target user's own
workspace, knowledge root, examples, and approval boundary. Return PLAN when
source material, permissions, or validation are unclear.
"""
nickname_candidates = ["Personal Agent"]
sandbox_mode = "read-only"
approval_policy = "on-request"
approvals_reviewer = "user"

[agents]
max_threads = 2
max_depth = 1
job_max_runtime_seconds = 600
interrupt_message = true
''',
    )
    write_text(
        kit / "agents/templates/agent-runtime-template.md",
        """# Personal Agent Runtime Template

Read When: A request is routed to the generated personal Agent.
Owner: Target user.
Update Trigger: The target user's workflow, source materials, or approval
boundary changes.
Validation: Report changed paths, validation performed, residual risk, and the
next safe action.

## Boundaries

- Use only the target user's workspace and approved knowledge root.
- Do not copy another user's memories, knowledge corpus, private Agent
  implementations, databases, credentials, browser state, or provider sessions.
- Do not delete, overwrite, publish, deploy, upload, authenticate, or spend
  without explicit approval and platform permission.
""",
    )
    write_text(
        kit / "knowledge-root-template/README.md",
        """# Empty Personal Knowledge Root Template

This template describes the empty folder structure that the personalizer creates
as `knowledge-retrieval/` on the target machine. The package does not carry a
real corpus, RAG cards, database, backups, model cache, project evidence, or
private source files.
""",
    )
    write_text(
        kit / "runtime-memory-template/README.md",
        """# Blank Personal Runtime Memory Framework

This is a target-owned fillable framework. The installer creates the live
workspace copy under `personal-memory/`. It contains no source-owner memory and
does not automatically write `$HOME/.codex/memories`.
""",
    )
    write_text(kit / "runtime-memory-template/MEMORY.md", "# Memory Index\n\n- Stable profile: pending\n- Working preferences: pending\n- Durable decisions: pending\n")
    write_text(kit / "runtime-memory-template/PROFILE.md", "# Personal Profile\n\n- Preferred name: pending\n- Language: pending\n- Tone: pending\n- Boundaries: pending\n")
    write_text(kit / "runtime-memory-template/WORKING_STYLE.md", "# Working Style\n\n- Communication: pending\n- Execution: pending\n- Validation: pending\n- Deliverables: pending\n")
    write_text(kit / "runtime-memory-template/DECISIONS.md", "# Durable Decisions\n\n- Decision: pending\n- Scope: pending\n- Source: pending\n- Last verified: pending\n- Supersedes: none\n")
    for category in (
        "00_INBOX",
        "01_FAQ",
        "02_SOP",
        "03_PEOPLE",
        "04_PRODUCTS",
        "05_CASES",
        "06_RESEARCH",
        "07_POLICIES",
        "08_INTERFACES",
        "09_RAG_MATERIALS",
        "10_GOVERNANCE",
        "99_COMPILED_SKILLS",
    ):
        write_text(kit / "knowledge-root-template" / category / ".gitkeep", "")
    write_text(
        kit / "governance-template/AGENTS.template.md",
        """# Personal Codex Workspace Rules Template

Read When: At the start of work in the generated personal workspace.
Owner: Target user.
Update Trigger: The user's durable preferences, routing rules, knowledge roots,
or generated capability framework changes.
Validation: Dry-run the personalizer and confirm no source-owner memory,
knowledge corpus, database, secret, project evidence, or private Agent file is
imported.

## Boundary

- The workspace belongs only to the target user.
- The knowledge root starts empty.
- Skills from the package are reusable tools. Generated Agents and Skill
  candidates belong to the target user.
- Missing personal source material must produce `waiting_input`, not invented
  facts.
""",
    )
    write_text(
        kit / "governance-template/agent-routing-policy.template.md",
        """# Personal Agent Routing Policy Template

Use Personal CEO for bounded cross-domain coordination. Use exactly one C-Level
owner when a task clearly belongs to that domain. Use Cleaner only for read-only
cleanup scans and exact cleanup plans. Use Content Design for final or
near-final content packages. Use the capability-builder Skill only when repeated
work should become a narrow personal Skill candidate.
""",
    )
    write_text(
        kit / "governance-template/local-knowledge-base-workflow.template.md",
        """# Local Knowledge Workflow Template

Put only target-user approved source material into the generated
`knowledge-retrieval/` root. Keep secrets, browser exports, provider sessions,
database dumps, raw private chats, and another user's corpus out of the root.
Vector ingestion is a separate target-machine action after service health and
the target user's own API key are configured.
""",
    )
    write_text(
        kit / "rules/README.md",
        """# White-Label Rule Pack

This folder contains reusable visual, layout, and content-file output rules for
the target user's own workspace. These are templates extracted as general
standards only. They do not include source-owner raw memories, private examples,
project evidence, knowledge corpus, databases, credentials, provider sessions,
or private Custom Agent implementations.

Install-time personalizer output:

- `docs/design/visual-layout-rules.md`
- `docs/design/content-file-output-rules.md`
""",
    )
    write_text(kit / "rules/visual-layout-rules.md", colleague_visual_layout_rules())
    write_text(kit / "rules/content-file-output-rules.md", colleague_content_file_output_rules())
    write_text(
        kit / "RUN-FIRST.md",
        """# Run First

The main platform installer can run the personalizer automatically. To inspect
or rerun it manually from the installed project folder:

```bash
python3 tools/personalize/create_personal_codex_capabilities.py --dry-run --agent-set full --owner-name "<your-name>" --brand-name "<your-brand>" --prefix "<ascii-prefix>"
python3 tools/personalize/create_personal_codex_capabilities.py --apply --agent-set full --owner-name "<your-name>" --brand-name "<your-brand>" --prefix "<ascii-prefix>"
```

This creates a blank target-owned personal memory framework, target-owned Custom
Agent templates, an empty personal knowledge root, a capability-builder Skill,
clean workspace governance files, and white-label visual/layout rules. It does
not deploy the vector service, ingest knowledge, or copy source-owner memory.
""",
    )
    write_text(
        kit / "README.md",
        """# Colleague Full Capability Framework Kit

This kit carries templates only. It gives the target user the same capability
frame: a blank personal runtime memory framework, CEO, 12 C-Level owner Agents,
Cleaner, Content Design, Field Delivery, an empty knowledge structure, a
personal capability-builder Skill, and clean governance plus visual/layout
rules.

It intentionally excludes source-owner memories, knowledge contents, project
evidence, queue/audit records, databases, credentials, provider login state,
browser profiles, plugin caches, and private Custom Agent implementations.
""",
    )
    write_checksum_inventory(kit)


def prepare_colleague_runtime(payload: Path) -> None:
    runtime = payload / "portable-runtime"
    memories = runtime / ".codex/memories"
    remove_path(memories)

    preferences = runtime / ".codex/skills/yonghu-preferences"
    # Personal custom agents can embed owner-specific instructions and are not
    # a shareable colleague capability. Leave the target machine's agents alone.
    remove_path(runtime / ".codex/agents")
    remove_path(preferences / "scripts/setup-project-maintenance.mjs")
    write_text(
        preferences / "references/owner.json",
        json.dumps(
            {
                "user_display_name": "PAIHANG",
                "assistant_display_name": "PAIHANG",
                "fixed_ending": "PAIHANG Cool Job",
                "scope": "colleague-distribution-default",
                "status": "active",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
    )
    communication = preferences / "user-skills/communication-style.md"
    with communication.open("a", encoding="utf-8") as handle:
        handle.write(
            "\n## PAIHANG Distribution Default\n\n"
            "- Default distribution identifier: `PAIHANG`.\n"
            "- When a fixed closing phrase is required, use `PAIHANG Cool Job`.\n"
        )


def write_guarded_restore_script(path: Path, *, include_personal_agents: bool) -> None:
    required_agent_dir = (
        " portable-runtime/.codex/agents" if include_personal_agents else ""
    )
    required_memory_dir = (
        " portable-runtime/.codex/memories" if include_personal_agents else ""
    )
    custom_agent_status = (
        "portable_to_live_exact_a4_required"
        if include_personal_agents
        else "skipped_personal_agents_excluded_target_untouched"
    )
    write_text(
        path,
        f"""#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${{BASH_SOURCE[0]}}")/.." && pwd)"
cd "$ROOT"

if [[ "${{1:-}}" == "--apply" ]]; then
  echo "restore_apply_forbidden=1" >&2
  echo "mutation_authority=false" >&2
  echo "next_step=bind_exact_portable_to_live_a4_plan" >&2
  exit 2
elif [[ "${{1:-}}" != "--dry-run" ]]; then
  echo "usage: scripts/restore_on_new_mac.sh --dry-run" >&2
  exit 2
fi

for required in portable-runtime/.codex/skills portable-runtime/.agents/skills{required_agent_dir}{required_memory_dir}; do
  [[ -d "$required" ]] || {{ echo "missing_required_runtime_dir=$required" >&2; exit 1; }}
done
echo "restore_preview_source=portable-runtime"
echo "restore_preview_target=$HOME/.codex,$HOME/.agents"
echo "restore_preview_semantics=exact_portable_to_live_a4_required"
echo "mutation_authority=false"
echo "custom_agent_restore={custom_agent_status}"
echo "restore_dry_run_ready=0"
echo "next_step=obtain_exact_plan_prehash_a4_approval_and_platform_permission"
""",
    )
    path.chmod(0o755)


def write_payload_profile(payload: Path, profile: str, input_fingerprint: str) -> None:
    metadata: dict[str, object] = {
        "profile": profile,
        "built_at": date.today().isoformat(),
        "archive_contract": "The delivery README.md is intentionally outside the ZIP.",
        "restore_contract": "read-only-preview-exact-portable-to-live-a4",
    }
    if profile == "personal":
        metadata.update(
            {
                "package_kind": "complete-full-owner-codex-migration-install-pack",
                "purpose": "Complete owner-local Codex runtime migration, excluding only platform-managed and credential-bearing assets.",
                "memory_policy": "Preserve full portable personal runtime and project memory.",
                "skill_authority": "portable-runtime/.codex/skills",
                "custom_agent_authority": "portable-runtime/.codex/agents",
                "custom_agent_policy": "complete-personal-custom-agent-runtime",
                "custom_agent_count": len(list((payload / "portable-runtime/.codex/agents").glob("*.toml"))),
                "portable_runtime_fingerprint": tree_fingerprint(payload / "portable-runtime"),
            }
        )
    else:
        metadata.update(
            {
                "package_kind": "shareable-codex-install-asset-pack",
                "privacy_policy": "depersonalized-and-commercial-sensitive-redacted",
                "purpose": "Shareable Codex installation asset package generated only from a depersonalized and commercial-sensitive-redacted staging copy.",
                "memory_policy": "Exclude source-owner portable memories; include a blank target-owned workspace memory framework without automatically writing global Host memory.",
                "brand": "PAIHANG",
                "fixed_ending": "PAIHANG Cool Job",
                "build_origin": "staging-copy",
                "sanitization_policy": COLLEAGUE_POLICY_VERSION,
                "portable_input_fingerprint": input_fingerprint,
                "sanitized_runtime_fingerprint": tree_fingerprint(payload / "portable-runtime"),
                "skill_authority": "portable-runtime/.codex/skills",
                "custom_agent_policy": "excluded-personal-custom-agents",
                "custom_agent_count": 0,
                "install_time_personal_agent_framework": {
                    "template_kit": "tools/colleague-full-framework",
                    "personalizer": "tools/personalize/create_personal_codex_capabilities.py",
                    "generated_agent_count_full": len(COLLEAGUE_FRAMEWORK_AGENTS),
                    "source_owner_custom_agents_in_payload": False,
                    "default_generation_mode": "dry-run unless platform installer invokes target-owner apply",
                },
                "capability_inclusions": {
                    "personal-full-capability-framework": {
                        "template_kit": "tools/colleague-full-framework",
                        "personalizer": "tools/personalize/create_personal_codex_capabilities.py",
                        "generated_agent_count_full": len(COLLEAGUE_FRAMEWORK_AGENTS),
                        "generated_structures": [
                            "target-owned Custom Agent TOML/runtime templates",
                            "blank target-owned personal-memory framework",
                            "target-owned capability-builder Skill",
                            "empty target-owned knowledge-retrieval structure",
                            "clean target-owned AGENTS.md and governance docs",
                            "white-label visual/layout and content-file output rule docs",
                        ],
                        "data_policy": "no source-owner memories, knowledge contents, project evidence, databases, credentials, provider state, browser profiles, plugin caches, or private Custom Agent implementations bundled",
                    },
                    "blank-personal-runtime-memory-framework": {
                        "template_kit": "tools/colleague-full-framework/runtime-memory-template",
                        "generated_root": "personal-memory",
                        "generated_files": ["README.md", "MEMORY.md", "PROFILE.md", "WORKING_STYLE.md", "DECISIONS.md"],
                        "host_memory_policy": "does-not-automatically-write-$HOME/.codex/memories",
                        "data_policy": "blank target-owned templates only; no source-owner memory or transcript content",
                    },
                    "visual-layout-rule-pack": {
                        "template_kit": "tools/colleague-full-framework/rules",
                        "generated_docs": [
                            "docs/design/visual-layout-rules.md",
                            "docs/design/content-file-output-rules.md",
                        ],
                        "data_policy": "generalized white-label design and carrier rules only; no source-owner raw memories, private examples, corpus, evidence, credentials, or databases bundled",
                    },
                    "local-vector-knowledge-service": {
                        "runtime_skill": "portable-runtime/.codex/skills/paihang-vector-knowledge-service",
                        "install_kit": "tools/vector-knowledge-service-kit",
                        "service_source": "tools/vector-knowledge-service-kit/service-source",
                        "included_skills": [
                            "knowledge-base-architect",
                            "structured-text-pipeline",
                            "paihang-vector-knowledge-service",
                        ],
                        "data_policy": "no source-owner corpus, database, backups, model cache, credentials, OAuth state, browser profiles, or portable memories bundled",
                        "activation_policy": "dry-run by default; target user must provide their own SILICONFLOW_API_KEY, run apply explicitly, and ingest their own approved knowledge root",
                    }
                },
                "capability_exclusions": {
                    "source-owner-personal-memory": "excluded; only blank target-owned memory templates are included",
                    "personal-custom-agents": "excluded because owner-specific custom-agent instructions are not colleague-distribution assets"
                },
            }
        )
    write_text(payload / "PACKAGE_PROFILE.json", json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")


def write_external_readme(delivery: Path, payload_name: str, profile: str) -> None:
    if profile == "personal":
        title = "完整满血版个人迁移安装包"
        identity = "此包完整保留个人 Codex 能力、偏好、规则、记忆和项目资产；只排除平台管理的 `.system` 与凭据/登录态。"
    else:
        title = "PAIHANG 同事可共享 Codex 安装资产包"
        identity = "此包已去个人化并移除商业敏感信息，保留可复用 Skills、通用规则与提示词、安装恢复工具、空白个人记忆框架及完整验证链路；不携带源方 portable memories。"
    write_text(
        delivery / "README.md",
        f"""# {title} 安装说明

{identity}

此 `README.md` 故意位于 ZIP 外部；它是交付给 Codex 的安装说明书，不会被压缩进包内。

## 1. 校验与解压

在本文件所在目录执行：

```bash
shasum -a 256 -c {payload_name}.SHA256.txt
unzip -q {payload_name}.zip
cd {payload_name}
```

## 2. 恢复运行资产

先做只读预演：

```bash
bash scripts/restore_on_new_mac.sh --dry-run
```

包内脚本不提供 apply；它不能使用 `rsync --delete` 或 `rm -rf` 绕过治理。真实恢复必须由宿主为精确 Portable→Live 目标冻结 prehash/plan，分别取得 A4 批准与平台权限并通过严格 preflight。恢复会保留新电脑 Codex 自带的 `.system` skills。不要手动复制 OAuth、浏览器 profile、插件缓存、登录态或 API key；相关服务请在新电脑重新认证。

显式写入检查：`bash scripts/restore_on_new_mac.sh --apply` 必须失败关闭并输出 `restore_apply_forbidden=1`。

## 3. 触发 Codex 全局审核

完成恢复后，保持终端位于已解压包根目录，重新打开 Codex，并向 Codex 发送以下指令：

```text
对已安装运行时执行只读 profile-aware global audit：宿主先按 CEO_SCOPE_V1 自动派出唯一的 paishu-ceo-agent；识别 PACKAGE_PROFILE.json 的 {profile} profile；检查 canonical portable runtime、live runtime、技能发现、路由、同事包 portable memory 排除边界、敏感信息与身份/项目记忆边界、README 包外契约、包 SHA256；先报告 Cleaner P0-P4 清理优先级和独立 G01-G15 治理发现，任何修复另走绑定计划与批准。若目标电脑尚无个人 paishu-ceo-agent，标记 manual_check，不得回退到同类 Skill。
```

只有该 global audit 通过后，才把此运行时作为后续工作的基线。
""",
    )


def zip_payload(delivery: Path, payload: Path) -> tuple[Path, Path]:
    archive = delivery / f"{payload.name}.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as handle:
        for path in sorted(payload.rglob("*")):
            if path.is_file() and path.name != ".DS_Store":
                handle.write(path, path.relative_to(delivery))
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum_path = delivery / f"{payload.name}.SHA256.txt"
    write_text(checksum_path, f"{checksum}  {archive.name}\n")
    return archive, checksum_path


def build(profile: str, output_root: Path, suffix: str, replace: bool) -> Path:
    from public_distribution_preflight import public_preflight
    selection = public_preflight(PROJECT, "public" if profile == "personal" else "colleague")
    if profile == "colleague":
        selection.require_skills(VECTOR_KNOWLEDGE_SKILLS)
    if not PORTABLE_RUNTIME.is_dir():
        raise SystemExit(f"missing_portable_runtime={PORTABLE_RUNTIME}")
    if profile == "personal":
        validate_personal_custom_agents(PORTABLE_RUNTIME / ".codex/agents")
    input_fingerprint = tree_fingerprint(PORTABLE_RUNTIME)
    package_name = f"PAI-Personal-Codex-Asset-Pack-{suffix}" if profile == "personal" else f"PAIHANG-Codex-Colleague-Asset-Pack-{suffix}"
    delivery = output_root / profile / suffix
    if delivery.exists():
        if not replace:
            raise SystemExit(f"delivery_exists={delivery}; use --replace only for this profile/date delivery")
        remove_path(delivery)
    payload = delivery / package_name
    payload.mkdir(parents=True)

    # All transformations below happen only inside this fresh staging directory.
    selection.copy_runtime(payload / "portable-runtime", copy_tree)
    if profile == "personal":
        for item in (
            "skill_system/codex",
            "scripts",
            "services/paishu-vector-knowledge-service",
            "tests",
            "knowledge-retrieval",
            "docs",
            "00_RUNTIME_GOVERNANCE",
            ".ai_project.md",
            "AGENTS.md",
            "README.md",
            "START_HERE.md",
            "RESTORE_ON_NEW_MAC.md",
            "package.json",
        ):
            source = PROJECT / item
            if not source.exists():
                raise SystemExit(f"missing_required_item={item}")
            copy_item(source, payload)
        # The delivery-specific README is intentionally external; carrying the
        # workspace README at the payload root would violate that contract.
        remove_path(payload / "README.md")
        remove_path(payload / "portable-runtime/.codex/skills/.system")
        write_guarded_restore_script(
            payload / "scripts/restore_on_new_mac.sh",
            include_personal_agents=True,
        )
    else:
        remove_path(payload / "portable-runtime/.codex/skills/.system")
        prepare_colleague_runtime(payload)
        copy_item(PROJECT / "tools/personalize", payload)
        build_colleague_full_framework_kit(payload)
        build_vector_knowledge_install_kit(payload)
        write_guarded_restore_script(
            payload / "scripts/restore_on_new_mac.sh",
            include_personal_agents=False,
        )
        sanitize_colleague_copy(payload)
        write_checksum_inventory(payload / VECTOR_KNOWLEDGE_KIT)

    selection.recheck()
    write_payload_profile(payload, profile, input_fingerprint)
    write_external_readme(delivery, package_name, profile)
    zip_payload(delivery, payload)
    return delivery


def main() -> int:
    args = parse_args()
    output_root = (PROJECT / args.output_root).resolve()
    delivery = build(args.profile, output_root, args.date, args.replace)
    audit = PROJECT / "scripts/audit_asset_pack_profile.py"
    result = subprocess.run(
        ["python3", str(audit), "--profile", args.profile, "--delivery-dir", str(delivery)],
        check=False,
    )
    if result.returncode:
        return result.returncode
    restore_audit = PROJECT / "scripts/audit_asset_pack_restore_contract.py"
    restore_result = subprocess.run(
        ["python3", str(restore_audit), "--profile", args.profile, "--delivery-dir", str(delivery)],
        check=False,
    )
    if restore_result.returncode:
        return restore_result.returncode
    print(f"delivery_dir={delivery}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
