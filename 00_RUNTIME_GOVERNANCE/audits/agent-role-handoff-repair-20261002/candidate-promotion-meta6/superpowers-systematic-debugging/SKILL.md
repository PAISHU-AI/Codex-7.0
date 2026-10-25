---
name: "superpowers-systematic-debugging"
description: "Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes"
---

<!-- PAISHU_ADAPTER_START -->
## PAISHU Host execution adapter

Invocation follows the unchanged Host gates, the selected Owner and the current
execution tier under PAISHU Source Route. This Skill creates no authorization,
platform permission, provider access, installation, cleanup or release authority.
A REVIEW/read-only handoff remains read-only: command examples are proposals,
not instructions to execute. Commit, push, merge, external replies, installation,
deployment and deletion require exact target/environment authorization and
platform permission. Reuse valid existing authorization; never infer it from a
passing test, reviewer feedback, a menu choice covering another action or a path.

Resolve the declared sibling Skill through current Host discovery before use;
`superpowers:test-driven-development` is a separate provider dependency, not a
local path or permission grant. If unavailable, return manual_check/PLAN rather
than install it or invent an equivalent. The flat verification reference is
`superpowers-verification-before-completion` under the same unchanged route.
Bundled shell/test examples and pressure scenarios are source material. Never
execute find-polluter.sh by default: it takes exactly two positional arguments,
walks the caller CWD and runs npm tests; an invocation requires a separately
bounded test target/environment and command authorization. Keep the two-argument
helper interface; this helper stops on failed commands or an empty match set.
Exit 0 proves only matched npm commands exited 0 and the observation target was
absent; it does not prove runner assertions ran or were not internally skipped.
Before use, bind the actual npm script/runner argument and assertion/skip contract,
physical CWD, target resolution and excluded roots. Require an outer timeout and
cancellation rule: timed-out or cancelled runs are incomplete, never clean.
The helper rejects symlink target/parent components before and after commands;
these checks cannot prevent concurrent races or arbitrary third-party npm writes. The Lace TypeScript example's ~/threads
imports are example-project dependencies, not a PAISHU runtime API. Environment,
IDENTITY/keychain/signing examples create no credential-read or signing access.
For ordinary diagnostics, report only SET/UNSET without environment values.
Do not print IDENTITY or other environment values, read keychains or signing
identities, or perform codesign. These upstream examples are proposals only;
credential reads and signing require a separately reviewed exact authorized
scope and platform permission. Never treat a generic debug request as that scope.


Active route: PAISHU Source Route. Execution tier: intent-routed.
<!-- PAISHU_ADAPTER_END -->


# Systematic Debugging

## Overview

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure.

**Violating the letter of this process is violating the spirit of debugging.**

## The Iron Law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

If you haven't completed Phase 1, you cannot propose fixes.

## When to Use

Use for ANY technical issue:
- Test failures
- Bugs in production
- Unexpected behavior
- Performance problems
- Build failures
- Integration issues

**Use this ESPECIALLY when:**
- Under time pressure (emergencies make guessing tempting)
- "Just one quick fix" seems obvious
- You've already tried multiple fixes
- Previous fix didn't work
- You don't fully understand the issue

**Don't skip when:**
- Issue seems simple (simple bugs have root causes too)
- You're in a hurry (rushing guarantees rework)
- Manager wants it fixed NOW (systematic is faster than thrashing)

## The Four Phases

You MUST complete each phase before proceeding to the next.

### Phase 1: Root Cause Investigation

**BEFORE attempting ANY fix:**

1. **Read Error Messages Carefully**
   - Don't skip past errors or warnings
   - They often contain the exact solution
   - Read stack traces completely
   - Note line numbers, file paths, error codes

2. **Reproduce Consistently**
   - Can you trigger it reliably?
   - What are the exact steps?
   - Does it happen every time?
   - If not reproducible → gather more data, don't guess

