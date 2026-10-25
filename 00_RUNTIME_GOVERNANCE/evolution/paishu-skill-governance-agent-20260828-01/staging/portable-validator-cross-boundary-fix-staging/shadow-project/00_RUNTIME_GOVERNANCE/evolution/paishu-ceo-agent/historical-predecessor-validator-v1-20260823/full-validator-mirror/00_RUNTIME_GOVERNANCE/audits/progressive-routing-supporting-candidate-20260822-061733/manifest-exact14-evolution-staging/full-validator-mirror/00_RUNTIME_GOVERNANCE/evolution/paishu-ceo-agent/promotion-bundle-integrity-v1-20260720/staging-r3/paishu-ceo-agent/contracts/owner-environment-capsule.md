# Owner Environment Capsule Contract

Read for `CAPSULE` mode.

## Layered Deliverable

An owner environment is not one indiscriminate archive:

```text
PAISHU-CEO-Owner-Environment/
├── personal-runtime/             # restorable, governed runtime payload
├── conversation-archive/         # optional owner-only export, never restorable state
├── agent-derived-state/           # audited redacted repetition DB, no conversations
├── REPROVISION-MANIFEST.json     # Plugin/MCP/App/tool versions and reauth gaps
├── AUTHORITY-MAP.json
├── EXCLUSIONS.json
├── RESTORE-AND-REAUTH.md
├── G01-G15-AUDIT/
└── SHA256SUMS
```

The restorable runtime includes reviewed project assets, canonical Portable custom
Agents, Codex Skills, Agent Skills, preferences, governed memories, rules, prompts,
knowledge, evidence, manifests, restore tools, and required project source roots.

Exclude Codex-managed `.system`, tokens, cookies, passwords, private keys, OAuth,
browser profiles, login state, Plugin caches, App databases, model caches, hidden
system/developer prompts, internal reasoning, unrelated data, and unrequested large
source clones.

The Agent-owned database at
`$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3` is a separate derived
state asset. Include it in the personal capsule only after schema, mode-0600,
integrity, privacy, and hash checks. Never represent it as conversation history and
never merge it into `conversation-archive/`.

## Executable Inventory, Plan, And Build

Use `scripts/build_owner_capsule.py`. It is a standard-library, fail-closed builder
with three commands:

```text
inventory --spec <absolute-spec.json>
plan --spec <absolute-spec.json> --output <absolute-new-directory>
build --spec <absolute-spec.json> --output <absolute-new-directory> \
  --approval <absolute-approval.json>
```

`inventory` and `plan` are read-only and emit JSON to stdout. They do not create the
output directory. `build` is A4 and requires an exact approval bound to the current
spec digest, current plan digest, absolute new output realpath, local-only data-flow
flag, and computed approval digest. A changed source hash, missing source, stale
expected hash, changed output, approval mismatch, existing output, relative path,
symlink, special file, forbidden state, or copy/hash mismatch stops closed. A failed
build removes only the new partial output directory it created and never overwrites an
existing target.

The explicit JSON spec uses schema
`paishu-ceo-agent/owner-capsule-spec-v1`. Its `assets` object must contain every
category exactly once: all 15 categories are mandatory even when a category is an
empty list:

```text
runtime_paths
prompts_rules
roles_routing
custom_agents
codex_skills
agent_skills
preferences
memories
project_memory
knowledge_evidence
tools_reprovision
automation
dependencies
evolution_state
conversation_archive
```

Every asset declares an absolute `path` plus explicit `restorable`, `archive_only`,
and `reprovision_only` booleans. `conversation_archive` is archive-only;
`tools_reprovision` is reprovision-only; every other category is restorable. An
optional safe `name` controls the destination leaf, and optional `expected_sha256`
adds a frozen freshness check.

