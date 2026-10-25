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
| `knowledge-retrieval/` | Current local knowledge retrieval root. |
| `docs/memory/` | Canonical project-memory retrieval, evidence, and invalidation layer. |
| `docs/knowledge/` | Knowledge workflow docs plus the KG2 relationship index; it does not replace source docs. |
| `plugins/` | Reviewed local Codex plugin source area; currently empty and separate from the portable skill authority. |
| `services/paishu-vector-knowledge-service/` | Canonical source for the local PostgreSQL + pgvector global knowledge service. |
| `skill_system/codex-v5/` | Retained prompt-lineage directory containing the current V6.0 runtime/full prompt pair declared by `runtime-version.json`; the directory name is not a version assertion. |
| `scripts/` | Current validation, packaging, cleanup, and closeout tools. |
| `scripts/validate_content_office_p0_skills.py` | Permanent structural, route, syntax, eval-fixture, and 24-test gate for the six content/office P0 Skills. |
| `scripts/validate_content_office_p1_skills.py` | Permanent structural, route, syntax, eval-fixture, and 16-test gate for the four content/office P1 Skills. |
| `scripts/validate_content_office_p2_skills.py` | Permanent structural, route, syntax, eval-fixture, and 12-test gate for the three content/office P2 Skills. |
| `scripts/validate_sop_runbook_builder.py` | Permanent structure, route, strict-frontmatter, boundary, six-case eval, and seven-test gate for `sop-runbook-builder`. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json` | Canonical catalog `1.4.0` with 104 fixed STATUS/AUDIT/REMEDIATE tasks: direct STATUS G07/G14/G15 evidence, independent G13 privacy audit, Finding target binding, strict independent post-audit, build-before-Current-consumers ordering, and per-target iteration closeout. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py` | Durable foreground queue engine with catalog hashing, write-before-publish validation, pre-claim dependency/permission/handler checks, typed redacted failures, lease-safe interruption/finalization, cancellation/supersede recovery, approvals, and stage lineage; it is not a daemon or scheduler. |
| `scripts/validate_paishu_ceo_agent.py` | Permanent custom-Agent TOML, queue/catalog, delegation, privacy, G01-G15, session-API, Skill-factory, dynamic test/evaluation discovery, legacy-Skill-absence, and Portable/Live parity gate for `paishu-ceo-agent`; read its current output for totals. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/governance-master-contract.md` | Post-CEO/Cleaner-gate Governance Master contract: bounded multi-owner route-plan output, fixed upstream-miss evidence, A1-only, and zero mutation/direct dispatch. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py` | Deterministic policy and frozen evaluation engine for GOVERNANCE_MASTER_SCOPE_V1; it can only reuse the existing CEO Agent after both prior gates miss. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent.toml` | Canonical identity for the read-only-first, foreground `paishu-cleaner-agent`; it is a Custom Agent rather than a Skill or active route. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py` | Deterministic P0-P4 priority-only scan/report and exact-plan approval-verification boundary; the strict shipped engine performs zero cleanup mutation and blocks P0 when conditional inode deletion cannot be proved. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/high_risk_audit.py` | Independent high-risk governed-asset audit and Chinese selection parser for seven categories; its Run-ID/plan-hash/candidate-ID/fingerprint-bound copyback produces review intake only and always carries `mutation_authority=false`. |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/contracts/high-risk-audit-contract.md` | Versioned `AUDIT_HIGH_RISK` / `REVIEW_HIGH_RISK_SELECTION` contract; high-risk candidates remain outside P0-P4 and complete cross-layer Runtime governance remains CEO-owned. |
| `scripts/validate_paishu_cleaner_agent.py` | Permanent Cleaner TOML/resource/routing/eval/safety/Portable-Live parity gate; fresh-session discovery remains a separate manual check. |
| `PAISHU-Codex-Current/` | Current owner-release target. Read current Skill, Custom Agent, Agent-Skill, and memory counts from the generated runtime manifest; V6.0 acceptance requires both Custom-Agent validators, a post-audit-first rebuild, checksum, full restored-runtime verification, evidence/package freshness, fresh-task discovery, and the version-contract-driven full release gate. |
| `output/asset-packs/personal/` | Owner migration package; includes the vector-service source required by its bundled service-bound Skill. |
| `output/asset-packs/colleague/` | Sanitized package without project service source; the builder removes `paishu-vector-knowledge-service` rather than shipping a broken source-bound Skill. |
| `output/asset-packs/daily/` | Governed delta profile whose project scope includes `services/`. |
