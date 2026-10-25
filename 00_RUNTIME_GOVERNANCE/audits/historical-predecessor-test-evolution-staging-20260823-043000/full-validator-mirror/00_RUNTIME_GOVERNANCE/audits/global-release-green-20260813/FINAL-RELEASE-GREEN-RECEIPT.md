# PAISHU Codex V6.0.3 final release green receipt

Timestamp: 2026-08-13T05:14:00+08:00

Status: PASS.

Scope:

- Release line: `PAISHU-Codex-Current`
- Runtime revision: `6.0.3`
- Compatibility title suffix: `v6.0`
- Current delivery surface: `输出/资产包工作区/Current`
- Final package ZIP: `输出/资产包工作区/Current/PAISHU-Codex-Current.zip`
- Final package ZIP SHA-256: `f261d35d42c3de2f014f5e91fbce7c73e5fc1d959665480f4a45eebde05d1eed`

Authority state:

- Canonical Portable skill authority: `portable-runtime/.codex/skills`
- Canonical Portable memory authority: `portable-runtime/.codex/memories`
- Canonical Portable personal custom-Agent authority: `portable-runtime/.codex/agents`
- Live runtime mirror: `$HOME/.codex` and `$HOME/.agents`
- Current package: delivery derivative only, not source authority.

Completed lanes:

1. Lane 1 Skill/User-skill drift:
   - Receipt: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/LANE1-SKILL-DRIFT-A2-RECEIPT.md`
   - Receipt SHA-256: `a272dbbd9f7abe2720164e97fde6a5955b8699e91dee3b7ff2a0b30f513c6e7b`
   - Independent review: PASS_WITH_NOTES.

2. Lane 2 durable memory settlement:
   - Non-conflict receipt: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/memory-drift/LANE2-NONCONFLICT-A2-RECEIPT.md`
   - Non-conflict receipt SHA-256: `8072f734ba02590116ba54f634b1359471debfd3adb0644afb9dbbf83f9b6d2b`
   - Conflict receipt: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/memory-drift/LANE2-CONFLICT-A2-RECEIPT.md`
   - Conflict receipt SHA-256: `5c7384de7094ba3241efa436e85a9a1caed1c40d12ec182c0ab711c4b7643805`
   - Final memory parity: Portable memory files 295, Live memory files 295, diff count 0.
   - Independent review: PASS.

3. Lane 3 project memory evidence refresh:
   - Receipt: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/LANE3-EVIDENCE-REFRESH-A2-RECEIPT.md`
   - Receipt SHA-256: `e79eb8e8665c7f9dceae0fa9bc0bf22f342d6028d4843e80bdf07282bc80cecb`
   - Evidence records added: 26
   - Invalidation records added: 26
   - Post-audit: `ok=true`, errors 0, warnings 0.
   - Independent review: PASS.

4. Lane 4 knowledge governance:
   - Audit: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/LANE4-KNOWLEDGE-GOVERNANCE-AUDIT.json`
   - Audit mode: read-only local loopback evidence check.
   - Result: `ok=true`, knowledge findings 0, knowledge root count 1.

5. Lane 5/Lane 5B release residue cleanup:
   - Portable `.pyc` cleanup receipt: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/residue-cleanup/LANE5-PYCACHE-CLEANUP-A2-RECEIPT.md`
   - Receipt SHA-256: `6c1e27df4e0764004f8342f4601fd865ae15837423ab96da4e263f3e0aa79fdf`
   - Release residue cleanup receipt: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/residue-cleanup/LANE5B-RELEASE-RESIDUE-CLEANUP-A2-RECEIPT.md`
   - Receipt SHA-256: `a0ad154588188e50d56038f39567dd7e4bdfa09b0d6cf3eff3debc746eccabc8`
   - Final residue check: `cleanup_targets=0`
   - Independent review: PASS.

6. Lane 7 source-only release gate:
   - Log: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/LANE7-SOURCE-ONLY-FINAL-RELEASE-CHECK.log`
   - Log SHA-256: `d1ae47819373622c007bf0d08d3855900df0f69c9b515be9603bb18070a7a9e2`
   - Result: `PASS: PAISHU Codex V6.0.3 release checks are clean.`