Inventory records, for every item, its canonical realpath, existence, regular-file
or directory type, aggregate byte size, SHA-256, freshness status and observed mtime,
plus the three disposition booleans. Directory hashes include sorted relative paths,
empty directories, file sizes, and file content hashes. Duplicate source realpaths or
destination names are rejected.

The built package has three hard layers:

```text
personal-runtime/       # restorable categories only
conversation-archive/   # archive-only visible conversation exports
reprovision/            # tool metadata and reinstall/reauth evidence only
```

It generates `MANIFEST.json`, `AUTHORITY-MAP.json`, `EXCLUSIONS.json`,
`REPROVISION-MANIFEST.json`, `RESTORE-AND-REAUTH.md`, and `SHA256SUMS`. The builder
never follows symlinks and verifies the source and copied hash after each copy.
High-confidence secret values, credential-bearing files, raw Codex session stores,
Plugin caches, browser profiles, login state, cookies, OAuth state, and private-key
material are release-blocking rather than silently excluded.

## Conversation Archive

Conversation export is optional, personal-only, archive-only, and A4. It cannot be
used as runtime memory and is not a supported thread restore mechanism.
Every generated conversation payload must declare `archive_only: true`.

Supported read surfaces:

- Codex desktop host `list_threads` followed by exact `read_thread` calls; or
- local Codex app-server `thread/list` followed by `thread/read` with
  `includeTurns: true`.

The supplied helper uses the app-server surface and exports only:

- threads whose `agentRole` is exactly `paishu-ceo-agent`; it explicitly requests
  all current `sourceKinds` so the app-server interactive default cannot hide the
  custom Agent's subAgent threads;
- `userMessage.content[]` entries whose type is `text`;
- `agentMessage.text`, including commentary/final phase metadata when present;
- minimal thread IDs, optional user-facing titles, timestamps, counts, redaction
  totals, and the API methods used.

It omits hook prompts, plans, reasoning, command execution, patches, tool calls,
MCP/dynamic calls, image generation, attachments, filesystem paths, cwd, session
IDs, raw App state, and private tool payloads. It must never copy, parse, walk,
search, or package `$HOME/.codex/sessions` or archived raw session stores.
Never copy `$HOME/.codex/sessions` under any capsule profile.
Hard rule: never copy $HOME/.codex/sessions.

Use a two-step flow:

1. inventory supported threads without message bodies;
2. obtain an A4 JSON approval bound to the exact thread IDs and absolute new output
   path, then export with `scripts/export_visible_threads.py`.

The output is a new mode-0600 JSON file. Existing outputs, symlinks, relative
targets, approval mismatch, unknown protocol response, unsupported message shape,
timeout, or secret-redaction failure stop closed. The helper never overwrites.
Secret redaction is defense in depth, not proof that the archive is safe; owner
review and approved encryption remain separate gates.

## Reprovision Manifest

For each Plugin, MCP, App, connector, CLI, SDK, or tool, record installed,
available, enabled, cached, and runtime-visible as separate states. Record safe
source/version evidence, credential dependency without values, permission/restart
requirements, target-machine install or reauthentication, and a health check.

Presence does not prove enablement, discovery, invocation, execution, or end-to-end
delivery. If a secure supported export or encryption path is absent, report
`archive_unavailable`; do not fall back to raw state.

## Acceptance

- personal runtime inventory, archive members, SHA-256, freshness, profile policy,
  Portable/Live parity, and restore dry-run pass;
- the explicit spec contains all required categories, every asset has a disposition,
  and `build` is bound to the exact A4 approval digest and a new absolute output;
- `MANIFEST.json`, `AUTHORITY-MAP.json`, `EXCLUSIONS.json`,
  `REPROVISION-MANIFEST.json`, `RESTORE-AND-REAUTH.md`, and `SHA256SUMS` parse or
  verify successfully;
- conversation claims match exact supported API results and exclusion counts;
- credentials and protected content are absent from payloads and manifests;
- restart, reinstall, reauth, manual checks, and unavailable capabilities are
  explicit.
