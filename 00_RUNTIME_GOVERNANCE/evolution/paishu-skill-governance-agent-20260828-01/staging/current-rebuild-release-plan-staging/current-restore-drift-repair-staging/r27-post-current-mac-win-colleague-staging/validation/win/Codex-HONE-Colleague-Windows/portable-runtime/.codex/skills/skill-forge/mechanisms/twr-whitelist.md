# TWR · Trusted Domain Whitelist

> **Role**: Submodule of [`task-website-resolver.md`](./task-website-resolver.md). The trusted-domain registry consumed by Path 1 (Whitelist Verification).
>
> **Read order**: Invoked by Path 1 verification logic in `twr-three-paths.md`.

---

## §1 · What This Submodule Owns

This file defines:
- Trusted-domain entries (categorized)
- Wildcard pattern rules
- Whitelist maintenance protocol

Iron rule, path selection, and verification logic live elsewhere — this file is purely a registry.

---

## §2 · Whitelist Structure

```yaml
trusted_domains:
  anthropic_ecosystem:
    - { pattern: "anthropic.com", wildcard: true }
    - { pattern: "docs.anthropic.com", wildcard: true }
    - { pattern: "claude.ai", wildcard: true }
    - { pattern: "agentskills.io", wildcard: true }

  openai_ecosystem:
    - { pattern: "openai.com", wildcard: true }
    - { pattern: "platform.openai.com", wildcard: true }
    - { pattern: "chatgpt.com", wildcard: true }

  google_ecosystem:
    - { pattern: "google.com", wildcard: false }
    - { pattern: "ai.google.dev", wildcard: true }
    - { pattern: "cloud.google.com", wildcard: true }
    - { pattern: "gemini.google.com", wildcard: true }

  developer_platforms:
    - { pattern: "github.com", wildcard: true }
    - { pattern: "gitlab.com", wildcard: true }
    - { pattern: "bitbucket.org", wildcard: true }
    - { pattern: "stackoverflow.com", wildcard: true }

  package_registries:
    - { pattern: "npmjs.com", wildcard: true }
    - { pattern: "npmjs.org", wildcard: true }
    - { pattern: "pypi.org", wildcard: true }
    - { pattern: "rubygems.org", wildcard: true }
    - { pattern: "crates.io", wildcard: true }

  documentation_aggregators:
    - { pattern: "mdn.mozilla.org", wildcard: true }
    - { pattern: "developer.mozilla.org", wildcard: true }
    - { pattern: "w3.org", wildcard: true }
    - { pattern: "ecma-international.org", wildcard: true }

  cloud_platforms:
    - { pattern: "aws.amazon.com", wildcard: true }
    - { pattern: "azure.microsoft.com", wildcard: true }
    - { pattern: "vercel.com", wildcard: true }
    - { pattern: "netlify.com", wildcard: true }
    - { pattern: "fly.io", wildcard: true }
    - { pattern: "render.com", wildcard: true }

  standards_bodies:
    - { pattern: "ietf.org", wildcard: true }
    - { pattern: "iana.org", wildcard: true }
    - { pattern: "unicode.org", wildcard: true }
```

The above is the Genesis baseline. Real production whitelists evolve through M2 Upgrade additions.

---

## §3 · Pattern Matching Semantics

```
{ pattern: "github.com", wildcard: false }
  Matches:    github.com
  Matches:    https://github.com
  Matches:    https://github.com/some/repo
  Does NOT:   raw.githubusercontent.com  (different subdomain)

{ pattern: "docs.anthropic.com", wildcard: true }
  Matches:    docs.anthropic.com
  Matches:    docs.anthropic.com/en/api/messages
  Matches:    https://docs.anthropic.com/anything
  Does NOT:   api.docs.anthropic.com  (different subdomain)
  Does NOT:   anthropic.com  (parent domain)

Wildcard means "any path under this domain".
It does NOT mean "any subdomain". For subdomain matching, list each.
```

---

## §4 · Match Procedure

```python
def matches_whitelist(identifier: str, whitelist: list[dict]) -> bool:
    """Check if identifier matches a whitelist entry."""
    # Normalize: strip protocol, query, fragment; lowercase
    normalized = normalize(identifier)  # "https://github.com/x?y=1" → "github.com/x"

    for entry in whitelist:
        pattern = entry["pattern"].lower()
        wildcard = entry["wildcard"]

        if wildcard:
            # Matches if normalized starts with pattern + "/" OR equals pattern
            if normalized == pattern or normalized.startswith(pattern + "/"):
                return True
        else:
            # Exact match only
            if normalized == pattern:
                return True

    return False
```

---

## §5 · Whitelist Maintenance Protocol

### Adding Entries

```
Trigger: Path 3 (User-Confirm) succeeded → user references a domain
         not yet in whitelist.

Protocol:
  1. Record the verified identifier in delivery trace
  2. After delivery, surface to user:
     "I verified {domain} via your confirmation. Add to TWR whitelist
      for future no-prompt verification? (Y/N)"
  3. If Y → user reviews proposed entry → user accepts via M2 Upgrade
  4. If N → no auto-add; future references will re-prompt
```

**Important**: AI does NOT silently add to whitelist. Every whitelist mutation requires explicit user action via M2. This prevents drift toward over-trusting domains.

### Removing Entries

```
Trigger: Path 2 (Runtime Verification) fails on a whitelisted domain
         → domain may have shut down, been acquired, or restructured.

Protocol:
  1. Record the runtime failure
  2. Surface to user:
     "Whitelisted domain {domain} failed runtime verification. Investigate?"
  3. User investigates; if domain is genuinely gone → M2 removes entry
  4. If transient → mark with `transient_failure_note`; retry on next emission
```

### Reviewing Entries

```
Suggested cadence: 6 months (or on each M4 Diagnose run).

For each whitelist entry:
  - Does the domain still exist? (sample runtime check)
  - Has the platform been acquired / renamed?
  - Are the references still pointing to current paths (or legacy/deprecated)?
```

---

## §6 · The Anti-Pattern: Whitelist Bloat

```
A whitelist that lists every domain ever referenced becomes useless:
  - Slow to scan
  - Hard to maintain
  - Defeats the purpose of "trusted" (everything is "trusted")

Discipline:
  - List only domains referenced in MULTIPLE Skills, OR
  - Domains where verification value justifies cost, OR
  - Domains the user explicitly approved during M2 Upgrade

For one-off references, prefer Path 3 user-confirm over whitelist add.
```

---

## §7 · Genesis Baseline vs Production Reality

This Genesis-baseline whitelist is sufficient for **most general Skills**. Production deployments often customize:

- Internal corporate domains added (per-organization)
- Industry-specific platforms added (e.g., for healthcare Skills, FHIR registries)
- Regional services added (per-locale)

These customizations are made via M2 Upgrade mode by the user; they do NOT come from skill-forge defaults.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：机制层 · mechanisms/twr-whitelist　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Whitelist not matching, need Path 2/3 | → [`./twr-three-paths.md`](./twr-three-paths.md) |
| Implementing the matching logic | → [`./twr-dual-script.md`](./twr-dual-script.md) |
| Return to TWR main entry | → [`./task-website-resolver.md`](./task-website-resolver.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |
