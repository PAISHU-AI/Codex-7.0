# 20260811 Stale Cleanup Evidence Settlement

Read When: Reviewing the 2026-08-11 approved cleanup of review-required original, temporary, downloaded, and lock-file candidates.
Owner: Project assistant + Rule Governor.
Update Trigger: A cleanup candidate from `00_RUNTIME_GOVERNANCE/cleanup-entrypoints/20260811-stale-assets-review/review-required-delete-paths.txt` is deleted, restored, or reclassified.
Validation: `python3 -B scripts/audit_project_memory_evidence.py`; `python3 -B scripts/validate_source_capability_registry.py`; `python3 -B scripts/audit_portable_runtime.py`; `python3 -B scripts/validate_asset_package_delivery_surfaces.py`.

## Authorization

User-approved execution text, 2026-08-11:

> 先做证据结算，再删除复核清单中的原始/临时/下载/锁文件候选，最后验证，不重建 Current，除非验证提示必须重建。

This settlement is evidence preservation only. It is not a backup, rollback package, second authority, Live sync, or Current rebuild instruction.

## Settled Evidence

The old downloaded PAISHU merge review report directory was scheduled for deletion through `downloaded-skills/guizang-paishu-rebrand`. The report files below were copied byte-preserving into the stable project evidence area before deletion:

| New evidence path | SHA-256 |
|---|---|
| `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/post-apply-audit-2026-08-02.json` | `a7b2c1c3e1c61110b60b20e98a3483b386a483c9c6dcc64044e5703ffa07e7e3` |
| `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/post-apply-validation-summary-2026-08-02.json` | `30b73f3e0afea1337286d09b686b6fe2f174098a32f458b72303d21efede9485` |
| `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-apply-plan-2026-08-02.md` | `17337500f744958cee95d2511bba1462f22cbf8e595c10575e20976e2c662bae` |
| `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-compare-2026-08-02.json` | `c92d4b0286750fddb929d8aa0dd9013014a27082afa0202a04f5317cf40bd514` |
| `docs/memory/evidence/audits/20260811-stale-cleanup-settlement/guizang-paishu-rebrand-reports/skill-merge-review-2026-08-02.md` | `5b3db9b13ad1d9694ef3b2f491fa18162ae4002175f69ea1d2f1bd1c52dc4a12` |

`docs/memory/evidence/index.jsonl` and `docs/memory/invalidations.jsonl` were updated so the active historical evidence path now points to the retained `post-apply-validation-summary-2026-08-02.json` copy above. The source hash remains unchanged: `sha256:30b73f3e0afea1337286d09b686b6fe2f174098a32f458b72303d21efede9485`.

The 88-source external intake retains its compact evidence and machine-readable manifests in place:

| Retained path | SHA-256 |
|---|---|
| `00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/SOURCE-MANIFEST.tsv` | `35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88` |
| `00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/CAPABILITY-MATRIX.md` | `09d1cd5bb8ec0003b014570165822248d3f323c93c6facdab0a9ab1c99e6dfa1` |
| `00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/PAISHU-RELABEL-RECEIPT.json` | `961b8b5a2c49b298c4da4311f17da47546b8d244c44bf455797994ade967f1a2` |
| `00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/SOURCE-ORIGINAL-DELETION-RECEIPT.md` | `00b59faa3e411e6d4adeb76b2e903056cd83de934eec569a708a2d5e0955e348` |

## Approved Deletion Classes

The deletion applies only to the already reviewed candidate list:

- `memory_staging/post-delivery`
- nine stale `00_RUNTIME_GOVERNANCE/queues/*.lock` files
- six `downloaded-skills/*` source/demo/intake directories
- `00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/raw`
- `00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/expanded`
- `00_RUNTIME_GOVERNANCE/remediation/external-skill-intake-20260809/source-zips`

## Protected Boundaries

The guarded deletion entrypoint excludes these authority-bearing paths:

- `portable-runtime/`
- `输出/资产包/`
- `docs/memory/`
- `00_RUNTIME_GOVERNANCE/audits/`
- full `00_RUNTIME_GOVERNANCE/queues/` directories
- `.codex/`, `.agents/`, `AGENTS.md`, `.ai_project.md`

## Current Package Policy

Current is not rebuilt during evidence settlement or deletion. If freshness validation reports that `PAISHU-Codex-Current.zip` must be rebuilt to represent the new source state, rebuild is treated as the conditional continuation authorized by the user text above; otherwise the package is left untouched.

<!-- PAISHU_META created_at=2026-08-11T03:00+08:00 updated_at=2026-08-11T03:00+08:00 last_verified_at=2026-08-11T03:00+08:00 authority_scope=project source_hash=sha256:multiple freshness_status=current supersedes=none -->
