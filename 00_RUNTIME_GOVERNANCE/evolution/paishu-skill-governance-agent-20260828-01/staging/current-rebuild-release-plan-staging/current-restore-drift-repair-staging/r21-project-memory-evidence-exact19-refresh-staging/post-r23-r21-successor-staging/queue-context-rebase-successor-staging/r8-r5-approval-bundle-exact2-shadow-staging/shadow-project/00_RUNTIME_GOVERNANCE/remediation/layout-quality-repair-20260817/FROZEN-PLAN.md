# Formal Content Layout Quality Repair — Frozen Plan

Queue ID: `queue-452cddc6a91a3468dc5ae47a`  
Audit ID: `audit-20260817-150000`  
Finding ID: `G15-FORMAL-CONTENT-VISUAL-QA-ENFORCEMENT`  
Audit artifact-set status: strict seven-artifact validation passed  
Primary mode: `REMEDIATE`  
Current authority: user-facing A1 only; external FDE publish remains A2  

## 1. Frozen Scope

This transaction may do only the following:

1. Repair the Canonical Portable formal-file release gate so it verifies real artifacts and real page evidence instead of trusting declarations.
2. Build a workspace-local FDE v2 candidate from the approved existing HTML/PDF/contract line, then independently inspect all 43 pages.
3. Build a workspace-local AI-course v3 candidate and independently inspect all 34 slides; do not publish it as a third retained version until the exact v1 deletion is separately authorized.
4. Keep Event v7 optimization and Agent Buddy render-first review as explicit residual stages; do not claim they are repaired in this transaction.

No Live mirror, Current rebuild, provider call, Kimi send, GPT-Image-2 generation, deletion, overwrite, login, permission change, or external publish is authorized by this plan.

## 2. Exact Targets And Frozen Pre-hashes

### Slice `portable-quality-gate` — user-facing A1 / persisted A3

| Exact target | Pre-hash |
|---|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md` | `ae23e85254e3031293f7f79be2a46cd727841a125532d1c635a12a9e9bb3fafc` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md` | `e93da8b1476a03d2a02370b1eab26b2eed899f934042ad76d782e7761a17da97` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/design-spec.md` | `d6fb1f40b86f75e99e195901f59f152ef7c91680d27ce13944b61b4579e013e5` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/document-visual-design-contract.md` | `108bef993b5ef23e5714e2dbf17b6a221153990e8b2ca93db935c44b32f89226` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/carrier-visual-evidence-v2.schema.json` | `missing` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/scripts/validate_document_visual_design_contract.py` | `b27400f623b04fea9b4bb0940151e253d071c921cf4a3db0575cd0d2703c6f52` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/tests/test_document_visual_design_contract.py` | `13df2e90b2aa25b756846fcb2c4d48e67b17381ee40377229d85e0d2bef3c9ba` |

Compensation scope: if any focused test or post-hash check fails, stop and restore only these seven targets to their frozen pre-state; do not touch Live or Current.

### Slice `fde-workspace-candidate` — user-facing A1 / persisted A3

| Exact target | Pre-hash |
|---|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/layout-quality-repair-20260817/candidates/fde-v2` | `missing` |

Source lineage is frozen read-only:

- HTML SHA-256 `99e6b676de468fba9dc735da711a3deb75e186bbaa1a351e432baf56ecd8e69b`
- PDF SHA-256 `360b8d7dff14394b6cbaef271f418a046f6d8bd8a4a4f9f887c3b003251e046c`
- visual contract SHA-256 `3e554673f817f48c8b18830a0fefd598a53e15f48242f5245315b967959e182d`

Compensation scope: remove only the unpromoted candidate directory if candidate generation fails; do not change the source or external delivery directory.

### Slice `ai-course-workspace-candidate` — user-facing A1 / persisted A3

