# Diff Summary: `skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`

- Live source: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/review/same-path-conflict-variants/live/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`
- Portable source: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/review/same-path-conflict-variants/portable/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`
- Candidate: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase3-manual-candidates/candidate/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`
- Live SHA-256: `sha256:d2e5554d21ba6eb658b388400394133adf1676e5e3cbf6a456b6e33b27e92a50`
- Portable SHA-256: `sha256:6d4e0e4f900b6d286cb26e8c8ba7060e7ce4b3fce63cb878b29e9b9726972d38`
- Candidate SHA-256: `sha256:d2e5554d21ba6eb658b388400394133adf1676e5e3cbf6a456b6e33b27e92a50`
- Mutation authority: `false`
- Apply permission: not granted by this file

## Manual Merge Decision

Candidate uses the Live variant after full-text review because the changed lines tighten or fill current delivery gates while preserving the Portable file structure, frontmatter, use boundary, procedure sections, pitfalls, and verification checklist intent.

## Absorbed Current Rules

- Adds the current WeChat article length rule: `3,000字起、高密度判断优先` supersedes the older 2,000-3,000 range unless the user changes it.
- Tightens HTML/DOCX visible-text parity: order comparison must pass; failures require concrete differences, repair, and rerun before reporting parity as passed.

## Portable To Candidate Diff

```diff
--- portable/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md+++ candidate/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md@@ -12,7 +12,7 @@ ## Inputs and first checks
 
 1. Read the project-root `AGENTS.md` and the relevant automation memory before drafting.
-2. Determine the latest article number, prior issue’s ending, requested carrier(s), and whether visible text is locked.
+2. Determine the latest article number, prior issue’s ending, requested carrier(s), whether visible text is locked, and the newest applicable length rule. For the current series, treat “3,000字起、高密度判断优先” as superseding an older 2,000–3,000 range unless the user changes it.
 3. Run `paishu-kb health`; search `paishu-global-v2` only as a locator, then read the cited `knowledge-retrieval/` source files.
 4. Resolve Codex paths before use. If `$CODEX_HOME` is unavailable or unexpanded, use the known absolute `/Users/hinchamtsang/.codex/...` path.
 
@@ -59,7 +59,7 @@ 1. Project-root `AGENTS.md`, automation memory, and source files were read.
 2. Article number and topic progress from the previous issue without duplication.
 3. Facts are source-backed; missing evidence remains marked rather than fabricated.
-4. HTML and DOCX visible text match the same source body.
+4. HTML and DOCX visible text match the same source body and their visible-text order comparison passes. If it fails, print the concrete differences, repair the carrier, and rerun it; do not report parity as passed.
 5. HTML semantic checks and DOCX ZIP/XML/text checks passed.
 6. DOCX visual QA either passed page by page or is clearly reported as incomplete with the reason.
 7. No automation deployment or persistent-state change occurred without authorization.
```

## Live To Candidate Diff

```diff
# no diff: candidate bytes equal reviewed Live variant
```
