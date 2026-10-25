# Optional Model-Output Evaluation

Use only when the testing stage includes model-output regression evaluation and the caller supplies a frozen case set or an evaluation plan.

Required inputs:

- immutable golden-set identifier and content hash
- pinned baseline identifier and result hash
- scorer definitions, versions, and calibration evidence
- acceptance thresholds fixed before candidate scoring
- supplied candidate results or an inert execution plan
- separately reported quality, drift, latency, usage, and estimated cost fields

Rules:

1. Freeze cases, baseline, scorer versions, and thresholds before comparing a candidate.
2. Calibrate subjective scorers against adjudicated examples and report disagreement.
3. Keep deterministic checks separate from model-assisted scores.
4. Report baseline regression independently from distribution drift.
5. Report quality independently from latency, usage, and estimated cost.
6. Never fabricate scores or invoke a model, network service, or provider.
7. If supplied evidence is incomplete, return `manual_check` or `partial` with missing fields.

The resulting section is embedded in the unified test-execution receipt under `optional_model_evaluation`.
