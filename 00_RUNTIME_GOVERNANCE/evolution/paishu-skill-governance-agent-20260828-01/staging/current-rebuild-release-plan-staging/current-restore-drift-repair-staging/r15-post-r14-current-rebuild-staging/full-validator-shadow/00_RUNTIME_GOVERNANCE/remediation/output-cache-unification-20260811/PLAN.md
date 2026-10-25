# PAISHU Output And Cache Unification Plan

Read When: Before auditing or changing generated-output and cache roots in this workspace.
Owner: Project assistant + Runtime governance.
Update Trigger: Output root, cache root, Current package delivery surface, daily-output path, or generated-content cleanup policy changes.
Validation: `python3 -B scripts/validate_asset_package_delivery_surfaces.py`, `python3 -B scripts/audit_project_memory_evidence.py`, `python3 -B scripts/build_current_package.py`, and `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`.

## User-Approved Target Contract

- Ordinary generated outputs live under exactly one root: `输出/`.
- Caches, temporary render work, QA previews, and intermediate artifacts live under exactly one root: `缓存/`.
- Wrong generated files or generated content should be removed when the user asks for correction.
- Task-scoped temporary render, QA, and intermediate artifacts should be removed after the task is complete unless they are explicitly promoted as retained deliverables or evidence.

## Exact Migration Map

| Existing root | Target | Rationale |
| --- | --- | --- |
| `Asset package ZIP/` | `输出/资产包/` | Current/Mac/Win are user-facing delivery surfaces. |
| `output/` | `输出/历史成品/output/` | Preserve existing evidence paths by stable prefix migration. |
| `outputs/` | `输出/历史成品/outputs/` | Preserve older generated deliverables before line-level cleanup. |
| `generated-deliverables/` | `输出/内容文档/generated-deliverables/` | Generated document deliverables. |
| `deliverables/` | `输出/内容文档/deliverables/` | User-facing delivered documents. |
| `automation-output*` | `输出/每日任务/电商运营公众号文章/` | Daily task output line. |
| `pptx-beautify-work/` | `缓存/临时渲染/pptx-beautify-work/` | Historical PPT render/build workspace, not canonical delivery. |
| `pptx-restructure-work/` | `缓存/临时渲染/pptx-restructure-work/` | Historical PPT render/build workspace, not canonical delivery. |
| `tmp/` | `缓存/临时渲染/tmp/` | Task-scoped temporary files. |
| `.mypy_cache/` | delete | Rebuildable cache; no retained value. |
| `.DS_Store` | delete | OS residue. |
| `.tmp-daily-routing.json` | delete | Root-level temporary routing residue. |
| `.tmp-feishu-auth-qr.png` | delete | Temporary auth QR artifact; not retained. |
| root one-off automation scripts | `缓存/临时渲染/旧根目录脚本/` | Historical one-off build scripts kept outside root for review. |

## Protected Or Deferred

- Do not move or read `pkcs11.txt` in this pass; it is mode `0600` and treated as a sensitive candidate for a separate user-managed decision.
- Do not move source/governance roots: `portable-runtime/`, `00_RUNTIME_GOVERNANCE/`, `docs/`, `scripts/`, `knowledge-retrieval/`, `memory_staging/`, `services/`, `tests/`, `skill_system/`, `PAISHU Knowledge Base/`.
- Empty or non-output roots such as `plugins/`, `previews/`, `tools/`, and `downloaded-skills/` are not deleted in this pass unless validation proves they are governed residue and the user separately authorizes their final disposition.

## Reference Update Policy

- Update package delivery scripts from `Asset package ZIP/` to `输出/资产包/`.
- Update internal package build defaults from `output/asset-packs/` to `输出/资产包工作区/`.
- Update current evidence JSON/JSONL path references for migrated roots so hash validation still proves the same files after the move.
- Update project memory and operating-state docs with the new root contract and migration note.

<!-- PAISHU_META updated_at=2026-08-11T00:00+08:00 last_verified_at=2026-08-11T00:00+08:00 authority_scope=project source_hash=local-fs-audit freshness_status=current supersedes=none -->
