# Validation

Validate the package locally:

```bash
python3 scripts/validate_kimi_native_skills.py "/absolute/path/to/kimi-native-skills"
kimi --skills-dir "/absolute/path/to/kimi-native-skills" --help
python3 portable-runtime/.codex/skills/kimi-cli-adapter/scripts/kimi_run.py --help
```

Validation checks:

- every skill directory has `SKILL.md`;
- skill names are lowercase letters, numbers, and hyphens;
- descriptions and compatibility fields are present;
- referenced files exist;
- no skill claims final HTML/PPTX/PDF ownership;
- no skill asks Kimi to read raw private local files or secrets.
- Codex-side wrapper examples default to immediate Codex/PAISHU local fallback on
  clear Kimi provider failure; `--max-attempts 3` is only an explicit transient
  retry ceiling.
- formal or near-final HTML/PPTX/PDF examples carry `--formal-carrier`, default
  model `K3-256k`, and requested thinking `high` through Codex-side evidence.
- sub-agent, AgentSwarm, cluster-agent, and background-agent examples inherit
  the same carrier defaults instead of downgrading Kimi.
- visual-plan examples allow the complete approved PAISHU visual packet in the
  prompt envelope while still forbidding direct local file reads and prohibited
  data.
- guizang-ppt-equivalent wording is semantic only; generated evidence must show
  PAISHU-ppt plus PAISHU visual plans plus Kimi K3 first-pass carrier
  generation plus Codex/PAISHU local materialization and QA, not a
  `guizang-ppt` execution step.
