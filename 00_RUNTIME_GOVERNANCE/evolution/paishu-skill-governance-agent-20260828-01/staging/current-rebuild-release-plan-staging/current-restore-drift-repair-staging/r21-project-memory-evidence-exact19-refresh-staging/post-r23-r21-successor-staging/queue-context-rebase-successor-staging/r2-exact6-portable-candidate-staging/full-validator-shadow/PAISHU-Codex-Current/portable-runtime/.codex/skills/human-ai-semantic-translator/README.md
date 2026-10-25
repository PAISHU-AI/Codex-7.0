# Human-AI Semantic Translator

Bidirectional semantic translation between human expression and model-ready language.

The skill preserves intent, operationalizes vague terminology, fills only bounded gaps,
and labels every inference. Its canonical runtime source is this portable directory.

## Modes

- `H2M`: human language to model-ready task language
- `M2H`: model or technical language to clear natural language
- `TERM`: contextual terminology translation
- `ROUNDTRIP`: translation plus semantic-loss audit

## Validation

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/validate_semantic_packet.py packet.json
```

