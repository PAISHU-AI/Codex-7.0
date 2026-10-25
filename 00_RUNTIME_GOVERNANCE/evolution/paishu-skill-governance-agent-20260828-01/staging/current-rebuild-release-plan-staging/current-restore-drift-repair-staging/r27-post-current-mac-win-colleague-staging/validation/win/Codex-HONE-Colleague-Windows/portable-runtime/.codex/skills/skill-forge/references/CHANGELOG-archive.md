# CHANGELOG · Historical Archive

> ⚠️ **AP-56 ANTI-CONTAMINATION NOTICE** ⚠️
>
> This file is **R3-tier historical archive** (per `compilers/how-to-build-references.md` §2).
>
> **DO NOT consult this file during M4 Diagnose audit** until an INDEPENDENT verdict has been
> committed. Pre-reading historical entries during active audit causes verdict drift toward
> "consistency with the past" rather than honest current-state assessment. This is AP-56 (P0).
>
> Use this file ONLY for:
> - Evolution-trend analysis AFTER current verdict is formed
> - Onboarding context for new maintainers
> - Restoring previously-deprecated decisions
>
> See [`../shared/anti-patterns.md`](../shared/anti-patterns.md) AP-56 for full protocol.

---

## §1 · Archive Status at Genesis Edition Launch

```
At v1.0 Genesis Edition release (2026-05):

This archive is EMPTY by design.

Genesis Edition is the first release in its lineage line. Previous-lineage
entries from skill-builder-agent v2.5 through v2.6.1.4 live in the
*Chinese sibling's* archive, not this English-line archive.

The first archived entry will appear at the v1.1 release (or whenever the
first M2 Upgrade ships, whichever comes first).
```

---

## §2 · Cross-Lineage Reference

```
For Chinese-lineage history (skill-builder-agent v2.5 → v2.6.1.4):
  → see the Chinese sibling Skill's CHANGELOG-archive.md (if accessible)

For English-line history (skill-forge):
  → this file (currently empty)

These two archives are intentionally separate. skill-forge is a re-cast,
not a translation. Its lineage starts fresh at v1.0 Genesis Edition.
```

---

## §3 · When Entries Will Be Archived

```
Entries move from main CHANGELOG.md to this archive when:

  Trigger 1: CHANGELOG.md exceeds 200 lines
            → archive everything except the latest 2-3 versions

  Trigger 2: A major version bumps (v1.X → v2.0)
            → archive all v1.X entries

  Trigger 3: 12 months elapsed since an entry was current-version
            → that entry archives

Archive entries retain full structure per
`schemas/changelog-entry.schema.md`, with `is_current: false`.
```

---

## §4 · Reading Order When Consulting Archive

When you DO consult the archive (after current-verdict commitment):

```
1. Read newest-archived entries first
2. Note the THEME of each version, not just the changes
3. Look for evolution patterns:
   - Are similar APs triggering across versions? (systemic issue)
   - Are L1 court yellow cards in the same area? (persistent weakness)
   - Are honest reservations being addressed? (progress signal)

4. Use trend findings to inform NEXT version's planning,
   NOT to revise the just-committed current verdict.
```

---

## §5 · Empty Archive Placeholder

```yaml
archived_entries: []   # Genesis Edition launch state

# When the first archive event triggers, the structure will be:
# archived_entries:
#   - version: "v1.0 · Genesis Edition · 2026-05"
#     date: "2026-05-17"
#     is_current: false
#     # ... per schemas/changelog-entry.schema.md
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

> **No Next-Read recommendations**: this is a R3 archive. Return to master control or
> active CHANGELOG.md as needed:
>
> - Active changelog: `CHANGELOG.md` (Phase 7)
> - Master control: [`../SKILL.md`](../SKILL.md)
> - AP-56 deep: [`../shared/anti-patterns.md`](../shared/anti-patterns.md)

---

## 📍 Next-Read Recommendations

> ⛔ **Terminal-by-design (AP-56)**: this is a historical archive — a deliberate end node. It is consulted LAST (M4 Phase 4), never as a forward routing hop. No onward Next-Read by design.

| Your Context | Next File |
|--------------|-----------|
| Returning to current judgment after history review | → [`../SKILL.md`](../SKILL.md) |
| Active (non-archived) change log | → [`../CHANGELOG.md`](../CHANGELOG.md) |
