# Supported Host bounded read-only evidence

Owner: paishu-cio-agent; status: partial; mutation_authority=false.

Four exact tools were discovered in runtime ALL_TOOLS, then each invoked once in
functions.exec as tools[exactName]({}). Calls took place on 2026-10-05 UTC.
Only redacted projections were stored and emitted. No raw connector payload,
identity name, email, identifier, plan, token or login URL was retained.

| Exact method | Params | Tool return | Explicit auth | Count |
| --- | --- | --- | --- | --- |
| mcp__codex_apps__figma_whoami | {} | success | unknown | not applicable |
| mcp__codex_apps__github_list_installed_accounts | {} | success | unknown | 1 |
| mcp__codex_apps__github_list_installations | {} | success | unknown | 1 |
| mcp__codex_apps__hugging_face_hf_whoami | {} | success | unknown | not applicable |

Success means return without exception or isError=true. Authentication is unknown
because the safe projection did not establish an explicit boolean. Permission
scope is unknown for all four. Counts came from parsed returned list arrays;
only lengths were retained. Count does not mean all accounts or all permissions.
No equivalent retry or fallback was performed.

OpenAI Docs Skill was read and used for the official-documentation check.
[Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference)
documents memory use and generation settings.
[Developer commands](https://learn.chatgpt.com/docs/developer-commands)
documents /memories settings and external-agent /import.
[Sandbox Agents](https://developers.openai.com/api/docs/guides/agents/sandboxes)
documents SDK sandbox memory persistence. These scopes do not establish a
supported raw-byte reconciliation channel for this Codex Host Memory.
[App Server](https://learn.chatgpt.com/docs/app-server) was fetched; memory matches
concerned loaded thread state, and the attestation search found no match.

This bounded search established no new supported Host raw Memory reconciliation
or backend attestation channel. It does not prove universal absence. No backend,
private database, session, RPC, CLI export, login, setup or provider write was
attempted. Source, Live, Current, Host Memory, Queue, UI and hooks were untouched.
Old schema6b, 25matrix and usage_limits proofs were not repeated.

The metadata evidence cannot close all OAuth/privacy/DLP, all provider scopes,
production workflow coverage or backend identity acceptance. Primary should
independently accept this receipt and retain those unresolved boundaries.
Historical memory was used only as a boundary reminder; old drift counts were
not treated as current evidence.
