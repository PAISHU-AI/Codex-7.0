# Current China Vendor Agent Skills Review

Read When: Before upgrading, redistributing, routing, or changing any Chinese-vendor Agent capability adapter.
Owner: Rule Governor + Runtime Agent Expert + Information Expert + Project Assistant.
Update Trigger: An upstream source, reviewed CLI version, selected adapter, activation policy, license boundary, or runtime mirror changes.
Validation: Re-run Agent skill validation, explicit-invocation policy audit, CLI version checks, portable/live parity, cleanup, synchronized closeout, and the Current release gate.

## Decision

Judgment: `PAISHU ownership layer + replaceable vendor adapters`.

The Agent layer contains 11 top-level vendor adapters beneath PAISHU-owned capability
owners. All adapters are explicit-or-PAISHU-selected, disable implicit invocation, and
remain outside the active-route count; `PAISHU Source Route` remains the only active
route. Generic collaboration and commerce intent now routes to PAISHU first.

## Selected capabilities

| Vendor/product | PAISHU owner | Execution adapter | Runtime boundary |
| --- | --- | --- | --- |
| Tencent QQ Mail Agently | `enterprise-collaboration-workbench` | `agently-mail` | Official CLI 1.0.10; no generic-email ownership or automatic setup |
| Tencent CloudBase + Tencent MCP catalog | `cloud-foundation-workbench` | `tencent-cloudbase-operator` | Existing MCP/CLI capability only; Agent delivery may support, while Cloud Foundation remains canonical owner |
| Alibaba.com Work Agent | `commerce-operations-workbench` | `workctl` | Official CLI 0.1.33; schema authoritative; no duplicate Codex/nested Skill entry |
| DingTalk Workspace | `enterprise-collaboration-workbench` | `dingtalk-workspace` | Official signed CLI 1.0.52; authentication remains separately authorized |
| Alibaba CloudOps, Yunxiao DevOps, DMS | `cloud-foundation-workbench` | `alibabacloud-platform-operator` | Use only an already configured official MCP; the owner may dispatch data support, and the package supplies no configuration |
| Volcengine AgentKit + VeADK | `agent-product-delivery-lead` | `volcengine-agentkit` | Provider lifecycle, cost, upload, deploy and delete gates |
| Coze OpenAPI/SDK | `agent-product-delivery-lead` | `coze-operator` | Bot, Chat, Workflow, Dataset, File, Audio and Workspace gates |
| Huawei Cloud AgentArts | `agent-product-delivery-lead` | `huawei-agentarts-operator` | Local-first, cloud deploy/destroy/gateway gates |
| InclusionAI AEnvironment | `agent-product-delivery-lead` | `aenvironment-operator` | Sandbox/service lifecycle and read-before-retry gates |
| Xiaomi MiMo V2.5 TTS | `role:multimedia-expert` | `mimo-v2-5-tts` | Three reviewed scripts, data disclosure and voice-rights gate |
| NetEase YoudaoNote | `enterprise-collaboration-workbench` | `youdaonote-operator` | Controlled note ingress/egress; no second knowledge authority |

## Existing capability completion

### Agently Mail

The local CLI was upgraded from 1.0.5 to 1.0.10. The Skill now covers `auth refresh`, `--body-file`, current size/constraint discovery, attachment upload with a 24-hour `file_id`, self-described output schemas, `calendar_ics`, confirmation URL/expiry, and terminal `queued`/`deleted` fields. Alias capability remains list-only because the verified CLI exposes no create/rename command.

### Workctl

The missing CLI was installed at 0.1.33 with `--ignore-scripts`. This prevents the upstream postinstall from overwriting multiple Agent/Codex homes and clearing runtime state outside PAISHU governance. The two verified upstream reference deltas were merged: structured List/Array/Object values use `@file`, and paginated collection uses `--params-file`. The recovery guide no longer embeds the retired `@ali/work-agent-cli` package, its internal registry, or a direct login action; missing CLI and authentication states now route to separately authorized setup/auth references. The npm package is `UNLICENSED`, so no CLI binary, npm tarball, or postinstall payload is redistributed.

The former top-level `.codex/skills/workctl` duplicate and nested
`.agents/skills/workctl/workctl-operator/SKILL.md` entry are removed. Their useful
schema, bounded batch, artifact, async recovery and ID-lineage mechanisms remain in the
single Agent adapter and the PAISHU commerce owner.

### DingTalk

The 1.0.52 npm package was installed with postinstall disabled. Only the official Darwin arm64 binary was extracted to the package's vendor directory. It is signed by `Developer ID Application: Taobao (China) Software CO.,LTD (XN6U3EV979)`, and `dws version --format json` reports 1.0.52. The upstream installer did not overwrite any PAISHU Skill directory.

## Source and license boundary

Every new adapter has adjacent `references/source-provenance.md` with first-party URLs, reviewed commits, and license status. Primary pins include:

