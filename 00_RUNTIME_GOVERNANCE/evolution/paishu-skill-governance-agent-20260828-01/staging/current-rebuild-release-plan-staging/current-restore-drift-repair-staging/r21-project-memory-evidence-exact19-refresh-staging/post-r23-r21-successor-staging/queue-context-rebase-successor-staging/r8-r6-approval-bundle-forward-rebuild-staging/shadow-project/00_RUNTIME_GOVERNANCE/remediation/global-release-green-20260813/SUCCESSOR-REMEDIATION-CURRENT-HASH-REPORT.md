# Global Release Green Successor Remediation Current Hash Report - 2026-08-13

Read When: Before reviewing or executing `SUCCESSOR-REMEDIATION-FROZEN-PLAN.md`.
Owner: PAISHU CEO control plane + Host fallback orchestration.
Update Trigger: Any bound source, target, blocker, pre-hash, or validation command output changes.
Validation: Recompute SHA-256 values and rerun the listed short audits before any lane execution.

## Bound plan and receipt

- Status receipt path: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/STATUS-AUDIT-RECEIPT.md`
- Status receipt SHA-256: `5ef5e971cf8bd7290fcd3dd2fe6fcafd060b98c9d78c83aaf0905d5a3b3de7b6`
- Frozen plan path: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/SUCCESSOR-REMEDIATION-FROZEN-PLAN.md`
- Frozen plan SHA-256: `0769a28c7c649cfe578784b3475c1ce44383fb468c7e4b9f37d60f702fe6845d`

## Directory inventory before successor report

Observed files in `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/` before this report was created:

- `STATUS-AUDIT-RECEIPT.md`

The Host fallback then created:

- `SUCCESSOR-REMEDIATION-FROZEN-PLAN.md`
- `SUCCESSOR-REMEDIATION-CURRENT-HASH-REPORT.md`

No other remediation output was observed at the time of this report.

## Skill drift pre-hashes

These hashes bind the current Portable/Live drift inputs for Lane 1.

| Scope | Path | SHA-256 |
|---|---|---|
| Portable authority | `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` |
| Portable authority | `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` |
| Live mirror | `$HOME/.codex/skills/yonghu-preferences/user-skills/role-host-style.md` | `1b6073ae802b7cab4e85f0326452393d6f84eec13fe3354a8b7df80e30829f82` |
| Live mirror | `$HOME/.codex/skills/yonghu-preferences/user-skills/routing-core.md` | `b527f632c5cc11566c6bd0c0999f72966231ee43e74ada2db9505c49374a6b0a` |

## Bound blocker snapshot

This report binds the blocker set from the status receipt, plus the independently reviewed High omission that was added to that receipt.

- Portable/Live runtime audit: failing.
  - Skill drift: 2.
  - Memory drift: 49.
  - Custom Agent drift: 0.
  - Agent Skill drift: 0.
- Project memory evidence audit: failing.
  - Evidence records: 1457.
  - Invalidation records: 1140.
  - Error count: 25.
  - Failure class: source-hash mismatches.
- Knowledge governance audit: failing.
  - Code: `KG-VECTOR-EVIDENCE-UNAVAILABLE`.
  - Severity: high.
  - Root ID: `paishu-project-knowledge`.
  - Projection ID: `paishu-global-v4-siliconflow-qwen3-text06b`.
  - Evidence digest: `sha256:6e8b37f3b839b04d6179c21a6597cd98d02053ec70a3c5951811a67b9d8bf0f7`.
- Current/package freshness: failing.
  - Portable-to-package ZIP: stale, missing 2, changed 29.
  - Source-to-package ZIP: stale, missing 81, changed 69.
  - Checksum sidecar: ok.
- Restore readiness: not proven.
  - Portable authority guard slice passed.
  - Full restore chain failed or remains unaccepted.
- Final release gate: failing.
- Residue/cache: cleanup candidates exist; no deletion authorized or performed by this report.

## Short command evidence used for this report

- `shasum -a 256 STATUS-AUDIT-RECEIPT.md`: matched the bound receipt hash.
- `shasum -a 256` for the four Lane 1 skill files: produced the hashes listed above.
- `find 00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813 -maxdepth 1 -type f -print | sort`: only the status receipt existed before the plan/report pair.
- `python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py --signals -`: returned `delegate=true`, `agent=paishu-ceo-agent`, `mode=REMEDIATE`, `scope=GLOBAL_CONTROL_PLANE`, `match_reason=cross_layer_runtime_governance_requires_ceo`.

## Non-action statement

This report did not:

- write Live runtime files;
- modify Portable runtime assets beyond the two local remediation documents;
- modify Current/Mac/Win package surfaces;
- delete or clean any residue;
- call providers or network services;
- claim or mutate any Queue;
- rebuild packages;
- run full release validation;
- declare release green.

## Review requirement

Independent read-only plan review must verify:

1. this report's plan and receipt hashes;
2. the eight-lane structure in the frozen plan;
3. the A1/A2 and platform-permission boundaries;
4. that broad user authorization is not treated as a bypass of exact target and pre-hash gates;
5. that no A2 action occurred during this plan/report creation.

<!-- PAISHU_META updated_at=2026-08-13T03:59+08:00 last_verified_at=2026-08-13T03:59+08:00 authority_scope=project source_hash=sha256:0769a28c7c649cfe578784b3475c1ce44383fb468c7e4b9f37d60f702fe6845d freshness_status=current supersedes=none -->
