# Structured Output Adapter Cards

Verified from official first-party sources on 2026-07-19. Examples were not executed.

## Guidance

Official source: [Guidance](https://github.com/guidance-ai/guidance). The local `Mock`
surface supports deterministic grammar tests without a provider call:

```python
from guidance import gen
from guidance.models import Mock
grammar = "expr=" + gen(regex=r"\d+([+*]\d+)*", name="expr")
assert grammar.match("expr=12+7*3") is not None
assert grammar.match("expr=12+*3") is None
Mock(b"<s>expr=12+7*3") + grammar
```

Package installation is `DOWNLOAD`; a real model adapter may add GPU, authentication,
data transfer, or spend. Test termination, invalid prefixes, Unicode, nested structures,
and unsupported grammar features.

## Outlines

Official docs: [Outlines Generator](https://dottxt-ai.github.io/outlines/main/features/core/generator/).
Current v1 behavior returns raw text for schema types; parse independently:

```python
raw = generator("Recommend a book", max_new_tokens=100)
book = BookRecommendation.model_validate_json(raw)
```

Model acquisition may be `DOWNLOAD/GPU`; provider-backed models may add
`AUTH/DATA_LEAVES_DEVICE/SPEND`. Keep schema parsing and semantic checks outside the
generator.

## Instructor

Official docs: [Instructor models](https://python.useinstructor.com/concepts/models/).
This example is `AUTH/DATA_LEAVES_DEVICE/SPEND` and must remain unexecuted without approval:

```python
client = instructor.from_provider("openai/gpt-4o-mini")
obj = client.create(response_model=Schema, messages=[...])
```

Record first-attempt validity separately from retry success. Preserve a redacted raw
response/error for diagnosis and cap retries, tokens, latency, and cost.

## Adapter-independent tests

- termination and maximum tokens/time;
- syntax, schema, and semantic validity as separate metrics;
- recursive, deep, wide, Unicode, empty, refusal, truncated, and malicious-text fixtures;
- first-attempt versus repaired/retried result;
- provider/model revision, sampling, latency, token, cost, and raw-response evidence.

