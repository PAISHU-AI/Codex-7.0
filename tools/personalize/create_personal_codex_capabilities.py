#!/usr/bin/env python3
"""Initialize a colleague-owned Codex capability workspace.

Default behavior is dry-run. Use --apply to create files under the target
user's home directory. The script creates empty personal scaffolding only: it
does not copy source-owner memories, knowledge, databases, API keys, browser
state, or private Custom Agent implementations.
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import platform
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from personal_memory_templates import (
    decisions_template,
    memory_index_template,
    personal_memory_readme,
    profile_template,
    working_style_template,
)


SCRIPT_VERSION = "2026.08.13"
DEFAULT_WORKSPACE_NAME = "Codex-Personal-Workspace"
SAFE_SLUG_RE = re.compile(r"[^a-z0-9-]+")
FORBIDDEN_ROOTS = {
    Path("/").resolve(),
    Path.home().resolve().anchor and Path(Path.home().resolve().anchor).resolve(),
}
KNOWLEDGE_CATEGORIES = [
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
]
CORE_AGENT_KEYS = ["ceo", "cleaner", "content-design"]
FULL_AGENT_KEYS = [
    "ceo",
    "cto",
    "cfo",
    "cio",
    "coo",
    "cro",
    "cmo",
    "cdo",
    "cco",
    "cbo",
    "cno",
    "cqo",
    "cgo",
    "cleaner",
    "content-design",
    "fde",
]
AGENT_CATALOG: dict[str, tuple[str, str, str]] = {
    "ceo": (
        "Personal CEO",
        "bounded cross-domain coordination, owner dispatch, governance planning, and final integration for this user's own workspace",
        "AGENT_RUNTIME.md",
    ),
    "cto": (
        "Personal CTO",
        "software architecture, implementation planning, technical validation, and engineering risk",
        "AGENT_RUNTIME.md",
    ),
    "cfo": (
        "Personal CFO",
        "finance, budget, pricing, unit economics, and money-risk review from user-provided sources",
        "AGENT_RUNTIME.md",
    ),
    "cio": (
        "Personal CIO",
        "information systems, tooling, data flow, integration planning, and internal operations technology",
        "AGENT_RUNTIME.md",
    ),
    "coo": (
        "Personal COO",
        "operating model, process design, runbooks, delivery cadence, and cross-functional execution",
        "AGENT_RUNTIME.md",
    ),
    "cro": (
        "Personal CRO",
        "revenue strategy, sales funnel, partnerships, retention, and customer-facing conversion work",
        "AGENT_RUNTIME.md",
    ),
    "cmo": (
        "Personal CMO",
        "marketing strategy, positioning, campaigns, channels, and content distribution planning",
        "AGENT_RUNTIME.md",
    ),
    "cdo": (
        "Personal CDO",
        "data strategy, analytics, knowledge assets, measurement, and evidence-backed decisions",
        "AGENT_RUNTIME.md",
    ),
    "cco": (
        "Personal CCO",
        "customer communication, community, support language, and relationship quality",
        "AGENT_RUNTIME.md",
    ),
    "cbo": (
        "Personal CBO",
        "brand system, offer narrative, visual identity direction, and brand consistency review",
        "AGENT_RUNTIME.md",
    ),
    "cno": (
        "Personal CNO",
        "network growth, ecosystem relationships, partnerships, and external collaboration planning",
        "AGENT_RUNTIME.md",
    ),
    "cqo": (
        "Personal CQO",
        "quality standards, acceptance checks, audits, release readiness, and defect prevention",
        "AGENT_RUNTIME.md",
    ),
    "cgo": (
        "Personal CGO",
        "growth experiments, acquisition loops, product-led growth, and measurable learning plans",
        "AGENT_RUNTIME.md",
    ),
    "cleaner": (
        "Personal Cleaner",
        "read-only cleanup scans, evidence-bound residue reports, and deletion plans that require explicit approval",
        "AGENT_RUNTIME.md",
    ),
    "content-design": (
        "Personal Content Design",
        "content brief, knowledge grounding, carrier planning, content QA, and delivery package review",
        "AGENT_RUNTIME.md",
    ),
    "fde": (
        "Personal Field Delivery Engineer",
        "field implementation, customer-context adaptation, delivery evidence, and productization handoff",
        "AGENT_RUNTIME.md",
    ),
}


@dataclass(frozen=True)
class PlannedFile:
    path: Path
    content: str
    mode: int = 0o644


def eprint(message: str) -> None:
    print(message, file=sys.stderr)


def slugify(value: str, fallback: str = "personal") -> str:
    lowered = value.strip().lower()
    lowered = lowered.replace("_", "-").replace(" ", "-")
    lowered = SAFE_SLUG_RE.sub("-", lowered)
    lowered = re.sub(r"-{2,}", "-", lowered).strip("-")
    return lowered[:48] or fallback


def title_case(value: str) -> str:
    cleaned = value.strip()
    return cleaned if cleaned else "Personal"


def sha256_text(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def resolve_home(raw_home: str | None) -> Path:
    home = Path(raw_home).expanduser() if raw_home else Path.home()
    home = home.resolve()
    if not str(home):
        raise SystemExit("Unable to resolve target home directory.")
    if home in FORBIDDEN_ROOTS:
        raise SystemExit(f"Refusing unsafe home directory: {home}")
    return home


def resolve_workspace(raw_workspace: str | None, home: Path) -> Path:
    workspace = Path(raw_workspace).expanduser() if raw_workspace else home / DEFAULT_WORKSPACE_NAME
    workspace = workspace.resolve()
    if workspace in FORBIDDEN_ROOTS:
        raise SystemExit(f"Refusing unsafe workspace directory: {workspace}")
    return workspace


def path_under(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
    except ValueError:
        return False
    return True


def detect_python_command() -> str:
    exe = Path(sys.executable).name or "python3"
    return "py -3" if platform.system().lower().startswith("win") else exe


def default_owner_name() -> str:
    user = getpass.getuser().strip()
    return user or "personal-user"


def agent_toml(agent_name: str, display_name: str, authority: str, runtime_file: str) -> str:
    return f'''name = "{agent_name}"
description = "{display_name} personal Codex Custom Agent. It owns {authority} for this user's own workspace. It is an Agent, not a Skill, plugin, daemon, scheduler, or source-owner clone."
developer_instructions = """
You are {agent_name}, a personal Codex Custom Agent for this user's own
workspace. You are not a Skill, plugin, MCP server, background daemon,
scheduler, or global router.

Before substantive work, read $CODEX_HOME/agents/{agent_name}/{runtime_file}.
Accept only a bounded user request or a structured handoff. Default to PLAN
when the target, source material, acceptance criteria, permissions, or safety
boundary is unclear.

Your authority is limited to {authority}. You do not own another person's
memories, source materials, private databases, credentials, browser sessions,
provider accounts, or package release authority. Do not import or invent those
assets. When a task needs personal knowledge, ask the user for their own source
material or use their own workspace knowledge root.

Supported modes are PLAN, EXECUTE, REVIEW, REPAIR, and HANDOFF. Return
complete, partial, waiting_input, manual_check, blocked, or waiting_approval
with changed artifacts, validation, residual risk, and the next safe action.
"""
nickname_candidates = ["{display_name}"]
sandbox_mode = "read-only"
approval_policy = "on-request"
approvals_reviewer = "user"

[agents]
max_threads = 2
max_depth = 1
job_max_runtime_seconds = 600
interrupt_message = true
'''


def agent_runtime(agent_name: str, display_name: str, authority: str, workspace_root: str) -> str:
    return f"""# {display_name} Runtime

Read When: A request is routed to `{agent_name}` or the user explicitly names it.
Owner: The local user who ran the personal capability initializer.
Update Trigger: This user's goals, workflows, knowledge sources, or approval
boundaries change.
Validation: Agent returns exact changed paths, validation performed, residual
risk, and next safe action.

## Scope

This Agent coordinates only this user's own workspace:

```text
{workspace_root}
```

Authority: {authority}.

## Boundaries

- Do not copy another user's memories, knowledge base, custom Agents, private
  prompts, browser state, databases, API keys, or local service credentials.
- Do not deploy services, log in to providers, spend credits, publish remotely,
  delete files, or overwrite active runtime assets without explicit user
  approval and platform permission.
- If source material is missing, return `waiting_input` instead of inventing
  user-specific facts.
- If a repeatable workflow emerges, propose a personal Skill candidate under
  this user's own skill-candidates folder before installing it.

## Working Pattern

1. Identify the user's actual goal and the artifact needed.
2. Check whether the task needs personal knowledge, a personal Skill, or a
   one-off answer.
3. Use only the minimum local files needed for the task.
4. Keep generated capabilities explicit and narrow until the user validates
   them on real work.
5. Report the result with changed paths and validation.
"""


def capability_skill_md(skill_name: str, owner_name: str, brand_name: str) -> str:
    return f"""---
name: {skill_name}
description: Use only when {owner_name} explicitly asks to design, stage, review, or update a personal Codex Skill for {brand_name}. Do not use for ordinary project work, broad routing, provider login, secret handling, or another user's capability system.
metadata:
  owner: "{owner_name}"
  brand: "{brand_name}"
  invocation: explicit-only
---

# Personal Capability Builder

This Skill helps the local user turn repeated work into a small, explicit,
auditable personal Skill.

## Workflow

1. Ask for 2-3 real examples of the repeated task.
2. Define the narrow trigger, owner, source materials, forbidden actions, and
   acceptance checks.
3. Stage the candidate under the user's `skill-candidates/` folder first.
4. Keep `SKILL.md` concise. Put detailed references in `references/` only when
   needed.
5. Do not install or overwrite an active Skill until the user approves the exact
   candidate path.
6. After installation, tell the user whether a new Codex session is needed for
   discovery.

## Safety

- Never embed credentials, API keys, cookies, browser profiles, private account
  data, or another person's memory.
- Never create broad triggers such as "always use this skill".
- Never create a same-named Agent and Skill as compatibility substitutes.
- If the work needs an external provider, produce a plan first and ask for
  explicit authorization before login, upload, spending, or remote writes.
"""


def openai_yaml(display_name: str, short_description: str, prompt: str) -> str:
    return f'''interface:
  display_name: "{display_name}"
  short_description: "{short_description}"
  default_prompt: "{prompt}"
'''


def custom_skill_md(skill_name: str, owner_name: str, brand_name: str, description: str) -> str:
    return f"""---
name: {skill_name}
description: "{description}"
metadata:
  owner: "{owner_name}"
  brand: "{brand_name}"
  status: draft
  invocation: explicit-only
---

# {skill_name}

Use this draft Skill only for the owner's own workflow. Replace this placeholder
with the actual procedure after testing it on real examples.

## Trigger

Use when the owner explicitly asks for `{skill_name}` or describes the exact
workflow this Skill owns.

## Inputs

- Source material:
- Desired output:
- Constraints:
- Validation:

## Workflow

1. Confirm the task belongs to this Skill.
2. Read only task-relevant local files or references.
3. Produce the requested artifact or plan.
4. Report changed paths, validation, and unresolved risks.

## Boundaries

- Do not use another user's private memories, knowledge, Agents, service data,
  credentials, or brand facts.
- Do not call external providers, upload files, or change accounts unless the
  owner explicitly approves that action.
- If source material is missing, ask for it instead of inventing facts.
"""


def workspace_readme(owner_name: str, brand_name: str, prefix: str) -> str:
    return f"""# {brand_name} Codex Personal Workspace

Owner: {owner_name}
Prefix: `{prefix}`
Created By: `create_personal_codex_capabilities.py`

This folder is the local user's own capability workspace. It starts empty by
design. Add only the user's own materials, decisions, examples, and workflow
notes.

## Folders

- `knowledge-retrieval/`: user-owned knowledge source material.
- `docs/design/`: user-owned visual, layout, and content-file output rules.
- `personal-memory/`: reviewed long-term notes the user chooses to keep.
- `skill-candidates/`: staged personal Skill drafts before installation.
- `service-plans/`: local service setup plans and health notes.

## Rules

- Do not import another user's memories, private knowledge base, service
  database, browser state, credentials, or Custom Agent implementation.
- Keep source materials traceable.
- Read `personal-memory/MEMORY.md` and its linked templates when a task depends
  on durable user preferences or prior decisions.
- Keep provider keys only in the provider's local config or approved secret
  store, never in this workspace.
"""


def knowledge_readme(owner_name: str, brand_name: str) -> str:
    return f"""# {brand_name} Knowledge Root

This is an empty local knowledge root for {owner_name}. Put only user-approved
source materials here.

Suggested categories:

- `00_INBOX/`: newly received material waiting for classification.
- `01_FAQ/`: frequently asked questions.
- `02_SOP/`: procedures and runbooks.
- `03_PEOPLE/`: public or user-approved people notes.
- `04_PRODUCTS/`: product or offer facts.
- `05_CASES/`: case studies and examples.
- `06_RESEARCH/`: reports and research notes.
- `07_POLICIES/`: policies, compliance, legal or operating rules.
- `08_INTERFACES/`: APIs, data contracts, schemas and tool interfaces.
- `09_RAG_MATERIALS/`: reviewed retrieval-ready material.
- `10_GOVERNANCE/`: knowledge lifecycle rules.
- `99_COMPILED_SKILLS/`: installable/shareable Skills created from reviewed knowledge.

Do not put secrets, cookies, browser exports, private account data, raw chat
transcripts, or another user's knowledge assets here.
"""


def vector_service_plan(owner_name: str, brand_name: str) -> str:
    return f"""# Local Knowledge Service Plan

Owner: {owner_name}
Workspace: {brand_name}
Status: plan only

This file is a placeholder for the user's own retrieval backend. Running the
initializer does not install PostgreSQL, Docker, embeddings, databases, API
keys, or any remote provider.

## Before Deployment

1. Confirm the user actually needs a local vector/retrieval service.
2. Choose a provider and embedding model.
3. Keep API keys only in a local config or secret store.
4. Import only the user's own approved `knowledge-retrieval/` source root.
5. Run a health check before claiming the service is available.

## Required Separation

- Corpus existence is not runtime availability.
- A Skill that describes retrieval is not a deployed backend.
- A database backup is not a shareable knowledge source.
- Provider ingestion requires explicit approval.
"""


def visual_layout_rules(owner_name: str, brand_name: str) -> str:
    return f"""# Visual And Layout Rules

Read When: Before UI design, document design, slide design, visual QA, or any
formal HTML/PDF/DOCX/PPTX/Web Deck output in this workspace.
Owner: {owner_name}.
Update Trigger: The user's visual taste, brand rules, carrier requirements, or
quality bar changes.
Validation: Inspect the rendered artifact or carrier-specific preview; confirm
hierarchy, typography, spacing, contrast, responsiveness or pagination, and no
source-owner private material.

## Source Boundary

This is a white-label rule template. It preserves reusable visual and layout
standards, but it does not include another user's raw memories, private
examples, project evidence, knowledge corpus, databases, provider credentials,
or historical proof files. Replace or extend it only with {owner_name}'s own
approved examples and preferences.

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
- Do not store private examples, credentials, raw chats, or another user's
  memory in this rules file.
