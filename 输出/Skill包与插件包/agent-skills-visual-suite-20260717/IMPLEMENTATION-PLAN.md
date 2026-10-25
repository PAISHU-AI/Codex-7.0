# Agent Skills A/B/C HTML Suite Implementation Plan

> **For agentic workers:** Execute inline in the current Codex session. The workspace is not a Git repository, so worktree and commit steps are intentionally omitted under the project no-commit rule.

**Goal:** Build four self-contained offline HTML files that present all 11 governed Agent adapters as an overview atlas, an A3 poster, an interactive dashboard, and a unified entry page.

**Architecture:** Each HTML file owns its markup, styles, data, and optional JavaScript so it can be copied or opened independently. A and C embed the same verified 11-item dataset; B carries a compressed static projection; the index links the three artifacts without loading shared runtime dependencies.

**Tech Stack:** Semantic HTML5, CSS Grid/Flexbox, CSS custom properties, vanilla JavaScript, headless Chromium for runtime and visual QA.

---

### Task 1: Shared data contract and source lock

**Files:**
- Read: `00_RUNTIME_GOVERNANCE/manifests/agent-skills-policy.json`
- Read: `00_RUNTIME_GOVERNANCE/audits/CURRENT_CHINA_VENDOR_AGENT_SKILLS_REVIEW.md`
- Create: `output/agent-skills-visual-suite-20260717/01-agent-skills-overview.html`

- [ ] Encode exactly 11 adapter records with `id`, `nameZh`, `vendor`, `owner`, `domain`, `capabilities`, `scenarios`, `dependency`, `risks`, and `noAuto`.
- [ ] Add the shared governance statement `explicit-or-paishu-selected` and `report-only-unless-authorized`.
- [ ] Verify the embedded ID set against the policy manifest with a local validation command.

### Task 2: A — single-screen capability atlas

**Files:**
- Create: `output/agent-skills-visual-suite-20260717/01-agent-skills-overview.html`

- [ ] Build a single-screen hero, five PAISHU owner groups, and 11 adapter cards.
- [ ] Render cards from the verified dataset and open an accessible detail dialog on click or Enter.
- [ ] Make the dialog close via close button, backdrop click, and Escape while restoring focus.
- [ ] Verify desktop and mobile layouts and confirm all 11 detail triggers work.

### Task 3: B — A3 static poster

**Files:**
- Create: `output/agent-skills-visual-suite-20260717/02-agent-skills-poster.html`

- [ ] Build a fixed A3 landscape poster with a PAISHU ownership thesis, five domain bands, and 11 condensed cards.
- [ ] Use only static HTML/CSS; do not require JavaScript or external assets.
- [ ] Add print CSS with `size: A3 landscape`, exact color adjustment, single-page dimensions, and overflow protection.
- [ ] Render a print screenshot and confirm no clipped text or second page.

### Task 4: C — interactive dashboard

**Files:**
- Create: `output/agent-skills-visual-suite-20260717/03-agent-skills-dashboard.html`

- [ ] Add keyword search plus vendor, domain, and PAISHU owner filters.
- [ ] Show live result count, active filter chips, reset control, and empty state.
- [ ] Render matching cards and open a complete detail drawer with capabilities, scenarios, dependency, risks, and no-auto rules.
- [ ] Verify combined filters, reset, keyboard navigation, Escape close, and mobile stacking.

### Task 5: Unified entry page and handoff

**Files:**
- Create: `output/agent-skills-visual-suite-20260717/index.html`
- Create: `output/agent-skills-visual-suite-20260717/README.md`

- [ ] Explain the three versions with a short decision guide and direct local links.
- [ ] Include the current governed inventory statement: 11 top-level replaceable vendor adapters under PAISHU owners.
- [ ] Add offline/use/print instructions and source-boundary notes.
- [ ] Validate every relative link and confirm all pages open without network access.

### Task 6: Browser and structural verification

**Files:**
- Verify: all four HTML files
- Create: `output/agent-skills-visual-suite-20260717/qa/` screenshots and reports

- [ ] Run structural checks: unique IDs, expected titles, 11-record coverage, no external `http(s)` assets, no TODO markers.
- [ ] Load each page in Chromium at desktop and mobile viewport sizes.
- [ ] Inspect console output and confirm zero errors or warnings caused by page code.
- [ ] Capture one screenshot per version and verify A/B/C visually.
- [ ] Copy the verified folder to `/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/2026-07-17_Agent-Skills-ABC可视化套件/` without overwriting an existing delivery.