| Exact target | Pre-hash |
|---|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/layout-quality-repair-20260817/candidates/ai-course-v3` | `missing` |

Source lineage is frozen read-only:

- current Web Deck SHA-256 `33b0fa7e460c4211419b13922e59ddc8a3b675893dc090dbb7509dbfa613d21a`
- current PPTX SHA-256 `234294531ef0dd01de3cc0fd6a74ab3989f2cdb365aaa6431614cbc9903849c8`
- current design contract SHA-256 `7ba9c3b8ba4fe20542b026bbb5fdcf26dbaa19b08e3046dcf5c7b2905c46e47e`
- current 34-page preview-set SHA-256 `7f7bfdd6f83bf417cdfa151dabfae7e04cf7efa1c4d3f9b5813d25b2eca91d6b`

Compensation scope: remove only the unpromoted candidate directory if generation fails; do not change the retained v1 or v2 directories.

### Slice `fde-external-publish` — user-facing A2 / persisted A4

| Exact target | Pre-hash |
|---|---|
| `/Users/hinchamtsang/Downloads/Codex-Agent/输出/内容成品/2026-08-17_广告策划机构FDE数据资产化升级方案-v2.0` | `missing` |

This slice is `waiting_approval` and additionally needs Host/platform filesystem permission. It may copy only an already passing workspace candidate into this exact new directory. It may not overwrite the original 2026-08-14 directory.

## 3. Mechanism Acceptance

The repaired validator must derive the release verdict and reject all of these cases:

- artifact path missing, empty, symlinked, unreadable, or SHA mismatch;
- page evidence missing, duplicate, undecodable, tampered, dimensionally invalid, or not bound to the current artifact hash;
- actual page/slide count differs from contract or evidence coverage;
- producer and reviewer run IDs are equal;
- any P0 or P1 page finding remains open;
- quality score below 90 or a hard failure derived from evidence;
- PPTX with more than 10 pages has fewer than four layout families, more than three consecutive equal layouts, or one body layout above 40% without an independently reviewed exception;
- B+ `artifact-manifest-v1`, `qa-evidence-v1`, and `delivery-package-v1` hashes do not cross-bind the same run and artifact;
- PDF, DOCX, PPTX, HTML, or Web Deck declares success without its carrier-native real-render evidence.

Positive release requires real ordinary files, computed hashes, exact page coverage, independent reviewer evidence, P0=0, P1=0, computed score at least 90, and carrier-specific structural checks.

## 4. FDE Candidate Acceptance

- Preserve 43 pages and approved visible content.
- Print CSS must keep the intended 16:9 composition and must not inherit the mobile single-column breakpoint.
- P01–P43 must retain complete visual wells, footers, and safe zones; no bottom clipping.
- At least cover, problem, architecture, process, timeline, matrix, comparison, data, and closing page families must be visibly distinct; no more than three consecutive equal layouts.
- Actual title line breaks must match the frozen title locks.
- Web Deck navigation, focus, overview, reduced motion, and export-chrome exclusion must pass in a real browser.
- PDF must be rebuilt and all 43 pages rasterized and independently reviewed.

## 5. AI Course Candidate Acceptance

- Preserve 34 slides and shared visible content across PPTX and Web Deck.
- P34 must use a true frozen line lock; the closing rule must sit below the measured title bounding box with no intersection.
- Add real layout signatures and visible narrative variation; no more than three consecutive equal layouts.
- PPTX must remain natively editable. Any still-image generation, if later needed, must use only the GPT-Image-2 chain and needs a separately available built-in image surface.
- Execute `PPTX -> PDF -> 34 page images` and 34 browser screenshots, then inspect every page.
- Add the B+ manifest, QA evidence, and delivery package receipts with cross-bound hashes.

Publication to `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/PPT与演示/AI课程重组课件_能力增长UI-v3.0/` is blocked until the owner separately authorizes deletion of exact retained v1 path `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/PPT与演示/AI课程重组课件_20260814/`; the current v2 directory remains preserved.

## 6. Residual Stages

- Event v7: keep source content hash fixed; later reuse the existing empty v8 directory, raise principal text to 20–28pt, reduce continuous table layouts, diversify action visuals, and rerun all 76 pages. No change in this transaction.
- Agent Buddy: render every DOCX page first; decide whether to reflow only after current visual evidence exists. No change in this transaction.

## 7. Authority Boundaries

- A1 currently covers the three workspace-local slices only.
- A2 is still required for the exact external FDE publish target, Live synchronization, Current rebuild, deletion, provider actions, or permission changes.
- A passing candidate or plan never grants A2 or platform permission.

