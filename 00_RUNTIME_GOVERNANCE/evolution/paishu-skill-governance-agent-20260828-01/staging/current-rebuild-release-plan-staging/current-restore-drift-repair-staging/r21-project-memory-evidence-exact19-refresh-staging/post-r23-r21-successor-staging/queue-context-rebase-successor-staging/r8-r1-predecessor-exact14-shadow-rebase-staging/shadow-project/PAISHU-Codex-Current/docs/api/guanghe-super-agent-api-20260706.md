# 光核超级智体 Local Agent API Contract

## Read When

Before changing the desktop software API, model gateway, local vector knowledge base, local Skill runtime, or frontend integration.

## Owner

Runtime Agent Expert + API/interface design.

## Update Trigger

Endpoint path, request/response shape, error envelope, model gateway behavior, persistence model, or local runtime path changes.

## Validation

Start `输出/开发原型/guanghe-super-agent-desktop-20260706/server.py`; verify `/api/health`, `/api/bootstrap`, `POST /api/knowledge/documents`, `POST /api/knowledge/import`, `POST /api/knowledge/link`, `POST /api/knowledge/search`, `POST /api/skills`, `POST /api/skills/import`, `POST /api/skills/link`, `POST /api/skills/translate`, `/api/fonts`, `/api/memory`, `/api/files`, `/api/media`, `/api/images/generate`, `/api/models`, `POST /api/agent/chat`, `/api/settings` including API-key save/clear and `systemPrompt`, `/api/diagnostics`, and `/api/openapi.json`.

## Boundary

This is a local-first Agent API for a simplified Codex-style desktop software prototype.

The software owns:

- local vector knowledge storage and retrieval;
- local Skill folders and `SKILL.md` files;
- local Skill upload and path import, with all runnable Skills copied into the app runtime;
- local Skill route/capability classification and model-backed Skill translation;
- local text knowledge upload and path import, with generated records written into the app runtime knowledge store;
- bundled and uploaded UI font installation under the app runtime;
- local long memory and temporary memory under the app runtime;
- prompt assembly for Agent calls;
- model gateway configuration, local API-key persistence, and API-key isolation.
- image generation task assembly from local Skill, selected knowledge, and optional reference/product images;
- local media upload, generated-image storage, thumbnail serving, and download URLs.

OpenAI is used only as the large-model provider through an OpenAI-compatible model gateway. OpenAI does not provide local Skill installation or local knowledge-base installation APIs for this product; those are implemented by this software under:

```text
输出/开发原型/guanghe-super-agent-desktop-20260706/agent-runtime/
```

Local storage is intentionally single-rooted:

- User-installed Skills must live under `agent-runtime/skills/{skill}/SKILL.md`.
- Generated or imported knowledge records must live under `agent-runtime/knowledge/documents.json` and `agent-runtime/knowledge/vector-index.json`.
- Path-based import endpoints may read external files once, but runtime execution must not depend on external Skill folders or external knowledge folders.

## Envelope

Success:

```json
{
  "data": {},
  "requestId": "string"
}
```

Error:

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "requestId": "string"
  }
}
```

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Local API health check. |
| GET | `/api/bootstrap` | Returns runtime paths, model status, knowledge documents, vector index status, and local Skill list. |
| POST | `/api/agent/chat` | Runs the Agent loop: retrieve local knowledge, read selected local Skill, assemble prompt, call model gateway. |
| GET | `/api/knowledge/documents` | Lists local knowledge documents. |
| POST | `/api/knowledge/documents` | Ingests a local knowledge document and updates the local vector index. |
| POST | `/api/knowledge/import` | Imports uploaded text/Markdown/JSON/CSV/HTML/YAML content into the local vector index. |
| POST | `/api/knowledge/link` | Reads a local text file or folder path, then writes indexed records into `agent-runtime/knowledge/`. |
| POST | `/api/knowledge/search` | Searches the local vector knowledge base. |
| GET | `/api/skills` | Lists local Skill folders. |
| POST | `/api/skills` | Creates or updates a local Skill folder with `SKILL.md`. |
| POST | `/api/skills/import` | Imports an uploaded `.md`, `.skill`, or `.txt` Skill into `agent-runtime/skills/`. |
| POST | `/api/skills/link` | Reads a local `SKILL.md` file or Skill folder path, then copies it into `agent-runtime/skills/`. |
| POST | `/api/skills/translate` | Calls the configured model gateway to translate a local Skill and install the translated copy. |
| GET | `/api/fonts` | Lists fonts installed inside the app runtime. |
| POST | `/api/fonts` | Copies an uploaded `.ttf`, `.otf`, `.ttc`, `.woff`, or `.woff2` font into `agent-runtime/fonts/`. |
| GET | `/api/fonts/{id}/file` | Serves an installed runtime font file for the UI. |
| GET | `/api/memory` | Lists long memory and temporary memory records. |
| POST | `/api/memory` | Adds a long memory or temporary memory item. |
| POST | `/api/memory/clear` | Clears long memory, temporary memory, or both. |
| POST | `/api/files` | Uploads a reference/product image into `agent-runtime/media/uploads/`. |
| GET | `/api/media` | Lists uploaded and generated media assets. |
| GET | `/api/media/{id}/file` | Serves a media file for thumbnail and download. |
| POST | `/api/images/generate` | Creates an image generation or image edit task using prompt, Skill, selected knowledge, and optional references. |
| GET | `/api/models` | Reads local/cached text and image model candidates. |
| POST | `/api/models/refresh` | Calls the configured gateway `/models` endpoint and caches available model IDs. |
| GET | `/api/model/status` | Reads model provider, base URL, model name, API-key env name, and whether the key is present. It never returns the real key. |
| GET | `/api/settings` | Reads gateway settings, feature switches, system prompt, API-key status, and local config paths. |
| POST | `/api/settings` | Updates gateway settings, saves or clears a local API key, feature switches, appearance, and system prompt. |
| GET | `/api/diagnostics` | Reads Python, runtime, model, path, process, and package health diagnostics. |
| GET | `/api/openapi.json` | Returns the machine-readable local API contract. |

## Agent Chat

Request:

```json
{
  "message": "基于本地知识库，调用写朋友圈 Skill，生成 3 条朋友圈内容。",
  "skillId": "moments",
  "agentMode": "office",
  "skillMode": "auto",
  "topK": 4
}
```

Behavior:

- `message` is required.
- `agentMode` is `office` or `development`. The frontend uses it to filter Skill lists.
- `skillMode` is `auto` or `custom`. In office auto mode, the server can select an office-route Skill when `skillId` is empty.
- `skillId` is optional. When present, it must match a folder under `agent-runtime/skills/` and the selected route.
- `topK` controls how many local knowledge chunks are retrieved.
- The server reads selected `SKILL.md`, searches the local vector index, then calls the configured model gateway.
- The configured `systemPrompt` is used as the base system instruction, then local Skill, knowledge context, and enabled local memory are appended.
- `model` can override the default model for one request.
- `knowledgeIds` can force one or more selected knowledge documents instead of automatic retrieval.
- `fileIds` can attach already uploaded local media references as context notes.
- Long memory and temporary memory are controlled by `features.longMemory` and `features.temporaryMemory`.
- After each chat task, the server records a temporary memory summary when temporary memory is enabled.
- If `OPENAI_API_KEY` is missing, the endpoint returns a local diagnostic response instead of failing the whole software.

Response records include:

```json
{
  "id": "chat-...",
  "message": "task text",
  "answer": "model or local diagnostic output",
  "model": "gpt-5.5",
  "mode": "remote",
  "skill": {"id": "moments", "name": "写朋友圈"},
  "retrieved": [],
  "memory": {
    "used": [],
    "temporaryRecorded": {}
  }
}
```

## Knowledge Ingestion

Request:

```json
{
  "title": "客户 IP 基础资料",
  "category": "people",
  "text": "人物主张、产品边界、案例素材、禁用表达..."
}
```

Behavior:

- Data is persisted to `agent-runtime/knowledge/documents.json`.
- Text is chunked locally.
- Each chunk receives a local hashing-vector representation.
- Vector records are stored in `agent-runtime/knowledge/vector-index.json`.

The current vector implementation is intentionally zero-dependency for a runnable prototype. Replace it later with embeddings, SQLite vector extensions, FAISS, or another vector store when quality and scale matter.

Upload request:

```json
{
  "filename": "customer-ip.md",
  "title": "customer-ip",
  "category": "uploaded",
  "text": "source text..."
}
```

Link request:

```json
{
  "sourcePath": "/Users/name/Documents/customer-kb",
  "category": "imported"
}
```

Rules:

- Supported text extensions are `.txt`, `.md`, `.markdown`, `.json`, `.csv`, `.html`, `.htm`, `.yaml`, and `.yml`.
- A path-imported folder indexes up to 30 supported text files per request.
- Imported knowledge is copied into the local JSON knowledge store as indexed text records; the source path is recorded only for traceability.

## Skill Creation

Request:

```json
{
  "name": "客户成交话术",
  "description": "把客户资料编译成成交话术。",
  "instructions": "读取本地知识库，提取客户场景、痛点、证据和禁用表达，输出三段成交话术。"
}
```

Behavior:

- Creates `agent-runtime/skills/{slug}/SKILL.md`.
- The Skill becomes selectable in AI dialogue after refresh.
- No files are written to `$HOME/.codex/skills`.

Skill import request:

```json
{
  "filename": "my-skill.md",
  "name": "客户成交话术",
  "content": "---\nname: customer-sales\n---\n# 客户成交话术\n..."
}
```

Skill path install request:

```json
{
  "sourcePath": "/Users/name/skills/customer-sales/SKILL.md"
}
```

Rules:

- Uploaded Skill files must be `.md`, `.skill`, `.txt`, or `SKILL.md`.
- Local Skill folders must contain `SKILL.md`.
- Path-installed Skills are copied into `agent-runtime/skills/{skill}/`; list/chat/translation only read the runtime copy.
- The original source path can be recorded for traceability, but it is not the runnable Skill source.

Skill list response records include:

```json
{
  "id": "moments",
  "name": "写朋友圈",
  "description": "把观点拆成短句、故事、钩子和轻 CTA。",
  "path": "agent-runtime/skills/moments/SKILL.md",
  "source": "local",
  "route": "office",
  "capabilities": []
}
```

`route` is `development` or `office`. `capabilities` can include `image` or `translation`; the image-generation UI filters to image-capable Skills.

Skill translation request:

```json
{
  "skillId": "moments",
  "targetLanguage": "en-US",
  "name": "moments-en"
}
```

Rules:

- `targetLanguage` must be `zh-CN` or `en-US`.
- The server reads the source `SKILL.md`, calls the configured text model, and writes the translated copy to `agent-runtime/skills/{slug}/SKILL.md`.
- If no API key is configured, the endpoint returns `status: needs-api-key` and does not create a translated Skill.

## Font Installation

`POST /api/fonts` accepts raw font bytes. The UI sends:

```text
X-Filename: brand-font.otf
X-Font-Family: Brand Font
```

Rules:

- Supported font extensions are `.ttf`, `.otf`, `.ttc`, `.woff`, and `.woff2`.
- Max font size is 6 MB.
- Fonts are copied into `agent-runtime/fonts/`; the app does not install fonts into the operating system.
- On startup, the server registers 10 bundled UI fonts in `agent-runtime/fonts/`.

## Memory

Memory is stored locally at:

```text
agent-runtime/memory/memory.json
```

Add memory request:

```json
{
  "type": "long",
  "title": "客户偏好",
  "text": "需要长期保留的事实、偏好、限制或项目规则。"
}
```

Rules:

- `type` must be `long` or `temporary`.
- Long memory is intended for stable user/project facts.
- Temporary memory is intended for recent task process and output summaries.
- `POST /api/memory/clear` accepts `{"type":"temporary"}`, `{"type":"long"}`, or `{"type":"all"}`.

## Model Gateway

Runtime config lives at:

```text
agent-runtime/config.json
```

Local secrets live at:

```text
.env
```

Default environment variables:

```text
OPENAI_API_KEY
OPENAI_MODEL
GUANGHE_AGENT_PORT
```

The server calls:

```text
POST {baseUrl}/responses
```

or, for domestic/custom OpenAI-compatible gateways:

```text
POST {baseUrl}/chat/completions
```

with `model`, messages/input, and `temperature`. API keys stay server-side and are never returned by `/api/settings`, `/api/bootstrap`, `/api/model/status`, or `/api/diagnostics`.

Model discovery:

```text
POST /api/models/refresh
```

calls:

```text
GET {baseUrl}/models
```

and stores only model IDs in `agent-runtime/models-cache.json`.

## Image Generation And Media

`POST /api/files` accepts raw image bytes with:

```text
X-Filename: product.png
X-File-Role: reference
```

Supported files: `.png`, `.jpg`, `.jpeg`, `.webp`, max 20 MB.

Image generation request:

```json
{
  "mode": "text-to-image",
  "prompt": "基于产品知识生成一张朋友圈宣传图",
  "imageModel": "gpt-image-2",
  "skillId": "gpt-image-2-content-factory",
  "knowledgeIds": ["customer-ip"],
  "referenceIds": [],
  "productIds": [],
  "size": "1024x1024",
  "quality": "auto",
  "outputFormat": "png"
}
```

Rules:

- `mode` is `text-to-image` or `image-to-image`.
- `skillId` must point to an image-capable Skill when provided.
- In `text-to-image`, `referenceIds` and `productIds` are ignored.
- In `image-to-image`, `referenceIds` and `productIds` are separate upload groups and at least one uploaded image ID is required.
- With API Key, the server calls `{baseUrl}/images/generations` or `{baseUrl}/images/edits`.
- Without API Key, the server writes a local diagnostic SVG thumbnail into the media library instead of pretending remote generation succeeded.
- Outputs are listed by `/api/media` and served by `/api/media/{id}/file`.

## Settings And Diagnostics

Settings request:

```json
{
  "provider": "openai",
  "baseUrl": "https://api.openai.com/v1",
  "defaultModel": "gpt-5.5",
  "imageModel": "gpt-image-2",
  "chatEndpoint": "responses",
  "apiKeyEnv": "OPENAI_API_KEY",
  "apiKey": "sk-...",
  "modelEnv": "OPENAI_MODEL",
  "timeoutSeconds": 60,
  "temperature": 0.4,
  "knowledgeTopK": 4,
  "systemPrompt": "# 光核超级智体 系统指令 (System Prompt)...",
  "features": {
    "knowledgeRetrieval": true,
    "skillExecution": true,
    "diagnostics": true,
    "autoOpenBrowser": true
  },
  "appearance": {
    "theme": "dark-console",
    "colorMode": "dark",
    "language": "zh-CN",
    "fontFamily": "system",
    "fontScale": 1.0,
    "density": "comfortable"
  }
}
```

Rules:

- `apiKey` is optional. When present and non-empty, it is written to local `.env` under `apiKeyEnv`.
- `clearApiKey: true` removes the local `.env` value for the current `apiKeyEnv`.
- Settings responses only return `hasApiKey`, `hasSavedApiKey`, and a non-secret status label. They do not return the key value or suffix.
- `defaultModel` defaults to `gpt-5.5`; actual availability is determined by `/api/models/refresh`.
- `baseUrl` must start with `http://` or `https://`.
- `apiKeyEnv` and `modelEnv` must be environment variable names.
- `chatEndpoint` must be `responses` or `chat_completions`.
- Feature switches control whether Agent chat uses local knowledge retrieval and local Skill execution.
- `systemPrompt` is optional in updates. Empty input resets to `agent-runtime/default-system-prompt.md`, which currently contains the uploaded 光核超级智体 system instruction. The server stores at most 20000 characters.
- Appearance settings control UI theme, day/night mode, interface language, font family, font scale, and density.
- Supported `appearance.theme` values are `dark-console`, `apple-frosted`, `quantum-geek`, `graphite-lab`, `jade-terminal`, `sapphire-grid`, `ember-command`, `paper-ink`, `nebula-black`, and `titanium-pro`.

Diagnostics returns:

- app root, PID, server state, and current port;
- Python executable, version, and platform;
- runtime paths, document/chunk/Skill counts;
- model status and whether the API-key environment variable is present;
- file/path health checks used by the settings screen.

## Production Gates

- Add authentication before exposing the API beyond localhost.
- Add upload scanning before accepting customer files.
- Add streaming responses before long-form generation workflows.
- Add real embedding/vector storage before large customer knowledge bases.
- Add real video generation only after the text Agent and image-generation loops are stable.
- Add explicit confirmation before any future feature writes to live `$HOME/.codex/skills` or project `knowledge-retrieval/`.
