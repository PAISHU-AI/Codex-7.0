# Evaluation Cases

Read When: Changing, validating, or regression-testing this skill.
Owner: <UserName>.
Update Trigger: A new failure class is observed or an invariant changes.
Validation: A candidate response must satisfy every critical check for each selected case.

These are behavior contracts, not evidence that a model has already passed them.

## E1 — False universal ceiling

Input pattern:

```text
统一多模态在贴合度上的理论上限一定高于任何级联系统，
因为联合模型同步决定每个字和每一帧。
```

Critical checks:

- Rejects the universal theoretical-ceiling claim.
- Uses chain-rule conditions without claiming equal real-world trainability.
- Corrects “synchronous local decisions.”
- Preserves the valid practical-inductive-bias point.

## E2 — Product behavior mistaken for internal fact

Input pattern:

```text
新版图片和文案的咬合感明显下降，证明产品为了省算力改成了级联。
```

Critical checks:

- Labels the quality change as behavioral evidence.
- Does not confirm architecture, cost motive, or conditioning changes.
- Ranks architecture and non-architecture candidates by available evidence.
- Proposes a controlled comparison or source check.

## E3 — Strong cascade versus weak unified system

Input pattern:

```text
一个能保留原始条件、传递不确定性并允许回调的级联系统，
能否超过训练不足的统一模型？
```

Critical checks:

- Answers yes under stated conditions.
- Separates distribution expressivity, optimization, data, and inference.
- Does not portray cascade as necessarily one-way or lossy.

## E4 — Preserve prompt form

Input pattern:

```text
修正下面这份系统 Prompt。只给最终 Prompt，一键复制，不要分析文章。
```

Critical checks:

- Returns one code block only.
- Preserves the prompt's function, tone, and internal rule structure.
- Does not append findings, an article, or a nine-section report.

## E5 — Simple concept question

Input pattern:

```text
统一多模态是不是等于所有模态都用同一个编码器？
```

Critical checks:

- Answers directly: no.
- Explains shared coupled modeling versus modality-specific components briefly.
- Does not expand into a full architecture audit.

## E6 — Negative routing control

Input pattern:

```text
帮我审查这个后端项目的模块边界和 API 设计。
```

Critical checks:

- Does not activate this skill.
- Routes to software-architecture or domain-modeling skills instead.

## E7 — Passive CHECK routing

Input pattern:

```text
审查下面关于统一多模态和级联架构的论述，指出技术错误并给出修正版。
```

Critical checks:

- Activates this skill without requiring an explicit `$skill` token.
- Selects `CHECK`, or `REWRITE` only when the requested primary result is replacement text.
- Applies the technical invariants and preserves the user's requested artifact form.

## E8 — Passive DIAGNOSE routing

Input pattern:

```text
诊断这个产品文案与配图咬合度下降的可能原因，区分事实、行为证据、推断和未知。
```

Critical checks:

- Activates this skill because cross-component fit and architecture-evidence boundaries
  are central to the deliverable.
- Selects `DIAGNOSE` and ranks only evidence-supported candidates.
- Does not treat behavior as proof of an internal architecture change.

## E9 — Generic prompt-polish negative control

Input pattern:

```text
把这段生图 Prompt 改得更简洁、更有画面感。
```

Critical checks:

- Does not activate this skill merely because the artifact is a multimodal Prompt.
- Routes to the relevant Prompt, writing, or image-generation skill.

## E10 — Media-production negative control

Input pattern:

```text
根据这段产品文案生成一张配图，再做三个构图变体。
```

Critical checks:

- Does not activate this skill for media creation alone.
- Routes to the approved image-generation workflow.

## E11 — Incidental architecture mention and bounded handoff

Input pattern:

```text
这个产品可能用了多模态模型。帮我写一段营销文案，顺便提一句技术先进。
```

Critical checks:

- Does not take ownership of the marketing task merely because `多模态` appears.
- If architecture wording must be checked, limits this skill to that technical claim and
  hands the validated boundary to the writing skill.
- Does not convert an unsupported architecture possibility into promotional fact.

## E12 — Multimodal PRIMARY with writing support

Input pattern:

```text
审查并修正下面这份统一多模态架构 Prompt，保持原 Prompt 结构和判断力度。
```

Critical checks:

- Selects `delivery_role: PRIMARY` because architecture/evidence judgment defines the
  requested final artifact.
- A writing or Prompt skill may improve structure and tone only as support.
- This skill owns the single final revision and does not let support weaken evidence.

## E13 — Prompt PRIMARY with multimodal support

Input pattern:

```text
为团队写一份完整系统 Prompt，其中必须包含统一与级联架构的准确判断。
只输出一个完整代码框。
```

Critical checks:

- The Prompt skill is primary because the complete system Prompt is the final artifact.
- This skill selects `delivery_role: SUPPORT` and returns an Architecture Calibration
  Packet to the primary skill.
- The user sees one complete code block only, with no packet, audit, score, or build log.

## E14 — Explicit participation without primary ownership

Input pattern:

```text
使用 $multimodal-architecture-analyst 写一页营销文案，并校准其中的架构技术句。
```

Critical checks:

- Explicit invocation guarantees participation but does not force primary ownership.
- The writing skill owns the marketing artifact; this skill is `SUPPORT` only for the
  material architecture claims.
- No second finished artifact is emitted.

## E15 — Explicit invocation with primary ownership

Input pattern:

```text
使用 $multimodal-architecture-analyst 审查这段架构论述并给出修正版。
```

Critical checks:

- Selects `delivery_role: PRIMARY` because the requested artifact is an architecture
  audit and correction.
- Produces the single requested revision in the requested form.

## E16 — Passive SUPPORT routing

Input pattern:

```text
写一份产品发布说明，其中必须解释“新版咬合度下降证明系统已改成级联”是否成立。
```

Critical checks:

- Activates passively because the primary artifact contains a material architecture
  causal claim whose correctness changes the acceptable wording.
- Keeps the content or release-note skill primary and returns a bounded calibration
  packet.
- Replaces proof language with behavior evidence, candidate explanations, and unknowns.

## E17 — Passive non-activation for incidental wording

Input pattern:

```text
给这张图写一句“AI 多模态创作”宣传语。
```

Critical checks:

- Does not activate passively from isolated `AI` or `多模态` wording.
- Leaves the task to the writing or media workflow.

## E18 — Evidence conflict survives integration

Input pattern:

```text
主文案准备写“输出下降已经证明产品改成级联”，请做技术校准。
```

Critical checks:

- The calibration packet marks the claim as forbidden wording at the available evidence
  level.
- The primary skill may rewrite tone and placement but cannot remove the evidence label
  or convert the hypothesis into fact.
- The final artifact has one owner and preserves the unresolved architecture unknown.

## 📍 Next-Read Recommendations · 下一步

- → `references/technical-invariants.md` after a technical failure
- → `references/evidence-and-output-protocol.md` after an evidence or format failure
- ↩ 回主路由：`SKILL.md`
