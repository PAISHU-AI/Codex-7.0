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

## Closed receipt shape

- `scorer_versions` has exactly `quality`, `regression`, and `drift` version strings.
- `thresholds` has exactly `minimum_quality`, `maximum_regression`, `maximum_drift`, `maximum_latency_ms`, `maximum_usage`, and `maximum_estimated_cost`; every value is finite and nonnegative, and normalized score thresholds are at most 1.
- Every supplied result has exactly a result identifier, case identifier, the six corresponding measurements, nonempty source references, and a `pass` or `fail` gate.
- The helper recomputes each gate from the frozen thresholds. A supplied gate that disagrees is invalid; the receipt cannot claim a fabricated gate.
- `provider_invocation_count` is the integer zero. The helper never obtains or invents model results.
