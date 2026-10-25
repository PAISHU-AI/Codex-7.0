thread_id: 019fef66-ab15-7432-b159-615781fffd64
updated_at: 2026-08-20T19:19:20+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/08/11/rollout-2026-08-11T13-58-30-019fef66-ab15-7432-b159-615781fffd64.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# Rebuilt the updated Mac/Windows colleague packages from the current runtime standard

Rollout context: In `/Users/hinchamtsang/GPT Codex PAISHU HONE `, the user asked to regenerate colleague packages after the system update, explicitly requiring the agent to look back at the historical packaging scope and standards. The request was limited to the Mac/Windows colleague packages; the Current full package was not to be rebuilt.

## Task 1: Re-audit and rebuild Mac/Windows colleague packages

Outcome: success

Preference signals:

- The user said “系统已经更新了，请重新生成同事包，你要往回看打包的范围和标准” -> future package rebuilds should re-check current project rules, package scope, exclusion rules, and historical packaging standards before building, rather than blindly rerunning a stale builder.
- The user previously required that after a new package is generated, the old package must be deleted immediately and never retained. This rollout confirmed the active invariant: each permanent `Current/`, `Mac/`, and `Win/` surface contains exactly one latest ZIP plus matching installer, runtime-prompt, and checksum sidecars; old ZIPs, sidecars, backups, archives, dated copies, and comparison files are forbidden.
- The user distinguishes colleague packages from the full Current package: colleague packages must be white-label/depersonalized and must not carry the owner’s memories, private knowledge, project evidence, databases, credentials, or personal Custom Agents; the Current package was intentionally left unchanged.

Key steps:

- Read current user-skill routing, automation, packaging, project-memory, runtime governance, Current operating state, runtime audit, application-delivery contract, Portable manifest, and packaging/audit scripts.
- Detected and corrected an outdated statement in `portable-runtime/MANIFEST.md` that said colleague packages removed the vector service Skill. The current standard is: exclude the root-level project `services/` source tree, but include the white-label `paihang-vector-knowledge-service` Skill and sanitized `tools/vector-knowledge-service-kit/`.
- Re-ran build preflight after the correction: Python compilation passed; 82 focused package/install/application-delivery/runtime-version tests passed; `validate_app_delivery_contracts.py` passed; `audit_runtime_version_contract.py` passed with runtime `6.0.4` / compatibility `6.0`.
- Rebuilt via `python3 scripts/build_whitelabel_colleague_packs.py --date 20260821 --replace`. The builder used ephemeral temporary staging and replaced the permanent Mac/Win surfaces, leaving no persistent `colleague/` or `colleague-whitelabel/` staging directories.
- Final package scope includes: Prompt Revision 6.0.4 runtime prompts; application-delivery contract language (`project-execution-profile-v1`, `app-delivery-evidence-v1`, `protected-assets-manifest-v1`); target-owned full capability framework templates; `create_personal_codex_capabilities.py`; empty knowledge-root scaffolding; visual/layout and content-file output rule templates; white-label vector Skill; sanitized vector-service kit; and platform installers.
- Final exclusions include source-owner Custom Agents, Portable memories, project knowledge contents, project evidence, databases, provider state, browser profiles, plugin caches, credentials, root-level project `services/`, `.DS_Store`, `.system`, `.git`, bytecode/cache residue, and stale/private identity markers.
- Generated a read-only post-delivery closeout proposal; no Portable/Live memory promotion and no cleanup mutation occurred.

Failures and how to do differently:

- An initial Python compile command incorrectly included the shell script `scripts/verify_colleague_pack_checksum.sh`, producing a Python `SyntaxError`. This was a command mistake, not a source failure. Re-run `py_compile` only on Python files and use `bash -n` for shell scripts.
- The first rebuild passed, but the CEO read-only audit found a stale vector-service scope statement inside the package-included `portable-runtime/MANIFEST.md`. Future package builds must scan packaged documentation for stale scope statements, not only scan filenames and ZIP hygiene.
- `pwsh` was unavailable on the macOS build host, so Windows PowerShell execution was not run. Windows validation was limited to structural checks, ZIP integrity, checksum/hygiene, installer-content inspection, and static script assertions. Do not claim a real Windows install smoke without a Windows/PowerShell host.
- `git status` was unavailable because the workspace is not a Git repository. Use file/path validation and explicit artifact listings instead of claiming a Git diff.

