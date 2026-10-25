---
name: kimi-cli-adapter
description: Explicit Kimi CLI provider adapter for PAISHU workflows. Use only when the user explicitly asks to call, run, drive, or use Kimi CLI, or when a PAISHU owner has already selected Kimi as the provider adapter for bounded drafting, outline generation, speaker notes, or rewrite assistance. It performs health checks, builds a redacted prompt envelope, executes `kimi -p` only after explicit confirmation, captures manifests, and can export sessions. Do not use for generic writing or local knowledge retrieval.
license: PAISHU-Proprietary
---

# Kimi CLI Adapter

This skill is an explicit-only provider adapter under the single PAISHU Source
Route. It drives the local `kimi` command without becoming a content owner,
knowledge owner, runtime router, or authentication manager.

## Trigger

Use this skill when:

- the user explicitly says to call, run, use, or drive Kimi CLI;
- a PAISHU owner has already chosen Kimi as a provider adapter for a bounded
  subtask;
- the task needs Kimi prompt-envelope generation, health evidence, response
  capture, or session export.

Do not use it for ordinary writing, local file search, knowledge-base grounding,
deck design, image generation, code implementation, or provider setup.

## Capability Check

Before execution, run:

```bash
python3 scripts/kimi_health.py
```

Record the actual command path, version, help surface, and status. During
creation in this workspace, `kimi --version` returned `0.31.0`; always re-check
because the CLI can change.

Capability states:

- `missing`: no `kimi` executable on `PATH`.
- `available-unknown-auth`: CLI is present, but no prompt was run.
- `available-authorized`: a user-approved prompt run succeeded.
- `available-error`: CLI is present but the checked command failed.

## Data Boundary

Kimi is an external provider path. Keep secrets, credentials, API keys, raw
private corpora, unredacted customer records, payment data, private contact
details, and files outside the approved prompt envelope out of every Kimi
request. Summarize local knowledge first and include only the minimum
source-backed packet needed for the adapter task.

Running `kimi -p` sends prompt content outside the local workspace. The wrapper
requires `--confirm-external-send` so accidental execution fails closed.

## Prompt Envelope

Before a run, create a prompt file with:

- task purpose;
- approved source summary;
- excluded data classes;
- allowed claims and forbidden claims;
- desired output format;
- citation or provenance expectations;
- instruction to flag gaps instead of inventing facts.

Read [references/prompt-envelope.md](references/prompt-envelope.md) before
constructing the prompt.

## Execution

Use the wrapper:

```bash
python3 scripts/kimi_run.py \
  --prompt-file /absolute/path/prompt.md \
  --out-dir /absolute/path/kimi-run \
  --label bounded-draft \
  --confirm-external-send
```

The wrapper saves:

- prompt copy;
- Kimi response;
- command metadata;
- exit code;
- manifest JSON.

It does not use `--auto`, `--yolo`, `provider add`, `login`, or provider
mutation commands.

## Session Export

Only export after explicit user approval:

```bash
python3 scripts/kimi_export.py \
  --out-dir /absolute/path/kimi-export \
  --confirm-export
```

The export wrapper passes `--no-include-global-log` to avoid bundling the active
global diagnostic log.

## Closeout

Return the manifest path, output path, command status, provider-data boundary,
and any unresolved source gaps. Do not claim Kimi results are verified facts
until they are checked against the user's knowledge base or source files.
