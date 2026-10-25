# 2026-08-08 外部 Skill Intake 冻结计划

## Scope

从 7 个固定 GitHub 快照中只吸收一个独立、无需账号或外部执行器的能力：将内容效果假设转化为可校准的预测与复盘循环。其余 6 个快照不进入 Portable 或 Live runtime，完成验证后删除。

## Fixed Source Evidence

| Source | Commit | Tree SHA-256 | Decision |
|---|---|---|---|
| `Panniantong/agent-reach` | `1221ecd0c3e0502ee37406f03543bedf7503f2c7` | `28b3951c11b16539f64ece58403f70dc987df40f2487fe932535f919304a8fc4` | study, delete checkout |
| `jackwener/opencli` | `399c0de2a76eb979aee3a3836cf2d24fd247780f` | `8dd8875351c77bf27d560cd3b3e646635ab376d2dc17e415be4d21855afd9ac3` | study, delete checkout |
| `XBuilderLAB/cheat-on-content` | `cb9020ea971eaf3a8e94779c98f286f7bd77fa87` | `d3a2d8862ee49dd1e48e3bcd8bcb1118d2518e88335e01402d68ed7899ef2ae7` | clean-room adapt |
| `lijigang/ljg-skills` | `fc5b2810cb829f893a387207c17bf2d05ac4728f` | `722e2b6b3b4067e529e0a6e0411ed0b93c8fc8f556ba919aabcbb0e5b334a7f7` | skip, delete checkout |
| `op7418/guizang-social-card-skill` | `cf4b810fac1c73fb65a2bb31d8c9278d82cbc4c5` | `72059ec0987c0baa62b8bd21d641248d6bf6d0e61236ecfd93ebc424762a4b14` | skip, delete checkout |
| `helloianneo/ian-xiaohei-illustrations` | `91b560849e8f883922cc2fa8a358a668caa94105` | `e72a948c617f8f09c23f8d550fea85c406894af77d525fd94cbceeaaf6a07d4d` | study, delete checkout |
| `tw93/kami` | `bbdfe4efb973be1ec3e154875702e06312afe8e7` | `e0bf1079881f3d1d617c847f7d4ae5a6aacb651de224d01c39a6d4b3acbc04df` | study, delete checkout |

The supplied `opencli/opencli` URL did not resolve on 2026-08-08. The fixed `jackwener/opencli` source is the repository matching the requested browser-operation capability.

## Exact Portable Change

- Add `portable-runtime/.codex/skills/paishu-content-calibration-loop/` as a PAISHU-authored, explicit-only Skill.
- Register it only in the passive `Content / Creative` compatibility group.
- Do not copy upstream code, prose, prompts, source-specific rubrics, hooks, scripts, browser/credential paths, fonts, or assets.
- Mirror only this new Skill to `/Users/hinchamtsang/.codex/skills/paishu-content-calibration-loop/` and replace only the Live installed-skill index. The Live skill path must be absent before the mirror; the index pre-hash is `58faef070a38112e2677d97c354439d0a75bd921f887095c9acf65032fb8aef5`.
- Do not delete any Live file, invoke a provider, install external dependencies, or rebuild Current.

## Validation

1. Verify the new Skill has valid frontmatter and only PAISHU-authored files.
2. Run the focused Portable skill checks and route validation.
3. Confirm Portable/Live byte parity for the new Skill and the refreshed index.
4. Confirm the seven intake checkouts no longer exist after deletion.

## Compliance Boundary

PAISHU owns the newly authored implementation only. This plan does not erase upstream licenses or claim ownership of upstream repositories. The AGPL provenance concern in the existing `paishu-social-card-skill` is outside this intake and requires separate remediation.

## Direct Owner-Sponsored Addendum - 2026-08-08

The PAISHU owner explicitly authorized two named, independent, PAISHU-authored Skills after the original intake decision: `paishu-ljg-plain` and `paishu-agent-reach`. This addendum supersedes only the original `skip` / `study` disposition for those two capability targets; the fixed snapshots and every other source disposition remain unchanged.

### Bounded Portable-only Plan

| Skill | Canonical target | Precondition | Scope |
|---|---|---|---|
| `paishu-ljg-plain` | `portable-runtime/.codex/skills/paishu-ljg-plain/` | target absent | explicit-only, local, dependency-free rewriting of supplied or verified Chinese text into plain language |
| `paishu-agent-reach` | `portable-runtime/.codex/skills/paishu-agent-reach/` | target absent | explicit-only, public, read-only multi-platform topic research; no Cookie, login, account state, browser automation, write, background, or generic-route behavior |

Both authoring targets are clean and bounded: no upstream code, prose, examples, prompts, assets, scripts, hooks, browser profile, or provider setup is copied. The direct requests retain the automatic 3/2 thresholds as unused and deny implicit promotion, runtime dispatch, Live sync, and Current rebuild. This A1 plan alters Canonical Portable only; Live mirroring and fresh-session discovery require a separately authorized A2 task with exact Live pre-hashes.

### Direct Request Evidence

- `paishu-ljg-plain`: request `direct-20260808-paishu-ljg-plain`, run `run-20260808-ljg-plain`, source reference `sha256:722e2b6b3b4067e529e0a6e0411ed0b93c8fc8f556ba919aabcbb0e5b334a7f7`.
- `paishu-agent-reach`: request `direct-20260808-paishu-agent-reach`, run `run-20260808-agent-reach`, source reference `sha256:28b3951c11b16539f64ece58403f70dc987df40f2487fe932535f919304a8fc4`.

### Validation

1. Validate each redacted direct request without a repetition database.
2. Validate the two Skill folders and frontmatter.
3. Run focused source, execution-tier, lifecycle, sole-route, and Portable audits.
4. Confirm the new paths remain Portable-only; do not claim Live discovery or Current-package inclusion.

## A2 Live Mirror Addendum - 2026-08-08

The PAISHU owner explicitly authorized completion of the two-Skill Live mirror in this foreground task. The exact A2 scope is limited to:

- create `/Users/hinchamtsang/.codex/skills/paishu-ljg-plain/` from the canonical Portable folder, which was absent at preflight;
- create `/Users/hinchamtsang/.codex/skills/paishu-agent-reach/` from the canonical Portable folder, which was absent at preflight; and
- replace only `/Users/hinchamtsang/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md`, whose pre-hash was `3da78ff7ff2e36f569d8ed832da761dbd41ea935c38a0021e08fe36132495d54`.

Frozen Portable SHA-256 values are `34fdb837356d2f19448ef11c96c50df11532aed4287526716fd94fa8f0f23cd0` for `paishu-ljg-plain/SKILL.md`, `3ae352f1f7a45946312d7972c835c2b47bcd0bb1f353d70342b2b555009569bb` for `paishu-agent-reach/SKILL.md`, and `550fde583ca74c85d95f911085c7cb5455d9296da8f3eff4f4fcf41d08077795` for the refreshed Portable index. No other Live path, memory, custom Agent, package, Current artifact, provider, or deletion is bound by this approval.

After the copy, verify exact byte parity, structural discovery of both Live `SKILL.md` files, source review, lifecycle, routing controls, and the known runtime-drift report. Current rebuild remains explicitly out of scope.

### A2 Result

The exact copy completed against the frozen preconditions. Both new Live folders and the refreshed Live index are byte-identical with their Canonical Portable sources. The two target paths are structurally present for new-session discovery. No other Live Skill, memory, custom Agent, package, Current artifact, provider, or deletion action was performed.

<!-- PAISHU_META updated_at=2026-08-08T02:08+08:00 last_verified_at=2026-08-08T02:08+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
