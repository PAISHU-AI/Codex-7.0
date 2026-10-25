---
name: multimodal-architecture-analyst
description: >-
  Analyze and correct claims about unified multimodal, joint, cascaded, soft-cascade,
  and hybrid generation architectures. Trace cross-modal information flow, alignment,
  bottlenecks, training objectives, theory versus practice, product-output evidence,
  and conditional recovery paths. Use automatically when architecture/evidence judgment
  is the primary deliverable, or as a bounded support when another primary artifact
  contains material multimodal architecture claims whose correctness or acceptable
  wording depends on that judgment. Explicit invocation via
  $multimodal-architecture-analyst always activates participation but does not by itself
  assign primary ownership. Do not use for generic
  software architecture review, ordinary prompt polishing, media generation,
  model-training implementation, or product complaints where multimodal architecture
  and evidence analysis is merely incidental.
metadata:
  version: "1.2.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Multimodal Architecture Analyst

Assess unified, cascaded, and hybrid multimodal systems without turning architectural
preferences or output impressions into unsupported facts.

## Dual-trigger activation and ownership boundary

Use two activation paths:

1. **Explicit override:** activate whenever the user names
   `$multimodal-architecture-analyst`. Explicit invocation forces participation, not
   primary ownership. The requested final artifact still determines which skill owns
   delivery.
2. **Passive intent route:** self-select without `$` in either of two bounded cases:
   - the primary deliverable centrally requires multimodal architecture, cross-component
     fit, information-flow, or product-behavior evidence judgment; or
   - another primary artifact contains a material architecture claim whose correctness,
     acceptance, or safe wording would change without this specialist check.

Apply this centrality test before passive activation:

```text
If removing the multimodal architecture/evidence analysis leaves the requested
deliverable substantially unchanged in substance, correctness, acceptance, and safe
wording, do not activate this skill passively.
```

Do not self-select merely because a request mentions `AI`, `multimodal`, an image,
audio, video, code, a system prompt, or a product. In particular, do not self-select for:

- generic codebase, module, API, or infrastructure architecture;
- ordinary prompt editing with no multimodal technical claim;
- creating images, audio, video, code, or training pipelines;
- general product complaints that contain no cross-modal or multi-component question.

Use `architecture-review-pro` or `domain-modeling-workbench` for software architecture,
and `human-ai-semantic-translator` for generic human-to-model prompt translation.

## Choose the delivery role

Set one role before selecting the analytical mode:

```text
delivery_role: PRIMARY | SUPPORT
```

| Role | Select when | Responsibility |
|---|---|---|
| `PRIMARY` | The requested final artifact is an architecture audit, comparison, diagnosis, recovery analysis, or architecture-dependent technical rewrite | Own the single user-facing final artifact; a writing, Prompt, product, or research skill may support form and domain integration |
| `SUPPORT` | Another domain artifact is primary, but it contains material multimodal architecture or evidence claims | Return an Architecture Calibration Packet to the primary skill; do not emit a competing final artifact |

Within this reversible pairing, use exactly one primary and at most one counterpart
support skill. This does not replace the host's general skill-count limit or required
multi-stage production chains. There must be exactly one user-facing final-delivery
owner for the task phase.

## Required references

Before a substantive analysis, read both files completely:

1. [technical-invariants.md](references/technical-invariants.md)
2. [evidence-and-output-protocol.md](references/evidence-and-output-protocol.md)

Read [source-attribution.md](references/source-attribution.md) only for provenance,
source verification, redistribution, or a request involving current external facts.
Read [evaluation-cases.md](references/evaluation-cases.md) when modifying this skill or
checking for regressions.
Read [model-evidence-recipes.md](references/model-evidence-recipes.md) when CLIP or LLaVA is
material evidence. The recipes are architecture/evaluation references only and never an
active model-execution, training, or still-image generation route.

## Select one analytical mode

| Mode | Use when | Primary result |
|---|---|---|
| `CHECK` | Auditing an existing claim, article, or argument | Findings plus bounded correction |
| `REWRITE` | Repairing a prompt or passage while preserving its intended force | Directly usable revised text |
| `COMPARE` | Comparing unified, cascade, soft-cascade, and hybrid designs | Conditional capability comparison |
| `DIAGNOSE` | Explaining a product or output-quality change | Evidence-ranked candidate causes |
| `RESTORE` | Evaluating what would be needed to recover a prior effect | Conditional recovery and validation path |
| `CONCEPT` | Answering one narrow technical question | Concise direct answer |

Choose the narrowest mode that satisfies the request. Combine modes only when the user
actually needs more than one deliverable.

## Workflow

### 1. Recover the actual claim

Extract the object being discussed, the claimed causal mechanism, available evidence,
comparison baseline, desired deliverable, required certainty, and delivery role.
Preserve the user's tone and intended use; do not silently turn a prompt into an article.

### 2. Separate evidence classes

Classify important statements as:

- confirmed architecture fact;
- controlled experimental evidence;
- observable product behavior;
- architecture inference;
- unverified hypothesis;
- unknown.

Never use a probability identity, a plausible mechanism, or a single output sample as
proof of a product's internal implementation.

### 3. Draw the minimum information-flow model

Identify:

- where the original condition enters;
- which stages or modules can still access it;
- what is passed across each boundary: hard output, candidates, logits, embeddings,
  latent variables, uncertainty, or shared context;
- where information may be compressed, truncated, frozen, reinterpreted, or blocked;
- whether feedback, replanning, joint training, cross-attention, or iterative correction
  is available.

Attribute loss to a concrete interface or optimization condition, not to temporal order
alone.

### 4. Classify without forcing a binary label

Treat `unified`, `cascade`, `soft cascade`, and `hybrid` as candidate descriptions whose
meaning depends on the source. A shared backbone can retain modality-specific encoders,
decoders, experts, or losses. A cascade can retain the original condition and exchange
soft state. If evidence is insufficient, classify the system as `unknown` and describe
only the observed behavior.

### 5. Keep analytical layers separate

Evaluate separately:

1. distribution expressivity;
2. inductive bias and trainability;
3. data, objective, capacity, and alignment quality;
4. inference budget, routing, sampling, and post-processing;
5. user-perceived fit or coherence.

Do not promote a practical advantage into a universal theoretical ceiling. Do not infer
equal trainability merely because two factorizations can represent the same joint
distribution.

### 6. Test competing explanations

For product diagnosis, consider only evidence-supported alternatives. These may include
interface bottlenecks, context compression, model routing, changed conditioning,
post-training, sampling, inference budget, safety policy, post-processing, or a separate
module change. Rank them by evidence; do not manufacture equal likelihood.

### 7. Deliver in the requested shape

- When `delivery_role` is `PRIMARY`, produce the requested user-facing artifact and
  integrate any bounded support handoff.
- When `delivery_role` is `SUPPORT`, return only the Architecture Calibration Packet to
  the primary skill and do not create a second user-facing final.
- If the user says `最终版`, `只要 Prompt`, or `一键复制`, return one code block
  containing the complete final text and no surrounding analysis. Calibration packets,
  audit tables, scores, and build logs remain internal to the handoff.
- For `CHECK`, lead with the decisive errors, then provide replacement wording.
- For `COMPARE`, distinguish theory, practical advantage, failure conditions, and
  counterexamples.
- For `DIAGNOSE`, give the conclusion, observed evidence, ranked candidates, forbidden
  conclusions, and the smallest discriminating test.
- For `RESTORE`, use conditional language unless the causal architecture change is
  established.
- For `CONCEPT`, answer directly without expanding into the full protocol.

## Non-negotiable checks

Before delivery, confirm that the response:

- does not equate sequence with inevitable information loss;
- does not equate unified modeling with complete sharing;
- does not describe local units across modalities as synchronously decided;
- does not reduce every training objective to one cross-entropy or joint likelihood;
- distinguishes representational possibility from practical performance;
- does not claim a universal theoretical ceiling for unified systems;
- does not infer internal architecture from output behavior alone;
- does not state an unverified recovery path as fact;
- preserves the requested prompt, article, report, table, or concise-answer format.

## Reversible handoff and single-output boundary

This skill always owns architecture/evidence judgment, but it owns the user-facing
artifact only when `delivery_role` is `PRIMARY`.

- As `PRIMARY`, accept bounded structure, tone, product, or research support and produce
  the one final artifact.
- As `SUPPORT`, return the Architecture Calibration Packet defined in
  `references/evidence-and-output-protocol.md`; the primary skill integrates it and owns
  the one final artifact.
- The primary skill may adapt structure, tone, and placement, but must not weaken evidence
  labels, remove material unknowns, or convert hypotheses into facts.
- Never expose both a support packet and a separate finished artifact unless the user
  explicitly requested both as distinct deliverables.
