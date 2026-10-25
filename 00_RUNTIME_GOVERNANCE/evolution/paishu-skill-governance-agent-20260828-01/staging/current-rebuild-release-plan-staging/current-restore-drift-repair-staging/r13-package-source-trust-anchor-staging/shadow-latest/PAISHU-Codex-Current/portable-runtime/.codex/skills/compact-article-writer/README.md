# Compact Article Writer

Chinese micro, short, and medium-length article creation for roughly 100-2500 characters.

The skill routes longer work to `master-voice-writer` and uses `human-voice-polisher` only
as the final support layer.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/validate_article_brief.py brief.json
```

