# Training Data Curation

Read When: Preparing text, image, video, or audio corpora for model training, fine-tuning, or evaluation.
Owner: `data-platform-workbench`.
Update Trigger: Dataset sources, consent/license basis, quality filters, model task, modality, or evaluation split changes.
Validation: Reproduce the manifest, filters, deduplication, redaction, split, and quality report on a bounded fixture before paid or production-scale processing.

## Contract

1. Inventory every source, acquisition basis, owner, modality, time range, language, schema, and intended use. Unknown rights or provenance remain blocked or excluded.
2. Preserve immutable source identifiers and content hashes; perform normalization, filtering, redaction, and conversion in derived outputs.
3. Define exact duplicate, near-duplicate, and semantic-duplicate thresholds. Keep representative examples and false-positive review samples.
4. Specify quality filters, language/domain balance, safety/NSFW checks, PII and secret detection, document boundaries, and modality-specific corruption checks.
5. Freeze train, tuning, validation, and held-out splits before optimization. Prevent duplicate or near-duplicate leakage across splits.
6. Report retained/removed counts by rule and protected slice; never silently drop records or claim quality from a zero-exit job alone.
7. Require separate approval for large downloads, uploads, GPU processing, remote jobs, paid compute, or release of a derived corpus.

## Output

Return source/provenance manifest, transformation graph, filtering and deduplication policy, privacy/safety exceptions, split manifest, quality metrics, reproducibility config, and execution status.

## Source Intake Note

This provider-neutral mechanism absorbs the useful corpus-curation signal from the owner-supplied PAI-zong-NB `nemo-curator` Skill without retaining a shallow provider-named runtime owner, installer, dependency, or GPU action.
