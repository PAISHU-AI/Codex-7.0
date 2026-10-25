# Social Card Skill Fusion — Frozen Live Mirror Plan

Status: `waiting_A2_and_platform_permission`; `mutation_authority=false`.
Canonical source: `portable-runtime/.codex/skills/` in this workspace.
Destination: `/Users/hinchamtsang/.codex/skills/` on this host only.
This plan is evidence, not authorization. Recheck every pre-hash, absence,
source hash, and target before any apply; drift invalidates the plan.

| Exact Live target | Current prestate | Intended Portable SHA-256 |
|---|---|---|
| `paishu-social-card-skill/SKILL.md` | `sha256:da5d47a8bddaf7b5e572fc3ffd443721ac468fb48f32e9bc7c73a82b7b002a21` | `sha256:65d0dc45aff8bb024c042df614c5f55bc45ad8353de8debc2dea278184d4dd85` |
| `paishu-social-card-skill/references/single-card-content-system.md` | absent | `sha256:b802890f449f1be4da22f59026f11260c1fa06b100792b8b3e53b876dcc8580c` |
| `paishu-social-card-skill/agents/openai.yaml` | `sha256:57f944622651ec939c2813f650283853d93176139c104d8ce3778fac88e67800` | `sha256:4d23c136070e7d58a25826cc41d92741fd8a0abd2982bc8d6502f618701a2ff8` |
| `share-card-engine/SKILL.md` | `sha256:e541dc4a12b21775f3e429aae46a05ad63a3605f5135fc8e3192c4240be35850` | `sha256:69078ef7bc827e36371d9919c66ded20c86bb6185ea05727990b123b6cb8e0f1` |
| `share-card-engine/agents/openai.yaml` | absent | `sha256:4c0f03a40827801def1fd3db3d5e3f59644fd957700e715935cee3d027a629cf` |

Action class: A2 exact Live synchronization, subject to separate host/platform
filesystem permission. Apply only these five files from Canonical Portable;
preserve all other Live bytes and user work. No recursive directory replacement.

Exclusions: no Skill deletion, version-residue cleanup, memory write or mirror,
Agent TOML change, runtime prompt edit, `Current`/Mac/Win package rebuild,
provider call, remote write, publishing, dependency installation, or license
reclassification. The old Skill remains explicit-only provenance in Live;
this plan does not remove its directory or package a fused distribution.

Post-apply acceptance: verify five post-hashes, focused Portable/Live tree diff
for both affected Skill roots, strict frontmatter, execution-tier and source
review with unrelated drift separately reported, social Skill doc checks,
focused 14-test merge suite, and a genuine fresh Codex task for catalogue and
semantic selection. Static tests alone do not prove Host semantic behavior.

Known independent drift: `quarkclouddrive` is present on Portable disk but
missing from the execution-tier list; three design Skill attribution records
currently have no license. This plan does not alter them to manufacture a
green whole-catalog receipt. Current remains a delivery derivative.

<!-- PAISHU_META updated_at=2026-09-15T12:04+08:00 last_verified_at=2026-09-15T12:04+08:00 authority_scope=project source_hash=sha256:da5d47a8bddaf7b5e572fc3ffd443721ac468fb48f32e9bc7c73a82b7b002a21 freshness_status=waiting-approval supersedes=none -->
