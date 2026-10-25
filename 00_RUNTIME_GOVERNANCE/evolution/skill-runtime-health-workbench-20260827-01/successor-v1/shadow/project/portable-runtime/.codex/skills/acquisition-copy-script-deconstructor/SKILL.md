---
name: acquisition-copy-script-deconstructor
description: Reverse-engineer, diagnose, score, and rebuild customer-acquisition copy with a four-lane system and five-step persuasion chain for expert IP, consulting, training, knowledge products, B2B services, and private-domain lead generation. Use when Codex needs to analyze an existing script, recover its persuasion logic, repair weak hooks or causal diagnosis, expose audience psychology without manipulation, generate a complete acquisition script, adapt it across channels, or design a matched CTA and lead handoff.
metadata:
  version: "1.1"
  maturity: "structural upgrade; empirical evaluation pending"
---

# Acquisition Copy Script Deconstructor

Build a verifiable acquisition system from raw copy. Keep source facts, inference, strategy, and generated wording separate. Never invent proof, credentials, outcomes, prices, scarcity, user reactions, or cases.

## Required Route

Use four lanes in order:

```text
Lane 0 Account foundation
-> Lane 1 Source copy and evidence
-> Lane 2 Paradox -> Diagnosis -> Formula -> Psychology -> CTA
-> Lane 3 Content goal -> User barriers/value -> Persuasion progression
```

Do not polish sentences before Lane 0 and Lane 1 are usable.

## Operating Modes

Choose the narrowest mode that satisfies the request. See `references/output-modes.md` for required inputs and outputs.

- `拆解审计`: recover the source structure, evidence, missing causal bridges, and score; do not rewrite a full script unless asked.
- `诊断修复`: preserve the existing position and repair the weak hook, diagnosis, formula, psychology, or CTA.
- `完整重构`: create a new end-to-end script only after Lane 0, evidence boundaries, and the desired handoff are usable.
- `渠道改编`: preserve the approved persuasion logic while adapting length, pacing, surface structure, and CTA to one channel.

If the user does not name a mode, infer it from the requested deliverable and state the choice in one line. Ask at most three decision-critical questions before final copy; otherwise proceed with a clearly marked framework or draft.

## Workflow

1. Decode Lane 0:
   - Identify operator identity, credibility boundary, offer, target audience, buying scene, channel, content goal, and desired next action.
   - Mark missing decision-critical facts as `待补充`.
2. Parse Lane 1:
   - Split the source into atomic statements.
   - Label user language, observable phenomenon, fact/case, mechanism, author judgment, action, and unsupported claim.
   - Record the source location, evidence source, claim risk, and treatment action. Do not upgrade a judgment into a fact.
3. Rebuild Lane 2:
   - `Paradox`: relevant counter-belief -> phenomenon -> psychology -> result -> contrast -> question.
   - `Diagnosis`: symptom -> behavior -> mechanism -> essential error -> cost -> likely conclusion.
   - `Formula`: name -> definition -> A/B distinction or <=3 steps -> example -> effect -> boundary -> immediate action.
   - `Psychology`: latent motive -> visible behavior -> self-justification -> correction -> warning.
   - `CTA`: closing judgment -> one action -> promised asset/outcome -> explicit next step.
4. Calibrate Lane 3:
   - Choose one primary content role and one conversion position.
   - State the audience's theme barrier, secondary comprehension barrier, and intended perceived value.
   - Verify the five progression jobs: stop, diagnose, give a handle, deepen to motive, hand off.
5. Map perception migration:
   - Move through `停留 -> 对号入座 -> 自我怀疑 -> 接受诊断 -> 看见抓手 -> 承认动机 -> 愿意行动`.
   - Assign one job to each sentence; remove repeats and bridge jumps.
6. Design the handoff:
   - Match CTA intensity to trust level.
   - Define keyword/action, promised asset, destination, qualification question, and follow-up route.
7. Draft, compress, score, and revise:
   - One judgment per paragraph and one job per sentence.
   - Score with `references/scorecard.md`; repair every failed gate before language polish.

## Scope and Handoff

This skill owns source-copy deconstruction, persuasion diagnosis, script reconstruction, and CTA-to-lead-handoff continuity.

- Use `content-strategy-master` when the offer, audience, buying scene, or market positioning is not yet defined.
- Use `ad-copywriter` after the structure passes the scorecard and the user needs channel-native wording, tone, titles, or variants.
- After selling logic and copy are approved, route requested still images to the matching generated-registry vertical (normally poster or ecommerce), then to `gpt-image-2-visual-engine`.
- Do not invent proof, cases, credentials, metrics, scarcity, audience reactions, or proprietary mechanisms to fill a Lane 0 or Lane 1 gap.

## Input Contract

Proceed with partial inputs, but show decision-critical gaps before final copy:

- Account/expert identity and credibility boundary
- Offer and delivery form
- Target audience, buying scene, and maturity stage
- Raw copy, topic, or user question
- Available proof and prohibited claims
- Channel, length, and tone
- Primary content goal
- Desired conversion action and promised asset

## Output Contract

Return these sections unless the user requests a narrower result:

1. `一句话诊断`
2. `Lane 0 账号底座`
3. `Lane 1 原文证据账本`
4. `Lane 2 五步结构拆解`
5. `Lane 3 内容策略校准`
6. `七级心理迁移`
7. `完整脚本`
8. `转化承接链`
9. `评分与修改清单`
10. `事实边界与待补充`

Use the table schema in `references/analysis-schema.md` for full audits. Apply the minimum output for the selected operating mode; do not force a full ten-section report for a narrow request.

## Decision Rules

- A paradox must challenge a real belief and remain explainable.
- Diagnosis attacks an incorrect model or behavior, never the reader's character.
- Formula must shorten execution distance; prefer one contrast or at most three steps.
- Psychology explains motive without mind-reading, shame, fear manipulation, or unsupported certainty.
- Public content earns recognition and trust; later stages qualify and close.
- CTA must be single, low-friction for cold traffic, and semantically continuous with the content promise.
- If evidence is missing, produce a framework or marked draft, not fabricated final claims.

## References

- Read `references/methodology.md` for the complete model, templates, channel adaptation, and anti-patterns.
- Read `references/analysis-schema.md` for the sentence-level audit and workbench.
- Read `references/scorecard.md` before approving or comparing scripts.
- Read `references/output-modes.md` before choosing a narrow deliverable or adapting an approved script across channels.
- Use `assets/framework-map.png` as the general operating overview; use `assets/framework-map-original-replica.png` only when the user requests the original-style visual framework.

## Quality Gate

Reject or revise when any condition is true:

- Lane 0 attracts an audience that the offer cannot serve.
- The hook is sensational but unrelated to a real audience belief.
- Diagnosis jumps from symptom to conclusion without a causal bridge.
- Formula is a slogan, catalog, or invented proprietary mechanism.
- Psychology assigns motives as facts or humiliates the reader.
- Proof is invented, vague, or stronger than the source.
- CTA asks for more commitment than the content has earned or promises an unrelated asset.
- The selected mode requires an input that remains decision-critical and unmarked.
