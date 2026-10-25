# Source Attribution

Read When: Auditing provenance, verifying technical baselines, adapting this skill, or
preparing an authorized redistribution.
Owner: <UserName>.
Update Trigger: The canonical knowledge asset, technical baselines, or cited primary
sources change.
Validation: The canonical source path exists and its metadata hashes match the reviewed
knowledge asset before repackaging.

## Canonical <UserName> knowledge source

This skill is compiled from the reviewed internal knowledge asset:

```text
knowledge-retrieval/06_RESEARCH/unified-multimodal-architecture-prompt/
```

Within that asset:

- `source/original-prompt.md` preserves the user-provided source for provenance only.
- `kb/original-style-corrected-prompt.md` is the semantic authority.
- `kb/technical-judgment-rules.md` is the structured technical baseline.
- `kb/unified-multimodal-architecture-system-prompt.md` is the system/developer prompt.
- `kb/unified-multimodal-architecture-analysis-prompt.md` is the optional expanded
  analysis protocol.
- `metadata.yml` records review status and content hashes.

The skill is a compact execution layer. It does not replace the knowledge source and
must not make its packaged copy the authority for future factual revisions.

## Primary technical references used for calibration

- Chameleon, mixed-modal early-fusion token modeling and autoregressive generation:
  https://arxiv.org/abs/2405.09818
- Transfusion, a shared model combining language-model and diffusion objectives:
  https://arxiv.org/abs/2408.11039
- Janus, unified multimodal modeling with decoupled visual encoding:
  https://arxiv.org/abs/2410.13848

These references support bounded examples of possible unified designs. They do not prove
the hidden architecture of a commercial product, a universal industry distribution, or
an unconditional performance ranking.

## Ownership and adaptation

The user-provided prompt, <UserName> corrections, execution protocol, and skill composition
are <UserName>-owned project assets. No paper text, model code, or third-party scripts are
copied into this package. External sources are cited only as technical calibration and
must be rechecked when a task depends on current versions or claims.

## 📍 Next-Read Recommendations · 下一步

- → `references/evaluation-cases.md` when validating changes
- ↩ 回主路由：`SKILL.md`
