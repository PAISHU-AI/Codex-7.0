---
name: kimi-cli-adapter
description: Explicit Kimi CLI provider adapter for <UserName> workflows. Use when the user explicitly asks to call, run, drive, or use Kimi CLI; when a <UserName> owner selects Kimi as the provider adapter; or when HTML, PPTX, or PDF generation follows the <UserName> Kimi-first carrier generation route with Codex/<UserName> local fallback. It performs health checks, builds a redacted prompt envelope, executes `kimi -p` only after explicit user confirmation, classifies provider availability failures, captures manifests, and can export sessions. Do not use for local knowledge retrieval or as the local Office/file materialization owner.
license: <UserName>-Proprietary
---

# Kimi CLI Adapter

This skill is an explicit-only provider adapter under the single <UserName> Source
Route. It drives the local `kimi` command without becoming a content owner,
knowledge owner, runtime router, or authentication manager.

## Trigger

Use this skill when:

- the user explicitly says to call, run, use, or drive Kimi CLI;
- a <UserName> owner has already chosen Kimi as a provider adapter for a bounded
  subtask;
- formal or near-final HTML, PPTX, or PDF generation automatically triggers the
  <UserName> Kimi-first carrier route decision and needs Kimi K3 to generate the
  first-pass carrier source package before Codex/<UserName> local materialization;
- the task needs Kimi prompt-envelope generation, health evidence, response
  capture, or session export.

Do not use it for ordinary writing, local file search, knowledge-base grounding,
deck design, image generation, code implementation, or provider setup. When this
adapter supports HTML, PPTX, or PDF, Kimi is the default first-pass generator
for the requested carrier source package. Codex/<UserName> still owns local file
materialization, native PPTX/PDF/HTML assembly, source reconciliation, and QA.

## Capability Check

Before execution, run:

```bash
python3 scripts/kimi_health.py
```

Record the actual command path, version, help surface, and status. During
creation in this workspace, `kimi --version` returned `0.31.0`; the latest
local check for this rule update returned `0.31.1`. Always re-check because the
CLI can change.

Capability states:

- `missing`: no `kimi` executable on `PATH`.
- `available-unknown-auth`: CLI is present, but no prompt was run.
- `available-authorized`: a user-approved prompt run succeeded.
- `available-error`: CLI is present but the checked command failed.
- `fallback-required`: `kimi -p` cannot be used for this run because the CLI is
  missing, not authenticated, out of token/quota/credits, refused by provider
  auth, externally blocked, or not approved for external send.

## HTML/PPTX/PDF Kimi-First Binding

For <UserName> HTML, PPTX, or PDF generation, this adapter may be paired with
`paihang-motion-visual-system`. Read
[references/kimi-first-carrier-binding.md](references/kimi-first-carrier-binding.md)
before running Kimi for carrier work.

Bound behavior:

1. Codex reads local knowledge and freezes the content/file design contract.
2. `paihang-motion-visual-system` freezes motion and static fallback contracts
   when dynamic visual effects are requested.
3. Formal or near-final HTML/PPTX/PDF carrier runs call the wrapper with
   `--formal-carrier <html|pptx|pdf>`. Unless the current task explicitly
   overrides them, the wrapper selects <UserName> semantic model `K3-256k` and
   requested thinking `high`. Before invoking Kimi, the wrapper resolves that
   semantic model name through `kimi provider list --json` to the installed CLI
   model alias, for example `K3-256k` -> `kimi-code/k3-256k`, and records both
   `selected_model` and `cli_model` in the manifest. Current Kimi CLI 0.31.1
   exposes `--model` but no
   `--thinking` flag; when a future CLI still lacks that flag, the wrapper
   records thinking in the prompt envelope and manifest instead of passing an
   unsupported argument.
4. If the formal carrier run is invoked from a sub-agent, AgentSwarm,
   cluster-agent, or background-agent path, that path inherits the same
   Kimi-first carrier rule, model `K3-256k`, requested thinking `high`,
   external-send boundary, and immediate fallback behavior. Do not downgrade the
   model, omit thinking, or bypass the adapter merely because a worker agent is
   producing the Kimi carrier generation package.
5. The redacted prompt envelope may include the full approved visual plan for
   the requested carrier: layout, typography, font families, font sizes, color
   palette, spacing, PPTX layout specification, document visual design contract,
   motion/static fallback contract, and `paihang-ppt-skill` visual rules. Kimi
   still must not read local files directly; Codex packages the approved visual
   plan into the envelope.
6. Treat the visual capability as guizang-ppt-equivalent only in semantics. The
   actual execution chain is `paihang-content-file-design` +
   `paihang-ppt-skill` + <UserName> visual plans + Kimi K3 first-pass carrier
   generation + Codex/<UserName> local materialization and QA.
   Do not claim `guizang-ppt` was called, used as owner, or used as evidence.
7. This adapter sends only the redacted prompt envelope to Kimi for the
   first-pass HTML/PPTX/PDF carrier source package: content source, page or
   slide structure, speaker notes, HTML source snippets, PDF prose, visual
   mapping, and QA instructions. This is allowed only after current-task
   external-send confirmation.
8. Codex/<UserName> reconciles the Kimi output against local source material,
   materializes the final files locally, rebuilds editable PPTX/PDF/HTML
   carriers under their native rules, and runs QA.
9. For `kimi -p` provider failures, including no token, no login, quota
   exhaustion, provider auth failure, command failure, timeout, or empty
   response, stop the Kimi path as soon as the failure is clear and use
   Codex-native generation. `--max-attempts` is only an upper cap for explicit
   transient retry; do not keep sending prompts merely to reach 3 attempts. If
   external send is not approved or the prompt envelope would require
   prohibited data, fail closed without attempting Kimi.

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
  --skills-dir /absolute/path/kimi-native-skills \
  --formal-carrier pptx \
  --prompt-file /absolute/path/prompt.md \
  --out-dir /absolute/path/kimi-run \
  --label bounded-draft \
  --timeout-seconds 120 \
  --confirm-external-send
```

The wrapper saves:

- prompt copy;
- Kimi response;
- command metadata;
- formal carrier list, selected <UserName> model, resolved Kimi CLI model alias,
  model-resolution evidence, selected thinking, and how thinking was delivered
  (`cli-flag`, `prompt-envelope`, or `none`);
- exit code;
- attempt count, stop reason, retry policy, and per-attempt failure classes;
- manifest JSON.

It does not use `--auto`, `--yolo`, `provider add`, `login`, or provider
mutation commands.

## Kimi Native Skills Closure

When a Kimi-native skills package is available, pass its root directory through
the wrapper with one or more `--skills-dir` flags. This lets Kimi read its own
native prompt guidance while Codex still controls local knowledge grounding,
external-send approval, manifest capture, source verification, final file
materialization, QA, and fallback.

Use the Kimi-native package only for first-pass carrier source generation
guidance. It may shape the HTML/PPTX/PDF source package inside the redacted
prompt envelope, but it must not read local private files directly, bypass
local source reconciliation, or replace Codex/<UserName> carrier QA.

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

Return the manifest path, output path, command status, failure class when
present, provider-data boundary, fallback decision, and unresolved source gaps.
Do not claim Kimi results are verified facts until they are checked against the
user's knowledge base or source files.
