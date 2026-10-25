# Evidence and Output Protocol

Read When: Every substantive use of `multimodal-architecture-analyst`.
Owner: <UserName>.
Update Trigger: Evidence labels, product-inference boundaries, delivery-role routing, or
support-handoff contract changes.
Validation: Observations, inferences, hypotheses, and unknowns never collapse into one
certainty level; the output shape follows the user's requested artifact.

## Evidence levels

| Level | Basis | What it supports |
|---|---|---|
| `E1 Confirmed` | Official architecture material, primary paper, source code, reliable internal evidence, or directly verifiable configuration | Relatively firm internal-architecture statements within the source scope |
| `E2 Strong indirect` | Reproducible controlled comparisons, ablations, or multiple independent consistent tests | Strong mechanism inference, not hidden implementation certainty |
| `E3 Behavioral` | Stable output samples or repeated product behavior without internal evidence | Observed symptoms and bounded candidate explanations |
| `E4 Hypothesis` | A plausible mechanism without direct or controlled evidence | A testable possibility only |
| `Unknown` | Evidence cannot discriminate between candidates | No causal or architecture conclusion |

Do not attach artificial probabilities. A paper can confirm its architecture, not a
commercial product's current implementation.

## Evidence ledger

For each decisive claim, record as needed:

```text
Claim:
Evidence:
Level:
Scope and date:
Alternative explanations:
Allowed wording:
Forbidden wording:
Discriminating test:
```

Show it for audits or diagnoses, not simple answers or prompt-only delivery.

## Architecture Calibration Packet

Use this compact packet when the skill runs with `delivery_role: SUPPORT`. It is an
observable handoff contract, not hidden reasoning:

```text
scope:
claims_checked:
evidence_labels:
allowed_wording:
forbidden_wording:
replacement_text:
unresolved_unknowns:
integration_constraints:
```

Rules:

1. Include only claims material to the primary artifact; do not expand into a second
   report or finished deliverable, and do not create a second user-facing final.
2. The primary skill owns the user-facing final artifact and may adapt structure, tone,
   and placement.
3. The primary skill must preserve evidence labels, forbidden wording, material unknowns,
   and integration constraints. It must not convert a hypothesis into fact.
4. If the requested output is `只要 Prompt`, `最终版`, or `一键复制`, keep the packet,
   audit ledger, scores, and compilation notes internal. The only user-facing result is
   one complete code block owned by the primary delivery skill.
5. If an unresolved unknown changes a consequential claim, the primary artifact must
   retain the uncertainty or omit the claim; it may not silently fill the gap.

## Product-diagnosis protocol

1. Fix prompt, inputs, version, date, model, settings, trials, and outputs.
2. Describe behavior before mechanism: what became less aligned, where, and how reliably.
3. Locate bottlenecks in interpretation, planning, representation, generation, routing,
   post-processing, or safety layers.
4. Rank only plausible candidates supported by the observations.
5. State what cannot be concluded from the evidence.
6. Propose the smallest controlled test that separates the leading candidates.

Candidate tests include fixed inputs, repeated trials, stage ablation, checking whether
later modules retain omitted conditions, and testing routing or budget changes.

## Architecture-comparison protocol

Compare on separate axes:

| Axis | Required question |
|---|---|
| Expressivity | Can the factorization represent the target conditional distribution under sufficient information and capacity? |
| Information interface | What condition, uncertainty, latent state, or hard output crosses boundaries? |
| Trainability | How are cross-modal dependencies learned and optimized? |
| Data efficiency | Does the architecture expose useful shared signals under finite data? |
| Inference | What is serialized, routed, sampled, or iteratively corrected? |
| Modularity | What can be replaced, inspected, scaled, or repaired independently? |
| Failure modes | Where can bottlenecks, error propagation, negative transfer, or objective conflict appear? |
| Evidence | Which claims are general theory and which depend on a specific implementation? |

Do not collapse these axes into one verdict without task conditions.

## Rewrite protocol

When correcting a user passage or prompt:

1. Preserve thesis, tone, density, use, and artifact form.
2. Replace invalid absolutes, causal leaps, scope errors, and architecture myths.
3. Be direct when evidence supports it; add conditions only where material.
4. If only a final version is requested, output one complete code block with no audit.

## Adaptive output contracts

These contracts govern the analytical result. `PRIMARY` emits the matching user-facing
artifact; `SUPPORT` maps the result into the Architecture Calibration Packet for the
single final-delivery owner.

### `CHECK`

```text
Conclusion -> material findings -> why each matters -> corrected wording
```

### `COMPARE`

```text
Conditional conclusion -> theory -> practical conditions -> failure modes -> counterexample
```

### `DIAGNOSE`

```text
Core judgment + evidence level -> observations -> ranked candidates
-> cannot conclude -> smallest discriminating test
```

### `RESTORE`

```text
Verified cause or stated assumption -> required capability layers
-> reversible checks -> conditional recovery path -> remaining unknowns
```

### `REWRITE`

Return the replacement artifact. Add annotations only if requested.

### `CONCEPT`

Answer in the fewest sentences that preserve the relevant boundary.

## Forbidden inference jumps

Do not state any of the following without claim-matched evidence:

- unified is the only “native AI” architecture;
- sequence necessarily causes information loss;
- unified means every modality shares every representation and loss;
- local units are synchronously decided across modalities;
- all unified systems optimize one joint cross-entropy objective;
- unified systems have a universally higher theoretical ceiling;
- stronger sharing always produces stronger alignment;
- most production systems use one architecture, absent a defined population and source;
- weaker product coherence proves a cascade conversion or cost-driven simplification;
- restoring an entry point or a nominal architecture guarantees restored behavior.

## Source discipline

Use primary papers, official documents, source code, and controlled experiments. Verify
current product claims at task time. Otherwise say `未核验` or `未知`; never invent evidence.

## 📍 Next-Read Recommendations · 下一步

- → `references/source-attribution.md` when provenance matters
- ↩ 回主路由：`SKILL.md`
