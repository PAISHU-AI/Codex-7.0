# visual-asset-card — Frozen Live Install Plan

Scope: local user-supplied ZIP installation of one explicit-only Skill under
the sole `PAISHU Source Route`. Original ZIP SHA-256:
`e8dbdd4da6f76614ea3896513e6cd2eace250adb12b92b8502580652babce4ef`.
Canonical Portable root:
`portable-runtime/.codex/skills/visual-asset-card/`.
Exact Live root:
`/Users/hinchamtsang/.codex/skills/visual-asset-card/`.
The Live root was absent at preflight. Do not overwrite it if it appears before
apply. The source was independently inspected: 10 ZIP members, no bad paths,
duplicates, symlinks, encryption, scripts, or CRC failure. Eight original
members retain byte parity; only `SKILL.md` and the generic tool-adapter
reference have necessary PAISHU compatibility edits. Three local adapter/
policy/attribution files were added.

## Exact source manifest

| Relative target under the absent Live root | Portable SHA-256 |
|---|---|
| `README.md` | `9bbb35bccb8561a61fd476fa9d3dc114e8ba5a40af8ebc884d918b2ce873a8af` |
| `SKILL.md` | `5f9fdc05ecbdec3a92fca41748460d4c304f45018a0cfb627d97a80c25dc6093` |
| `agents/openai.yaml` | `2153673779cf9dca10e5e310f419927c5b6f4312d0ed29114a5a0612904a6252` |
| `assets/asset-brief.template.yaml` | `a58fcfb10f62f7e4a65f84f4c471f9c2314d2ff24a55b6c32c7a017cf6dc726d` |
| `assets/generation-prompt.template.md` | `15baa84a13d19ca181e57ccd0d37523585d8b65766a3c70d3d16431041340d0e` |
| `references/generation-and-layout.md` | `09477c6ada27db90f89c7bbdea4f08361fbdfb4dd93a7870809809895e48f9ec` |
| `references/paishu-runtime-adapter.md` | `30e7f8770f97ecfb0333362c7f3a71b3fed3f0559ef3a3c2d62bd103d35f4f92` |
| `references/quality-gates.md` | `753cfb78276ef5e9238ad4aa5d3dd832ce9c4a91cdff92d0c33cad8adb3823f1` |
| `references/source-attribution.md` | `a4f02d0fe2877288ad4819dca2335885ef3db1c647db686abeb3f75f677b080a` |
| `references/subject-profiles.md` | `837a8902d3a3d37a7c280d47b21cb67c18e3c462f63087b7560111898db25dbb` |
| `references/tool-adapter.md` | `19854ae139878895970e4a62636c7d4f181b199f01a2839b49641b9b47aaf8ca` |
| `tests/acceptance-cases.md` | `1e850ca69d0a51e9edb291f0a727d68e2b69b4d2d01e2c66275ffd62c2dbca96` |
| `tests/validation-report.md` | `29eebfd3060c039803f2658fae2f523fb0efcaad0403bb793655613e3a10e6e3` |

One additional exact Live file is the passive compatibility index:
`/Users/hinchamtsang/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md`.
Pre-hash:
`7e984f3d92dc5739b69e12cdf5f7a7194a9f1bca3d0b8035059b53620f66807e`.
Intended Portable post-hash:
`e5f87d2ad7c1760ae624ded94848fe864c52091622d5f10d5a809c6aa31f8886`.

Action class: A2 exact Live installation, independently subject to platform
filesystem permission. Recheck original ZIP, all source hashes, Live root
absence, index pre-hash and destination directory safety before copy; any drift
invalidates this plan. Copy only this 13-file tree into the absent Live root
and the one exact index file. No symlink traversal or broad runtime copy.

Exclusions: no install of a second GPT-Image-2 vertical; no image-registry
change, direct still-image call, provider use, reference-image upload, package
distribution, Current rebuild, Agent change, memory mirror, cleanup, deletion,
or original ZIP modification. The absence of a LICENSE is recorded as
`manual_review_required` for redistribution; local installation is not a
redistribution claim.

Post-apply acceptance: 13/13 source-to-Live hashes, Skill tree zero diff,
index byte parity, strict frontmatter, execution-tier policy, source-review
with missing license honestly reported, GPT-Image-2 registry tests, and full
runtime audit with unrelated drift separately itemized. The user's request
provided no actual subject reference image; genuine generation/visual QA and
fresh top-level Host selection remain `not_run`/`manual_check`.

Status: `user_requested_install`; `platform_permission_pending`;
`mutation_authority=false` until both gates match.

<!-- PAISHU_META updated_at=2026-09-15T12:28+08:00 last_verified_at=2026-09-15T12:28+08:00 authority_scope=project source_hash=sha256:e8dbdd4da6f76614ea3896513e6cd2eace250adb12b92b8502580652babce4ef freshness_status=waiting-platform-permission supersedes=none -->
