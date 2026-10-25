# Current 发布闭环预处理计划

## Scope and Authority

- User-facing action model: A1 contract repair, followed by separately frozen A2 release apply (legacy/internal A4).
- Canonical authority: `portable-runtime/`; Live remains unchanged during this A1 step.
- Current source inclusion: retain the existing `00_RUNTIME_GOVERNANCE` inclusion contract. This keeps the project-held PAISHU 88-source evidence, including `source-zips/`, `raw/`, and `expanded/`; no intake exclusion is introduced.

## A1 Contract Repair

The former builder removed root-level `PAISHU-Codex-Current*` paths even though the delivery contract publishes only six files under `Asset package ZIP/Current/`. The repaired builder now replaces only the declared delivery surface. Root-level legacy names are not build targets; if any reappear, the final release gate fails closed and they require a separate exact-path deletion authorization.

The Canonical Portable task catalog and queue validator now bind exactly these six A2 delivery targets:

1. `Asset package ZIP/Current/PAISHU-Codex-Current.zip`
2. `Asset package ZIP/Current/PAISHU-Codex-Current.SHA256.txt`
3. `Asset package ZIP/Current/PAISHU-Codex-Current.install.sh`
4. `Asset package ZIP/Current/PAISHU-Codex-Current.install.sh.SHA256.txt`
5. `Asset package ZIP/Current/PAISHU-Codex-Current.system-prompt-runtime.txt`
6. `Asset package ZIP/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt`

## Frozen Pre-Repair Evidence

- Recorded at: `2026-08-09T03:29+08:00`.
- Source manifest SHA-256: `35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88` (88 retained PAISHU source ZIPs).
- Builder pre-hash: `ad975b719b0c1c7a6a321d90ac0a62916e210e467e196f1c9a6d5bd3bd856d5b`.
- Catalog pre-hash: `6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5`.
- Queue-validator pre-hash: `6d8fab9fac6ccc7479a8defdab835e4793b7ac4d9c550436001f26263735a425`.
- Queue-contract pre-hash: `970a5733cc08e44abf9b6e7332dd60505072eb98839c7d67a06dea7f33e0908a`.
- Current delivery inventory digest: `588e153a77154e829778a892d137080f235d42ac90d0849c996704b1ad881f53`.
- Current ZIP pre-hash: `fb4d28a6ee64f120954755fba7d942d66218b54a928a71b83cd54b501f106c02`.

## A1 Apply Evidence

- Builder post-hash: `d8b98ab03f2e78493c2d25076977b1e7e2320eec8add98a24118878f8f72b3f2`.
- Catalog post-hash: `8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe`.
- Queue-validator post-hash: `c9d50af3d447228d96e40aad0290b27289b6ef0f451dc81f9a14ba6d45d74230`.
- Queue-contract post-hash: `1b49eb3134b3d75faa3ef33349629b99e797396b24271553461680692d6058b1`.
- Passed: catalog validator (104 tasks / 15 domain owners), 8 Current-contract tests, 62 queue tests, and Portable-only CEO validator.
- Live and Current were not written in this A1 step.

## Remaining Review Before A2

- Skills: 3 same-path `seedance-prompt` differences.
- Custom Agent: 3 same-path and 7 Portable-only differences under `paishu-ceo-agent`.
- Memories: 8 same-path, 22 Portable-only, and 20 Live-only differences. Live-only files remain intake candidates; no Live-to-Portable overwrite is allowed.
- A2 applies only after individual source review, exact target pre-hashes, approved Portable-to-Live targets, and a privacy-classified union-first memory plan.

## Required Release Gates

`validate_source_capability_registry.py` -> Portable/Live zero-diff audit -> fresh-session registry discovery -> post-fresh memory settlement -> Current rebuild -> `verify_restored_runtime.sh` -> package freshness -> checksum -> `final_release_check.sh --package PAISHU-Codex-Current`.

<!-- PAISHU_META updated_at=2026-08-09T03:32+08:00 last_verified_at=2026-08-09T03:32+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
