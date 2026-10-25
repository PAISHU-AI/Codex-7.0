# Rebased Diff Summary: `paishu-content-file-design`

- Current Portable target: `portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md`
- Current Portable SHA-256: `sha256:c109a2bf0840033222922b2fa953b1a180e14a7a6bf3e9feac624620e6a0cbfa`
- Phase 3 candidate SHA-256: `sha256:0503613218fa2e34b3a3ed1dc0101eff6987b70a837f15636c21e93a920aab71`
- Rebased candidate path: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase5-rebased-candidates/candidate/skills/paishu-content-file-design/SKILL.md`
- Rebased candidate SHA-256: `sha256:fb158884c5eecbc5f9044c65be017e5ca891e606bd80977b6fbb8ef00bd79e73`
- Decision: `rebased_candidate_generated_waiting_a2`
- Current target ordered subsequence of candidate: `true`
- References inspected:
  - `portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md` (`sha256:f8b73e3b9db65ba66c3f6f0ce61267dd310b8b097b007821d2ac9c12d1a6a593`)
  - `portable-runtime/.codex/skills/paishu-content-file-design/references/document-visual-design-contract.md` (`sha256:ab3c30f2539fbf13245ccce5264b3e65cb71e1a92affc0be6ce7125ea1a1fc2e`)
- Preserved governance: final-output-rule authority, document visual design contract, cross-format contract, PPTX standard layout, PPTX visual enrichment, scripts/validator references, per-page PDF and PPTX QA.

## Absorbed Missing Rule

- Explicit `pdfinfo` / equivalent metadata inspection before raster QA, preserving current Portable final-output-rule and design-contract governance.

## Diff From Current Portable To Rebased Candidate

```diff
--- portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md
+++ 00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase5-rebased-candidates/candidate/skills/paishu-content-file-design/SKILL.md
@@ -113,6 +113,7 @@
 - Internal trace removal check.
 - Page-type visual strategy, asset-to-claim fit, and the editable source layer check for PPTX/HTML/PDF visual outputs.
 - Frozen document visual design contract validation, requested-carrier scores `>=85`, and zero hard failures.
+- PDF metadata check: run `pdfinfo` or an equivalent local metadata inspector before raster QA to confirm A4 or specified paper dimensions and page count; metadata inspection does not replace per-page raster QA.
 - PDF per-page raster QA when PDF is requested.
 - PPTX-to-PDF-to-all-page-image QA when PPTX is requested; spot checks are insufficient.
 - PPTX visual enrichment QA when PPTX is requested: beautification stage, asset budget, realistic GPT-Image-2 pipeline, image slot policy, no-text image boundary, factual-integrity boundary, editable layer preservation, and all-slide preview.
```
