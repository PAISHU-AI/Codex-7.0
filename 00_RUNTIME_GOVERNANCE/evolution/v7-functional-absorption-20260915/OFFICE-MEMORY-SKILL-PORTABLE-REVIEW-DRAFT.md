---
name: office-creative-paishu-execution-layer
description: Historical memory compatibility note for PAISHU content-execution standards selected by the user or an active project rule; current registered Skills and verified project knowledge remain the execution authority.
argument-hint: "[deliverable-or-path] [create|edit|qa]"
user-invocable: false
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
---

# PAISHU Content-Execution Standards — historical memory note

## When to use

Use this memory note only when the user or an active project rule selects the PAISHU content-execution standards. In this workspace, the registered knowledge README selects the standards for PAISHU Office / Creative content. Current registered Skills and project rules own routing and execution; this note does not create a second route or a default for unrelated client projects.

Typical triggers: “apply PAISHU content-execution standards,” “将这两份内容练成知识库,” or an explicitly selected project rule for an article, report, PPT copy, deck, proposal, poster, HTML page, social post, briefing, white paper, speech, document polish, or office/creative QA.

Do not use this note as a substitute for live domain verification on factual, legal, financial, medical, policy, current-market, or compliance claims.

## Inputs / context to gather

1. Identify the deliverable type and whether the task is `create`, `edit`, or `qa`.
2. Check whether the user or project already provided a stronger brand/style/output rule.
3. Confirm whether the task needs writing only, visual/file-design only, or both.
4. Confirm the user/project has selected these standards and identify whether the output is PAISHU-branded or another project with an explicit adoption of the standards.
5. Check whether the task is final or near-final content production and therefore must pass the local knowledge gate.
6. Check whether the task contains claims that require live authoritative verification.

## Procedure

1. Confirm selection, then route and style.
   - Use the relevant professional skill for the deliverable domain first.
   - Apply these standards only after confirming they are selected for this task.
2. Verify and load the current selected project sources.
   - Knowledge entry: `knowledge-retrieval/10_GOVERNANCE/paishu-content-execution-standards/README.md`.
   - Visual/file-design execution reference: `portable-runtime/.codex/skills/paishu-content-file-design/references/design-spec.md`.
   - Writing/text-style execution reference: `portable-runtime/.codex/skills/paishu-content-asset-guidelines/references/article-style-writing-guidelines.md`.
   - Outside this workspace, resolve the current project's verified sources; if they are unavailable, report the source gap instead of assuming these paths exist.
3. Respect override order.
   - Newer explicit user instructions override this skill.
   - Project/client brand requirements override PAISHU defaults for non-PAISHU outputs.
   - Keep the PAISHU execution discipline even when the brand is different: clear judgment, evidence boundaries, readable structure, no AI traces, and clean final QA.
4. Run the local knowledge gate before final content.
   - For final or near-final Office / Creative content, identify the subject/categories and search related material under the current project's registered knowledge root, beginning with `knowledge-retrieval/` when it owns the subject.
   - If relevant local knowledge exists, read it before drafting the final content.
   - If no related local knowledge exists, ask the user to submit source material before producing the final content.
5. Choose the writing route.
   - Default to `01 咨询论断体` when the user did not specify a style.
   - Route by intent when needed: `02 科技简练体`, `03 杂志编辑体`, `05 文人书卷体`, `08 公文简报体`, `09 轻盈种草体`, `10 深度长文体`.
   - Put the core judgment on the first screen.
6. Adapt by carrier.
   - PPT copy: one page, one judgment; title within 18 Chinese characters; 3-5 short body points.
   - Social posts: one hook, short paragraphs, one memory point each.
   - Speeches: oral rewrite, shorter sentences, pauses, and concrete actions.
7. Apply visual/file-design defaults when presentation matters.
   - If the output is PAISHU-branded and needs full design execution, also use `paishu-content-file-design`.
   - When both text and visual systems are active, align the writing style number with the visual/style recipe number when feasible.
8. Handle evidence and uncertainty correctly.
   - Separate facts, assumptions, inferences, and recommendations.
   - Add verification markers like `【需核实数据来源】` when the fact base is incomplete.
   - Perform live verification when the claim type requires it.
9. Clean and deliver.
   - Remove placeholders, AI voice, outline residue, TODOs, version notes, internal comments, and unreplaced variables.
   - For external delivery, include the right signature/copyright when appropriate.

## Efficiency plan

1. Resolve override order before doing heavy writing or formatting work.
2. If the task is final or near-final content, resolve the knowledge gate before drafting heavily; stop early and ask for source material when `knowledge-retrieval/` has no relevant entry.
3. Decide early whether the task is writing-only, visual-only, or both; do not load the full design path unnecessarily.
4. Reuse `01 咨询论断体` unless another style is clearly a better fit.
5. For QA runs, inspect only the first screen, one dense middle section, and the ending before widening the pass.
6. If the task is PAISHU-branded and design-heavy, hand off visual defaults to `paishu-content-file-design` instead of duplicating its full checklist here.

## Pitfalls and fixes

- Symptom: a non-PAISHU deliverable gets forced into PAISHU branding.
  - Likely cause: execution discipline and brand defaults were conflated.
  - Fix: keep client/project brand requirements, but retain PAISHU structure, evidence, and QA discipline.
- Symptom: the draft sounds polished but unsupported.
  - Likely cause: style rules were applied without evidence boundaries.
  - Fix: separate facts from assumptions and add live verification or verification markers.
- Symptom: final content is drafted quickly but misses known project facts or source material.
  - Likely cause: the local knowledge gate was skipped.
  - Fix: search the current project's registered knowledge root first and ask the user for source material when no relevant entry exists.
- Symptom: PPT or social copy is too long and reads like an article dump.
  - Likely cause: carrier adaptation was skipped.
  - Fix: rewrite for the carrier instead of pasting article paragraphs directly.

## Verification checklist

1. The user or project explicitly selected the PAISHU content-execution standards for this task.
2. A stronger user/project style rule does not override this skill.
3. The correct professional skill or task domain route was used first.
4. The chosen writing style is explicit; default is `01 咨询论断体` if unspecified.
5. The first screen states the core judgment.
6. If the content is final or near-final, the `knowledge-retrieval/` search was done and either relevant local knowledge was used or the user was asked for source material.
7. Facts, assumptions, and recommendations are clearly separated where needed.
8. Claim-heavy sections were live-verified or marked with verification placeholders.
9. No AI traces, placeholders, or internal residue remain.

<!-- PAISHU_META updated_at=2026-09-16T01:05+08:00 last_verified_at=2026-09-16T01:05+08:00 authority_scope=portable source_hash=sha256:0db88ed274ddc4e3ce4f61bc0ad03e4b5993471e08c9f09791c9947e4fbcb8d8 freshness_status=intake-candidate supersedes=office-creative-route-default-memory-note -->
