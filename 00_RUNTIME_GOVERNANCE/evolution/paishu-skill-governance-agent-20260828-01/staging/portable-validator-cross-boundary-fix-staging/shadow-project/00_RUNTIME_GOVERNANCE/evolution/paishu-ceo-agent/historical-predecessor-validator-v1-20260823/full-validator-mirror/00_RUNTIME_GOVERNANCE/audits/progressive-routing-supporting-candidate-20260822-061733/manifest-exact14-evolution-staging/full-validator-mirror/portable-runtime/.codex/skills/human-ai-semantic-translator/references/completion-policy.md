# Completion Policy

Use this policy when the source is incomplete, ambiguous, or consequential.

## Evidence classes

| Label | Meaning | Allowed treatment |
|---|---|---|
| `[explicit]` | Directly stated or present in a supplied source | Preserve faithfully |
| `[inferred]` | Strongly implied, low-risk completion | Include with rationale/confidence |
| `[branch]` | Multiple reasonable meanings | Show conditions and alternatives |
| `[unknown]` | Missing and not safely inferable | Leave open or ask |
| `[verified]` | Checked against an authoritative source in this task | Cite or identify evidence |

Never upgrade `[inferred]` to `[explicit]` or `[verified]`.

## G0 Normalize

Use when only expression is incomplete:

- remove repetition and filler;
- resolve pronouns when the referent is unambiguous;
- turn colloquial verbs into precise actions;
- preserve tone unless target format requires a different register.

## G1 Infer

All conditions must hold:

1. One interpretation is materially more likely than alternatives.
2. A wrong guess is cheap and reversible.
3. The inference does not create facts, commitments, authority, or external side effects.
4. The inference is labeled or summarized.

Examples: expected headings for a draft report; basic empty/error/loading states for a
prototype; requesting a concise JSON object when the user explicitly needs API input.

## G2 Branch

Use when two or more interpretations would produce different useful outputs.

```text
If "上线" means internal preview -> build and deploy to a private test environment.
If "上线" means public production -> require release, security, rollback, and approval gates.
```

Recommend one branch only when the basis is explicit.

## G3 Ask

Ask a focused question when the answer changes:

- legal rights, obligations, jurisdiction, or filing;
- money, price, budget, payment, tax, or procurement authority;
- production data, deployment, deletion, migration, or permissions;
- medical, physical, employment, or personal-data consequences;
- the core audience, product thesis, acceptance standard, or final publishing channel.

Ask at most three questions at once. Continue with a clearly labeled draft only when doing
so is safe and useful.

## Conflict handling

When source statements conflict:

1. preserve both statements;
2. identify the conflicting field;
3. do not silently choose the newest-looking or more detailed statement;
4. use evidence priority if the user/project defines one;
5. otherwise ask or provide conditional outputs.

## Completion budget

Do not expand a one-sentence request into a large specification by default. Add only what
the next actor needs to avoid a predictable execution failure. Put optional improvements
under `Suggested additions`, not into the authoritative translation.

