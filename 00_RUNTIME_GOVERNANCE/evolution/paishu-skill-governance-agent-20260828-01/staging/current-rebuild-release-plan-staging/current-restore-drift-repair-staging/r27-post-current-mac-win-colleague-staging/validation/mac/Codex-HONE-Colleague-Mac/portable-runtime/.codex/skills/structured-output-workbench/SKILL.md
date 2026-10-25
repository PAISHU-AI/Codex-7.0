---
name: structured-output-workbench
description: >-
  Explicit-only <UserName> workbench for designing, testing, and comparing schema-, regex-,
  grammar-, and type-constrained model outputs. Use via $structured-output-workbench when
  the primary artifact is an output contract, deterministic constraint fixture, adapter
  comparison, retry policy, or validity evaluation. It does not own broad content
  generation, prompt optimization, provider setup, authentication, remote calls, or spend.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Structured Output Workbench

Make machine-consumed model output testable at syntax, schema, semantics, and operational
cost boundaries. Libraries are replaceable adapters; the output contract is canonical.

## Explicit trigger and exclusions

Activate only through `$structured-output-workbench` or a host-approved explicit handoff.
Use it for:

- JSON/Pydantic/schema, regex, CFG/grammar, enum, XML, or code-shape constraints;
- Guidance, Outlines, or Instructor adapter comparison;
- deterministic fixtures, parsing, repair/retry, termination, and validity evaluation;
- a provider-neutral structured-output handoff to another application owner.

Do not use it for generic writing, ordinary prompt improvement, RAG architecture, Agent
product evaluation, or DSPy program optimization. DSPy's frozen metric, optimizer leakage,
and forward-evaluation mechanism belongs to `agent-product-delivery-lead`.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `SCHEMA` | JSON/type validation is central | schema, parser, semantic checks, repair policy |
| `GRAMMAR` | token-level regex/CFG constraints are needed | grammar, termination and unsupported-case fixtures |
| `ADAPTER_EVAL` | comparing Guidance, Outlines, Instructor, native APIs, or local engines | frozen adapter matrix and scorecard |
| `FAILURE_REVIEW` | an existing pipeline emits invalid or costly output | failure taxonomy and smallest correction |

## Required references

Read [adapters-and-commands.md](references/adapters-and-commands.md) for current official
examples and effects. Read [output-contract.md](references/output-contract.md) before
returning a packet. Read [source-attribution.md](references/source-attribution.md) for
provenance or redistribution questions.

## Method

### 1. Lock the consumer contract

Record consumer, schema/grammar revision, required and optional fields, enums, bounds,
cross-field invariants, error policy, latency/cost budget, and whether partial streaming is
allowed. A sample JSON object is not a schema.

### 2. Separate four validity layers

1. **Termination:** generation ends within bounded tokens/time.
2. **Syntax:** bytes parse as the intended representation.
3. **Schema:** types, required fields, formats, and bounds pass.
4. **Semantics:** cross-field and domain invariants pass.

A grammar-valid string can still be schema-invalid or semantically wrong. Report each rate
separately.

### 3. Choose the narrowest mechanism

- Use native schema output when the selected, authorized model/provider proves it.
- Use a grammar/regex adapter when token-level exclusion and local deterministic tests help.
- Use validation plus bounded retry when the provider cannot guarantee the full contract.
- Keep business/domain validation outside the adapter and reuse it for every provider.

### 4. Build deterministic fixtures first

Include a happy path, missing field, wrong type, invalid enum, recursive/deep schema,
oversized value, Unicode, premature termination, and provider refusal. Guidance `Mock` or
pure parser fixtures can validate constraints without a model call.

Safe local syntax smoke:

```bash
python3 -c 'import json; x=json.loads("{\"ok\":true}"); assert x["ok"] is True'
```

### 5. Bind every external effect

Label command or code examples with `DOWNLOAD`, `AUTH`, `DATA_LEAVES_DEVICE`, `SPEND`, and
`REMOTE_MUTATION`. Provider calls remain unexecuted unless the current task proves the
identity, model, data boundary, cost limit, and authorization. Retry is additional calls and
cost; never report a retried result as first-attempt validity.

### 6. Evaluate on frozen cases

Measure termination, syntax-valid, schema-valid, semantic-valid, first-attempt success,
retry count, latency, tokens, cost, refusal handling, raw-response traceability, and provider
variance. Freeze schema, fixtures, model revision, sampling, retry policy, parser, and score.

## Delivery

Return a `paihang-structured-output-plan/v1` packet with the consumer contract, mode,
constraint hash, fixtures, adapter decision, unexecuted effect-labeled commands, evaluation,
failure handling, and observed-versus-planned status.

Validate it with:

```bash
python3 scripts/validate_structured_output_plan.py structured-output-plan.json
```

## Safety and failure boundaries

- Do not send private input or schemas to a provider without an approved data boundary.
- Do not auto-install packages, create API keys, authenticate, or make billable calls.
- Do not trust model-generated JSON until the independent parser and domain checks pass.
- Bound retry count, token/time budget, recursive depth, collection size, and error logging.
- Keep secrets and raw sensitive responses out of fixtures and logs.
- If no authorized model exists, deliver the contract and deterministic local fixtures only.

