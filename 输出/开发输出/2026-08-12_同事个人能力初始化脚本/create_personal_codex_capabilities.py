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


SCRIPT_VERSION = "2026.08.12"
DEFAULT_WORKSPACE_NAME = "Codex-Personal-Workspace"
SAFE_SLUG_RE = re.compile(r"[^a-z0-9-]+")
FORBIDDEN_ROOTS = {
    Path("/").resolve(),
    Path.home().resolve().anchor and Path(Path.home().resolve().anchor).resolve(),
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
- `personal-memory/`: reviewed long-term notes the user chooses to keep.
- `skill-candidates/`: staged personal Skill drafts before installation.
- `service-plans/`: local service setup plans and health notes.

## Rules

- Do not import another user's memories, private knowledge base, service
  database, browser state, credentials, or Custom Agent implementation.
- Keep source materials traceable.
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


def profile_template(owner_name: str, brand_name: str) -> str:
    return f"""# Personal Profile Template

Owner: {owner_name}
Brand or workspace name: {brand_name}
Status: draft

Fill this in gradually with the user's own choices.

## Communication

- Preferred name:
- Language:
- Tone:
- Output folder:

## Workflows

- Repeated tasks worth turning into Skills:
- Tools used:
- External providers that need separate approval:

## Boundaries

- Never store secrets here.
- Never copy another user's memories or private facts here.
- Mark unverified claims as pending source.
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


def install_notes(py_cmd: str, owner_name: str, brand_name: str, prefix: str) -> str:
    return f"""# Install Notes

Generated for: {owner_name} / {brand_name}

## Run

Dry run:

```bash
{py_cmd} create_personal_codex_capabilities.py --dry-run --owner-name "{owner_name}" --brand-name "{brand_name}" --prefix {prefix}
```

Apply:

```bash
{py_cmd} create_personal_codex_capabilities.py --apply --owner-name "{owner_name}" --brand-name "{brand_name}" --prefix {prefix}
```

Create one extra personal Skill skeleton:

```bash
{py_cmd} create_personal_codex_capabilities.py --apply --owner-name "{owner_name}" --brand-name "{brand_name}" --prefix {prefix} --create-skill client-proposal-reviewer --skill-description "Review client proposal drafts for this user's own workflow."
```

After applying, restart Codex or start a new task if newly created Skills or
Custom Agents need to appear in discovery.
"""


def planned_files(args: argparse.Namespace) -> list[PlannedFile]:
    home = resolve_home(args.home)
    owner_name = title_case(args.owner_name or default_owner_name())
    brand_name = title_case(args.brand_name or f"{owner_name} Workspace")
    prefix = slugify(args.prefix or owner_name)
    workspace = (Path(args.workspace).expanduser() if args.workspace else home / DEFAULT_WORKSPACE_NAME).resolve()

    codex_root = home / ".codex"
    skills_root = codex_root / "skills"
    agents_root = codex_root / "agents"
    personal_root = codex_root / "personal-capabilities"
    candidates_root = workspace / "skill-candidates"

    files: list[PlannedFile] = []
    files.append(PlannedFile(workspace / "README.md", workspace_readme(owner_name, brand_name, prefix)))
    files.append(PlannedFile(workspace / "personal-memory/PROFILE.md", profile_template(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "knowledge-retrieval/README.md", knowledge_readme(owner_name, brand_name)))
    files.append(PlannedFile(workspace / "service-plans/local-knowledge-service-plan.md", vector_service_plan(owner_name, brand_name)))
    files.append(PlannedFile(personal_root / "INSTALL-NOTES.md", install_notes(detect_python_command(), owner_name, brand_name, prefix)))

    categories = [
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
    for category in categories:
        files.append(PlannedFile(workspace / "knowledge-retrieval" / category / ".gitkeep", ""))

    core_agents = {
        "orchestrator": (
            "Personal Orchestrator",
            "bounded planning, owner routing, and capability coordination",
            "AGENT_RUNTIME.md",
        ),
        "capability-builder": (
            "Personal Capability Builder",
            "personal Skill and Agent candidate planning",
            "AGENT_RUNTIME.md",
        ),
        "knowledge-steward": (
            "Personal Knowledge Steward",
            "user-owned knowledge intake, source hygiene, and retrieval readiness",
            "AGENT_RUNTIME.md",
        ),
    }
    full_agents = {
        "content-owner": (
            "Personal Content Owner",
            "content brief, local knowledge grounding, content QA, and delivery package review",
            "AGENT_RUNTIME.md",
        ),
        "technical-owner": (
            "Personal Technical Owner",
            "software architecture, implementation planning, validation, and technical risk",
            "AGENT_RUNTIME.md",
        ),
        "operations-owner": (
            "Personal Operations Owner",
            "runbooks, process design, service plans, and operational handoff",
            "AGENT_RUNTIME.md",
        ),
        "review-owner": (
            "Personal Review Owner",
            "quality review, safety review, and release-readiness checks",
            "AGENT_RUNTIME.md",
        ),
    }
    selected_agents: dict[str, tuple[str, str, str]] = {}
    if args.agent_set in {"core", "full"}:
        selected_agents.update(core_agents)
    if args.agent_set == "full":
        selected_agents.update(full_agents)

    for slug, (display, authority, runtime_file) in selected_agents.items():
        agent_name = f"{prefix}-{slug}-agent"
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
        "created_skill_candidates": [slugify(s, fallback="custom-skill") for s in args.create_skill],
        "safety": {
            "copies_source_owner_memories": False,
            "copies_source_owner_knowledge": False,
            "copies_databases_or_secrets": False,
            "deploys_services": False,
            "provider_login": False,
        },
        "files": [{"path": str(item.path), "sha256": sha256_text(item.content)} for item in files],
    }
    files.append(PlannedFile(personal_root / "personal-capability-init-manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", 0o600))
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


def validate_plan(files: Iterable[PlannedFile], home: Path) -> None:
    resolved_home = home.resolve()
    for item in files:
        target = item.path.resolve()
        if not str(target).startswith(str(resolved_home) + os.sep):
            raise SystemExit(f"Refusing target outside home: {target}")
        if target == resolved_home:
            raise SystemExit(f"Refusing home root target: {target}")


def print_plan(files: list[PlannedFile], args: argparse.Namespace) -> int:
    home = resolve_home(args.home)
    validate_plan(files, home)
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
    validate_plan(files, home)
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