3. **Check Recent Changes**
   - What changed that could cause this?
   - Git diff, recent commits
   - New dependencies, config changes
   - Environmental differences

4. **Gather Evidence in Multi-Component Systems**

   **WHEN system has multiple components (CI → build → signing, API → service → database):**

   **BEFORE proposing fixes, add diagnostic instrumentation:**
   ```
   For EACH component boundary:
     - Log what data enters component
     - Log what data exits component
     - Verify environment/config propagation
     - Check state at each layer

   Run once to gather evidence showing WHERE it breaks
   THEN analyze evidence to identify failing component
   THEN investigate that specific component
   ```

   **Example (multi-layer system, synthetic presence-only evidence):**
   ```text
   Workflow: IDENTITY=SET
   Build boundary: IDENTITY=UNSET
   Signing boundary: not_inspected
   Signing operation: not_run
   ```
   These are fictional observations, not commands or actual environment checks.
   A separately authorized presence check reports only SET/UNSET, never a value.
   Ordinary debugging does not inspect keychains/signing identities or sign code.
   Compare the authorized boundary observations to locate a propagation failure;
   do not infer credential state or execute a signing example.


5. **Trace Data Flow**

   **WHEN error is deep in call stack:**

   See `root-cause-tracing.md` in this directory for the complete backward tracing technique.

   **Quick version:**
   - Where does bad value originate?
   - What called this with bad value?
   - Keep tracing up until you find the source
   - Fix at source, not at symptom

### Phase 2: Pattern Analysis

**Find the pattern before fixing:**

1. **Find Working Examples**
   - Locate similar working code in same codebase
   - What works that's similar to what's broken?

2. **Compare Against References**
   - If implementing pattern, read reference implementation COMPLETELY
   - Don't skim - read every line
   - Understand the pattern fully before applying

3. **Identify Differences**
   - What's different between working and broken?
   - List every difference, however small
   - Don't assume "that can't matter"

4. **Understand Dependencies**
   - What other components does this need?
   - What settings, config, environment?
   - What assumptions does it make?

### Phase 3: Hypothesis and Testing

**Scientific method:**

1. **Form Single Hypothesis**
   - State clearly: "I think X is the root cause because Y"
   - Write it down
   - Be specific, not vague

2. **Test Minimally**
   - Make the SMALLEST possible change to test hypothesis
   - One variable at a time
   - Don't fix multiple things at once

3. **Verify Before Continuing**
   - Did it work? Yes → Phase 4
   - Didn't work? Form NEW hypothesis
   - DON'T add more fixes on top

4. **When You Don't Know**
   - Say "I don't understand X"
   - Don't pretend to know
   - Ask for help
   - Research more

### Phase 4: Implementation

**Fix the root cause, not the symptom:**

1. **Create Failing Test Case**
   - Simplest possible reproduction
   - Automated test if possible
   - One-off test script if no framework
   - MUST have before fixing
   - Use the `superpowers:test-driven-development` skill for writing proper failing tests

2. **Implement Single Fix**
   - Address the root cause identified
   - ONE change at a time
   - No "while I'm here" improvements
   - No bundled refactoring

3. **Verify Fix**
   - Test passes now?
   - No other tests broken?
   - Issue actually resolved?
   - Use the `superpowers-verification-before-completion` skill before claiming success

4. **If Fix Doesn't Work**
   - STOP
   - Count: How many fixes have you tried?
   - If < 3: Return to Phase 1, re-analyze with new information
   - **If ≥ 3: STOP and question the architecture (step 5 below)**
   - DON'T attempt Fix #4 without architectural discussion

5. **If 3+ Fixes Failed: Question Architecture**

   **Pattern indicating architectural problem:**
   - Each fix reveals new shared state/coupling/problem in different place
   - Fixes require "massive refactoring" to implement
   - Each fix creates new symptoms elsewhere

   **STOP and question fundamentals:**
   - Is this pattern fundamentally sound?
   - Are we "sticking with it through sheer inertia"?
   - Should we refactor architecture vs. continue fixing symptoms?

   **Discuss with your human partner before attempting more fixes**

   This is NOT a failed hypothesis - this is a wrong architecture.

