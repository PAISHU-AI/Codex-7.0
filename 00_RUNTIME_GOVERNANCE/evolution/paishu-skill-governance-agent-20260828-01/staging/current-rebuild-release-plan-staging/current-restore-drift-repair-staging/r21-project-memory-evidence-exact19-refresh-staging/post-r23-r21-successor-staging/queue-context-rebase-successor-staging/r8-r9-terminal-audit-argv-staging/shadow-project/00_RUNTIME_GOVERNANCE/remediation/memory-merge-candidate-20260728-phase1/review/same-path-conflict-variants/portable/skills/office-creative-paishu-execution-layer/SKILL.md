---
name: office-creative-paishu-execution-layer
description: Apply the default PAISHU execution layer for Office / Creative Route deliverables such as articles, reports, decks, posters, HTML pages, briefs, or social content, unless the user gives a newer explicit style or brand override.
argument-hint: "[deliverable-or-path] [create|edit|qa]"
user-invocable: true
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
---

# Office / Creative Route PAISHU Execution Layer

## When to use

Use this skill when the task is an Office / Creative Route content deliverable and the user did not provide a newer explicit style, brand, legal, or project-specific output standard.

Typical triggers: article, report, PPT copy, deck, proposal, poster, HTML page, social post, briefing, white paper, speech, document polish, or office/creative QA.

Do not use this skill as a substitute for live domain verification on factual, legal, financial, medical, policy, current-market, or compliance claims.

## Inputs / context to gather

1. Identify the deliverable type and whether the task is `create`, `edit`, or `qa`.
2. Check whether the user or project already provided a stronger brand/style/output rule.
3. Confirm whether the task needs writing only, visual/file-design only, or both.
4. Identify whether the output is PAISHU-branded or a non-PAISHU project that still needs the route-level execution discipline.
5. Check whether the task is final or near-final content production and therefore must pass the local knowledge gate.
6. Check whether the task contains claims that require live authoritative verification.

## Procedure

1. Route first, style second.
   - Use the relevant professional skill for the deliverable domain first.
   - Then apply the PAISHU execution layer as the output standard.
2. Load the two source layers.
   - Visual/file-design layer: `/Users/hinchamtsang/GPT Codex PAISHU HONE /office-creative-skills/PAISHU内容文件设计规范_AI执行指令.md`.
   - Writing/text-style layer: `/Users/hinchamtsang/GPT Codex PAISHU HONE /office-creative-skills/PAISHU文章风格创作指南_AI执行指令.md`.
3. Respect override order.
   - Newer explicit user instructions override this skill.
   - Project/client brand requirements override PAISHU defaults for non-PAISHU outputs.
   - Keep the PAISHU execution discipline even when the brand is different: clear judgment, evidence boundaries, readable structure, no AI traces, and clean final QA.
4. Run the local knowledge gate before final content.
   - For final or near-final Office / Creative content, identify the subject/categories and search related material under `/Users/hinchamtsang/GPT Codex PAISHU HONE /knowledge-retrieval/`.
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
- Symptom: an office/creative task gets blocked because an older note said the design spec was PAISHU-only.
  - Likely cause: the local design-skill boundary was mistaken for the route-level execution rule.
  - Fix: use this skill for route-level defaults and keep `paishu-content-file-design` for PAISHU-branded design work.
- Symptom: final content is drafted quickly but misses known project facts or source material.
  - Likely cause: the local knowledge gate was skipped.
  - Fix: search `/Users/hinchamtsang/GPT Codex PAISHU HONE /knowledge-retrieval/` first and ask the user for source material when no relevant entry exists.
- Symptom: PPT or social copy is too long and reads like an article dump.
  - Likely cause: carrier adaptation was skipped.
  - Fix: rewrite for the carrier instead of pasting article paragraphs directly.

## Verification checklist

1. A stronger user/project style rule does not override this skill.
2. The correct professional skill or task domain route was used first.
3. The chosen writing style is explicit; default is `01 咨询论断体` if unspecified.
4. The first screen states the core judgment.
5. If the content is final or near-final, the `knowledge-retrieval/` search was done and either relevant local knowledge was used or the user was asked for source material.
6. Facts, assumptions, and recommendations are clearly separated where needed.
7. Claim-heavy sections were live-verified or marked with verification placeholders.
8. No AI traces, placeholders, or internal residue remain.
