# Task-Website Resolver (TWR) · Main Entry

> **Role**: The cross-domain mechanism for verifying external website / platform / service identifiers referenced inside Skill output. Enforces the **NEVER fabricate** iron rule.
>
> **Read order**: On-demand · loaded when Skill output references external platforms.

---

## §1 · The Boundary

```
TWR operates at the Skill ↔ External World boundary.

When Skill output mentions:
  - A URL (e.g., "submit at example.com/api/v2/")
  - A platform name (e.g., "post to Bluesky" / "deploy to Fly.io")
  - A service identifier (e.g., "use OpenAI Codex SDK")
  - An API endpoint
  - A domain in a code sample (e.g., "fetch from api.example.com")

→ TWR MUST verify the external identifier is REAL, not fabricated.
```

Without TWR, a Skill can confidently emit `api.fake-service-that-doesnt-exist.com` and the user will trust it. This is the most-damaging hallucination class in production Skills.

---

## §2 · The Iron Rule

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
              TWR IRON RULE (immutable):

   NEVER fabricate external identifiers.
   NEVER invent platform names, domains, URLs, or API paths
   that have not been verified against a trusted source.

   Any violation = AP-TWR-01 (P0 BLOCKER).
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**Why this is an iron rule**: a fabricated identifier in a deliverable artifact is undetectable to the user at delivery time. They will discover the fabrication only when they try to use the result — by which time trust is broken.

**Enforcement**: byte-level. See `twr-dual-script.md` for the dual-script verification protocol.

---

## §3 · Submodule Index

TWR is composed of three submodules. Loaded on demand by THIS main entry:

| Submodule | Purpose | Load when |
|-----------|---------|-----------|
| [`twr-three-paths.md`](./twr-three-paths.md) | 3 verification paths (whitelist / runtime-check / user-confirm) | Always, after iron-rule check |
| [`twr-whitelist.md`](./twr-whitelist.md) | Trusted-domain registry | For Path 1 (whitelist verification) |
| [`twr-dual-script.md`](./twr-dual-script.md) | Generator + verifier dual-script protocol | At code-generation time |

Main entry → submodule → main entry. Submodules do NOT cross-reference each other directly.

---

## §4 · Invocation Protocol

```
Step 1 · DETECT
  Skill output is being prepared. Scan for external identifiers:
    - URLs (https://... or http://...)
    - Domain-like strings (xxx.yyy.zzz)
    - Platform names in instructions
    - API endpoints in code samples

Step 2 · BRANCH
  For each detected identifier:
    Path 1: Whitelist match? → CONFIRMED, embed
    Path 2: Runtime-verifiable? → Run verifier script
    Path 3: Neither? → USER-CONFIRM required, halt and ask

Step 3 · ENFORCE
  Any identifier that fails all 3 paths → REFUSE to emit
  Do NOT proceed with fabricated identifier "to be helpful"

Step 4 · LOG
  Record what was verified, via which path, in delivery trace
```

---

## §5 · Failure Modes

### External-System Failures

```
Network unavailable (Path 2 runtime check):
  → Fall back to Path 1 whitelist
  → If not in whitelist → fall to Path 3 user-confirm
  → If user unreachable → REFUSE; do NOT fabricate

Whitelist out of date:
  → Add identifier to user-confirm flow
  → After confirmation, optionally suggest whitelist update via M2

External service deprecated:
  → If detected via Path 2 → warn user, suggest alternative
  → Update whitelist to remove deprecated entry
```

### Internal-Mechanism Failures

```
Dual-script verification mismatch:
  → REFUSE the identifier; treat as fabrication
  → Log mismatch for AP-TWR-01 review

Verifier script crash:
  → Fall to Path 3 user-confirm
  → Do NOT silently emit unverified identifier
```

---

## §6 · Anti-Pattern Bindings

| AP | Risk | Defense at TWR |
|----|------|---------------|
| **AP-TWR-01 (P0)** | Fabricated external identifier | Three-path enforcement; iron rule absolute |
| AP-05 (P0) | Dangerous bare operation referencing fake target | Identifier verification precedes operation emission |
| AP-44 (P0) | Force-output despite missing info | Identifier missing = halt for user-confirm, not invent |

---

## §7 · The "Plausible But Fake" Trap

```
Most dangerous fabrications LOOK plausible:
  - api.github-enterprise.io  (sounds reasonable; doesn't exist as fake)
  - claude.anthropic.com/v3   (close to real, but v3 path is invented)
  - npm-scoped/@vercel/edge-utils  (sounds real; not real)

These slip past surface-pattern checks. They REQUIRE:
  - Whitelist verification (Path 1), OR
  - Live runtime check (Path 2), OR
  - User confirmation (Path 3)

Never trust "looks right" — always verify.
```

---

## §8 · When TWR is NOT Needed

TWR loads ONLY for Skills that emit external identifiers. Skills that operate purely on user-provided content do not need TWR:

```
Needs TWR:
  - API documentation generator
  - Deployment instructions builder
  - Tutorial writer mentioning specific services
  - Code generator with external dependencies

Does NOT need TWR:
  - Blog post writer (no external IDs in output)
  - Methodology compiler operating on user input
  - Internal-data analysis Skills
  - Skills where output is purely textual reasoning
```

When in doubt: load TWR. The cost of unnecessary loading is small; the cost of missing it is fabrication.

---

## §9 · The Compliance Trace

For Skills using TWR, every emission records:

```yaml
twr_compliance_trace:
  identifiers_emitted: [
    { id: "https://docs.anthropic.com/...", verification_path: "whitelist" },
    { id: "https://example.com/...", verification_path: "user_confirm" },
    { id: "https://...", verification_path: "runtime_check", result: "verified" }
  ]
  fabrication_attempts_blocked: int
  refused_emissions: [string]   # identifiers we refused to emit
```

`fabrication_attempts_blocked > 0` is GOOD — it shows the mechanism working. `fabrication_attempts_blocked = 0` for output containing external IDs warrants verification.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：机制层 · mechanisms/task-website-resolver　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need verification path detail | → [`./twr-three-paths.md`](./twr-three-paths.md) |
| Check if identifier is whitelisted | → [`./twr-whitelist.md`](./twr-whitelist.md) |
| Implementing the verification scripts | → [`./twr-dual-script.md`](./twr-dual-script.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |
