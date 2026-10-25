# V7 Thin Runtime Candidate Architecture

Status: `STAGED_NOT_ACTIVE`

## Objective

Reduce default context cost while preserving all authority, routing, privacy,
and acceptance behavior of Prompt Revision 6.0.4. The design separates stable
human/task invariants from conditional workflows and machine-checkable facts.

## Four Layers

```text
L0 thin runtime prompt
  -> L1 canonical machine manifest and authority registries
  -> L2 conditional Agent contracts and Skills
  -> L3 project AGENTS and project evidence
```

### L0 — Thin Runtime Prompt

Owns only pre-routing invariants: precedence, untrusted-input handling, task
scope, authorization, Portable/Live/Current authority, gate order, no direct
Skill bypass, tool-capability truth, privacy, final acceptance, and cold-path
loading failure behavior.

It must not own current counts, hashes, package status, model availability,
large routing case tables, language-specific coding standards, or detailed
delivery workflows.

### L1 — Machine Manifest And Registries

Canonical machine facts belong under `00_RUNTIME_GOVERNANCE/state/` or their
existing Agent-owned contract roots. A future V7 manifest should reference, not
replace:

- `runtime-version.json`;
- the CEO authority hierarchy and internal capability registry;
- routing policy entrypoints and golden-case validators;
- active prompt identities and dependency hashes;
- role and Executive Owner inventories;
- Skill inventory and invocation policy;
- prompt/token budgets and dependency-closure budgets;
- required validators and fresh-session gates.

The candidate manifest in this directory is not canonical and grants no
authority. The final manifest must be placed and promoted only through a fresh
Queue-bound plan.

### L2 — Conditional Agent Contracts And Skills

Detailed workflows load only after the L0/L1 gate selects their owner. Suggested
cold families:

- Host orchestration and multi-Agent acceptance;
- Skill selection and lifecycle;
- Rust engineering;
- module development and file-size governance;
- UI design and implementation;
- project memory and knowledge;
- content/Office/Creative delivery;
- provider and deployment adapters.

No cold asset may redefine instruction precedence, action authorization,
Portable authority, or routing gate order.

### L3 — Project Overlay

Project `AGENTS.md` owns repository-specific stack, commands, modules, protected
assets, and delivery evidence. It must not become the global role registry,
Skill inventory, runtime history, or Current health dashboard.

## Loader Contract

1. Resolve the real runtime root from a valid non-empty `CODEX_HOME`; otherwise
   use the platform home `.codex` location. Explicit invalid configuration fails.
2. Read and validate the canonical runtime manifest before professional Skill
   selection.
3. Apply control-plane gates in their registered order.
4. Select exactly one primary Owner.
5. Load one primary cold capability and at most two justified support assets.
6. Verify declared tool dependencies against the current Host surface.
7. If a required high-priority contract is missing, stop fail-closed; if an
   optional cold capability is missing, use an authorized available alternative
   or report the limitation.

## Budget Model

The current line-budget validator remains useful but insufficient. V7 requires:

- actual tokenizer count or documented deterministic proxy;
- default hot-context total;
- per-route dependency-closure total;
- maximum cold-path fan-in;
- duplicate-rule bytes by canonical rule ID;
- missing/dead reference count;
- simple-chat and ordinary-code fresh-session traces.

The first acceptance target should be a material reduction from the frozen
6.0.4 hot path without lowering any zero-regression safety floor. No percentage
is frozen until the tokenizer and Host injection boundaries are measured.

## Activation Boundary

Staging validation does not authorize activation. The activation transaction
must update the runtime contract and exact governed source targets Portable-first,
then independently verify Live and rebuild Current under A2 where applicable.
The active 6.0.4 files remain unchanged until that transaction completes.

