# Source Attribution and Platform-Neutral Adaptation

Read When: Auditing provenance, license obligations, redistribution, upgrade decisions, or the replacement of `google-data-platform-workbench`.
Owner: Rule Governor.
Update Trigger: The generic workbench or Google adapter is changed from a newer source snapshot.
Validation: Confirm the pinned commit, adjacent `LICENSE`, provider boundary, and local lifecycle/release checks.

## Upstream snapshot

- Repository: `https://github.com/google/skills`
- Commit: `cb5b5c69cb68fee2d5a1289a1b58cdbd0a7b5546`
- Commit date: `2026-07-16T06:39:05-07:00`
- Initial review date: `2026-07-16`
- Platform-neutral migration date: `2026-07-17`
- Upstream license: Apache License 2.0; preserved in the adjacent `LICENSE` file.

## Mechanisms retained

- analytical contract, schema/metric preflight, cost and privacy controls;
- metric/dimension compatibility and reproducibility metadata;
- analytical AI/ML evaluation and data-transfer gates;
- separate upstream/downstream lineage with explicit scope and truncation.

## <UserName> transformation

The active skill supports local and remote analytical systems without assuming a vendor. BigQuery, Google Analytics, and Google Cloud Data Lineage concepts are isolated in `provider-google.md` and load only after explicit provider selection plus capability verification.

Automatic API enablement, login, dependency installation, unbounded query/export, resource mutation, mandatory all-region search, mandatory MCP usage, volatile examples, and upstream scripts remain excluded. The former Google-only active skill is replaced, not retained as an alias or archive.
