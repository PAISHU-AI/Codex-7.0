# Human Voice Polisher

A support-only final-pass skill for natural, specific, human-facing language.

Global behavior uses `LIGHT`. Substantive prose may use `STANDARD`, `SPOKEN`, or
`FORMAL-HUMAN`. The skill never changes controlled literals or source facts.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 scripts/lint_human_voice.py draft.txt
```

