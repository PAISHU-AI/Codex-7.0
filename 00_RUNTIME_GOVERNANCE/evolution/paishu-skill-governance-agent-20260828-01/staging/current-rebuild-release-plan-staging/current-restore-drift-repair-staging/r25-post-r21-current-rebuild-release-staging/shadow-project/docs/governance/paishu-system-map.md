# PAISHU System Map

## Read When

Before explaining, auditing, renaming, merging, deleting, or promoting PAISHU
runtime systems, domain systems, support engines, production hooks, or
cross-system governance documents.

## Owner

Project assistant + Rule Governor.

## Update Trigger

A top-level PAISHU system, support-only domain system, hook, Skill suite,
content-production boundary, image-generation boundary, runtime control plane,
or package authority boundary changes.

## Validation

Run `python3 -B scripts/audit_project_memory_evidence.py`, parse
`docs/memory/retrieval-index.json`, and search for retired top-level labels.

## Purpose

This map is the current reader-facing system table for the PAISHU workspace. It
separates top-level systems from subordinate components, production hooks,
support-only engines, and retired or non-top-level labels.

It does not create a route, install a Skill, grant A1/A2 authorization, synchronize
Live, rebuild Current, delete assets, or override the canonical Portable
runtime.

## Top-Level Systems

| System | Current role | Authority boundary | Primary references |
|---|---|---|---|
| Canonical Portable Runtime Authority | Source truth for Skills, Custom Agents, memories, and runtime rules. | Portable is canonical; Live is execution mirror; Current is delivery derivative. | `.ai_project.md`, `AGENTS.md`, `docs/CURRENT_OPERATING_STATE.md` |
| PAISHU CEO Control Plane | Highest bounded execution integrator for G01-G15, runtime governance, repeated-work Skill evolution, and CEO-Agent evolution; its Project Control Mode overlay specializes the Host discipline for matched CEO work, while the Host discipline also covers qualifying post-gate `Host -> Owner -> Skill` coordination. | Custom Agent, not Skill, route, or approval authority; the discipline preserves direct single-owner work and cannot create a new queue type or unrelated/parallel ledger, fabricate independent review, or treat a task result as acceptance. | `docs/governance/paishu-ceo-agent.md`, `docs/governance/runtime-routing-controls.md`, `00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/FROZEN-PLAN-HOST-REBASE.md` |
| PAISHU Executive Domain Owner Agents | CTO/CFO/CIO/COO/CRO/CMO/CDO/CCO/CBO/CNO/CQO/CGO Custom Agents for executive-domain ownership under CEO -> Owner -> Skill. | Real Custom Agents, not Skills or routes; they may dispatch subordinate Skills only inside their domain and hold no source/approval/platform/Live/Current authority. The advisory capability matrix maps core/support/provider Skills, handoff Owners, and forbidden capabilities without changing Skill files or runtime logic. | `docs/governance/paishu-executive-agents.md`, `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-contract.md`, `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json` |
| PAISHU Cleaner Governance | Foreground cleanup and high-risk governed-asset review. | Priority labels are cleanup triage only; mutation requires separate plan and permission. | `docs/governance/paishu-cleaner-agent.md` |
| Governance Master Routing | Read-only multi-owner coordination after CEO and Cleaner both miss. | Existing CEO mode; mutation_authority=false and direct_dispatch=false. | `docs/governance/governance-master-routing.md` |
| PAISHU Content System / Content OS | Support-only content ecosystem that organizes content owners, writing components, office suites, ecommerce chain, asset rules, and content-to-image handoffs. | One selected final-delivery owner remains mandatory. The system does not call GPT-Image-2 directly. | `docs/governance/paishu-content-system.md` |
| GPT-Image-2 Still-Image Skill System | Sole still-image generation/editing execution path through registered vertical owners and `gpt-image-2-visual-engine`. | No external still-image model or code-rendered fallback may satisfy still-image tasks. | `docs/governance/gpt-image-2-skill-system.md` |
| PAISHU Content File Design System | The only formal HTML / PDF / PPT / Word file-output standard; `final-output-rule.md` is the single output-rule entry. | Owns user-need-based carrier selection, A1-A24 themes, formal PDF route, document visual preflight, typography, print, and cleanup rules. | `docs/operations/content-file-design-system.md`, `portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md` |
| PAISHU Global Review Diagnosis System | Whole-system diagnosis trigger for G01-G15/global readiness. | Upstream diagnosis layer; standalone score review cannot trigger G01-G15 by itself. | `docs/governance/paishu-global-review-diagnosis-system.md` |
| PAISHU Score Review System | Read-only 150-point scoring and evidence-review layer. | Uses current evidence only; does not mutate runtime or create approvals. | `docs/governance/paishu-score-review-system.md` |
| PAISHU Runtime Health Dashboard | Current-state runtime health and release-readiness dashboard. | Status surface; release validators remain separate gates. | `docs/governance/paishu-runtime-health-dashboard.md` |
| Knowledge And Vector Governance | Local knowledge roots, project graph, and vector projection governance. | Knowledge roots are storage/retrieval areas; vector projection is derived state. | `docs/knowledge/local-knowledge-base-workflow.md`, `docs/knowledge/project-graph.json`, `docs/governance/derived-state-safe-fast-path.md` |
| Skill Domain System Framework | Explicit-only/support-only classification of Skill groups into domain systems. | Domain systems cannot capture final ownership, create routes, or bypass CEO/Cleaner/Governance Master. | `docs/governance/skill-domain-system-boundary-plan.md` |

