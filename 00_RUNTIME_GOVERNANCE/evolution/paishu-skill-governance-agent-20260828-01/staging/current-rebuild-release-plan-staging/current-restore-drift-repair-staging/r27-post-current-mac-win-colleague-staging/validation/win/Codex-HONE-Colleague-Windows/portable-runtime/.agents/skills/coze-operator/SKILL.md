---
name: coze-operator
description: Use when the user explicitly selects Coze, or when `agent-product-delivery-lead` selects this adapter after capability and authority checks for existing Coze bots, chat, conversations, workflows, datasets, files, audio, workspaces, publication, or execution.
license: MIT
metadata:
  version: "1.0.0"
---

# Coze Operator

Operate Coze through an installed official SDK or the documented OpenAPI. <UserName>'s
`agent-product-delivery-lead` owns the Agent outcome, portable contracts, provider
selection, grounding, evaluation, and release. Invoke this adapter explicitly only after
that owner selects Coze or the user names it; never self-select from generic chatbot,
workflow, knowledge-base, file, or audio intent.

## Establish the boundary

1. Read `references/capabilities-and-safety.md` for the reviewed resource surface and action gates.
2. Read `references/source-provenance.md` when selecting an SDK, API resource, or method.
3. Confirm whether the target is `coze.cn`, `coze.com`, or a user-controlled Coze Studio endpoint. Never infer the region from a token or resource ID.
4. Inspect the installed official SDK and its version. Do not install, upgrade, or authenticate without separate authority.
5. Read credentials from the approved runtime environment. Never display or persist them.

## Execute in five phases

### 1. Scope

Record the account/region, workspace, resource type, resource ID, requested outcome, expected data flow, and whether the action may consume quota or money. Resolve ambiguous names to IDs with read-only list/retrieve calls before proposing a mutation.

### 2. Classify

- **Read-only:** list or retrieve metadata, versions, run history, upload status, or other existing state.
- **Remote execution:** chat, workflow run/resume, speech, transcription, realtime audio, speaker identification, or other model/media processing. Treat as potentially metered.
- **Remote write:** create, update, cancel, publish, unpublish, upload, add/remove a member or collaborator, or change a dataset/document/image/voice resource.
- **Destructive:** delete a conversation, message, dataset, document, voiceprint resource, member, or other remote object.

Proceed with read-only inspection only within the explicit scope. Obtain confirmation for every remote execution, remote write, and destructive action.

### 3. Preview

Before confirmation, show:

- SDK method or HTTP operation;
- base URL and target IDs, with unrelated identifiers redacted;
- fields changing and files/data leaving the machine;
- downstream effects, including publication visibility, knowledge-base unbinding, membership changes, and possible quota/cost;
- recovery or cleanup path.

Confirmation is valid only for the displayed operation and target.

### 4. Operate

Use the narrowest official SDK surface already present in the project. Prefer typed SDK methods over hand-written HTTP. If direct HTTP is necessary, follow the current official OpenAPI schema exactly; do not invent endpoints or fields.

For streaming operations, handle terminal success, error, interrupt, and cancellation states. Preserve the response LogID/request identifier for support while redacting tokens and private payloads.

### 5. Verify

Re-read the affected resource or terminal run state. Report the operation, target, status, request identifier, usage information when returned, data uploaded, and any cleanup still required. Never claim success from an accepted request alone.

## Protect secrets, content, and identity

- Keep PAT, OAuth, JWT, API tokens, private keys, and refresh tokens out of source, prompts, logs, artifacts, and shell history.
- Do not print authorization headers or full signed URLs.
- Inspect each upload path and disclose its content class before confirmation.
- Minimize messages, documents, audio, and user identifiers sent to Coze.
- Require verified rights and explicit consent before voice cloning, voiceprint enrollment, speaker identification, or processing another person's audio. Refuse impersonation, surveillance, or deceptive use.
- Use least-privilege workspace roles and OAuth scopes. Never add a member or collaborator merely to unblock an operation.

## <UserName> result envelope

Return `capability`, `provider=coze`, `availability`, `authorization`, `operation`,
`target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`, `result`,
`verification`, and `cleanup`, including terminal run state and usage when observed.
Return control to `agent-product-delivery-lead` for product and release decisions.
