# Design contract schemas

Read this file when producing the contract pack.

## `DESIGN.md`

Use these headings exactly:

```markdown
# <Product or Brand> Design Contract

## 1. Visual Theme & Atmosphere
## 2. Color & Tokens
## 3. Typography
## 4. Spacing & Grid
## 5. Layout & Composition
## 6. Components & States
## 7. Motion, Responsive & Accessibility
## 8. Voice, Imagery & Assets
## 9. Anti-patterns & Acceptance
```

For each section, state binding rules, allowed variation, and any unresolved decision. Prefer semantic tokens and measurable constraints over vague adjectives.

## `design-contract.md`

Use this structure:

```markdown
# Design Contract Decision Record

## Job
- Product/surface:
- Audience/job:
- Output surfaces:
- Constraints:

## Evidence ledger
| Source | Kind | Supports | Confidence | Freshness | Limitations |
|---|---|---|---|---|---|

## Reference boundaries
| Reference | Keep | Change | Do not copy |
|---|---|---|---|

## Final stance

## Decision ledger
| Dimension | Decision | Status | Evidence/reason |
|---|---|---|---|

## Unknowns and risks

## Quality gate
```

Allowed decision statuses are `observed`, `provided`, `inferred`, and `unknown`.

## `implementation-handoff.md`

Keep it operational and brief:

```markdown
# Implementation Handoff

## Read first
## Binding tokens and rules
## Surface-specific translation
## Asset and rights boundary
## Responsive/accessibility requirements
## First artifact must prove
## Reject if
## Verification
```

## Optional `brand-evidence.json`

Create this file only after real measurement. Do not fill it from memory.

```json
{
  "sources": [
    {
      "id": "source-1",
      "type": "url|screenshot|file|source-code|user-note",
      "location": "redacted or public location",
      "observedAt": "ISO-8601 or unknown",
      "access": "public|user-provided|local-authorized",
      "limitations": []
    }
  ],
  "observations": [
    {
      "dimension": "color|typography|spacing|layout|component|motion|voice|imagery",
      "value": "measured or quoted value",
      "sourceId": "source-1",
      "status": "observed|provided|inferred|unknown",
      "confidence": "high|medium|low",
      "evidence": "selector, file region, screenshot region, or note"
    }
  ],
  "rights": {
    "mayReference": true,
    "mayCopyAssets": false,
    "notes": "Reference qualities only unless the user proves compatible rights."
  }
}
```

Keep private URLs, credentials, cookies, tokens, and raw authenticated headers out of the file.