## Subordinate Components

| Component | Parent system | Status |
|---|---|---|
| Writing stack / human-voice support | PAISHU Content System | Absorbed component. `compact-article-writer`, `master-voice-writer`, and `human-voice-polisher` keep one-final-owner boundaries. |
| Former PPT / PDF / HTML implementation hook | PAISHU Content System + PAISHU Content File Design System | Absorbed into `final-output-rule.md`, the document visual contract, and the native PPTX/DOCX/PDF carrier rules. The old hook file is no longer a readable rule entry. |
| Content and Office P0/P1/P2 suites | PAISHU Content System | Bounded intent owners under the sole `PAISHU Source Route`. |
| Ecommerce six-blades chain | PAISHU Content System | Six independent Skills composed in order; no seventh orchestrator Skill. |
| Commercial content image chain | PAISHU Content System + GPT-Image-2 Still-Image Skill System | Strategy and copy happen before image vertical selection. |
| A1-A24 document theme adapter | PAISHU Content File Design System | Theme module, not a second document-output standard. |
| Native presentation production chain | PAISHU Content File Design System | Subordinate deck-production chain after the final output rule selects a PPTX or presentation carrier; kept in `skill-router-style.md` and carrier-specific validators, not in a separate user-skill rule file. |
| Content production knowledge gate | PAISHU Content System + Knowledge Governance | Foreground source-grounding gate for final or near-final content. |

## Production Hooks

| Hook | Trigger | Boundary |
|---|---|---|
| Startup user-skill read | Each PAISHU runtime turn. | Reads minimal user-skills; does not auto-run unrelated professional Skills. |
| Content production knowledge gate | Final or near-final Office / Creative content. | Requires related local knowledge or asks for source material. |
| Post-delivery closeout | Completed project delivery. | Stages mutation_authority=false memory proposal and read-only residue report only. |
| Obsidian auto-write | User asks to save/write/archive/polish conversation-derived knowledge, and final content-generation tasks unless opted out. | Filesystem Markdown note only; not runtime memory authority. |

## Support-Only Engines And Candidates

| Engine or domain system | Status | Boundary |
|---|---|---|
| `paishu-content-system-engine` | Promoted explicit-only support Skill. | Creates content-system packets; does not become final owner. |
| `paishu-content-production-engine` | Historical Content OS support engine. | Superseded by Content System for current ecosystem mapping. |
| `gpt-image-2-visual-engine` | Sole direct built-in GPT-Image-2 executor. | Receives final `generation_instruction` and allowed references/options only. |
| `paishu-engineering-delivery-system` | Explicit-only/support-only domain system. | No final-owner capture, provider action, deployment, or Git push authority. |
| `paishu-knowledge-research-system` | Explicit-only/support-only domain system. | No knowledge ingest, vector publish, source deletion, Live sync, or Current rebuild authority. |
| `paishu-commerce-growth-system` | Explicit-only/support-only domain system. | No provider/store action, financial advice, ad spend, deletion, or default final ownership. |
| `paishu-risk-compliance-system` | Explicit-only/support-only domain system. | No licensed advice, secrets access, permission mutation, or enforcement action. |
| `paishu-governance-control-map` | Explicit-only/support-only governance map. | Read-only mapping support; cannot mutate Portable, Live, Current, prompts, Skills, Agents, or memories. |

## Retired Or Non-Top-Level Labels

| Label | Current disposition |
|---|---|
| `8. Writing stack / human-voice system` | Retired as a top-level label. It is now a PAISHU Content System component. |
| `9. PPT / PDF / HTML creation hook system` | Retired and absorbed. Its qualified duties now live in `final-output-rule.md`, `document-visual-design-contract.md`, and native carrier validators; the old hook file must not be read as a rule. |
| `PAISHU Content OS` as a separate current top-level system | Historical concept and source asset; current ecosystem authority is PAISHU Content System. |
| `PPT / PDF / HTML Implementation Hook` as a current rule entry | Invalid. The hook was absorbed into the final output rule and deleted from the active readable path. |
| Domain systems as active routes | Invalid. They are explicit-only/support-only systems under the sole `PAISHU Source Route`. |

## Audit Snapshot

The 2026-08-03 executive-agent updates register CTO, CFO, CIO, COO, CRO, CMO,
CDO, CCO, CBO, CNO, CQO, and CGO as real Custom Agents under the CEO hierarchy.
They are not Skills or routes, and their Skill access is limited to subordinate
`Owner Agent -> Skill` dispatch inside their domains.

The 2026-08-03 executive Skill capability matrix is a read-only advisory
contract for those 12 Owner Agents. It maps core/support/provider Skills,
handoff Owners, and forbidden capabilities so the existing 300+ Skill catalog is
usable by executive domains without changing Skill files, frontmatter, triggers,
routes, runtime logic, Agent TOML, Live mirrors, or Current packages.

The 2026-07-28 final cleanup keeps `final-output-rule.md` as the single output
rule. The old PPT / PDF / HTML hook, PPT trio user-skill, PDF / Word layout
annex, cross-format methodology, and cross-format ADR were absorbed and removed
from active readable paths. Any remaining references are historical evidence or
invalidation records only, not current execution rules.

<!-- PAISHU_META updated_at=2026-08-11T23:14+08:00 last_verified_at=2026-08-11T23:14+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
