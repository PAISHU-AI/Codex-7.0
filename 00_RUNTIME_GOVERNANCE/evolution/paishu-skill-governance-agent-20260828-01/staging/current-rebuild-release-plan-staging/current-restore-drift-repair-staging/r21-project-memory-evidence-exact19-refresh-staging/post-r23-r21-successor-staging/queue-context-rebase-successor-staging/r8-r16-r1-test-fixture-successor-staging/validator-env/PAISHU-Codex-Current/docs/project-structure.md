# Current Project Structure

## Read When

Before modifying the workspace layout or package boundary.

## Owner

Project assistant.

## Update Trigger

A current root, distribution path, or validation script changes.

## Validation

`docs/CURRENT_OPERATING_STATE.md` and `bash scripts/final_release_check.sh` agree.

| Path | Role |
|---|---|
| `portable-runtime/.codex/skills/` | Current canonical skill authority and migration source. |
| `portable-runtime/.codex/agents/` | Canonical source for personal Codex custom Agent TOML definitions and governed resources; Live execution mirrors to `$HOME/.codex/agents/`. |
| `portable-runtime/` | Current migration runtime, personal custom Agent, memory, and Agent-Skill adapter bundle. |
| `00_RUNTIME_GOVERNANCE/` | Current generated governance and audit state. |
| `docs/` | Current operating documentation only. |
| `PAISHU Knowledge Base/PAISHU个人长期记忆/PAISHU个人长期记忆/` | Active local Obsidian vault for cleaned and polished Codex conversation-derived personal long-term knowledge; Codex auto-writes Markdown notes to `Codex自动写入/` on explicit save/write/remember/archive requests. |
| `knowledge-retrieval/` | Current local knowledge retrieval root. |
| `content-file-design-system/` | Top-level and only PAISHU file/document output standard system; its single output-rule entry is `portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md`, and actual HTML/PDF/PPTX/DOCX/XLSX carriers are selected by user need. |
| `content-document-theme-adapter/` | A1-A24 document theme adapter module inside `content-file-design-system/`; it supports HTML documents, WeChat article HTML, reports, SOPs, methodology documents, Word / DOCX, PPT/PPTX, and Chrome-headless PDF sources, but is not a standalone or parallel standard. |
| `docs/memory/` | Canonical project-memory retrieval, evidence, and invalidation layer. |
| `docs/knowledge/` | Knowledge workflow docs plus the KG2 relationship index; it does not replace source docs. |
| `plugins/` | Reviewed local Codex plugin source area; currently empty and separate from the portable skill authority. |
| `services/paishu-vector-knowledge-service/` | Canonical source for the local PostgreSQL + pgvector global knowledge service. |
| `输出/` | Sole project-bound generated-output root for current packages, generated documents, PPT/deck outputs, daily-task outputs, visual assets, generated Skill packages, and retained deliverables. Root-level `output/`, `outputs/`, `automation-output-*`, `tmp/`, `temp`, and `previews/` must not be recreated as exits. |
| `缓存/` | Sole project-bound cache and temporary-artifact root for render workspaces, QA intermediates, probes, and build caches. |
| `输出/每日任务/电商运营公众号文章/automation-output-20260811/` | Migrated daily article output formerly at project root `automation-output-20260811/`; retained under the legal project `输出/` root. |
| `/Users/hinchamtsang/Downloads/Codex-Agent/输出/` | Sole retained external Codex-Agent output exit when a task is not project-bound or requires external handoff. |
| `/Users/hinchamtsang/Downloads/Codex-Agent/输出/历史迁移_GUANGHE-PAISHU-Output_20260821/` | Migrated historical contents of the retired external `GUANGHE-PAISHU-Output/` root; it is a retained historical deliverable collection under the legal external output exit, not a new output root. |
| `skill_system/codex-v5/` | Retained prompt-lineage directory containing the current V6.0 runtime/full prompt pair declared by `runtime-version.json`; the directory name is not a version assertion. |
| `scripts/` | Current validation, packaging, cleanup, and closeout tools. |
| `docs/governance/paishu-global-review-diagnosis-system.md` | Upstream PAISHU global review diagnosis contract: CEO-owned G01-G15 audit plus downstream score review, Governance Master route-plan request, and Cleaner read-only scan/report request. |
| `scripts/global_review_diagnosis.py` | Read-only one-command PAISHU global review diagnosis orchestrator; it composes G01-G15 evidence status, score review output, Governance Master route-plan requests, and Cleaner scan requests without dispatching Agents, creating queues, or mutating files. |
| `scripts/score_review_system.py` | Read-only PAISHU 150-point score review executor; it preserves the original 100-point runtime/governance base, adds a 50-point content/IP/brand/commerce/value extension, prints score tables, evidence levels, Findings, and Governance Master/Cleaner handoff requests, and may consume a read-only `paishu-score-review-evidence/v1` JSON file without writing files or executing mutations. |
| `tests/fixtures/score_review_system/` | Golden score-review evidence fixtures for A-level current evidence and X-level failure evidence. |
| `scripts/validate_content_office_p0_skills.py` | Permanent structural, route, syntax, eval-fixture, and 24-test gate for the six content/office P0 Skills. |
| `scripts/validate_content_office_p1_skills.py` | Permanent structural, route, syntax, eval-fixture, and 16-test gate for the four content/office P1 Skills. |
| `scripts/validate_content_office_p2_skills.py` | Permanent structural, route, syntax, eval-fixture, and 12-test gate for the three content/office P2 Skills. |
| `scripts/validate_sop_runbook_builder.py` | Permanent structure, route, strict-frontmatter, boundary, six-case eval, and seven-test gate for `sop-runbook-builder`. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json` | Canonical catalog `1.4.0` with 104 fixed STATUS/AUDIT/REMEDIATE tasks: direct STATUS G07/G14/G15 evidence, independent G13 privacy audit, Finding target binding, strict independent post-audit, build-before-Current-consumers ordering, and per-target iteration closeout. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py` | Durable foreground queue engine with catalog hashing, write-before-publish validation, pre-claim dependency/permission/handler checks, typed redacted failures, lease-safe interruption/finalization, cancellation/supersede recovery, approvals, and stage lineage; it is not a daemon or scheduler. |
| `scripts/validate_paishu_ceo_agent.py` | Permanent custom-Agent TOML, queue/catalog, delegation, privacy, G01-G15, session-API, Skill-factory, dynamic test/evaluation discovery, legacy-Skill-absence, and Portable/Live parity gate for `paishu-ceo-agent`; read its current output for totals. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/governance-master-contract.md` | Post-CEO/Cleaner-gate Governance Master contract: bounded multi-owner route-plan output, fixed upstream-miss evidence, A1-only, and zero mutation/direct dispatch. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py` | Deterministic policy and frozen evaluation engine for GOVERNANCE_MASTER_SCOPE_V1; it can only reuse the existing CEO Agent after both prior gates miss. |
| `portable-runtime/.codex/agents/paishu-cto-agent.toml` | Canonical identity for the CTO executive Domain Owner Custom Agent; it owns technology strategy, architecture, engineering delivery, and technical Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cfo-agent.toml` | Canonical identity for the CFO executive Domain Owner Custom Agent; it owns finance strategy, budget, cost, capital planning, and finance Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cio-agent.toml` | Canonical identity for the CIO executive Domain Owner Custom Agent; it owns information systems, data governance, enterprise IT, digital transformation, and IT Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-coo-agent.toml` | Canonical identity for the COO executive Domain Owner Custom Agent; it owns operating strategy, cadence, process execution, coordination, and operations Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cro-agent.toml` | Canonical identity for the CRO executive Domain Owner Custom Agent; in this system CRO means Chief Risk Officer and owns enterprise, market, financial-coordination, and operational-risk Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cmo-agent.toml` | Canonical identity for the CMO executive Domain Owner Custom Agent; it owns marketing strategy, market insight, campaign growth, acquisition, and marketing Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cdo-agent.toml` | Canonical identity for the CDO executive Domain Owner Custom Agent; in this system CDO means Chief Data Officer and owns data strategy, analytics, metrics, and data Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cco-agent.toml` | Canonical identity for the CCO executive Domain Owner Custom Agent; in this system CCO means Chief Compliance Officer and owns compliance, regulatory controls, policy governance, and compliance Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cbo-agent.toml` | Canonical identity for the CBO executive Domain Owner Custom Agent; it owns brand strategy, identity, voice, communications, and brand Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cno-agent.toml` | Canonical identity for the CNO executive Domain Owner Custom Agent; in this system CNO means Chief Negotiation Officer and owns negotiation, deal structure, partnerships, and negotiation Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cqo-agent.toml` | Canonical identity for the CQO executive Domain Owner Custom Agent; it owns quality strategy, quality management, standards assurance, service quality, and quality Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-cgo-agent.toml` | Canonical identity for the CGO executive Domain Owner Custom Agent; it owns growth strategy, funnel optimization, user/revenue growth, and growth Skill dispatch under CEO -> Owner -> Skill. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json` | Read-only advisory capability matrix for the 12 executive Owner Agents; maps core/support/provider Skills, handoff Owners, and forbidden capabilities without changing Skill files, routes, triggers, or runtime logic. |
| `scripts/validate_paishu_executive_agents.py` | Validator for all PAISHU executive Domain Owner Custom Agents; checks TOML, runtime contracts, no `SKILL.md`, no same-named Skill shim, authority registry boundaries, orphan C-level Agent dirs, advisory Skill capability map, and optional Live parity. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent.toml` | Canonical identity for the read-only-first, foreground `paishu-cleaner-agent`; it is a Custom Agent rather than a Skill or active route. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py` | Deterministic P0-P4 priority-only scan/report and exact-plan approval-verification boundary; the strict shipped engine performs zero cleanup mutation and blocks P0 when conditional inode deletion cannot be proved. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/high_risk_audit.py` | Independent high-risk governed-asset audit and Chinese selection parser for seven categories; its Run-ID/plan-hash/candidate-ID/fingerprint-bound copyback produces review intake only and always carries `mutation_authority=false`. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/contracts/high-risk-audit-contract.md` | Versioned `AUDIT_HIGH_RISK` / `REVIEW_HIGH_RISK_SELECTION` contract; high-risk candidates remain outside P0-P4 and complete cross-layer Runtime governance remains CEO-owned. |
| `scripts/validate_paishu_cleaner_agent.py` | Permanent Cleaner TOML/resource/routing/eval/safety/Portable-Live parity gate; fresh-session discovery remains a separate manual check. |
| `portable-runtime/.codex/agents/paishu-content-design-agent.toml` | Canonical candidate identity for the B+ `paishu-content-design-agent`; it is a Custom Agent, not a Skill, and coordinates content-production packages without taking vertical final authority. |
| `portable-runtime/.codex/agents/paishu-content-design-agent/` | B+ Content Design Agent resource root containing runtime instructions, control-plane contracts, schemas, routing evals, routing policy, and tests. |
| `scripts/validate_paishu_content_design_agent.py` | Validator for the Content Design Agent candidate; verifies TOML boundaries, required B+ receipts, JSON schemas, routing evals, tests, and Portable/Live carrier status. |
| `portable-runtime/.codex/agents/paishu-fde-agent.toml` | Canonical Portable identity for the explicit-only, CTO-owned `paishu-fde-agent`; it is a field-delivery Custom Agent, not a Skill, Executive Owner, route, or router. |
| `portable-runtime/.codex/agents/paishu-fde-agent/` | FDE resource root containing the lifecycle contract, four closed evidence schemas, deterministic intake policy, policy evals, and unit tests. |
| `scripts/validate_paishu_fde_agent.py` | Permanent FDE structure, TOML-boundary, schema, intake-eval, unit-test, no-same-name-Skill, and optional Portable/Live parity gate. |
| `输出/资产包工作区/Current/` | Permanent user-facing Current delivery surface. It may contain exactly one latest `PAISHU-Codex-Current.zip` version plus its matching installer, runtime prompt, and checksum sidecars; after a new package is successfully generated, the old files in this surface must be deleted immediately before publishing the new files. Validation reads current Skill, Custom Agent, Agent-Skill, and memory counts from the generated runtime manifest plus ZIP/checksum freshness. |
| `输出/资产包工作区/Mac/` | Permanent user-facing Mac colleague delivery surface. It may contain exactly one latest `Codex-HONE-Colleague-Mac.zip` version plus its matching installer, runtime prompt, and checksum sidecars; after a new package is successfully generated, the old files in this surface must be deleted immediately before publishing the new files. |
| `输出/资产包工作区/Win/` | Permanent user-facing Windows colleague delivery surface. It may contain exactly one latest `Codex-HONE-Colleague-Windows.zip` version plus its matching installer, runtime prompt, and checksum sidecars; after a new package is successfully generated, the old files in this surface must be deleted immediately before publishing the new files. |
| `输出/资产包工作区/personal/` | Owner migration package; includes the vector-service source required by its bundled service-bound Skill. |
| `同事包白标 staging` | Ephemeral temporary build area created by `scripts/build_whitelabel_colleague_packs.py`; it must be deleted after publishing final colleague deliverables to `输出/资产包工作区/Mac/` and `输出/资产包工作区/Win/`, and must not remain as a persistent folder under `输出/资产包工作区/`. |
| `输出/资产包工作区/daily/` | Governed delta profile whose project scope includes `services/`. |
