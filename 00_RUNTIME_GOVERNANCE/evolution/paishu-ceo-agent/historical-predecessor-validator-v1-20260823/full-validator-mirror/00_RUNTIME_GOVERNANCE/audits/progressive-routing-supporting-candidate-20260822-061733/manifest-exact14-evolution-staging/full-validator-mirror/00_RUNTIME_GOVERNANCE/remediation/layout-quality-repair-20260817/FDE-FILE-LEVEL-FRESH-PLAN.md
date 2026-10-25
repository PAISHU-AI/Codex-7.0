# FDE Workspace Candidate — Fresh File-Level Plan

Queue ID: `queue-452cddc6a91a3468dc5ae47a`  
Run ID: `run-20260817-layout-quality-fde-file-successor`  
Audit ID: `audit-20260817-190000`  
Finding: `G15-FDE-WORKSPACE-FILE-LEVEL-CLOSURE`  
Authority: user-facing A1 / persisted A3, workspace only  

## Source Lock

- External source HTML SHA-256: `99e6b676de468fba9dc735da711a3deb75e186bbaa1a351e432baf56ecd8e69b`
- External source PDF SHA-256: `360b8d7dff14394b6cbaef271f418a046f6d8bd8a4a4f9f887c3b003251e046c`
- External source contract SHA-256: `3e554673f817f48c8b18830a0fefd598a53e15f48242f5245315b967959e182d`
- Completed local intake: `/private/tmp/paishu-fde-v2-prep-20260817`; intake is evidence only until independently revalidated.

## Existing File Targets

| Exact path relative to candidate root | Pre-hash |
|---|---|
| `build_fde_v2.py` | `0c67db5baec2a13305d4f14afc635440b683bb4114fcc380323ed7715c1c01f4` |
| `交付说明_v2.0.md` | `517db989e59eab87ebaf6a9247256da619b3883f082275689581fe34f9c72302` |
| `广告策划机构FDE数据资产化升级方案_WebDeck_v2.0.html` | `9612eb89a44bce072619e4de6ab48239befaf573ca8ad2011be69c11819b259b` |
| `广告策划机构FDE数据资产化升级方案_视觉设计合同_v2.0.json` | `9f6044dd19d7bddd722968380cae729353bcd3dfe9fa19a76a197d9768c34f06` |

## Missing Output Targets

- `广告策划机构FDE数据资产化升级方案_WebDeck_v2.0.pdf`
- `browser-qa.json`
- `evidence/`
- `previews/`
- `carrier-visual-evidence-v2.json`
- `artifact-manifest-v1.json`
- `qa-evidence-v1.json`
- `delivery-package-v1.json`

Every missing target must remain absent through approval and claim. Evidence and preview directories are separate missing targets, never a reused non-missing root directory target.

## Acceptance

- HTML and PDF contain exactly 43 pages; PDF size is 960×540 points.
- HTML, WebDeck, and PDF evidence each contains 43 unique page images.
- No mobile breakpoint changes print layout; no clipped visual well, footer, title, or safe-zone content.
- At least four visibly distinct layout families; no more than three consecutive identical layouts.
- Title line locks match actual browser and PDF rendering.
- Independent CQO review covers all 43 PDF pages and all 43 WebDeck pages, with P0=0 and P1=0.
- Six-dimension computed score is at least 90.
- `carrier-visual-evidence-v2`, `artifact-manifest-v1`, `qa-evidence-v1`, and `delivery-package-v1` bind the same run, artifact IDs, exact file hashes, page evidence, and reviewer receipt.
- New Canonical `validate-design` and `validate-release` both pass.

## Apply Discipline

Long rendering and review happen in `/private/tmp` before any Queue claim. Apply uses short, non-overlapping slices: existing files, PDF/browser QA, evidence directory, previews directory, and four receipt files. Each successful slice records an exact post-hash receipt.

## Exclusions

Downloads publication, AI course, Portable, Live, Current, memory, providers, installation, permission changes, deletion, sync, background execution, v7, and Agent Buddy remain excluded. After workspace acceptance, stop before the external Downloads A2 target.

