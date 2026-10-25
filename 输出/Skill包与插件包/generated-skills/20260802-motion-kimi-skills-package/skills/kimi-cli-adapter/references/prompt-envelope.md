# Prompt Envelope

Create a prompt file before calling Kimi. Keep it narrow and auditable.

## Template

```markdown
# Kimi Adapter Task

Purpose:
- <one bounded task>

Approved Source Summary:
- <source-backed facts only>

Excluded Data:
- secrets
- credentials
- raw private corpus
- private contact or payment details

Allowed Claims:
- <facts Kimi may use>

Forbidden Claims:
- <claims Kimi must not invent>

Output Format:
- <outline, JSON, slide notes, draft, checklist>

Quality Bar:
- Flag missing evidence instead of filling gaps.
- Keep uncertain points under "needs source".
- Do not add provider, product, legal, medical, financial, or policy claims
  unless included in the approved source summary.
```

## Review

Before running, compare the prompt file against the task and remove any data that
does not need to leave the workspace.
