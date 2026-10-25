# Source Reference

元数据：{id: SRC-AIEXP-20260727-CONV-0235 | owner: PAISHU | status: review | source: conversations.json#record_index_0235 | tier: confidential}

## Source

- Source package: `knowledge-retrieval/00_INBOX/ai-export-20260727/source/original-export.zip`
- Source package SHA-256: `d4934e221d26659b82dbfb7bec52f75b1a3533a4cab30f10504531eba29401d7`
- Source file: `conversations.json`
- Source reference: `conversations.json#record_index_0235`
- Sanitized conversation id: `AIEXP-20260727-CONV-0235`
- Sanitized title: `Skill Two`
- Conversation created: `2026-02-05T22:10:48.677140Z`
- Conversation updated: `2026-02-21T12:24:01.200700Z`
- Message count: 36
- Sender counts: human 16 / assistant 20
- Attachment indicators: 3 direct file entries in parsed source
- Raw text SHA-256: `fd00cf95164c2163d185aead18da61d91327adb016dac8622272494153ec6061`

## Extraction Boundary

This asset does not copy raw conversation text, account data, thinking content, tool output content, generated skill file bodies, attachment content, provider platform claims, or install instructions.

The source conversation involved skill creation and generated files in another AI environment. Those outputs are treated as historical source context only. This asset extracts review patterns and architecture concepts, not executable runtime changes.

## Useful Extracted Pattern

The reusable pattern is a review-only Skill architecture framework:

1. Use `SKILL.md` as the main controller, entry point, routing surface, and core contract.
2. Place detailed methodology, engines, examples, and reference material in secondary files when size or reuse justifies it.
3. Keep transport format separate from content structure: a ZIP may carry the same folder structure, but is not a different knowledge architecture.
4. Do not collapse multi-file architecture into one file just because delivery is inconvenient.
5. Before any real installation or promotion, verify against the current PAISHU Portable Runtime and route governance.
