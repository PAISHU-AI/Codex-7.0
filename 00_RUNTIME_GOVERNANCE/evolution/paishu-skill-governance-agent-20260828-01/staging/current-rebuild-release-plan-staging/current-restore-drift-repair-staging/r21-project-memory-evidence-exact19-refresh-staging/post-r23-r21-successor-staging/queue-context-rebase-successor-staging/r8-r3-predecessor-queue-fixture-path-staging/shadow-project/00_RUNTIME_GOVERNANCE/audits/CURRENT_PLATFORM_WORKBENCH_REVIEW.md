# Current Platform Workbench Review

Read When: Before upgrading, replacing, distributing, or changing provider adapters for cloud, Agent, data, enterprise collaboration, commerce, or media capabilities.
Owner: Rule Governor + Runtime Agent Expert + Project Assistant.
Update Trigger: A provider-neutral workbench, provider adapter, source boundary, or runtime capability contract changes.
Validation: Run skill validation, lifecycle/route/source-review audits, portable/live parity, forward tests, synchronized closeout, and the full Current package gate.

## Correction

The initial `google/skills` absorption preserved valuable mechanisms but incorrectly made three active Codex Agent skills and routes Google-specific. The local runtime had no `gcloud`, `bq`, `gsutil`, `firebase`, or callable Google Cloud/Gemini/BigQuery tool, so the skills could design Google solutions but could not execute the implied platform operations.

Provider provenance is not a runtime capability. Skills define procedure; CLIs, MCP servers, connectors, SDKs, authentication, authorization, data access, and billing must be observed independently.

## Current architecture

| Former active skill | Current decision | Active owner |
|---|---|---|
| `google-cloud-foundation-workbench` | Adapt + rename; retire old folder | `cloud-foundation-workbench` |
| `google-agent-platform-workbench` | Merge reusable RAG/evaluation mechanisms; retire old folder | `agent-product-delivery-lead` |
| `google-data-platform-workbench` | Adapt + rename; retire old folder | `data-platform-workbench` |
| Generic workplace collaboration | Add PAISHU capability owner | `enterprise-collaboration-workbench` |
| Generic remote seller/store operations | Add PAISHU capability owner | `commerce-operations-workbench` |

The three former Google-only folders have no alias/archive. Google is retained only in `provider-google.md` references and source-attribution/license records.

## Provider contract

Every active workflow starts by classifying the actual interface and authority as `available-authorized`, `available-unauthorized`, `missing`, or `unknown`.

- No provider selected or no adapter available: produce local code, configuration, architecture, fixtures, tests, evaluation assets, and explicitly unexecuted plans.
- Provider selected: load only its adapter and refresh volatile facts from current official documentation.
- Authentication does not imply authorization, billing approval, data access, deployment permission, or destructive authority.
- Keep local work, remote read, paid compute, mutation, privilege/policy, and destructive work as separate action classes.
- Return the common PAISHU envelope for capability, provider, availability, authorization, operation, target, data egress, cost, mutation, confirmation, result, verification, and cleanup.

## Retained Google source boundary

| Active owner | Retained mechanisms | Google-only material location |
|---|---|---|
| `cloud-foundation-workbench` | foundation hierarchy, identity/network, workload placement, reliability, observability, quota/cost, IaC and action tiers | `references/provider-google.md` |
| `agent-product-delivery-lead` | control/data plane separation, full grounding lifecycle, Prepare → Infer → Grade → Analyze → Optimize evaluation flywheel | `references/provider-google.md` |
| `data-platform-workbench` | analytical contract, metric/query governance, cost/privacy, analytical AI/ML gates, two-direction lineage | `references/provider-google.md` |

The exact upstream snapshot remains `https://github.com/google/skills` commit `cb5b5c69cb68fee2d5a1289a1b58cdbd0a7b5546`. Apache License 2.0 files and source-attribution records are retained with each active owner. Automatic login, dependency installation, API enablement, project/billing setup, IAM self-elevation, paid inference, private-data import/export, deployment/deletion, mandatory MCP, all-region search, fixed volatile model/function lists, and upstream scripts remain excluded.

## Independent forward tests

Independent forward tests covered five owner workflows. Three provider-neutral tracks were delegated to fresh subagents, while collaboration and commerce used frozen scenario suites:

- Cloud: produced a provider-neutral SaaS foundation and provider-selection plan with no cloud CLI/login state.
- Data: produced a local CSV/SQLite reproducibility, quality, metric, and lineage workflow without choosing a warehouse or loading a provider adapter.
- Agent: produced a local provider-neutral RAG architecture and evaluation flywheel without a model provider or remote connector.
- Collaboration: five scenarios routed through the PAISHU owner, selected Agently/Youdao only conditionally, kept provider-undecided work local, and blocked email prompt-injection externalization.
- Commerce: four scenarios separated backend operations from content production, selected workctl only for an authorized Alibaba.com target, and gated a 50-product destructive batch.

No forward test edited files or performed remote actions. Provider-specific references were not loaded when the user had not selected a provider.

## Release-gate repair

- Source review now recognizes adjacent license files and source-attribution records, exposes a no-write `--check`, and rejects attribution without a license.
- Current package freshness now covers every path in the shared `build_current_package.py` source contract, not only `portable-runtime/`; condensed package-memory history remains the explicit exception.
- `final_release_check.sh` requires a current source-review manifest and reports full-source directory/ZIP freshness.

## Current release state

- Portable/live user-managed Codex skills: 233/233.
- Portable/live memories: 80/80 after this delivery's synchronized closeout.
- Agent adapters: 11/11; all are explicit-or-PAISHU-selected and disable implicit invocation.
- Frozen 20-scenario routing evaluation: 69/100 baseline, 100/100 candidate, protected metrics all 1.0.
- Skill, route, lifecycle, execution-tier, source-review, provider-routing, evidence, cleanup, and portable/live parity checks pass.
- `PAISHU-Codex-Current` passes checksum, ZIP integrity, restore dry-run, portable/full-source directory and ZIP freshness, and the V5.5 final release gate.
- Distribution state: ready. The active skill registry may require a Codex restart to refresh renamed folders in a running session.
