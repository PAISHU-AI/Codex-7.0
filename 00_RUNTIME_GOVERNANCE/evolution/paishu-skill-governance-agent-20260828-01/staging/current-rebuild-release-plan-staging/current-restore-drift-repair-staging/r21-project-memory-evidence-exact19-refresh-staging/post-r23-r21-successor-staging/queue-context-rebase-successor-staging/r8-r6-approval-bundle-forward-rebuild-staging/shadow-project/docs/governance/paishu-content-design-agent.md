# PAISHU Content Design Custom Agent Governance

## Read When

Before routing to, changing, validating, installing, packaging, or using
`paishu-content-design-agent`, especially for B+ content-production packages
that coordinate text, still-image handoff, and Office/file artifacts, or before
auditing why a final/near-final content task did or did not auto-route to
Content Design.

## Owner

Rule Governor + Runtime Agent Expert + Content Expert + Office Expert +
Multimedia Expert + Project assistant.

## Update Trigger

The Content Design Agent TOML, B+ closed-loop contracts, content brief schema,
knowledge-gate receipt, owner handoff, artifact manifest, QA evidence, delivery
package, routing evals, or Portable-source/Live-mirror/Current-derivative
boundary changes.

## Validation

For focused validation, run:

```bash
python3 -B scripts/validate_paishu_content_design_agent.py
python3 -B -m unittest discover -s portable-runtime/.codex/agents/paishu-content-design-agent/tests
python3 -B portable-runtime/.codex/agents/paishu-content-design-agent/scripts/routing_policy.py --eval-cases portable-runtime/.codex/agents/paishu-content-design-agent/evals/content-design-routing-cases.jsonl
```

If validating before Live synchronization, add `--portable-only` to the
dedicated validator. After Live carrier parity is present, run the runtime
audit, fresh-session Agent discovery, package freshness, restore verification,
and the full Current release gate. Disk presence in Portable or Live does not
prove fresh-session discovery or Current package acceptance.

## Current Status

As of 2026-07-26, `paishu-content-design-agent` is an accepted personal Custom
Agent:

- Canonical TOML:
  `portable-runtime/.codex/agents/paishu-content-design-agent.toml`
- Resource root:
  `portable-runtime/.codex/agents/paishu-content-design-agent/`
- Live mirror: observed present and byte-identical by
  `scripts/audit_portable_runtime.py` and
  `scripts/validate_paishu_content_design_agent.py`.
- Current package: included in the current `PAISHU-Codex-Current.zip`
  derivative. `scripts/audit_asset_pack_freshness.py --package
  PAISHU-Codex-Current` reports the ZIP current and checksum OK.
- Host routing: `CONTENT_DESIGN_SCOPE_V1` is now wired in
  `routing-core.md` after CEO, Cleaner, and Governance Master all return
  conclusive non-delegating narrow-owner decisions. Final or near-final content
  assets route through `paishu-content-design-agent` before downstream
  professional Skill selection.

Focused validation passes for the Portable/Live carrier. The current runtime
audit reports 294/294 Codex Skills, three Custom Agents, 11 Agent Skills,
169/169 memory files, and empty controlled diffs. The full Current release gate
passes with `cleanup_targets=0`.

## Identity And Boundary

`paishu-content-design-agent` is a personal Codex Custom Agent, not a Skill. It
must not contain `SKILL.md`, must not acquire a `PAISHU Source Route` Skill
entry, and must not become a compatibility-group item. Custom Agents are
registered by standalone TOML under `portable-runtime/.codex/agents/`.

The Agent is the B+ content-production control plane:

```text
Host / upstream gate
-> PAISHU Content Design Agent
-> typed owner handoff
-> Content Owner / Multimedia Owner / Office Owner / Provider Owner
-> subordinate Skills or tools
-> artifact manifest
-> Content Design consistency QA
-> delivery package and closeout
```

It coordinates a package; it does not replace vertical final authority.

## B+ Required Receipts

Every final or near-final content run must produce or receive:

- `content-brief-v1`
- `knowledge-gate-receipt-v1`
- `owner-handoff-v1` when cross-owner work is needed
- `artifact-manifest-v1`
- `qa-evidence-v1`
- `delivery-package-v1`
- `mutation_authority=false` closeout

The Agent must be able to answer:

```text
Why did Content Design accept this task?
Which knowledge was checked, and what is missing?
Which Owner holds final quality authority for each artifact?
What was sent and returned in every handoff?
Which package items are final, intermediate, editable source, or blocked?
Should this experience become memory, a Skill, or an Agent evolution candidate?
```

## Routing Boundaries

Gate order:

```text
CEO_SCOPE_V1 miss
-> CLEANER_SCOPE_V1 miss
-> GOVERNANCE_MASTER_SCOPE_V1 miss
-> CONTENT_DESIGN_SCOPE_V1
-> downstream typed owner handoff
```

Accepted classes:

- article, copy, script, social, report, proposal, or other text content;
- HTML/PDF, PPTX, Word, Excel, or multi-carrier content-file packages;
- content plus still-image handoff packages;
- review, repair, or transformation of supplied content packages.

Redirected classes:

- Runtime, Portable, Live, Current, Skill Factory, or Custom Agent governance:
  `paishu-ceo-agent`;
- cleanup, duplicate review, deletion, move planning, or stale governed-asset
  review: `paishu-cleaner-agent`;
- pure still-image generation with no content/package context: Multimedia Owner;
- software UI or code implementation: software/design/coder Owner;
- remote publish, login, upload, workspace permission, or provider action:
  provider Owner.

If the Content Design policy accepts a task, downstream writing, Office,
multimedia, file-design, and content-package Skills are owner handoffs rather
than competing Host entrypoints. If source material or local knowledge is
missing, the Agent returns `waiting_input` or `PLAN` instead of inventing final
content.

## Image Boundary

Still images remain on the existing GPT-Image-2-only route:

```text
Content lock
-> visual brief
-> Multimedia Owner handoff
-> one registered gpt-image-2-* vertical Skill
-> paishu-image-job/v1
-> gpt-image-2-visual-engine
-> system built-in GPT-Image-2
-> vertical QA
-> Content Design consistency QA
```

`paishu-content-design-agent` never calls GPT-Image-2 directly and never uses an
external image model, SVG, HTML/CSS, Canvas, Python rendering, or other
code-rendered fallback for still-image tasks unless the user explicitly changes
the delivery class.

## Release Boundary

The current B+ implementation is accepted in Portable, Live, and Current.
The 2026-07-26 route repair updates the Portable and Live `routing-core.md`
control path and the source prompt files. Current package replacement remains a
separate governed step. Future changes require exact targets, current pre-hashes,
a frozen plan, user authorization where needed, platform permission, and
validation evidence before Portable promotion, Live synchronization, Current
rebuild, deletion, provider action, or package reacceptance.
