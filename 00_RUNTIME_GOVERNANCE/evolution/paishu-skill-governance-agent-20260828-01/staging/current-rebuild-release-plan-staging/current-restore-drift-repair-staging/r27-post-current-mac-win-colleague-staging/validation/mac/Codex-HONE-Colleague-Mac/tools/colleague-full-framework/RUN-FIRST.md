# Run First

The main platform installer can run the personalizer automatically. To inspect
or rerun it manually from the installed project folder:

```bash
python3 tools/personalize/create_personal_codex_capabilities.py --dry-run --agent-set full --owner-name "<your-name>" --brand-name "<your-brand>" --prefix "<ascii-prefix>"
python3 tools/personalize/create_personal_codex_capabilities.py --apply --agent-set full --owner-name "<your-name>" --brand-name "<your-brand>" --prefix "<ascii-prefix>"
```

This creates target-owned Custom Agent templates, an empty personal knowledge
root, a capability-builder Skill, clean workspace governance files, and
white-label visual/layout rules. It does not deploy the vector service or ingest
knowledge.