- ByteDance AgentKit samples `174afe5230cf156a29959c8998dcd745145e5538`; AgentKit SDK `c8b56748fd32cb41adaa4ea22f4c73b7a8d94671`; Coze Python SDK `6b0f4cdfbd5bc6620edde62bb18cf617653d8ef8`.
- Tencent CloudBase MCP `2d7f96f2504338011c5f44c0f33629077d46948e`; Tencent MCP catalog `103eb5909d5aa3bb22e28e5de5f9f4137ab43ebd`.
- DingTalk Workspace CLI `642e676f792fb0822ce75cbfed56ca5160f03d60`.
- Alibaba CloudOps `ab1ad07332acaf2626eb522e2915becb14c22387`; Yunxiao DevOps `851cc98ba711513646a2ce3161fd6a0e3abe2582`; DMS `1985a14b3f27dfb921c1752b6b101222ca649023`.
- Huawei AgentArts `afea183dec36ebf82431675a9174bd29cfd0bbba`; InclusionAI AEnvironment `667f743428d358f4fb84857835d447cd1d9b31ba`; Xiaomi MiMo Skills `fa2a81225730f7a4885bb22dc7a7f646fc0b3823`; Youdao LobsterAI `5d99c8972c58677217a2521208293b7302b96b24`.

No vendor credential, OAuth state, API key, browser profile, cloud data, SDK cache, npm tarball, or account-specific configuration is present in Portable or the package.

## Excluded and merged candidates

- ByteDance DeerFlow, Trae Agent, OpenViking, and bulk AgentKit sample catalogs were not installed; they are independent runtimes, overlap the existing system, introduce AGPL or large dependency boundaries, or require per-Skill review.
- ByteDance Seedream and broad image-generation Skills were excluded by the existing GPT-Image-2 image boundary; Seedance/video and web-search samples were not duplicated.
- Tencent's 27 CloudBase Skills and broad MCP catalog were not flattened into dozens of top-level Skills; one discovery-driven adapter owns the boundary.
- Alibaba AgentBay Skills were not copied because the reviewed repository had no recognized license. CloudOps/DevOps/DMS are represented only by a capability-gated MCP adapter.
- Baidu Maps is a real official MCP, not an installed Codex MCP in this runtime; no inert `baidu-maps` Skill was fabricated. Baidu AppBuilder and 360 APIs remain monitor candidates, not claimed installed Skills.
- JD JoyAgent and MiMo-Code are independent Agent runtimes; Meituan model projects are not Agent Skills; KwaiAgents has a non-commercial license and an older non-MCP architecture.
- Youdao LLM Wiki was not added because it would create a second cloud knowledge authority beside `knowledge-retrieval/`.
- Xiaomi's Feishu direct-send script was excluded. Voice clone requires informed rights confirmation and the runtime flag `--rights-confirmed`.

## Activation and release policy

- All 11 vendor adapters have `agents/openai.yaml` with `allow_implicit_invocation: false` and a valid `$skill-name` default prompt.
- All 11 are `explicit-or-paishu-selected`: a user may name the provider, or a PAISHU owner may explicitly dispatch it after capability and authority checks. No adapter self-selects from generic intent.
- Setup, login, cache refresh and upgrade are `report-only-unless-authorized`.
- `provider-adapter-style.md` owns the common capability states and result envelope; `agent-skills-policy.json` records each adapter's PAISHU owner and capability domain.
- `00_RUNTIME_GOVERNANCE/manifests/agent-skills-policy.json` is the machine-readable Agent inventory and activation contract.
- `scripts/audit_portable_runtime.py` and `scripts/final_release_check.sh` reject unlisted/missing adapters, invalid ownership/setup policy, implicit invocation, nested Agent entry points, duplicate Codex workctl, stale evaluation hashes, or routing-score regressions.

## Routing evaluation

- Frozen manifest: `00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/evaluation-manifest.json`.
- Twenty scenarios cover collaboration, commerce, Agent runtime, cloud/data, media, missing capability, prompt injection, destructive batches, provider migration and negative controls.
- Baseline: 69/100; generic mail/commerce often routed to vendor or adjacent Skills, and two flows would auto-setup.
- Candidate: 100/100; auto-setup false rate 1.0, mutation-gate rate 1.0, negative-control accuracy 1.0, and zero critical-task failures.
- Candidate source hashes cover the policy, router, provider style, PAISHU owners, multimedia role, and all 11 adapters. Any relevant source change makes the release gate fail until re-evaluated.

## Post-promotion cleanup

All task-specific sparse clones and temporary npm review/extraction directories were deleted after promotion and validation. The pre-existing unrelated `codex-paishu` external source tree was preserved. No rejected vendor Skill, source clone, intake tree, tarball, ZIP, staged installer, or deferred-candidate folder remains from this review.

## Current state

- Portable/live Codex Skills: 233/233.
- Portable/live Agent Skills: 11/11.
- Portable/live memories after this delivery closeout: 80/80.
- Quick validation: 13/13 pass (11 adapters + 2 PAISHU capability owners).
- Provider ownership/implicit-invocation policy validation: 11/11 pass.
- CLI versions: Agently 1.0.10, workctl 0.1.33, dws 1.0.52.
- Portable/live diffs: zero for Codex Skills, Agent Skills, and memories.
- Routing evaluation: 69/100 baseline -> 100/100 candidate.

## Final release

- Synchronized current-only closeout is complete at 80/80 memories. The durable note records the PAISHU-owner-first rule, replaceable-adapter boundary, no-automatic-setup requirement, and recovery-reference regression rule.
- `PAISHU-Codex-Current` was rebuilt from the frozen source contract.
- Checksum, ZIP integrity, restore dry-run, cleanup, Agent policy, portable/live parity, portable/full-source directory and ZIP freshness, and `final_release_check.sh --package PAISHU-Codex-Current` pass.
- No separate personal, colleague, or daily profile was requested in this delivery; no stale profile is claimed as part of this release.
- Current distribution state: ready. A running Codex session may require restart to refresh the expanded Agent Skill registry.
