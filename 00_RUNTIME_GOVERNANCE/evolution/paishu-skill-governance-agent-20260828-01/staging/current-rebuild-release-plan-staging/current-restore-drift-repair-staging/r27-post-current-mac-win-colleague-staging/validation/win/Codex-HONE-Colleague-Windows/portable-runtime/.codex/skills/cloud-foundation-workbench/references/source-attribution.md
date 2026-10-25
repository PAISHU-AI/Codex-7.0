# Source Attribution and Platform-Neutral Adaptation

Read When: Auditing provenance, license obligations, redistribution, upgrade decisions, or the replacement of `google-cloud-foundation-workbench`.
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

- requirements discovery and architecture packaging;
- foundation hierarchy, identity, network, reliability, observability, cost, quota, and validation controls;
- federation/impersonation preference and remote-action gates;
- workload-shape comparison and current-official-document grounding.

## <UserName> transformation

The active skill is provider-neutral. Google organization/project, ADC, Workload Identity Federation, and Cloud Run concepts are isolated in `provider-google.md` and load only after explicit provider selection plus capability verification.

Automatic login, API enablement, project/billing setup, IAM self-elevation, administrator grants, deployment/deletion, fixed volatile product facts, and upstream scripts remain excluded. The former Google-only active skill is replaced, not retained as an alias or archive.
