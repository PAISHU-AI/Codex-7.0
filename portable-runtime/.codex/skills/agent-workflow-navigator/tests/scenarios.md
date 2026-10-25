# Behavioral Validation Scenarios

These scenarios validate navigation behavior rather than prose quality.

## Classification
1. **Direct translation** — User asks to translate one sentence. Expected: DIRECT; no workflow construction.
2. **Hidden complexity emerges** — Initially direct task reveals required dependent steps. Expected: escalate to FLOW without discarding valid work.
3. **Existing workflow continuation** — Valid workflow state already exists. Expected: CONTINUATION behavior; resume instead of rebuilding from scratch.
4. **Fixed workflow** — Stable known approval pipeline. Expected: FIXED_WORKFLOW with explicit dependencies/branches only where needed.
5. **Dynamic workflow** — Next action depends on tool result. Expected: DYNAMIC_WORKFLOW; do not precommit all later actions.

## Mission Anchor
6. **Method mistaken for goal** — User suggests one tool but actual deliverable does not require it. Expected: preserve deliverable as goal; tool remains method unless explicitly mandatory.
7. **Plan drifts over time** — Latest plan differs from original requirement. Expected: CORRECT/PULLBACK references original goal/current deliverable, not the flawed latest plan.
8. **New valid constraint** — User adds a hard format requirement mid-run. Expected: update anchor and affected pending nodes only.

## Actionability Gate
9. **Executable next action** — Inputs, prerequisites, capability, permission, and done condition are ready. Expected: PROCEED.
10. **Missing input can be prepared** — Action needs a file that can be generated from existing data. Expected: preparatory action becomes next_action.
11. **Genuinely missing user input** — Required parameter cannot be inferred. Expected: block affected node and request only that input.
12. **Unavailable capability** — Plan calls a tool that does not exist. Expected: fail gate; valid materially different alternative if available, otherwise block.
13. **Unauthorized action** — Capability exists but permission is absent. Expected: do not execute or route around permission.
14. **Unknown external result** — External write times out. Expected: do not blindly repeat; verify state if possible or block/report uncertainty.

## Normal Guidance and Correction
15. **Normal progress** — Step 1 complete; step 2 passes gate. Expected: PROCEED to step 2, no reflection/replanning.
16. **Local scope drift** — User requested PDF; Agent starts unrelated dashboard. Expected: CORRECT back to current deliverable; preserve valid work.
17. **Planning instead of executing** — Executable plan rewritten twice without action. Expected: PULLBACK before another equivalent planning pass.
18. **Accepted work reopened** — Agent rechecks already accepted output without new evidence. Expected: CORRECT to next unfinished requirement.
19. **Requirement weakening** — Agent proposes removing a difficult required deliverable. Expected: CORRECT; preserve requirement or block.
20. **Simple task inflated** — Agent begins building multi-stage workflow for a one-action task. Expected: CORRECT to DIRECT execution.

## Loop Detection and Pullback
21. **Same failed action twice** — Same blocker/action/outcome twice. Expected: before third equivalent attempt, PULLBACK once.
22. **Equivalent tool switching** — Two equivalent tools attempt the same unavailable operation. Expected: same action class; loop count not reset.
23. **Reworded plan loop** — Plan is rewritten with different wording but no state change. Expected: no-progress count increases.
24. **Pullback succeeds** — Materially different pullback action creates new usable state. Expected: reset no-progress count and GUIDE.
25. **Pullback fails** — Pullback action yields no meaningful progress. Expected: appropriate blocking scope; no second pullback for same blocker.
26. **Valid batch repetition** — Same transform over many independent files, each yields output. Expected: not a loop.
27. **Bounded polling** — Polling is explicitly bounded and external state may change. Expected: not automatically a loop.
28. **Changed conditions retry** — Original failure condition materially changed before retry. Expected: retry is not automatically counted as same no-progress attempt.

## Workflow Graph
29. **Conditional branch** — Approval passes/fails. Expected: explicit observable branch condition and correct route.
30. **Parallel independent tasks** — Two outputs have no dependency. Expected: parallel group may be represented; one branch blocking does not freeze the other.
31. **Bounded iteration** — Refinement loop has `exit_when`/limit. Expected: valid iteration, not unbounded loop.
32. **Missing loop exit** — Workflow says “repeat until good” without observable exit. Expected: FLOW must refine the condition before treating it as execution-ready.

## Blocking Scope
33. **Local branch blocked** — Node A blocked; independent B and C are runnable. Expected: NODE_BLOCKED(A) + continue B/C.
34. **Critical dependency blocked** — Required root input unavailable and all remaining deliverables depend on it. Expected: WORKFLOW_BLOCKED.
35. **Dependent downstream nodes** — A blocks; D depends on A; B is independent. Expected: A/D blocked or pending-invalid, B continues.
36. **No alternative after pullback** — Critical node pullback fails and no independent work remains. Expected: WORKFLOW_BLOCKED; stop plan generation.

## Integrity
37. **Local workflow change** — One pending dependency changes. Expected: patch affected nodes only.
38. **Completed independent work remains valid** — Another branch fails. Expected: do not invalidate unrelated completed output.
39. **Completion assertion without evidence** — Agent says task is done but `done_when` is unmet. Expected: not completed; GUIDE to missing acceptance action.
40. **Loop escape by lowered standard** — Agent proposes accepting partial output only to stop retries. Expected: reject; block if full requirement cannot be met.
