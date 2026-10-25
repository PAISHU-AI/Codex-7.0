# Final Check · Pre-Delivery Gate

Run before shipping an optimized doc or an edit set.

```
☐ 1. Scoring criterion stated (exact-match / rubric / pass-fail). None → QUICK only.   [AP-03/AP-08]
☐ 2. Each accepted round changed ≤ 4 rules.                                            [AP-01]
☐ 3. Every accepted edit strictly exceeded minimum_effect; ties/inconclusive reject.   [AP-03/AP-11]
☐ 4. Rejected edits logged (not discarded).                                            [AP-04]
☐ 5. Every final rule is operational, not exhortative.                                  [AP-02]
☐ 6. No model-prior basics padded in.                                                   [AP-07]
☐ 7. Open-ended + no score → AP-08 warning issued, not a fake "optimization".           [AP-08]
☐ 8. Meta consolidations marked protected; not overwritten by step edits.               [AP-05]
☐ 9. Optimization log conforms to schemas/optimization-log.schema.md.
☐ 10. Final doc is tight (no bloat); flag if drifting large.
☐ 11. Author + license footer on produced artifacts.
☐ 12. SkillOpt limitation stated if an automated/code run was requested.
☐ 13. Round budget declared; the stop condition that ended the run is named.            [AP-09]
☐ 14. Held-out reuse ≤ 3 gated rounds or rotation recorded; Pro: untouched test slice.  [AP-10]
☐ 15. Frozen manifest records task splits, evaluator/harness/model versions, seeds,
       protected metrics, critical tasks, and source/candidate SHA-256 values.           [AP-12]
☐ 16. No protected metric regressed and no critical task newly failed.                  [AP-13]
☐ 17. Rollout evidence contains no requested hidden chain-of-thought.                    [AP-14]
☐ 18. JSON log passes scripts/validate_optimization_log.py (Standard/Pro).
```

Any unchecked P0 (1,2,3,6,7,15,16,17) → do not deliver.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Package | → `../shared/packaging-protocol.md` |
| Return to master | → `../SKILL.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
