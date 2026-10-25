# Formal Content Layout Quality Repair — Fresh Successor Plan

Queue ID: `queue-452cddc6a91a3468dc5ae47a`  
Run ID: `run-20260817-layout-quality-recovery-successor`  
Source Audit ID: `audit-20260817-170000`  
Post-audit directory: `PAISHU-Codex-Global-Audit-20260817-170001`  
Action boundary: user-facing `A1` only  

The earlier summary digests `355e6a6262c3e69f749c198e8928eb154ab8d7db19e8c7604e86cc12b7dc1243` and `97db1f7997a4c4ca106ce27c6c3554e18553039275b82b623207fc91623370eb` have no persisted canonical JSON preimage and are not reused. The current Queue derives new plan and target-binding digests from the complete packets below.

## Findings

- `G15-FORMAL-CONTENT-VISUAL-QA-ENFORCEMENT` — actionable `approval_required` repair.
- `G01-CEO-AGENT-LIVE-RESOURCE-PARITY` — `manual_only`; no Live target or action is added.

## Exact A1 Targets And Current Pre-hashes

| Target | Current pre-hash |
|---|---|
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md` | `ae23e85254e3031293f7f79be2a46cd727841a125532d1c635a12a9e9bb3fafc` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md` | `e93da8b1476a03d2a02370b1eab26b2eed899f934042ad76d782e7761a17da97` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/design-spec.md` | `d6fb1f40b86f75e99e195901f59f152ef7c91680d27ce13944b61b4579e013e5` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/document-visual-design-contract.md` | `108bef993b5ef23e5714e2dbf17b6a221153990e8b2ca93db935c44b32f89226` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/references/carrier-visual-evidence-v2.schema.json` | `09ce6ca705bbf5c6087f35f3686aaf0a021411ad2137df6c3715bcd79fd2fc9d` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/scripts/validate_document_visual_design_contract.py` | `9bab20fa43cfb40aaa2cefad9d12df2800f4635fb8a93d874b45c08d790de334` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/paishu-content-file-design/tests/test_document_visual_design_contract.py` | `missing` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/layout-quality-repair-20260817/candidates/fde-v2` | `5e798f58fbed77fd6500ce256b646da32f900c707bfd17abd2b88659b2f31d0a` |
| `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/remediation/layout-quality-repair-20260817/candidates/ai-course-v3` | `missing` |

## Short-Lease Partition

1. `portable-schema-validator`: schema plus validator script.
2. `portable-tests`: one missing focused test file.
3. `portable-rules`: `SKILL.md` plus the three rule references.
4. `fde-workspace-candidate`: only the exact FDE candidate directory.
5. `ai-workspace-candidate`: only the exact AI candidate directory.

All five slices map user-facing A1 to persisted A3. Preparation and long rendering happen only in isolated `/private/tmp` directories before claim. Each claimed apply is a short, exact copy/patch plus post-hash verification. No two writers overlap.

## Portable Acceptance

- Schema has no duplicate JSON keys and rejects unknown or incomplete evidence.
- Validator opens real artifacts, computes SHA-256, derives actual page/slide counts, opens each evidence image, and binds every page to the artifact and render run.
- `producer_run_id` differs from `reviewer_run_id`.
- Per-page review proves P0=0 and P1=0; final six-dimensional computed score is at least 90.
- PPTX decks longer than ten slides enforce at least four layout families, no more than three consecutive identical layouts, and no dominant body layout above 40% without a reviewed exception.
- `artifact-manifest-v1`, `qa-evidence-v1`, and `delivery-package-v1` cross-bind the same run, artifact ID, artifact SHA, and evidence-set SHA.
- Positive fixtures pass. Missing/tampered artifacts or evidence, count mismatch, self-review, open P0/P1, low score, clipping/blank/contrast failure, repeated layout, and B+ receipt mismatch all fail.

## FDE Candidate Acceptance

- Source hashes remain unchanged; no write to Downloads.
- The candidate contains repaired Web Deck and PDF, exactly 43 PDF pages and 43 formal preview images.
- Screen/mobile CSS cannot alter print layout; every page retains its visual well, footer, and safe zone with no bottom clipping.
- Real title-line locks and at least four visible layout families pass independent review.
- `carrier_qa`, visual evidence v2, P0/P1=0, computed score at least 90, and the three B+ receipts are current and cross-bound.

## AI Candidate Acceptance

- No formal third version is published and no retained version is deleted.
- Candidate contains native editable PPTX and Web Deck with exactly 34 slides each.
- P34 title and closing line do not collide; page prototypes and visual rhythm are materially varied while approved content remains locked.
- Native shapes, charts, and approved local assets are preferred. Any new static-image need stops for Root-controlled built-in GPT-Image-2 execution; code-rendered image substitution is forbidden.
- PPTX to PDF to 34 images and Web Deck to 34 screenshots pass independent review with P0/P1=0, computed score at least 90, visual evidence v2, and cross-bound B+ receipts.

## Explicit Exclusions

External FDE publish, Live, Current, memory, provider calls, installation, permissions, synchronization, deletion, background execution, AI v1 deletion, formal AI v3 publication, and overwriting old deliverables are excluded. The Queue must stop before any A2 target.