7. Lane 8 Current rebuild and stabilization:
   - Prebuild freshness audit: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/LANE8-CURRENT-FRESHNESS-PREBUILD.json`
   - Prebuild freshness status: stale, rebuild required.
   - Stabilization rebuild output: `00_RUNTIME_GOVERNANCE/audits/global-release-green-20260813/LANE8-CURRENT-STABILIZATION-REBUILD-OUTPUT.log`
   - Stabilization rebuild output SHA-256: `4351e11e1d487668c4c8924b24ca1c2b02fbe28f477eb50f255b2ef7ce09350e`
   - Stabilized freshness audit: `00_RUNTIME_GOVERNANCE/audits/global-release-green-20260813/LANE8-CURRENT-FRESHNESS-STABILIZED.json`
   - Stabilized freshness audit SHA-256: `c4f55287e018fae9d69cbc12f4451623567dedb3ffd7473ec9f173f89bd31198`
   - Stabilized freshness result: Portable-to-package ZIP `current`; source-to-package ZIP `current`.
   - Current rebuild plan review: PASS.

8. Lane 9 final package release gate:
   - Log: `00_RUNTIME_GOVERNANCE/audits/global-release-green-20260813/LANE9-FINAL-PACKAGE-RELEASE-CHECK.log`
   - Log SHA-256: `142fec29d3c3a1970cc9b3001a698b1201f3081b988b613c195344d1715c9081`
   - Result: `PASS: PAISHU Codex V6.0.3 release checks are clean.`
   - Package freshness: Portable-to-package ZIP `current`; source-to-package ZIP `current`.

9. Lane 10 restore readiness:
   - Restore dry-run log: `00_RUNTIME_GOVERNANCE/audits/global-release-green-20260813/LANE10-RESTORE-DRY-RUN.log`
   - Restore dry-run log SHA-256: `264f56b8c6540de7d431878673e9f72065bf58aa6db4dae514fce0bdceac756f`
   - Restore dry-run exit code: 0
   - Restore dry-run result: `restore_dry_run_ready=1`, `restore_dry_run_complete=1`
   - Verify restored runtime log: `00_RUNTIME_GOVERNANCE/audits/global-release-green-20260813/LANE10-VERIFY-RESTORED-RUNTIME.log`
   - Verify restored runtime log SHA-256: `f7b89238e29646d9022be18b7595fb0d6e89e5e8fecd62fff1c6d89c7716ac5b`
   - Verify restored runtime exit code: 0
   - Verify restored runtime result: PASS.

Final release evidence:

- Source-only final release gate: PASS.
- Package final release gate: PASS.
- Runtime audit: PASS.
- Project evidence audit: PASS.
- Knowledge governance audit: PASS.
- Knowledge closed-loop validation: PASS.
- Source review manifest: PASS.
- Skill lifecycle and commercial content audits: PASS.
- CEO, Cleaner, Executive Owner, FDE, and GPT-Image-2 validators: PASS.
- Current package freshness: PASS.
- Restore dry-run and restored runtime verification: PASS.
- Release residue check: `cleanup_targets=0`.

Current delivery files:

- `PAISHU-Codex-Current.zip`
  - SHA-256: `f261d35d42c3de2f014f5e91fbce7c73e5fc1d959665480f4a45eebde05d1eed`
  - Size: 198,413,010 bytes
- `PAISHU-Codex-Current.SHA256.txt`
  - SHA-256: `5f88182744ac1c9a956c0eedd90d602bf5db4a4a98180c3d99e9dad3c1679a1e`
- `PAISHU-Codex-Current.install.sh`
  - SHA-256: `7d565e8c682e1c2b3f2f33c0c64024dc32f04e29ba1e2f62fa7272e8c33668f6`
- `PAISHU-Codex-Current.install.sh.SHA256.txt`
  - SHA-256: `413c994ab3580ab47852644ed19fa1a06f18adfc52fe680c1b9e2cf83673e767`
- `PAISHU-Codex-Current.system-prompt-runtime.txt`
  - SHA-256: `b21861c7af0a21448b3ae35e42d8faeb54a67a1810595c74a530e124fa92f78a`
- `PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt`
  - SHA-256: `0fa1609995eab9f1dea9ed00a55032c90266f5fd7873d075a4bd3aaf67f43490`

Residual risk:

- Final validation evidence under `00_RUNTIME_GOVERNANCE/audits/global-release-green-20260813/` is intentionally excluded from the Current package source profile to avoid self-referential package staleness.
- No production deployment, remote push, external publication, provider mutation, or real-data migration was performed.

Conclusion:

PAISHU Codex V6.0.3 is release green for the Current package line. The verified delivery artifact is `输出/资产包工作区/Current/PAISHU-Codex-Current.zip`.
