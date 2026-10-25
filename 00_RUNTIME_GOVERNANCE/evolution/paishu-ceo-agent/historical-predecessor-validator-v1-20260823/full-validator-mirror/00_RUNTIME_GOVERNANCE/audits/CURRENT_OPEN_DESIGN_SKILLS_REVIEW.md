# Current Open Design Skills Review

Read When: Before upgrading, redistributing, or changing the PAISHU skill distilled from `nexu-io/open-design`.
Owner: Rule Governor + Runtime Agent Expert + Project Assistant.
Update Trigger: The upstream commit, retained mechanisms, canonical skill, source boundary, or release decision changes.
Validation: Re-run source inventory, skill validation, lifecycle/source-review audits, forward tests, portable/live parity, and the Current release gate.

## Reviewed source snapshot

- Repository: `https://github.com/nexu-io/open-design`
- Commit: `3a6221a54b84bdc29d7f1bfe9b9da71c0935a229`
- Root license: Apache License 2.0
- Inventory: 162 directories with 162 `SKILL.md` files.
- Open Design modes: 53 prototype, 36 design-system, 28 image, 17 video, 9 deck, 9 template, 5 utility, 4 audio, and 1 design.
- This is a completed review snapshot, not a retained source tree or a distribution inventory.

## Decision

Judgment: `Adapt + selective merge`.

Do not bulk-install the repository. Create one PAISHU-owned, platform-neutral `design-contract-workbench` and retain only the distinct design-contract mechanisms.

## Why bulk installation was rejected

- 85 of 162 entries are lightweight catalogue stubs that advertise another upstream bundle instead of shipping the claimed workflow.
- 25 names overlap installed PAISHU capabilities exactly; most remaining entries overlap existing UI, deck, image, video, document, browser, and content skills or are overly narrow templates/provider adapters.
- A substantial portion of the catalogue depends on Open Design application/runtime conventions; those dependencies were excluded instead of being translated wholesale.
- Raw Open Design frontmatter uses `triggers`, localization, and `od` extensions that fail the Codex skill validator.
- The repository supports remote skill installation, precedence shadowing, and skill-body prompt injection while skill signing remains deferred.
- High-risk candidates include authenticated browser/network capture, third-party asset/source-map mirroring, direct model API uploads, global external CLI installation, and OD-only daemon/token endpoints.

## Retained mechanism owners

| Upstream source | Retained mechanism | PAISHU owner |
|---|---|---|
| `reference-design-contract` | evidence confidence; Keep/Change/Do-not-copy; DESIGN/decision/handoff pack | `design-contract-workbench` |
| `brand-extract` | real source measurement; semantic roles; anti-bot stop; untrusted evidence | `design-contract-workbench` |
| `design-brief` | explicit dimensions; transparent defaults | `design-contract-workbench` |
| `creative-director` | define quality bar, select resources, verify | `design-contract-workbench` |

## Excluded mechanisms

- Open Design desktop application, daemon, Cloud/BYOK service, telemetry, MCP server, `od` CLI, plugin registry, and agent configuration.
- Catalogue stubs and automatic upstream-install instructions.
- `web-clone` network/cookie/source-map capture and copyrighted asset mirroring.
- `hatch-pet` direct OpenAI API upload fallback and live-home overwrite behavior.
- `agent-browser` global CLI install, dynamic upstream prompt retrieval, Chrome CDP lifecycle, and `pkill` behavior.
- Vendor-specific FAL, Replicate, Venice, Imagen, Sora, and private OD token workflows.
- Duplicate UI, Figma, deck, image, video, document, browser, copy, and review skills.

## Canonical output

`design-contract-workbench` produces a traceable `DESIGN.md`, `design-contract.md`, and `implementation-handoff.md`, plus optional `brand-evidence.json` only after actual measurement. It does not generate the final surface.

Downstream ownership remains:

- Web/UI: `design-html`, `frontend-design-pro`, or the project frontend owner.
- Deck: the project PPT hook and locked presentation chain.
- Image: `gpt-image-2-content-factory` and the approved image-model boundary.
- Video: `auto-video-editing` or the approved video-prompt path.
- Review: `design-review` or `design-review-pro`.

## Release target

- Canonical portable skill first.
- Byte-identical live mirror after validation.
- One narrow passive route; no main-prompt expansion.
- Apache 2.0 license and commit-pinned source attribution adjacent to the skill.
- Rebuild `PAISHU-Codex-Current` only after synchronized closeout and frozen evidence/state docs.

## Post-promotion cleanup

- The four retained mechanisms were merged into the single canonical `design-contract-workbench`; the four upstream source folders are not installed separately.
- The other 158 reviewed entries were not absorbed, installed, created, routed, packaged, or retained as local source assets.
- The external sparse checkout was deleted after promotion and validation. No upstream clone, intake directory, archive, per-skill manifest, decision overlay, or rejected-skill backup remains in the workspace or the external-source staging root.
- Only the canonical skill, adjacent Apache 2.0 license, commit-pinned attribution, narrow route/index records, final audit record, synchronized closeout memory, and current release packages remain.

## Current release state

- Portable/live user-managed Codex skills: 233/233 with byte-identical `design-contract-workbench`, router, and installed index.
- Portable/live memories: 80/80 after the later PAISHU provider-ownership closeout; the Open Design decision itself is unchanged.
- Agent skills: 11/11 after the separate Chinese-vendor Agent capability review; the Open Design decision itself is unchanged.
- Codex skill validation, lifecycle scan, route verification, execution-tier generation, and source-review generation pass.
- Three independent forward tests pass: multi-surface contract, prohibited one-to-one imitation, and missing-evidence/anti-bot stop behavior.
- Synchronized closeout and final evidence are complete.
- `PAISHU-Codex-Current` passes checksum, ZIP integrity, restore dry-run, cleanup, portable/full-source directory and ZIP freshness, and the V5.5 final release gate.
- Selective-ingest cleanup passes: retained source assets = 0, unselected skill assets = 0, deferred candidates = 0.
- Distribution state: ready. A running Codex session may require restart to refresh the newly installed skill registry.
