# TWR · Three Verification Paths

> **Role**: Submodule of [`task-website-resolver.md`](./task-website-resolver.md). Defines the three pathways by which an external identifier can be cleared for emission. Iron rule applies: no path = no emission.
>
> **Read order**: Invoked when an external identifier requires verification.

---

## §1 · What This Submodule Owns

This file defines:
- Path 1 (Whitelist Verification)
- Path 2 (Runtime Verification)
- Path 3 (User Confirmation)

The iron rule and overall TWR protocol live in `task-website-resolver.md` main entry. This file is the detailed mechanics.

---

## §2 · Path Selection Decision Tree

```
External identifier detected →

  Is identifier in whitelist?
    YES → Path 1 (Whitelist). CONFIRMED. Embed.
    NO  → ↓

  Can identifier be runtime-verified (network available + endpoint accessible)?
    YES → Path 2 (Runtime).
          ├─ Verifies → CONFIRMED. Embed. Optionally suggest whitelist add.
          └─ Fails    → fall to Path 3.
    NO  → ↓

  Can user confirm in chat?
    YES → Path 3 (User-Confirm). Ask explicitly. Embed if confirmed.
    NO  → REFUSE emission. Do NOT fabricate.
```

Paths are tried in order. Path 1 is cheapest, Path 3 most disruptive — prefer earlier paths.

---

## §3 · Path 1 · Whitelist Verification

```
Mechanism: lookup against twr-whitelist.md trusted-domain registry.

Procedure:
  1. Normalize identifier (lowercase, strip query strings for matching)
  2. Match against whitelist (exact + wildcard patterns)
  3. If matched → CONFIRMED with confidence
  4. If not matched → fall to Path 2

Speed: instant (no I/O).
Risk: whitelist may be stale (fail-safe: missing-from-whitelist = fall to next path, not assume fake).

Suitable for:
  - Major platforms (github.com, anthropic.com, openai.com, etc.)
  - Stable public APIs
  - Documentation domains
  - Open-source package registries (npmjs.com, pypi.org)
```

Example:
```
Identifier: "https://docs.anthropic.com/en/api/messages"
Whitelist entry: "docs.anthropic.com" (wildcard child paths allowed)
Result: Path 1 CONFIRMED.
```

---

## §4 · Path 2 · Runtime Verification

```
Mechanism: live network probe to validate identifier exists.

Procedure:
  1. Build HTTP HEAD or minimal GET request
  2. Send with reasonable timeout (5s default)
  3. If 2XX or 3XX response → CONFIRMED
  4. If 4XX (especially 404) → likely fabricated; refuse
  5. If 5XX → service exists but unwell; proceed with note
  6. If timeout / DNS fail → fall to Path 3

Speed: 100ms-5s depending on target.
Risk: requires network; not available in offline runtime.

Suitable for:
  - Less-common but verifiable domains
  - Specific API paths within known platforms
  - Newly-launched services not yet in whitelist
```

Example:
```
Identifier: "https://newservice.example.io/v1"
Path 1 result: not in whitelist
Path 2: HTTP HEAD → 200 OK
Result: Path 2 CONFIRMED.
Optional: suggest user add "newservice.example.io" to whitelist via M2.
```

**Important**: Path 2 only confirms the domain/path RESPONDS. It does NOT confirm the path does what the Skill claims. For high-stakes claims (e.g., "POST to /v1/payments charges card"), additional user confirmation may still be warranted.

---

## §5 · Path 3 · User Confirmation

```
Mechanism: explicit user query in the chat interface.

Procedure:
  1. Pause emission
  2. Surface the unverified identifier to user
  3. Ask: "I want to reference {identifier}. Can you confirm this is the correct
     URL/platform/service for {context}?"
  4. Wait for response
  5. If user confirms (YES / "correct" / "use it") → embed with confirmed flag
  6. If user denies → ask for the correct identifier
  7. If user unreachable → REFUSE; do NOT proceed

Speed: depends on user response time (seconds to minutes).
Risk: friction; disrupts flow.

Suitable for:
  - User-specific systems (their internal tools)
  - Brand-new services not in whitelist or queryable
  - High-stakes references where verification matters more than convenience
```

Example interaction:
```
Skill: "I'd like to include this in the deployment doc:
        'Deploy via: https://internal-deploy.example-corp.com/api/v2/deployments'

        I can't verify this URL is correct — it appears to be a private/internal
        system. Can you confirm:
          a) This is the right URL
          b) This is the right path version (v2)
          c) Anything else I should adjust?"

User: "Yes, that's correct. Use it."

Skill: ✅ Path 3 CONFIRMED with user attestation. Embedding.
```

---

## §6 · The "Optional Fourth Path" That Doesn't Exist

```
Sometimes during Skill production it's tempting to invent a "best-guess" path:
  "I'll just use the most likely URL based on the platform's naming pattern."

This is NOT a fourth path. This is AP-TWR-01 fabrication.

Even if the pattern is "obvious" (e.g., user mentions "Acme Corp" and obviously
their docs would be at docs.acmecorp.com), the iron rule still applies:
  no Path 1/2/3 confirmation = no emission.

The cost of asking ("Is your docs URL docs.acmecorp.com?") is small.
The cost of fabricating ("Visit docs.acmecorp.com" when it doesn't exist)
is broken trust.
```

---

## §7 · Path Selection Compliance Trace

Each emission records which path cleared it:

```yaml
identifier_emission:
  identifier: "https://docs.anthropic.com/en/api/messages"
  verification_path: "whitelist"   # or "runtime_check" or "user_confirm"
  path_details:
    whitelist_entry_matched: "docs.anthropic.com (wildcard)"
    # OR
    runtime_check_result: { status: 200, response_time_ms: 123 }
    # OR
    user_confirm_query: "I want to reference [...]"
    user_confirm_response: "Yes, that's correct."
  emitted_at: ISO 8601
```

---

## §8 · Edge Cases

| Case | Resolution |
|------|-----------|
| Identifier looks like a placeholder ("example.com", "your-domain.com") | Path 3 user-confirm; explicitly ask if literal or placeholder |
| Identifier is a code-sample variable ("${API_URL}") | Skip verification — it's not a literal identifier |
| Identifier has dynamic segments ("/users/{id}/profile") | Verify base path; document dynamic segments separately |
| Multiple candidate identifiers (e.g., user mentioned both X and Y) | Verify each independently; do not assume one is canonical |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：机制层 · mechanisms/twr-three-paths　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Whitelist content | → [`./twr-whitelist.md`](./twr-whitelist.md) |
| Implementing verification scripts | → [`./twr-dual-script.md`](./twr-dual-script.md) |
| Return to TWR main entry | → [`./task-website-resolver.md`](./task-website-resolver.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |
