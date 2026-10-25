# Google Skills Source Attribution and Merge Record

Read When: Auditing provenance, license obligations, redistribution, or the retirement of `google-agent-platform-workbench`.
Owner: Rule Governor.
Update Trigger: The merged grounding/evaluation or Google adapter mechanisms change from a newer source snapshot.
Validation: Confirm the pinned commit, `LICENSE.google-skills`, merge boundary, and local lifecycle/release checks.

## Upstream snapshot

- Repository: `https://github.com/google/skills`
- Commit: `cb5b5c69cb68fee2d5a1289a1b58cdbd0a7b5546`
- Commit date: `2026-07-16T06:39:05-07:00`
- Initial review date: `2026-07-16`
- Merge date: `2026-07-17`
- Upstream license: Apache License 2.0; preserved in `LICENSE.google-skills`.

## Mechanisms retained

- control-plane/data-plane separation;
- end-to-end RAG source, preparation, indexing, retrieval, generation, and operations lifecycle;
- Prepare → Infer → Grade → Analyze → Optimize evaluation flywheel;
- paid-compute, data, mutation, deployment, privilege, and destructive action gates;
- current official documentation and evidence requirements.

## <UserName> transformation

The reusable mechanisms are merged into the existing provider-neutral `agent-product-delivery-lead`; the former Google-only active skill is retired rather than duplicated. Gemini and Google Agent Platform concepts are isolated in `provider-google.md` and load only after provider selection plus capability verification.

Fixed model lists, automatic authentication, dependency installation, credential-file transfer, implicit paid inference, corpus import, tuning, alert creation, deployment/deletion, mandatory MCP behavior, and upstream scripts remain excluded.
