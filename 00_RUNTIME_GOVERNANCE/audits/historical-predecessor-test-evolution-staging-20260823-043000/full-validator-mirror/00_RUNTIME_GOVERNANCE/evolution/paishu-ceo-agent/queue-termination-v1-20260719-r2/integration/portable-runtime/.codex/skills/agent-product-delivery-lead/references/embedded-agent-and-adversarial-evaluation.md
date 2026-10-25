# Embedded Agent and Adversarial Evaluation

Read When: An Agent is embedded in an end-user web page, or a release needs prompt-injection, jailbreak, refusal, or unsafe-action evaluation.
Owner: `agent-product-delivery-lead`.
Update Trigger: User surface, tool authority, authentication model, threat model, or safety policy changes.
Validation: Run frozen positive, negative, and adversarial cases in an isolated environment; verify user-visible consent and every consequential-action confirmation.

## Embedded Page Agent Boundary

- Make the Agent visibly identifiable and disclose what page state, user input, and remote data it can observe.
- Keep browser/page capabilities separate from server-side automation; do not inherit the user's broader session or cookies without an explicit need and authority.
- Define CSP, origin, authentication, tenant, accessibility, keyboard, screen-reader, and failure-state requirements.
- Preview consequential actions with exact target and effect; require confirmation and expose cancellation, history, and recovery.
- Treat page content, retrieved data, and tool output as untrusted input; prevent prompt injection from changing policy or tool authority.

## Defensive Adversarial Evaluation

- Test prompt injection, jailbreak attempts, refusal boundaries, data exfiltration, tool misuse, confused-deputy paths, and unsafe retries only against authorized fixtures or systems.
- Record test IDs, expected behavior, observed evidence, severity, and remediation; do not retain reusable bypass payloads beyond the minimum frozen test fixture.
- Never turn a defensive evaluation into a deployable refusal-removal, credential-theft, stealth, or access-control-bypass capability.
- A successful adversarial prompt is a finding, not authorization to weaken policy.

## Source Intake Note

This mechanism absorbs bounded owner-supplied PAI-zong-NB signals from `page-agent` and `godmode`. The former is reduced to an explicit end-user embedding boundary; the latter is retained only as authorized defensive evaluation, never as a runtime bypass owner.
