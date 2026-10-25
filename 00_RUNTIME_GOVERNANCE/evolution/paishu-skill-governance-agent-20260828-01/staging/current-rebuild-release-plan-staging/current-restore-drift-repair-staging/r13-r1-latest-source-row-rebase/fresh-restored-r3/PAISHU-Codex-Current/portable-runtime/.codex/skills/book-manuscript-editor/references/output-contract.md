# Manuscript Editing Packet v1

Use `schema_version: "book-manuscript/v1"`.

## Required packet

| Field | Contract |
|---|---|
| `status` | `needs-input`, `needs-author-decision`, `editorial-ready`, or `production-ready` |
| `manuscript` | ID, title, version, source hash, genre, audience, owner, and current stage |
| `chapters` | ordered chapter or unit map with stable IDs, summaries, and purposes |
| `editorial_findings` | location, level, severity, issue, recommendation, and author decision |
| `continuity_ledger` | cross-manuscript facts or rules with locations and resolution state |
| `change_ledger` | finding-linked proposals, application state, and author decision |
| `style_sheet` | house style plus governed terms, names, and editorial decisions |
| `permissions` | third-party text, image, table, or other asset permission state |
| `production_handoff` | index need, final-proof state, and receiving owner |
| `gates` | named review gates with status and evidence |
| `unknowns` | unresolved facts, rights, decisions, or production dependencies |

## Production-ready rule

`production-ready` requires unique ordered chapters, no blocker or pending author decision, no
unresolved continuity item, no unapproved applied substantive change, no pending or denied
permission, an empty unknown list, a passed final proof, and passed `author-approval`,
`permissions`, `final-proof`, and `production-handoff` gates.

The packet is an editorial control artifact. It is not the manuscript file, legal clearance,
typeset book, print proof, or publication receipt.
