# Source Reference

元数据：{id: SRC-AIEXP-20260727-CONV-0217 | owner: PAISHU | status: review | source: conversations.json#record_index_0217 | tier: confidential}

## Source

- Source package: `knowledge-retrieval/00_INBOX/ai-export-20260727/source/original-export.zip`
- Source package SHA-256: `d4934e221d26659b82dbfb7bec52f75b1a3533a4cab30f10504531eba29401d7`
- Source file: `conversations.json`
- Source reference: `conversations.json#record_index_0217`
- Sanitized conversation id: `AIEXP-20260727-CONV-0217`
- Sanitized title: `Skill 工厂`
- Conversation created: `2026-01-22T09:31:53.228378Z`
- Conversation updated: `2026-03-03T14:11:12.626147Z`
- Message count: 184
- Sender counts: human 85 / assistant 99
- Parsed direct file references: 59
- Raw text SHA-256: `b512a4fe951e6545d2eec81496d39df976a9949f92d6a3dab4f471d8f4bd9e27`

## Extraction Boundary

This asset does not copy raw conversation text, thinking content, tool output, account data, attachment content, source code bodies, or platform credentials.

The source conversation is runtime-adjacent and may include outdated assumptions about Skill installation, route state, package shape, and validation tooling. All such claims are treated as historical input only.

## Useful Extracted Pattern

The reusable pattern is a review-only lifecycle for Skill creation:

1. Capture the intended user outcome and reject vague capability stuffing.
2. Freeze a bounded Skill scope before drafting files.
3. Select the smallest structure that can carry the behavior.
4. Add validation gates, examples, and explicit non-goals.
5. Keep install/promotion separate from extraction and design review.
6. Reconcile any candidate with current Portable-first authority before runtime use.