Reusable knowledge:

- Canonical packaging entrypoints: `scripts/build_asset_pack.py`, `scripts/build_whitelabel_colleague_packs.py`, `scripts/current_package_contract.py`, `scripts/audit_asset_pack_profile.py`, and `scripts/validate_asset_package_delivery_surfaces.py`.
- Permanent delivery surfaces are `输出/资产包工作区/Mac/` and `输出/资产包工作区/Win/` for colleague packages, and `输出/资产包工作区/Current/` for the separate Current derivative. Colleague staging is ephemeral and should not remain.
- The colleague installer runs the target-owned personalizer with `--agent-set full`, producing 16 target-owned Agent TOMLs, an empty `knowledge-retrieval/` structure, a capability-builder Skill, governance files, and `docs/design/visual-layout-rules.md` plus `docs/design/content-file-output-rules.md`. It must not write `.codex/memories`.
- The colleague package includes the sanitized vector kit and white-label `paihang-vector-knowledge-service`; the target user supplies their own credentials and approved knowledge root. Provider deployment and ingestion remain separate explicit actions.
- The application-delivery contracts are general runtime rules for future user-visible app handoffs, not evidence that the colleague package itself is a specific application delivery.

References:

- [1] Final Mac ZIP: `输出/资产包工作区/Mac/Codex-HONE-Colleague-Mac.zip`; SHA-256 `4ca10eea51e431c15d236a8bef83948e197c3563efc9f921df4521abc6b52381`.
- [2] Final Windows ZIP: `输出/资产包工作区/Win/Codex-HONE-Colleague-Windows.zip`; SHA-256 `2b363237ca6605ecb1bebd495115f7040930fae27f2d529cbb092d2dc0735556`.
- [3] `python3 scripts/validate_asset_package_delivery_surfaces.py` returned `ok=true`; each Mac/Win surface contained exactly six expected files.
- [4] `bash scripts/verify_colleague_pack_checksum.sh "输出/资产包工作区/Mac/Codex-HONE-Colleague-Mac.zip.SHA256.txt"` and the Windows equivalent both returned `checksum_ok` and `package_hygiene_ok`.
- [5] Final ZIP scan found 2,857 members per archive, no forbidden paths, no forbidden markers, no stale vector-standard phrases, no `.DS_Store`, and required framework/vector/runtime files present.
- [6] Temporary HOME Mac install smoke passed: 16 generated target-owned Agent TOMLs, visual/layout rules present, empty knowledge root present, vector Skill installed, no Portable memories written, Prompt Revision 6.0.4 present, and zero forbidden identity markers.
- [7] Closeout proposal: `memory_staging/post-delivery/20260821-031831-228154-同事包-6-0-4-最终重新打包.md` with `mutation_authority=false`.

## Task 2: Preserve corrected package-scope documentation

Outcome: success

Key steps:

- Updated `portable-runtime/MANIFEST.md` to state that colleague packages exclude Portable memories, project service source, databases, credentials, provider state, source-owner Agents, and project knowledge, while allowing the white-label vector Skill and sanitized vector kit.
- Updated `.ai_project.md` and `docs/CURRENT_OPERATING_STATE.md` with the final 2026-08-21 package scope, hashes, validation results, and the explicit boundary that Current was not rebuilt.
- Retained historical evidence rather than rewriting unrelated historical records.

Reusable knowledge:

- The current package-scope authority is the combination of `.ai_project.md`, `scripts/build_asset_pack.py`, `scripts/build_whitelabel_colleague_packs.py`, `scripts/current_package_contract.py`, and the corrected `portable-runtime/MANIFEST.md`. If these disagree, investigate before packaging; do not trust an old manifest sentence over the active builder and current project rules.