"""


def content_file_output_rules(owner_name: str, brand_name: str) -> str:
    return f"""# Content File Output Rules

Read When: Before producing or QA-checking final or near-final HTML, PDF, DOCX,
PPTX, Web Deck, XLSX, Markdown, long image, poster, card, report, proposal, or
courseware output.
Owner: {owner_name}.
Update Trigger: The user's carrier plan, visual rules, brand style, document
requirements, or QA standard changes.
Validation: Confirm the selected carrier set, design source, frozen visual
contract, native carrier generation, and final preview checks.

## Source Boundary

This template gives {brand_name} a clean content-file standard without copying
another user's memory, source materials, project governance evidence, database,
or private examples. User-specific facts must come from {owner_name}'s own
approved source material.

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


def workspace_governance_rules(owner_name: str, brand_name: str, prefix: str) -> str:
    return f"""# {brand_name} Codex Workspace Rules

Read When: At the start of work in this personal workspace.
Owner: {owner_name}.
Update Trigger: The user's durable preferences, routing rules, knowledge roots,
or install-time capability framework changes.
Validation: Run the personal capability initializer in `--dry-run` mode and
verify no source-owner memories, knowledge corpus, databases, secrets, or
private custom Agent files were imported.

## Authority

- This workspace belongs only to {owner_name}.
- Generated Agent names use the `{prefix}` prefix.
- Runtime Skills copied from the package are reusable tooling. Generated Agents,
  knowledge files, profile notes, and Skill candidates must be created from this
  user's own source material.
- The local `knowledge-retrieval/` root starts empty. Fill it only with
  user-approved material.
- The local `personal-memory/` root starts as a blank target-owned framework.
  Fill it only with reviewed durable facts from this user; do not copy source-
  owner memory into it.
- Visual, layout, and formal file-output rules live under `docs/design/` and
  are templates until {owner_name} replaces or extends them with their own
  approved examples.

## Boundaries

- Do not import another person's memories, long-term context, project evidence,
  source corpus, databases, API keys, OAuth state, browser profiles, provider
  sessions, or private Agent implementations.
- Do not delete, overwrite, publish, upload, deploy, spend money, or change
  provider accounts without explicit approval and platform permission.
- If source material is missing, stop and ask for it instead of inventing
  personal facts.
- Keep generated Skills explicit-only until the user validates them on real work.

## Delivery Standard

Every substantive result should report:

- changed paths;
- validation performed;
- unresolved risk;
- next safe action.
"""


def agent_routing_policy(owner_name: str, brand_name: str, prefix: str) -> str:
    return f"""# Personal Agent Routing Policy

Owner: {owner_name}
Workspace: {brand_name}
Agent prefix: `{prefix}`

## Order

1. Use the Personal CEO Agent for bounded cross-domain coordination, governance
   plans, owner dispatch, or final integration.
2. Use one C-Level owner Agent when the final artifact clearly belongs to that
   domain.
3. Use the Cleaner Agent only for read-only cleanup scans and exact deletion
   plans. It does not grant deletion authority.
4. Use the Content Design Agent for final or near-final content assets that need
   knowledge grounding, carrier planning, and QA.
5. Use the Field Delivery Engineer Agent for user-approved field implementation
   and productization handoff.
6. Use the personal capability-builder Skill only when repeated work should
   become a narrow personal Skill candidate.

## Non-Routing Rules

- A Skill is not an Agent.
- A template is not proof that a service, database, or provider account is
  installed.
- A generated plan is not permission to write, delete, deploy, publish, upload,
  authenticate, or spend.
- Another user's package source is not this user's memory or knowledge authority.
"""


