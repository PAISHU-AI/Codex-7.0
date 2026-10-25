# Install And Use

Run Kimi with this root as a skills directory:

```bash
kimi --skills-dir "/Users/hinchamtsang/GPT Codex PAISHU HONE /output/generated-skills/kimi-native-skills"
```

Or let Codex drive Kimi through the adapter:

```bash
python3 portable-runtime/.codex/skills/kimi-cli-adapter/scripts/kimi_run.py \
  --skills-dir "/Users/hinchamtsang/GPT Codex PAISHU HONE /output/generated-skills/kimi-native-skills" \
  --formal-carrier pptx \
  --prompt-file /absolute/path/prompt.md \
  --out-dir /absolute/path/kimi-run \
  --label carrier-generation \
  --timeout-seconds 120 \
  --confirm-external-send
```

The second command sends prompt content to Kimi. Use it only after the prompt
envelope is redacted and approved for external send.

For formal or near-final HTML/PPTX/PDF, add one `--formal-carrier` flag per
requested carrier. The adapter defaults those Kimi-first carrier generation runs to model
`K3-256k` and requested thinking `high`. If the installed Kimi CLI has no
thinking flag, the wrapper records thinking in the prompt envelope and manifest
instead of passing an unsupported CLI argument.

If the run is delegated through a sub-agent, AgentSwarm, cluster-agent, or
background-agent worker, add the matching `--agent-context` flag to the wrapper
and keep the same Kimi-first defaults. Worker agents inherit `K3-256k`, thinking
`high`, external-send approval, and the immediate fallback rule.

The prompt envelope may include the complete approved PAISHU visual plan:
layout, typography, font families, font sizes, colors, spacing, PPTX layout
specification, document visual design contract, motion/static fallback, and
PAISHU-ppt visual rules. This is guizang-ppt-equivalent in visual capability
semantics only; the actual chain remains PAISHU-ppt plus PAISHU visual plans
plus Kimi K3 first-pass carrier generation plus Codex/PAISHU local
materialization and QA.

Direct Kimi provider failures immediately return a Codex/PAISHU local fallback signal.
Use `--retry-transient-failures --max-attempts 3` only when the current task
explicitly wants transient timeout/empty-response/provider-command retries; do
not keep sending prompts merely to reach 3 attempts.
