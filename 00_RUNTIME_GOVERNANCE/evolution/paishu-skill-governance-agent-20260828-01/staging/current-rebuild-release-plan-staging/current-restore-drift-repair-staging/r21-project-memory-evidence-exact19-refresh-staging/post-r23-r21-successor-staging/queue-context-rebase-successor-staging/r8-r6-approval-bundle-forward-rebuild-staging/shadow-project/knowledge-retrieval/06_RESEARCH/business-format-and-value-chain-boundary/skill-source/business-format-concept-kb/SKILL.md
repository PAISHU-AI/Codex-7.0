---
name: business-format-concept-kb
description: >-
  Explain, distinguish, classify, and correct the Chinese business concept “业态”
  without confusing operating format with upstream, midstream, or downstream value-chain
  position. Use for questions about business formats, new formats, format elements, or
  comparisons such as physical retail versus livestream ecommerce. Do not use as a source
  for current market data, company performance, policy, or unsupported industry facts.
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# Business Format Concept KB

Use this Skill to explain and apply the controlled PAISHU definition of “业态”. Its central guardrail is:

> Value-chain position tells where value is created or transferred; business format tells how an organization combines customers, offerings, operations, service, transactions, and space or channels to conduct business.

## Supported modes

- `DEFINE`: explain what 业态 means in precise and plain language.
- `DISTINGUISH`: separate 业态 from upstream/midstream/downstream or another explicitly defined concept.
- `CLASSIFY`: analyze a supplied business description and identify its chain position and format independently.
- `EVOLVE`: explain whether a change is format evolution, chain-position expansion, both, or still uncertain.
- `CORRECT`: repair text that incorrectly uses 业态 as a synonym for a value-chain link.

## Deterministic workflow

1. Identify the object being discussed and the evidence actually supplied.
2. Determine value-chain position separately: where does the object participate in value creation, processing, distribution, or sale?
3. Determine business-format elements separately: whom it serves, what it offers, how it operates, sells, serves, transacts, and delivers, and through what space or channel.
4. State the result using both axes. Never infer one axis only from the label on the other.
5. If evidence is incomplete, list the missing facts and stop before assigning a definitive format name.
6. When provenance matters, disclose that the controlled definition comes from the project knowledge asset, while any current external facts require separate verification.

## Required reads

- For every task, read [Concept and boundaries](references/concept-and-boundaries.md).
- For classification, comparison, evolution, or correction, also read [Analysis protocol](references/analysis-protocol.md).
- For any claim about where the definition came from, read [Source attribution](references/source-attribution.md).
- Before modifying this Skill or checking its behavior, read [Evaluation cases](references/evaluation-cases.md).

## Mode routing

| User intent | Minimum reads | Required output |
|---|---|---|
| “业态是什么” | concept and boundaries | definition + plain-language explanation + one example |
| “业态和上下游有什么区别” | concept + analysis protocol | two-axis comparison + corrected wording |
| “这个业务是什么业态” | concept + analysis protocol | evidence table + chain position + format + uncertainty |
| “这是不是新业态” | concept + analysis protocol | changed elements + format/chain distinction + verdict |
| “这段话把业态说错了吗” | concept + analysis protocol + attribution when needed | finding + reason + corrected sentence |

## Answer contract

Lead with a direct conclusion. A complete answer should normally contain:

1. `链条位置`：上游、中游、下游，或证据不足；
2. `业态判断`：目标客户、供给、经营、服务、交易与空间/渠道组合；
3. `二者关系`：说明它们为何可以同时成立，而非互相替代；
4. `证据与缺口`：只使用用户材料或已核验来源；
5. `必要纠错`：把误用的“业态”改为“产业链环节”“业务环节”或其他准确术语。

For a simple definition question, compress this to two or three clear paragraphs. Do not force a table when prose is clearer.

## Non-negotiable boundaries

- Do not call upstream, midstream, and downstream “three business formats”.
- Do not claim that two sales formats are upstream/downstream of each other without evidence of an actual supply relationship.
- Do not reduce 业态 to channel alone; channel is one component of the operating combination.
- Do not treat a new label, new technology, or single campaign as proof of a new format.
- Do not invent customers, products, service mechanisms, fulfillment, market trends, revenues, policy, or company facts.
- Do not use this Skill to decide commercial viability. It defines and classifies operating form; profitability and strategy require their own evidence and methods.
- When another framework uses 业态 narrowly to mean “touch and delivery”, preserve that wording as framework-specific shorthand and disclose that the general controlled definition is broader.

## Quality check

Before answering, verify:

- Have chain position and business format been analyzed on separate axes?
- Does the format label follow from observable operating elements?
- Is “卖给谁、卖什么、怎么卖” answered or explicitly marked unknown?
- Are examples presented as examples rather than universal laws?
- Are current or external facts either sourced or excluded?

📍 Navigation: This file is the root index. Follow only the linked references required by the selected mode.

↩ Back: root entry; no parent document.
