# Design contract checklist

Use this checklist before final handoff.

## P0 gates

- [ ] The target product, audience, job, surfaces, and constraints are named.
- [ ] Every material claim is labeled `observed`, `provided`, `inferred`, or `unknown`.
- [ ] Evidence sources, freshness, confidence, and limitations are recorded.
- [ ] Every reference has Keep, Change, and Do-not-copy boundaries.
- [ ] One coherent visual stance is selected.
- [ ] All nine design dimensions are resolved or explicitly unknown.
- [ ] Defaults and inferences are disclosed with reasons.
- [ ] Copyright, trademark, privacy, confidential-source, and asset-rights boundaries are explicit.
- [ ] `DESIGN.md` contains measurable rules and surface-safe variation, not only adjectives.
- [ ] `implementation-handoff.md` names the next owner and a first-artifact proof.
- [ ] No Open Design daemon, `od` CLI, external browser CLI, MCP installation, remote installer, or authenticated browsing is assumed.
- [ ] No CAPTCHA, access control, or anti-bot barrier was bypassed.

## Quality bar

A second agent should be able to answer without asking:

- What product and audience is this for?
- Which evidence supports each important decision?
- What must be preserved, changed, and never copied?
- Which tokens, layout, components, motion, voice, and asset rules bind?
- How should the contract translate to the target surface?
- What would make the first artifact fail review?

If any answer is missing, revise before handoff.

