# PAISHU Codex Project Roadmap

## Read When

Before planning the next runtime-governance, knowledge-service, project-memory, or package-hardening change.

## Owner

Project assistant + Rule Governor.

## Update Trigger

A current priority, accepted risk, package dependency boundary, project-memory contract, or validation gate changes.

## Validation

Compare this roadmap with `.ai_project.md`, `docs/CURRENT_OPERATING_STATE.md`, and the focused validators named below.

## Current Focus — 2026-07-18

| Workstream | Current source state | Next gate |
|---|---|---|
| Project memory | Canonical `docs/memory/` entrypoints, six-column Docs Index, evidence invalidations, and KG2 graph are the intended current structure. | `node portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs --cwd .` |
| Evidence | Current-only retired-source records must not remain as broken provenance; active records retain hash-checked source paths and canonical invalidations. | `python3 scripts/audit_project_memory_evidence.py` |
| Knowledge governance | Metadata access/provenance, source-to-publish hashes, and the knowledge skill closed-loop contract are required before claiming deterministic vector parity or release readiness. | `python3 scripts/audit_knowledge_governance.py`, `python3 scripts/validate_knowledge_skill_closed_loop.py`, and the full release gate. |
| Content and office P0 suite | Six bounded, intent-routed owners cover brand voice, evidence audit, search-content optimization, editorial publishing, scan reconstruction, and document/mail merge. | `python3 -B scripts/validate_content_office_p0_skills.py` plus the full Current release gate. |
| Content and office P1 suite | Four bounded, intent-routed owners cover research whitepapers, proof-governed case studies, podcast production packets, and multilingual transcreation governance. | `python3 -B scripts/validate_content_office_p1_skills.py` plus the full Current release gate. |
| Content and office P2 suite | Three bounded owners cover book-scale manuscript editing, proposal-only records lifecycle, and provider-neutral electronic-signature preparation and reconciliation. | `python3 -B scripts/validate_content_office_p2_skills.py` plus the full Current release gate. |
| SOP runbook compilation | One bounded owner converts oral walkthroughs, mixed source material, and observed real operations into evidence-backed SOP/runbook packets with exception, rollback, approval, and drill gates. Platform-memory parity is finalized at 104/104 with zero drift after synchronized closeout. | `python3 -B scripts/validate_sop_runbook_builder.py` plus the full Current release gate. |
| Personal CEO custom Agent | The superseded CEO Skill is replaced by the personal `paishu-ceo-agent`, canonical at `portable-runtime/.codex/agents/` and mirrored to `$HOME/.codex/agents/`. `CEO_SCOPE_V1` is its bounded automatic semantic gate; current test/eval totals are dynamically reported by its validator rather than frozen here. | Rerun `python3 -B scripts/validate_paishu_ceo_agent.py`, affected parity, fresh-task discovery, and final-release/evidence-freshness gates for any governed change. |
| Personal Cleaner custom Agent | `paishu-cleaner-agent` has an A2 isolated candidate for the second, narrower Custom Agent. Only after a CEO miss, `CLEANER_SCOPE_V1` passively routes a clear foreground cleanup scan for an exact target; SCAN precedes every ordinary P0-P4 continuation and the strict engine remains zero-mutation. The independent `AUDIT_HIGH_RISK` / `REVIEW_HIGH_RISK_SELECTION` surface covers seven governed categories, emits Chinese explanations with unchanged exact identifiers, and accepts only a Run-ID/plan-hash/candidate-ID/fingerprint-bound deletion-review request with `mutation_authority=false`; high-risk candidates remain outside P0-P4. Canonical Portable is the sole source authority, Live is its authorized execution mirror, and Current is a rebuilt delivery derivative; candidate staging proves none of those authorized transitions. | Re-run the Cleaner validator, project-memory evidence audit, and KG audit for source changes. A future Portable promotion, Live sync, Current rebuild, fresh-task discovery, or any deletion capability requires its own exact-target authorization and release gates; complete cross-layer Runtime governance remains CEO-owned. |
| Governance Master post-gate route | GOVERNANCE_MASTER_SCOPE_V1 is staged in Portable as the final, read-only Host gate after conclusive non-delegating CEO and Cleaner narrow-owner misses. It reuses paishu-ceo-agent to emit one multi-owner route plan with mutation_authority=false and direct_dispatch=false; it cannot execute work or replace CEO/Cleaner ownership. | Re-run Governance Master policy evals, the Portable-only CEO validator, runtime-version audit, project-memory evidence audit, then separately authorize Live parity, Current rebuild, and fresh-task discovery. |
| Vector service deployment | Direct and migration-kit installers are dry-run by default; apply and bootstrap ingestion are separately authorized operations. | Run installer dry-runs only unless A2 authorization is explicit. |
| Secret transport | PostgreSQL role password and New API token execution must avoid secret-bearing argv. | Focused static tests plus existing unit tests. |
| Package dependency scope | Owner Current, personal, and daily profiles include `services`; colleague omits service source and removes the source-bound vector Skill. Current counts are derived from the generated manifest, including all top-level personal Custom Agent TOMLs; historical fixed counts are not release evidence. | Rerun both Custom-Agent validators and `bash scripts/final_release_check.sh --package PAISHU-Codex-Current` after any governed source or package change. |

## Deferred Or Separately Authorized Work

- The corrected Current is publishable under its passing full release, freshness, checksum, and restore gates; personal/daily/colleague rebuilds remain separately request-scoped.
- Apply an installer, ingest knowledge, authenticate an external service, or modify live/global memory only with the corresponding approval.
- Re-run the complete G01-G15 audit after all approved remediation streams finish; focused project-memory success is not a substitute for that audit.

## Risks To Keep Visible

- A source hash proves file parity at capture time; it does not prove truth, redistribution rights, or external factual accuracy.
- Vector health totals can change independently of source docs. Update the timestamped runtime snapshot rather than overwriting historical counts without a capture time.
- The colleague profile must not advertise a Skill whose required project service source is intentionally excluded.
