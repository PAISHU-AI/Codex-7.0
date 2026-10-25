# Multi-Skill artifact contract

Use a user-approved build root. The logical structure is:

```text
<build-root>/<source-slug>/
|-- PIPELINE_STATE.json
|-- .state-receipts/
|-- SOURCE_INTAKE.md
|-- SOURCE_OVERVIEW.md
|-- verified.md
|-- INDEX.md
|-- GLOSSARY.md
|-- DIGEST.md
|-- pack-manifest.json
|-- candidates/
|   |-- frameworks.md
|   |-- principles.md
|   |-- cases.md
|   |-- counterexamples.md
|   `-- glossary.md
|-- rejected/
`-- skills/
    `-- <skill-slug>/
        |-- SKILL.md
        |-- references/source-evidence.md
        |-- evals/test-prompts.json
        `-- evals/test-results.md
```

Do not create empty directories or placeholders. Create an artifact only when the stage has real content for it.

## Deterministic pipeline state

`PIPELINE_STATE.json` must conform to [schemas/pipeline-state-v1.schema.json](schemas/pipeline-state-v1.schema.json). Every transition receipt must conform to [schemas/stage-transition-receipt-v1.schema.json](schemas/stage-transition-receipt-v1.schema.json).

Use `scripts/pipeline_state.py init` once, `transition` after every stage or status change, and `verify` before resuming. The writer binds:

- `source_fingerprint`: stable ID, kind, source realpath, and current SHA-256;
- `output_root_realpath`: the resolved build root, preventing moved-state reuse;
- `workflow_sha256`: digest of the candidate workflow implementation selected for this run;
- `rules_digest`: digest of the bounded applicable rule set supplied by the governing owner;
- `completed_artifacts`: relative paths, producing stage, and current SHA-256;
- `transition_seq` and `latest_receipt_id`.

Receipts are stored under `.state-receipts/`. Each receipt contains the prior-state hash, next-state hash and snapshot, from/to stages, artifact hashes, and the exact atomic-replace method. The writer persists the receipt first, then the state, using a same-directory temporary file, file `fsync`, `os.replace`, and directory `fsync`. A crash between the two replacements leaves a detectable receipt/state mismatch and therefore fails closed rather than presenting an ambiguous last-complete stage.

Resume only when source content, completed artifacts, output-root realpath, workflow hash, rules digest, schema, and the complete receipt chain all verify. On drift, preserve the evidence, transition to `invalidated` only after identifying the earliest affected stage, and do not silently continue.

## Candidate ledger

Every method candidate should record:

```yaml
id: <stable-id>
title: <short-title>
candidate_type: framework|principle
source_locators: [<chapter-page-timestamp-or-segment>]
source_anchor: <short-quote-or-precise-paraphrase>
mechanism: <original-language-explanation>
related_case_ids: []
related_counterexample_ids: []
tags: []
```

Case, counterexample, and glossary records are evidence resources and do not automatically become Skills.

## Verification ledger

For every accepted or rejected method, store:

```yaml
candidate_id: <stable-id>
independent_support:
  passed: true|false
  evidence:
    - support_context_id: <stable-context-id>
      locator: <chapter-page-timestamp-or-segment>
      independence_basis: <why-this-is-a-distinct-context>
      shared_cause_check: <why-this-is-not-one-case-split-into-two>
predictive_transfer:
  passed: true|false
  novel_question: <question>
  derived_answer: <answer>
distinctiveness:
  passed: true|false
  rationale: <why-this-is-or-is-not-beyond-common-advice>
decision: accept|reject|merge|evidence_only
decision_reason: <reason>
```

## Pack manifest

The JSON manifest binds source identity and every candidate artifact. At minimum include:

- schema and generated timestamp;
- source metadata, source hash, locator scheme, license/rights status;
- workflow source, adaptation version, `workflow_sha256`, and bounded `rules_digest`;
- output-root realpath and the latest verified state/receipt IDs;
- each Skill name, relative path, tree hash, validation state, and installation state;
- relationships and overlap decisions;
- test summary with negative-decoy failures visible;
- explicit exclusions and residual risks;
- `mutation_authority: false`.

The manifest is evidence, not authorization to install or publish.