def local_knowledge_workflow(owner_name: str, brand_name: str) -> str:
    return f"""# Local Knowledge Workflow

Owner: {owner_name}
Workspace: {brand_name}
Root: `knowledge-retrieval/`

## Intake

1. Put new user-approved material in `00_INBOX/`.
2. Classify it into FAQ, SOP, people, products, cases, research, policies,
   interfaces, RAG materials, governance, or compiled Skill candidates.
3. Record the source, date received, and confidence level in the file itself.
4. Keep secrets, account exports, raw private chats, and unreviewed dumps out of
   this root.

## Retrieval

- Use the vector knowledge service kit only after the target user installs it
  with their own provider key and ingests their own approved knowledge root.
- Do not claim vector search is available until the service health check passes.
- Do not mix another user's corpus or database backup into this workspace.
"""


def agent_registry_json(prefix: str, selected_keys: Iterable[str]) -> str:
    agents = []
    for key in selected_keys:
        display, authority, runtime_file = AGENT_CATALOG[key]
        agent_name = f"{prefix}-{key}-agent"
        agents.append(
            {
                "key": key,
                "agent_name": agent_name,
                "display_name": display,
                "authority": authority,
                "toml": f"$HOME/.codex/agents/{agent_name}.toml",
                "runtime": f"$HOME/.codex/agents/{agent_name}/{runtime_file}",
            }
        )
    payload = {
        "schema": "personal-agent-framework-registry/v1",
        "agent_count": len(agents),
        "agents": agents,
        "source_owner_private_assets_included": False,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def install_notes(py_cmd: str, owner_name: str, brand_name: str, prefix: str) -> str:
    return f"""# Install Notes

Generated for: {owner_name} / {brand_name}

## Run

Dry run:

```bash
{py_cmd} create_personal_codex_capabilities.py --dry-run --owner-name "{owner_name}" --brand-name "{brand_name}" --prefix {prefix} --agent-set full
```

Apply:

```bash
{py_cmd} create_personal_codex_capabilities.py --apply --owner-name "{owner_name}" --brand-name "{brand_name}" --prefix {prefix} --agent-set full
```

Create one extra personal Skill skeleton:

```bash
{py_cmd} create_personal_codex_capabilities.py --apply --owner-name "{owner_name}" --brand-name "{brand_name}" --prefix {prefix} --agent-set full --create-skill client-proposal-reviewer --skill-description "Review client proposal drafts for this user's own workflow."
```

After applying, restart Codex or start a new task if newly created Skills or
Custom Agents need to appear in discovery.
"""


def planned_files(args: argparse.Namespace) -> list[PlannedFile]:
    home = resolve_home(args.home)
    owner_name = title_case(args.owner_name or default_owner_name())
    brand_name = title_case(args.brand_name or f"{owner_name} Workspace")
    prefix = slugify(args.prefix or owner_name)
    workspace = resolve_workspace(args.workspace, home)

    codex_root = home / ".codex"
    skills_root = codex_root / "skills"
    agents_root = codex_root / "agents"
    personal_root = codex_root / "personal-capabilities"
    candidates_root = workspace / "skill-candidates"

    files: list[PlannedFile] = []
    files.append(PlannedFile(workspace / "README.md", workspace_readme(owner_name, brand_name, prefix)))
    files.append(PlannedFile(workspace / "AGENTS.md", workspace_governance_rules(owner_name, brand_name, prefix)))
    files.append(PlannedFile(workspace / "docs/governance/agent-routing-policy.md", agent_routing_policy(owner_name, brand_name, prefix)))
    files.append(PlannedFile(workspace / "docs/knowledge/local-knowledge-base-workflow.md", local_knowledge_workflow(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "docs/design/visual-layout-rules.md", visual_layout_rules(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "docs/design/content-file-output-rules.md", content_file_output_rules(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "personal-memory/README.md", personal_memory_readme(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "personal-memory/MEMORY.md", memory_index_template(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "personal-memory/PROFILE.md", profile_template(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "personal-memory/WORKING_STYLE.md", working_style_template(owner_name)))
    files.append(PlannedFile(workspace / "personal-memory/DECISIONS.md", decisions_template(owner_name)))
    files.append(PlannedFile(workspace / "knowledge-retrieval/README.md", knowledge_readme(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "service-plans/local-knowledge-service-plan.md", vector_service_plan(owner_name, brand_name)))
    files.append(PlannedFile(personal_root / "INSTALL-NOTES.md", install_notes(detect_python_command(), owner_name, brand_name, prefix)))

    for category in KNOWLEDGE_CATEGORIES:
        files.append(PlannedFile(workspace / "knowledge-retrieval" / category / ".gitkeep", ""))

    selected_agent_keys: list[str] = []
    if args.agent_set == "core":
        selected_agent_keys = CORE_AGENT_KEYS
    elif args.agent_set == "full":
        selected_agent_keys = FULL_AGENT_KEYS
    files.append(PlannedFile(workspace / "agent-framework/AGENT_REGISTRY.json", agent_registry_json(prefix, selected_agent_keys)))

    for key in selected_agent_keys:
        display, authority, runtime_file = AGENT_CATALOG[key]
        agent_name = f"{prefix}-{key}-agent"
        files.append(PlannedFile(agents_root / f"{agent_name}.toml", agent_toml(agent_name, display, authority, runtime_file)))
        files.append(PlannedFile(agents_root / agent_name / runtime_file, agent_runtime(agent_name, display, authority, str(workspace))))

    builder_skill = f"{prefix}-capability-builder"
    files.append(PlannedFile(skills_root / builder_skill / "SKILL.md", capability_skill_md(builder_skill, owner_name, brand_name)))
    files.append(
        PlannedFile(
            skills_root / builder_skill / "agents/openai.yaml",
            openai_yaml(
                "Personal Capability Builder",
                "Stage narrow personal Skills from repeated work",
                "Help design a narrow personal Skill candidate from my own examples.",
            ),
        )
    )

    for raw_skill in args.create_skill:
        slug = slugify(raw_skill, fallback="custom-skill")
        if not slug.startswith(prefix + "-"):
            slug = f"{prefix}-{slug}"
        description = args.skill_description or f"Use only when {owner_name} explicitly asks for the {slug} personal workflow."
        files.append(PlannedFile(candidates_root / slug / "SKILL.md", custom_skill_md(slug, owner_name, brand_name, description)))
        files.append(
            PlannedFile(
                candidates_root / slug / "agents/openai.yaml",
                openai_yaml(
                    slug.replace("-", " ").title(),
                    "Draft personal Skill candidate",
                    f"Use the draft {slug} personal workflow.",
                ),
            )
        )

    manifest = {
        "schema": "personal-codex-capability-init/v1",
        "script_version": SCRIPT_VERSION,
        "created_at": "deterministic-template",
        "owner_name": owner_name,
        "brand_name": brand_name,
        "prefix": prefix,
        "home": str(home),
        "workspace": str(workspace),
        "agent_set": args.agent_set,
        "generated_custom_agent_count": len(selected_agent_keys),
        "generated_custom_agents": [f"{prefix}-{key}-agent" for key in selected_agent_keys],
        "created_skill_candidates": [slugify(s, fallback="custom-skill") for s in args.create_skill],
        "safety": {
            "copies_source_owner_memories": False,
            "creates_blank_target_owned_memory_framework": True,
            "copies_source_owner_knowledge": False,
            "copies_databases_or_secrets": False,
            "deploys_services": False,
            "provider_login": False,
        },
        "files": [{"path": str(item.path), "sha256": sha256_text(item.content)} for item in files],
    }
    files.append(PlannedFile(personal_root / "personal-capability-init-manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", 0o600))
    files.append(PlannedFile(workspace / "PERSONAL_CAPABILITY_INIT_RECEIPT.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", 0o600))
    return files


def check_existing(path: Path, content: str, force: bool) -> tuple[str, str]:
    if not path.exists():
        return "create", ""
    if path.is_dir():
        return "error", "target is a directory"
    existing = path.read_text(encoding="utf-8", errors="ignore")
    if existing == content:
        return "skip", "already up to date"
    if force:
        return "overwrite", "different existing file"
    return "error", "different existing file; rerun with --force to overwrite"


def validate_plan(files: Iterable[PlannedFile], home: Path, workspace: Path) -> None:
    resolved_home = home.resolve()
    resolved_workspace = workspace.resolve()
    allowed_roots = (resolved_home, resolved_workspace)
    for item in files:
        target = item.path.resolve()
        if not any(path_under(target, root) for root in allowed_roots):
            raise SystemExit(f"Refusing target outside home: {target}")
        if target in allowed_roots:
            raise SystemExit(f"Refusing root target: {target}")


def print_plan(files: list[PlannedFile], args: argparse.Namespace) -> int:
    home = resolve_home(args.home)
    workspace = resolve_workspace(args.workspace, home)
    validate_plan(files, home, workspace)
    print(json.dumps({
        "ok": True,
        "mode": "apply" if args.apply else "dry-run",
        "script_version": SCRIPT_VERSION,
        "target_home": str(home),
        "file_count": len(files),
        "agent_set": args.agent_set,
        "created_skill_candidates": args.create_skill,
    }, ensure_ascii=False, indent=2))
    for item in files:
        action, note = check_existing(item.path, item.content, args.force)
        print(f"{action:9s} {item.path}" + (f"  # {note}" if note else ""))
        if action == "error":
            return 2
    return 0


def apply_plan(files: list[PlannedFile], args: argparse.Namespace) -> int:
    home = resolve_home(args.home)
    workspace = resolve_workspace(args.workspace, home)
    validate_plan(files, home, workspace)
    status = print_plan(files, args)
    if status != 0:
        return status
    if not args.apply:
        print("\nDry run only. Re-run with --apply to create these files.")
        return 0

    for item in files:
        action, _note = check_existing(item.path, item.content, args.force)
        if action == "skip":
            continue
        if action not in {"create", "overwrite"}:
            return 2
        item.path.parent.mkdir(parents=True, exist_ok=True)
        item.path.write_text(item.content, encoding="utf-8")
        try:
            item.path.chmod(item.mode)
        except OSError:
            pass
    print("\nApply complete.")
    print("Next: restart Codex or open a new task if you need new Skills/Agents to appear.")
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create colleague-owned Codex capability scaffolding without copying another user's private assets.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preview planned files. This is the default.")
    mode.add_argument("--apply", action="store_true", help="Create or update files under the target home.")
    parser.add_argument("--home", help="Target home directory. Defaults to the current user's home.")
    parser.add_argument("--workspace", help=f"Personal workspace path. Defaults to $HOME/{DEFAULT_WORKSPACE_NAME}.")
    parser.add_argument("--owner-name", help="Local user's name. Defaults to the OS login name.")
    parser.add_argument("--brand-name", help="Local user's workspace or brand name.")
    parser.add_argument("--prefix", help="Lowercase prefix for generated Skills and Agents. Defaults to owner-name slug.")
    parser.add_argument("--agent-set", choices=["none", "core", "full"], default="core", help="Custom Agent scaffold set to create.")
    parser.add_argument("--create-skill", action="append", default=[], help="Create a draft personal Skill candidate with this slug. Can be repeated.")
    parser.add_argument("--skill-description", help="Description for --create-skill when creating one custom Skill.")
    parser.add_argument("--force", action="store_true", help="Overwrite different existing files inside the exact generated targets.")
    args = parser.parse_args(argv)
    if not args.apply:
        args.dry_run = True
    if args.skill_description and len(args.create_skill) != 1:
        raise SystemExit("--skill-description requires exactly one --create-skill.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    files = planned_files(args)
    return apply_plan(files, args)


if __name__ == "__main__":
    raise SystemExit(main())
