# Official capability map and gates

This map reflects the reviewed official Coze Python SDK source. Equivalent resources may exist in official JavaScript, Java, and Go SDKs, but method names differ. Verify the installed SDK version before use.

## Authentication and clients

The official SDKs support token-based access, and the reviewed Python SDK documents PAT and OAuth flows, synchronous and asynchronous clients, streaming responses, pagination, configurable base URLs, timeouts, and response LogIDs.

Use environment-backed credentials and an explicit base URL. Do not copy a token between `coze.cn`, `coze.com`, or a private Coze Studio deployment without user confirmation and documented compatibility.

## Reviewed resource surface

### Bots, chat, and conversations

- Bots: create, retrieve, update, list, publish, and unpublish.
- Chat: create, stream, retrieve, cancel, and inspect chat messages.
- Conversations and messages: create, retrieve, update, list, and delete; message feedback is also represented.

Gate bot create/update/publish/unpublish, chat creation/cancellation, and conversation/message writes. Treat chat execution as potentially metered.

### Workflows

- Workflows: retrieve and list.
- Runs: create, stream, resume interrupted runs, and inspect run histories.
- Workflow chat: stream a chat-oriented workflow.
- Versions: list published workflow versions.

Gate every run, stream, resume, or workflow chat as a potentially metered remote execution. A retrieved workflow definition or version is not proof that the caller has permission to execute it.

### Datasets and files

- Datasets: create, update, delete, list, and inspect document processing progress.
- Dataset documents: create from supported sources, update, delete, and list.
- Dataset images: update and list.
- Files: upload and retrieve file metadata.

Gate every upload and dataset/document/image mutation. Dataset deletion can delete its uploaded files and unbind agents; include that impact in the confirmation preview.

### Audio

- Speech synthesis and transcription.
- Voice listing and voice cloning.
- Audio rooms and live-session retrieval.
- Voiceprint groups/features and speaker identification.
- WebSocket speech, transcription, chat, and realtime chat examples are documented by the official SDK.

Treat all audio processing as potentially metered and privacy-sensitive. Voice cloning, voiceprint enrollment, and speaker identification require verified rights and explicit subject consent in addition to the normal execution confirmation.

### Workspaces

- Workspaces: list.
- Workspace members: create, delete, and list.

Gate membership changes and show the workspace ID, affected user IDs, intended roles, and access impact.

## Confirmation matrix

| Action | Confirmation |
| --- | --- |
| Scoped list/retrieve | Not additional unless sensitive-data scope is unclear |
| Chat, workflow run/resume, speech, transcription, realtime, speaker identification | Required |
| Create/update/cancel/publish/unpublish/upload/member or collaborator change | Required |
| Delete any remote object | Required and destructive impact must be named |
| Voice clone or voiceprint enrollment | Required plus rights and subject-consent verification |

## Execution rules

- Do not install an SDK or create credentials automatically.
- Do not guess endpoint paths, request fields, connector IDs, workspace IDs, or publish channels.
- Do not treat API acceptance as completion; poll or retrieve terminal state where supported.
- Do not retry a non-idempotent write automatically after an ambiguous timeout.
- Treat returned usage fields and account pricing as the authority for cost; otherwise label cost as unknown.