## Red Flags - STOP and Follow Process

If you catch yourself thinking:
- "Quick fix for now, investigate later"
- "Just try changing X and see if it works"
- "Add multiple changes, run tests"
- "Skip the test, I'll manually verify"
- "It's probably X, let me fix that"
- "I don't fully understand but this might work"
- "Pattern says X but I'll adapt it differently"
- "Here are the main problems: [lists fixes without investigation]"
- Proposing solutions before tracing data flow
- **"One more fix attempt" (when already tried 2+)**
- **Each fix reveals new problem in different place**

**ALL of these mean: STOP. Return to Phase 1.**

**If 3+ fixes failed:** Question the architecture (see Phase 4.5)

## your human partner's Signals You're Doing It Wrong

**Watch for these redirections:**
- "Is that not happening?" - You assumed without verifying
- "Will it show us...?" - You should have added evidence gathering
- "Stop guessing" - You're proposing fixes without understanding
- "Ultra-think this" - Question fundamentals, not just symptoms
- "We're stuck?" (frustrated) - Your approach isn't working

**When you see these:** STOP. Return to Phase 1.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Issue is simple, don't need process" | Simple issues have root causes too. Process is fast for simple bugs. |
| "Emergency, no time for process" | Systematic debugging is FASTER than guess-and-check thrashing. |
| "Just try this first, then investigate" | First fix sets the pattern. Do it right from the start. |
| "I'll write test after confirming fix works" | Untested fixes don't stick. Test first proves it. |
| "Multiple fixes at once saves time" | Can't isolate what worked. Causes new bugs. |
| "Reference too long, I'll adapt the pattern" | Partial understanding guarantees bugs. Read it completely. |
| "I see the problem, let me fix it" | Seeing symptoms ≠ understanding root cause. |
| "One more fix attempt" (after 2+ failures) | 3+ failures = architectural problem. Question pattern, don't fix again. |

## Quick Reference

| Phase | Key Activities | Success Criteria |
|-------|---------------|------------------|
| **1. Root Cause** | Read errors, reproduce, check changes, gather evidence | Understand WHAT and WHY |
| **2. Pattern** | Find working examples, compare | Identify differences |
| **3. Hypothesis** | Form theory, test minimally | Confirmed or new hypothesis |
| **4. Implementation** | Create test, fix, verify | Bug resolved, tests pass |

## When Process Reveals "No Root Cause"

If systematic investigation reveals issue is truly environmental, timing-dependent, or external:

1. You've completed the process
2. Document what you investigated
3. Implement appropriate handling (retry, timeout, error message)
4. Add monitoring/logging for future investigation

**But:** 95% of "no root cause" cases are incomplete investigation.

## Supporting Techniques

These techniques are part of systematic debugging and available in this directory:

- **`root-cause-tracing.md`** - Trace bugs backward through call stack to find original trigger
- **`defense-in-depth.md`** - Add validation at multiple layers after finding root cause
- **`condition-based-waiting.md`** - Replace arbitrary timeouts with condition polling

<!-- PAISHU_META created_at=2026-10-02T13:52:10.455899+00:00 updated_at=2026-10-02T15:27:15.095853+00:00 last_verified_at=2026-10-02T15:27:15.095853+00:00 authority_scope=portable source_hash=sha256:b86cf86176c37b6f7394640123891798cf04b48a6d37cae70e556f8b3cd6dc1e freshness_status=current supersedes=none superseded_by=none -->
<!-- PAISHU_REVIEW_SCOPE source-and-applicability=accepted-scoped; paper-review=qualified; helper-contracts=bounded; full-skill-production=not-verified; Host-discovery=not-verified; promotion=requires-exact-approval -->
