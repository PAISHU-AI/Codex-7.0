# Technical Invariants

Read When: Every substantive use of `multimodal-architecture-analyst`.
Owner: <UserName>.
Update Trigger: A verified source changes one of the architecture, probability, training,
or inference boundaries below.
Validation: Each claim remains valid across unified, cascade, soft-cascade, and hybrid
systems, or states its conditions explicitly.

## 1. Order is not the loss mechanism

Generating `A` before `B` does not by itself imply information loss. Loss becomes likely
when an intermediate representation is prematurely hardened, compressed, truncated, or
made the only information available downstream.

A cascade can preserve strong coherence when later stages retain the original condition,
soft representations, candidate distributions, uncertainty, or shared latent state, and
when feedback, replanning, joint training, or iterative correction is available.

Use this distinction:

```text
temporal order != information bottleneck
hard or insufficient interface -> possible information bottleneck
```

## 2. Unified does not mean completely shared

Unified or joint multimodal systems may share a backbone, parameters, context, latent
space, mixed token sequence, or training signal while retaining modality-specific
encoders, decoders, experts, heads, or objectives.

Never infer that a system is non-unified merely because it contains specialized modules.
Never assume that more sharing is always better: full sharing can create representation
conflict or negative transfer.

## 3. Architecture order and generation order are different

A unified architecture can still generate autoregressively token by token, denoise over
multiple diffusion steps, or follow an ordered block schedule. “No cross-modal stage
order” means the system need not finish and lock one modality as the sole handoff before
another begins. It does not mean that a word, frame, sound, and code line are decided at
the same instant or have a one-to-one synchronized local correspondence.

Safer wording: local predictions may remain conditioned on shared cross-modal context and
may influence later tokens, modality units, or denoising steps.

## 4. Training objectives are architecture-specific

Possible objectives include next-token negative log-likelihood or cross-entropy,
diffusion denoising, score matching, variational objectives, contrastive alignment,
multi-task losses, explicit alignment signals, and combinations of them.

“Maximizing joint fit” is only an informal intuition. Do not claim that every unified
multimodal model directly optimizes one normalized joint likelihood or one cross-entropy
loss. An optimization objective is also not identical to human-perceived coherence.

## 5. Chain-rule factorization does not prove a lower cascade ceiling

For conditions `C` and modalities `A`, `B`:

```text
p(A,B|C) = p(A|C) * p(B|A,C)
```

If the downstream stage retains `C`, receives sufficient information and uncertainty,
and all stages have adequate capacity, a cascade factorization can in principle represent
the target joint distribution. This rejects an unconditional claim that unified models
have a universally higher distribution-expressivity ceiling.

The identity does not prove equal sample efficiency, optimization difficulty, compute
efficiency, calibration, or real product quality.

## 6. Unified systems may have a practical inductive-bias advantage

Under finite data, capacity, and inference budgets, continuous shared conditioning and
cross-modal training signals can reduce hard-interface bottlenecks and premature
commitment. This can improve coordination, unusual instruction following, and perceived
“fit.” Describe this as a practical engineering or inductive-bias advantage, not a
guarantee.

Actual performance also depends on data quality, capacity allocation, loss design,
alignment, post-training, sampling, routing, inference budget, and post-processing. A
well-trained cascade can outperform an undertrained unified system.

## 7. Use a continuum, not a forced binary

Useful labels include:

- hard cascade: a finalized intermediate output is the principal downstream input;
- soft cascade: the stages also exchange original conditions, candidates, embeddings,
  uncertainty, or feedback;
- unified: important cross-modal dependencies are learned within a coupled modeling
  system;
- hybrid: unified modeling and independently specialized components coexist;
- unknown: available evidence cannot support an internal label.

Definitions vary across papers and products. State the definition used for the current
analysis.

## 8. Output behavior is not an architecture x-ray

Reduced coherence, weaker local correspondence, or semantic conflict can support a
behavioral observation and architecture hypotheses. It cannot by itself prove a switch
to cascade, removal of a unified model, lower conditioning weight, cost cutting, or a
simplified pipeline.

Competing causes include routing, context compression, data or post-training changes,
sampling, inference budget, safety policy, post-processing, and independent component
updates.

## 9. Recovery claims must remain conditional

If controlled evidence establishes that a training or inference architecture change is
causal, recovery may require restoring model capability, objectives, shared conditions,
cross-modal representations, interface state, routing, inference paths, feedback, and
post-processing. Restoring a UI entry point alone is not evidence of restored capability.

Without causal evidence, provide candidate checks and conditional recovery paths only.

## 📍 Next-Read Recommendations · 下一步

- → `references/evidence-and-output-protocol.md`
- ↩ 回主路由：`SKILL.md`
