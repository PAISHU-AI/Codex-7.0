# Source Attribution

This <UserName>-owned workbench was synthesized from the reviewed collaboration mechanisms
already present in the canonical vendor adapters. It does not redistribute a vendor CLI,
credential, account state, command catalogue, or provider-specific code.

## Retained Mechanisms

- Agently Mail: two-stage write confirmation, self-described schema/limits, untrusted
  message handling, attachment disclosure, and terminal-state honesty.
- DingTalk Workspace: schema discovery, organization boundary, audience preview, batch
  limits, and untrusted remote-content handling.
- YoudaoNote: read-before-write, returned-ID verification, structured output, and the
  boundary that a cloud note service is not <UserName>'s knowledge authority.

Provider commands, authentication, IDs, resource semantics, versions, and upstream
licenses remain owned and documented by the adjacent vendor adapters and
`00_RUNTIME_GOVERNANCE/manifests/agent-skills-policy.json`.

The orchestration, provider-selection contract, normalized output envelope, and <UserName>
ownership model in this Skill are original <UserName> governance material.

## Composio Catalogue Second Pass

Repository: `composio-community/awesome-codex-skills`

Reviewed commit: `9c9da64cf1bbea611d43dd14a10788d55369b353`

The provider-neutral workflow reference directly adapts bounded mechanisms from these
licensed source folders:

- MIT: `notion-knowledge-capture`, `notion-meeting-intelligence`,
  `notion-research-documentation`, and `notion-spec-to-implementation`.
- Apache-2.0: `internal-comms`.

Retained mechanisms include artifact-type selection, audience and freshness intake,
source-ledger research, meeting objectives and timeboxed outputs, fact/decision/action
extraction, clarification blocks, spec-plan-task traceability, and format-aware internal
communication. Provider setup, OAuth instructions, Notion MCP calls, direct remote
creation or update, bundled templates, examples, and provider-specific schemas were not
retained.

`email-draft-polish`, `meeting-insights-analyzer`, `meeting-notes-and-actions`, and
`support-ticket-triage` have no source-folder license in the reviewed tree. They served
only as coverage-gap evidence. No source wording, examples, scripts, or assets were
copied; the additional provider-neutral patterns are independently authored <UserName>
material.

Applicable third-party notices are retained as `LICENSE-notion-mit.txt` and
`LICENSE-composio-apache-2.0.txt` in this directory.
