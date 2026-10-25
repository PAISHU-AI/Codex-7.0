# Output Contracts

## Clean

Return only the target translation. Use for low-risk wording cleanup when the user does not
need an audit trail.

## Annotated

```markdown
## Translated
...

## Completion notes
- [inferred] ... because ...
- [branch] If ... then ...
- [unknown] ...

## Questions
1. ...
```

## Dual

| Source meaning | Target expression | Status |
|---|---|---|
| ... | ... | explicit/inferred/branch/unknown |

Use for terminology review, stakeholder alignment, and training.

## Packet

```json
{
  "schema_version": 1,
  "mode": "H2M",
  "domains": ["software"],
  "source_summary": "Create a refined internal dashboard",
  "target_audience": "coding agent",
  "translation": {
    "objective": "Build an internal dashboard for daily operational review.",
    "context": [],
    "inputs": [],
    "constraints": [],
    "required_process": [],
    "output_contract": [],
    "acceptance_criteria": [],
    "non_goals": []
  },
  "completion": {
    "explicit": [],
    "inferred": [],
    "branches": [],
    "unknowns": []
  },
  "risk": {
    "level": "low",
    "requires_confirmation": false,
    "reasons": []
  }
}
```

`mode` must be `H2M`, `M2H`, `TERM`, or `ROUNDTRIP`. Risk is `low`, `medium`, or
`high`. A high-risk packet must set `requires_confirmation` to `true`.

## Roundtrip

Return:

1. target translation;
2. back-translation into the source reader's register;
3. semantic deltas: added, removed, narrowed, broadened, or unresolved;
4. decision: pass, revise, or ask.

Roundtrip passes only when additions are labeled, protected constraints remain intact,
and no unsupported commitment appears.

