# TWR · Dual-Script Verification Protocol

> **Role**: Submodule of [`task-website-resolver.md`](./task-website-resolver.md). Defines the dual-script architecture for code-level enforcement of the iron rule.
>
> **Read order**: Invoked at code-generation time, especially when a Skill emits code samples or scripts containing external identifiers.

---

## §1 · What This Submodule Owns

This file defines:
- The Generator script (proposes identifiers)
- The Verifier script (independently re-checks identifiers)
- The Cross-Check protocol (where both must agree)

Iron rule and path selection live elsewhere — this file is the enforcement mechanism.

---

## §2 · Why Two Scripts, Not One

```
A single script that BOTH generates and verifies identifiers has an
inherent conflict of interest. If the generator hallucinates a domain,
the same logical context may rationalize the hallucination as valid.

Two scripts with INDEPENDENT logic:
  - Generator   = proposes candidate identifiers based on context
  - Verifier    = independently checks each candidate against ground truth
  - Cross-check = candidates that survive BOTH scripts proceed; rest refused

This is the same principle as adversarial validation:
  one party proposes, another party challenges,
  only what survives both is accepted.
```

---

## §3 · The Generator Script

```python
"""
generator.py — Proposes candidate external identifiers from Skill context.
"""
from typing import List, Dict

def generate_candidates(skill_context: Dict) -> List[Dict]:
    """
    Returns candidate identifiers extracted from context.

    Sources:
      - User mentions in chat ("deploy to Vercel")
      - Domain inference from task ("API for my service")
      - Convention-based candidates ("docs are usually at docs.X.com")

    NEVER:
      - Fabricates a "best-guess" URL from naming patterns
      - Invents path segments
      - Combines partial info from different sources without flagging
    """
    candidates = []

    for mention in skill_context["user_mentions"]:
        candidates.append({
            "identifier": mention,
            "source": "user_explicit",
            "confidence": "high"
        })

    for inference in skill_context["task_inferences"]:
        candidates.append({
            "identifier": inference,
            "source": "task_inference",
            "confidence": "low",
            "requires_verification": True
        })

    return candidates
```

**The Generator's rule**: every candidate carries its source. No identifier exists without provenance.

---

## §4 · The Verifier Script

```python
"""
verifier.py — Independently re-checks candidate identifiers.
"""
from typing import Dict, Literal

VerificationResult = Literal["confirmed_path_1", "confirmed_path_2",
                              "needs_user_confirm_path_3", "rejected"]

def verify_candidate(candidate: Dict, whitelist: list, allow_network: bool) -> Dict:
    """
    Verifies a single candidate identifier.

    Logic INDEPENDENT of how the candidate was generated.
    The verifier does NOT trust the generator's confidence score.
    """
    identifier = candidate["identifier"]

    # Path 1: whitelist
    if matches_whitelist(identifier, whitelist):
        return {
            "candidate": identifier,
            "result": "confirmed_path_1",
            "details": {"whitelist_entry": find_matching_entry(identifier, whitelist)}
        }

    # Path 2: runtime check
    if allow_network:
        runtime_result = runtime_probe(identifier)
        if runtime_result["status_code"] in range(200, 400):
            return {
                "candidate": identifier,
                "result": "confirmed_path_2",
                "details": runtime_result
            }

    # Path 3: needs user confirm
    return {
        "candidate": identifier,
        "result": "needs_user_confirm_path_3",
        "details": {"reason": "not in whitelist, not runtime-verifiable"}
    }
```

**The Verifier's rule**: never trust the Generator's claim. Every identifier MUST clear independent verification regardless of what the Generator said.

---

## §5 · The Cross-Check Protocol

```python
"""
cross_check.py — Runs Generator + Verifier, reconciles.
"""

def cross_check_identifiers(skill_context: Dict, whitelist: list,
                             allow_network: bool) -> Dict:
    """
    The full TWR enforcement loop.
    """
    # Step 1: Generator proposes
    candidates = generate_candidates(skill_context)

    # Step 2: Verifier independently re-checks each
    verified = []
    needs_user_confirm = []
    rejected = []

    for candidate in candidates:
        result = verify_candidate(candidate, whitelist, allow_network)

        if result["result"].startswith("confirmed"):
            verified.append({**candidate, **result})
        elif result["result"] == "needs_user_confirm_path_3":
            needs_user_confirm.append({**candidate, **result})
        else:
            rejected.append({**candidate, **result})

    # Step 3: emit results
    return {
        "verified_for_emission": verified,
        "needs_user_confirm": needs_user_confirm,
        "rejected_do_not_emit": rejected,
        "compliance_trace": build_trace(verified, needs_user_confirm, rejected)
    }
```

---

## §6 · The Mismatch Case

```
What if Generator says "high confidence" and Verifier says "rejected"?

This is EXACTLY when the dual-script protocol earns its keep.

Verdict: REJECTED. Verifier wins.
Reasoning: high-confidence generation is exactly when hallucinations are most
dangerous — they LOOK plausible. The verifier exists to catch what the
generator's confidence has obscured.

Never override verifier with generator confidence.
```

This is also why the verifier has no access to the generator's confidence
score. The verifier judges identifiers solely on observable evidence
(whitelist match / runtime response / not-found).

---

## §7 · Integration with Path 3 User-Confirm

When `needs_user_confirm` list is non-empty:

```
1. PAUSE emission of the Skill output
2. Present user with:
   "I want to reference these external identifiers. I couldn't auto-verify
    them — please confirm each:

    [ ] https://newservice.io/api — used for: deployment endpoint
    [ ] @example-corp/internal-sdk — used for: build dependency
    [ ] docs.acme.com/v3 — used for: documentation link

    Confirm all (Y) / Review one-by-one (R) / Cancel (N)?"

3. User responds; verified items move to verified list
4. Re-run cross_check to ensure no leakage
5. Proceed with emission
```

The user is the third script in the dual-script protocol — the human verifier.

---

## §8 · Logging Discipline

Every cross-check execution writes a trace:

```yaml
twr_dual_script_trace:
  execution_at: ISO 8601 timestamp
  candidates_generated: int
  generator_sources:
    user_explicit: int
    task_inference: int
  verifier_results:
    confirmed_path_1: int
    confirmed_path_2: int
    needs_user_confirm: int
    rejected: int
  mismatches:
    - generator_confidence: "high"
      verifier_result: "rejected"
      identifier: string
  final_emission_count: int
  refused_emission_count: int
```

`mismatches` is the most valuable diagnostic: if mismatches are frequent → the Generator is being too liberal with inference; recalibrate.

---

## §9 · The "Why Bother" Question

```
Critic: "This is overkill for most Skills. A single check would suffice."

Response: True for most cases. But the dual-script protocol is for cases
where fabrication risk is non-zero, which means:
  - Whenever the Skill emits artifacts users will TRUST without re-verifying
  - Whenever errors cost more than the verification overhead
  - Whenever the platform context isn't user-known (B2B / regulated / etc.)

For low-stakes Skills, simpler protocols work. For production-grade Skills
that emit URLs / API paths / platform names, the dual-script protocol is
the engineering cost of trust.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：机制层 · mechanisms/twr-dual-script　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need verification path details | → [`./twr-three-paths.md`](./twr-three-paths.md) |
| Check whitelist contents | → [`./twr-whitelist.md`](./twr-whitelist.md) |
| Return to TWR main entry | → [`./task-website-resolver.md`](./task-website-resolver.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |
