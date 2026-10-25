# Local Obsidian Auto-Write

## Read When

Before writing, saving, cleaning, polishing, or archiving Codex conversation-derived knowledge into the user's personal long-term knowledge base. Also before finalizing any content-generation task in this workspace.

## Owner

Project assistant + Rule Governor.

## Update Trigger

The Obsidian app path, active vault path, auto-write folder, privacy boundary, or personal long-term memory workflow changes.

## Validation

Confirm the vault contains `.obsidian/`, write Markdown files by filesystem path, and avoid launching `/Applications/Obsidian.app/` unless the user explicitly asks.

## Contract

`/Applications/Obsidian.app/` is the user's local Obsidian software. The active local vault is:

```text
PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/
```

Default Codex auto-write destination:

```text
PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/Codex自动写入/
```

When the user asks to save, write, archive, clean, polish, remember, or deposit Codex conversation-derived knowledge into the personal long-term knowledge base, Codex should write a concise polished Markdown note directly into the local vault. It should not stop at project memory.

For every content-generation task in this workspace, Codex must also write one cleaned Markdown note into the destination above at final closeout unless the user explicitly says not to save it.

This applies to:

- articles;
- plans;
- personal-IP material;
- knowledge summaries;
- scripts;
- reports;
- proposals;
- deck or course text;
- public-facing copy;
- other final or near-final generated content.

## Naming And Granularity

Use one note per Codex task/window.

The filename and H1 must be:

```text
主题 - YYYY-MM-DD
```

The actual Markdown filename adds `.md`:

```text
主题 - YYYY-MM-DD.md
```

Rules:

- Topic comes first.
- Conversation generation date comes last.
- Keep the whole title simple.
- Use the local conversation creation date when available; otherwise use the current local date.
- If the same Thread ID already has a note, update that note.
- If a different Thread ID collides on the same topic and date, add a short numeric suffix before the date, for example `主题2 - YYYY-MM-DD.md`.

## Note Shape

Use cleaned content, not raw transcript.

Recommended structure:

```markdown
# 主题 - YYYY-MM-DD

- 对话生成日期：YYYY-MM-DD
- Codex 任务：任务标题
- Thread ID：...

## 清洗内容

...

## 复用记忆

...
```

Do not write raw transcripts, secrets, credentials, account data, or unreviewed sensitive material. Do not treat the vault as a governed runtime authority, Live memory mirror, automatic RAG ingestion root, or replacement for `knowledge-retrieval/`.
