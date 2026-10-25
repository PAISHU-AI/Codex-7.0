# 99 COMPILED SKILLS

Read When: A local knowledge base is compiled into an installable `.skill` package.
Owner: Knowledge Graph Skill Builder + Rule Governor.
Update Trigger: Compiled skill package, source knowledge base, graph index, or install status changes.
Validation: Generated packages pass package, graph, next-read, and length checks before distribution.

## Current Packages

| Package | Source authority | Structure | Activation |
|---|---|---|---|
| `business-format-strategy-workbench.skill` | `knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/` | Evidence-led dual-mode workbench; 12 E0 synthetic + 12 E2 public cases; compiled, not installed | explicit-only PUBLIC_RESEARCH or E4-gated INTERNAL_DECISION |
| `business-format-concept-kb.skill` | `knowledge-retrieval/06_RESEARCH/business-format-and-value-chain-boundary/` | Flat progressive references; graph intentionally omitted because the controlled corpus is small and relation-light; compiled, not installed | explicit or bounded questions distinguishing business format from value-chain position |
| `multimodal-architecture-analyst.skill` | `knowledge-retrieval/06_RESEARCH/unified-multimodal-architecture-prompt/` | Flat progressive references; graph intentionally omitted because the reviewed corpus has about 9 core judgment nodes | explicit participation + bounded PRIMARY/SUPPORT routing + single final owner |
| `extract-ecommerce-review-pains.skill` | `knowledge-retrieval/02_SOP/ecommerce-six-blades/` | Independent review-evidence stage; shared `commerce-content-pipeline/v1` contract | narrow intent or explicit six-stage loop |
| `identify-ecommerce-niche-angles.skill` | `knowledge-retrieval/02_SOP/ecommerce-six-blades/` | Independent niche-angle stage; validates optional stage-one artifact | narrow intent or explicit six-stage loop |
| `map-ecommerce-content-whitespace.skill` | `knowledge-retrieval/02_SOP/ecommerce-six-blades/` | Independent whitespace-verification stage; validates optional stage-two artifact | narrow intent or explicit six-stage loop |
| `compile-ecommerce-knowledge-base.skill` | `knowledge-retrieval/02_SOP/ecommerce-six-blades/` | Independent six-module knowledge-base stage; validates all three upstream artifacts in composed use | narrow intent or explicit six-stage loop |
| `forge-ecommerce-hook-scripts.skill` | `knowledge-retrieval/02_SOP/ecommerce-six-blades/` | Independent hook-script stage; preserves fact IDs and compliance boundaries | narrow intent or explicit six-stage loop |
| `rewrite-ecommerce-scripts-for-speech.skill` | `knowledge-retrieval/02_SOP/ecommerce-six-blades/` | Independent speech-rewrite stage and sole full-loop final owner | narrow intent or explicit six-stage loop |

The package is a compiled execution artifact. Factual or semantic changes must be made in
the source knowledge asset first, then recompiled; the `.skill` file is never the source
of truth.
