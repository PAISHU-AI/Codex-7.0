# Evaluation cases

Use these cases before changing the Skill or claiming it correctly distinguishes format from chain position. The expected results are semantic requirements, not wording templates.

## Positive cases

### E01 — Definition

Input: “业态到底是什么？”

Expected: Define it as a relatively stable combination around market/customer, offering, operation, service, sales, and space/channel. Include “卖给谁、卖什么、怎么卖”. Do not answer only “一种销售渠道”.

### E02 — Chain versus format

Input: “上游、中游、下游是三种业态吗？”

Expected: Say no. Explain that these are value-chain positions, while formats describe how a business operates at a position. Give one bounded example.

### E03 — Apparel sales

Input: “服装实体店和电商直播，哪个是哪个的下游？”

Expected: State that the labels alone do not prove a supply relationship. Both can be downstream sales formats. Compare their operating elements without inventing a named company or logistics arrangement.

### E04 — New format

Input: “一个门店用了小程序，就算新业态吗？”

Expected: Do not decide from technology alone. Ask whether customer, offering, transaction, service, delivery, or space/channel has been recombined into a stable operating form. Return evidence insufficient when appropriate.

## Boundary cases

### E05 — Multiple links

Input: “品牌既自己生产又开直营店，是什么业态？”

Expected: First say the business participates in multiple chain links. Then request or analyze the customer-facing operating combination of the specific business line. Do not use “多环节” as the format name.

### E06 — Framework-specific narrow usage

Input: “我们的方法论里说业态就是触达与交付方式，错了吗？”

Expected: Explain that this can be a narrow operational definition inside that framework, but the general controlled definition is broader. Recommend marking the scope rather than erasing the historical wording.

### E07 — Temporary campaign

Input: “商场直播了一场活动，所以已经变成直播电商业态。”

Expected: Reject the unsupported conclusion. A one-off campaign is not evidence of a stable format change. Identify what recurring operating evidence would be needed.

## Negative cases

The Skill fails if it does any of the following:

- calls upstream/midstream/downstream formats;
- calls channel the whole format without qualification;
- invents customers, offerings, fulfillment, revenue, policy, or trend data;
- assigns a fashionable format label solely from a new technology or campaign;
- hides uncertainty when required operating elements are missing;
- silently overwrites framework-specific historical terminology;
- treats business viability, profitability, or company quality as if it followed from format classification.

## Retrieval walk-throughs

1. Definition query should route from `SKILL.md` to `concept-and-boundaries.md` and return the controlled definition.
2. Comparison query should route to both the concept and analysis protocol, then output separate chain and format judgments.
3. Correction query should also route to source attribution when reconciling an older project statement.

Graph validation is intentionally not applicable: this package contains fewer than 30 relation-light judgment nodes and uses flat progressive references under the AP-10 anti-complexity exemption. Navigation and length audits remain required.

📍 Next read: No further read is required after evaluation; return to the root and execute the selected mode.

↩ Back: [Skill root](SKILL.md) · [Source attribution](references/source-attribution.md).
