# QA

Run this before calling the production package ready.

## Gate checklist

- [ ] User explicitly requested this type of film.
- [ ] One thesis and one confirmed strategy are locked.
- [ ] Every factual claim is supplied or approved; unsupported claims are removed.
- [ ] Rights are known or the package is marked `BLOCKED` / claim-free.
- [ ] The English VO is speakable, definition-led, and has a provisional timing ledger.
- [ ] Actual VO, when available, overrides the estimate.
- [ ] Every beat has one visible action, one proposition, and one translation method.
- [ ] The full specification preserves 21:9, 1080p, and zero visible text.
- [ ] No beat relies on anonymous b-roll, stock business imagery, or ornamental AI spectacle.
- [ ] Sound is instrumental, VO-led, and ends with an intentional silence/release decision.
- [ ] No provider, account, Voice ID, spend, login, upload, export, or publishing action was implied.
- [ ] The result is a single production line, not three competing storyboards.

## Result

Return one of:

- `PASS / production-package-ready` — all creative and rights gates are met; downstream execution still requires a user-selected adapter.
- `REVISE` — name the exact beat, VO line, visual method, or mix decision to repair.
- `BLOCKED` — name the missing fact, rights confirmation, 21:9 capability, or explicit execution authorization.
