# Kimi-First Carrier Binding

Use this binding when <UserName> generates formal or near-final HTML, PPTX, or PDF.
Those carriers automatically call Kimi CLI first for K3 first-pass carrier
source generation when external send is allowed and the prompt envelope is safe
to send. If Kimi returns a clear provider error, auth/token/quota problem,
timeout, empty response, or unsafe/unusable output, Codex/<UserName> immediately
falls back to the local generation path.

## Scope

Kimi may produce the first-pass carrier source package:

- content source;
- page or slide outlines;
- PPTX speaker notes;
- HTML section snippets;
- PDF report prose and structure;
- visual mapping and carrier assembly instructions;
- QA checklists or rewrite suggestions.
- visual-plan interpretations from the complete approved visual packet,
  including layout, typography, font family, font size, colors, spacing, PPTX
  layout specification, document visual design contract, motion/static fallback,
  and <UserName>-ppt visual rules.

Kimi must not:

- read local files directly;
- bypass local source reconciliation, native carrier materialization, or QA;
- replace `paihang-content-file-design`, `paihang-motion-visual-system`, PPTX,
  PDF, Office, image, or knowledge owners;
- receive secrets, raw private corpora, credentials, payment/contact details,
  or unredacted customer records;
- decide facts that were not included in the approved source summary.

## Route

1. Codex performs local knowledge grounding and source selection.
2. `paihang-content-file-design` freezes the carrier plan and final file rules.
3. If dynamic effects are requested, `paihang-motion-visual-system` freezes
   `motion_design_contract.json` with HTML/PPTX/PDF/static fallback mappings.
4. Build a Kimi prompt envelope with only approved source summaries, carrier
   requirements, the complete approved visual plan, motion contract excerpts,
   and requested output shape. "Complete visual plan" means the current
   carrier's layout, typography, font families, font sizes, color palette,
   spacing grid, PPTX layout specification, document visual design contract,
   motion/static fallback contract, and `paihang-ppt-skill` visual rules. Kimi
   does not read local files directly; Codex puts the approved visual packet
   into the prompt envelope.
5. Run `scripts/kimi_run.py` with `--formal-carrier html`, `--formal-carrier
   pptx`, and/or `--formal-carrier pdf` plus `--confirm-external-send`.
   Formal/near-final carrier runs default to <UserName> semantic model `K3-256k`
   and requested thinking `high` unless explicitly overridden. The wrapper
   resolves the semantic model through `kimi provider list --json` before
   invoking Kimi, so a local CLI alias such as `kimi-code/k3-256k` is passed to
   `--model` while `selected_model` remains `K3-256k` in evidence. The current
   Kimi CLI 0.31.1 help surface has no `--thinking` flag, so the wrapper records
   thinking in the prompt envelope and manifest when the flag is unavailable
   rather than passing an unsupported CLI argument. If a specific
   run needs transient retry, use `--retry-transient-failures --max-attempts 3`;
   otherwise a clear provider failure stops after the first attempt.
   If a Kimi-native skills package is available for this workflow, also pass it
   with repeated `--skills-dir /absolute/path/to/kimi-native-skills`.
6. If the Kimi call is made by a sub-agent, AgentSwarm, cluster-agent, or
   background-agent worker, the worker inherits the same route, model
   `K3-256k`, requested thinking `high`, external-send boundary, and fallback
   behavior. Worker agents must not silently downgrade or bypass this route.
7. Treat the visual result as guizang-ppt-equivalent only in semantics. The
   actual visual execution chain is `paihang-content-file-design` +
   `paihang-ppt-skill` + <UserName> visual plans + Kimi K3 first-pass carrier
   generation + Codex/<UserName> local materialization and QA.
   Do not report `guizang-ppt` as called, owner, provenance, or execution
   evidence.
8. Treat Kimi output as the primary carrier-generation source package for this
   attempt. Codex/<UserName> reconciles it with local sources, verifies facts and
   visual contracts, edits as needed, and materializes the final carrier files
   locally.

## Fallback To Codex Native

Fallback is required when any of these occur:

- `kimi` is not on `PATH`;
- `kimi doctor` or basic health checks fail;
- `kimi -p` returns authentication, login, token, quota, credit, billing,
  payment, API-key, permission, 401, 403, or rate-limit failure;
- the user or current task does not approve external send;
- prompt envelope would need prohibited data;
- Kimi returns a direct provider or command error, times out, returns empty
  output, or returns output that cannot be safely reconciled with the local
  sources.

Fallback means Codex/<UserName> produces the same requested HTML/PPTX/PDF outputs
using the local workflow. Do not try another external provider unless the user
explicitly selects one.

Do not keep sending prompts merely to reach 3 attempts. The three-attempt value
is only a retry ceiling for an explicitly selected transient-retry run.

## Evidence

Record in closeout:

- health status and Kimi version when available;
- selected <UserName> model, resolved CLI model alias, model-resolution source,
  selected thinking, formal carrier list, and `thinking_delivery`;
- caller agent contexts and the agent inheritance policy;
- visual plan access scope and actual visual generation chain;
- prompt manifest path when Kimi was called;
- `attempt_count`, `max_attempts`, `retry_transient_failures`, `stop_reason`,
  and per-attempt `failure_class` values;
- `failure_class` when fallback happened;
- whether Kimi output was used, partially used, or discarded;
- the locally materialized carrier files and QA results.
