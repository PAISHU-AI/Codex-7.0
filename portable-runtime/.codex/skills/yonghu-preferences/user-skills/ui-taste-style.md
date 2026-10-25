# UI Taste Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 1.2 |
| Last Updated | 2026-09-15 |
| Owner | User-controlled local preference skill |

## Purpose

Capture the user's UI and product design expectations for desktop and Web software.

## Trigger Conditions

- Use before UI design, redesign, beautification, visual QA, or implementation of product screens.
- Use when working on desktop/Web tools, dashboards, API-driven apps, admin panels, or SaaS-like screens.

## Behavior Rules

- Avoid generic AI-looking UI.
- Prefer professional product polish over decorative gimmicks.
- Use mature external design/taste skills when useful.
- For a new or materially changed UI, choose an available design Skill and
  define hierarchy, interaction states and acceptance evidence before coding.
  For a bounded fix to an established design, inspect and follow its current
  rules. A named external design Skill is not mandatory when unavailable.
- Consider desktop/Web tool usability, information density, state handling, and maintainability.
- Use screenshots or browser validation when important UI changes are implemented.
- After implementation, compare the actual rendered or interactive result with
  the selected design direction; source formatting alone cannot prove UI quality.
- Pair current UI work with `skill-router-style.md` so the selected Owner chooses an available matching professional Skill.
- Stable UI taste changes should be routed through `user-profile-growth-style.md`.

## Forbidden Behaviors

- Do not rely on template-like default SaaS layouts.
- Do not add random gradients, shadows, or motion without improving hierarchy or usability.
- Do not ignore loading, empty, error, disabled, success, and permission states.

## Output / Acceptance Checks

- UI has clear hierarchy, spacing, typography, and interaction states.
- Design direction is intentional rather than generic.
- Implementation follows existing project patterns when present.

## Related Profile Entries

- `UI-001`
- `UI-002`
- `UI-003`

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-05-16 | Created initial user skill. | Existing UI and product taste preferences. |
| 2026-05-16 | Added V5.0 skill-router and profile-growth coordination. | User requested user-skills to guide UI skill calls and long-term taste. |
| 2026-09-15 | Required an available design direction before material UI work and rendered QA after implementation. | User approved functional absorption of the system-adapted framework. |

<!-- PAISHU_META updated_at=2026-09-15T15:44+08:00 last_verified_at=2026-09-15T15:44+08:00 authority_scope=portable source_hash=sha256:c2a52754b614e18b0567af349b91c9871e530e809622cddcfc14f15836a64781 freshness_status=current supersedes=user-skills/ui-taste-style.md@sha256:c2a52754b614e18b0567af349b91c9871e530e809622cddcfc14f15836a64781 -->
