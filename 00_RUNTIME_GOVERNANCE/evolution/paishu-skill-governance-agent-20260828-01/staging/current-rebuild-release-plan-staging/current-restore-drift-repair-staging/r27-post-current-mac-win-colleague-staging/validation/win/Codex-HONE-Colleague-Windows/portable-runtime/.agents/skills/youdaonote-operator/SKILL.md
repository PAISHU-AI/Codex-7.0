---
name: youdaonote-operator
description: Use when the user explicitly selects YoudaoNote, or when `enterprise-collaboration-workbench` selects this adapter after capability and authority checks for Youdao cloud-note, folder, todo, search, read, create, update, organize, clip, or delete operations.
license: MIT
metadata:
  version: "1.0.0"
---

# YoudaoNote Operator

Operate Youdao cloud notes through the current `youdaonote` CLI without automatic installers or a second <UserName> knowledge authority.

## Activation boundary

Use only when the user explicitly selects YoudaoNote or <UserName>'s
`enterprise-collaboration-workbench` selects it after a capability matrix. The <UserName>
owner retains collaboration intent, provider choice, data boundary, and verification.
Do not route ordinary local notes, project documentation, or <UserName>
`knowledge-retrieval/` work here. Do not install the separate Youdao LLM Wiki Skill; its
cloud knowledge authority overlaps the local canonical knowledge workflow.

## Capability gate

```bash
command -v youdaonote
youdaonote -s ydn version
youdaonote -s ydn help --json
```

The reviewed official Skill requires CLI `>=1.3.3`. If absent or outdated, do not run a curl-pipe installer automatically. Point to the official guide and request approval for any network install/upgrade. API keys must be entered locally; never ask the user to paste one into chat or echo it.

## Safe workflow

1. Use `--json` and current `help --json` as the command authority.
2. Prefer read-only `search`, `list`, `read`, `recent`, `todo list`, and `todo groups` for discovery.
3. Before create/save/update/rename/move/clip or todo writes, show title, target folder/group, format, source URL/file, and whether content leaves the machine. Execute only after an explicit user request or confirmation covering that exact write.
4. Before any delete or group delete, name the exact ID/title and stop for fresh confirmation.
5. For Markdown, use `save` with `type: "md"` and `contentFile`; `create` is plain text and can silently lose formatting.
6. Validate writes by reading/listing the returned ID. Never guess file, folder, todo, or group IDs.

Read command details in [capabilities-and-safety.md](references/capabilities-and-safety.md) and source details in [source-provenance.md](references/source-provenance.md).

## <UserName> result envelope

Return `capability`, `provider=youdaonote`, `availability`, `authorization`, `operation`,
`target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`, `result`,
`verification`, and `cleanup`. Keep cloud-note ingress/egress distinct from <UserName>'s
local knowledge authority.
