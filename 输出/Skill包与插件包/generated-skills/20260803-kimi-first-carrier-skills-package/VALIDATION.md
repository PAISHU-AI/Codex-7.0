# Validation Summary

Validated on 2026-08-03 in the PAISHU workspace.

## Passed

- `skill_factory.py validate-folder` passed for `kimi-cli-adapter`, `paishu-motion-visual-system`, `paishu-content-file-design`, and the bundled PAISHU-ppt visual rules.
- Kimi adapter forward eval passed: 16 forward, 4 negative, 4 adversarial cases, including automatic formal HTML/PPTX/PDF route recognition, K3-256k/thinking-high default recognition, agent inheritance, first-pass carrier source generation, full visual-plan packet access, guizang-ppt claim guardrail, and fallback cases.
- Motion forward eval passed: 8 forward, 4 negative, 2 adversarial cases, including Kimi-first shared-motion cases and ordinary Kimi non-trigger cases.
- Python syntax compilation passed for Kimi and motion scripts.
- `kimi_health.py` and direct CLI checks found local Kimi CLI at `/Users/hinchamtsang/.kimi-code/bin/kimi`, version `0.31.1`, with prompt mode, `--model`, `--skills-dir`, export, and doctor support. The current help surface does not expose `--thinking`; auth/token/quota remains `available-unknown-auth` until a current approved prompt run succeeds.
- `kimi_run.py` fails closed without `--confirm-external-send`, has bounded `--timeout-seconds`, validates repeated `--skills-dir`, defaults to immediate fallback on clear provider failure, supports explicit `--retry-transient-failures --max-attempts 3`, and emits required `skills_dirs`, `formal_carriers`, `agent_contexts`, `agent_inheritance_policy`, `visual_plan_access`, `visual_generation_chain`, `selected_model`, `selected_thinking`, `thinking_delivery`, `retry_transient_failures`, `attempt_count`, `stop_reason`, per-attempt `failure_class`, and `fallback_recommended` manifest fields.
- Local fake-Kimi tests verified formal carrier defaults without a thinking CLI flag (`--model K3-256k`, prompt-envelope thinking high), future thinking-flag pass-through, explicit model/thinking override behavior, sub-agent/AgentSwarm inheritance, full visual-plan access, guizang-ppt non-call evidence boundary, no-token fallback after 1 attempt, provider command fallback after 1 attempt without retry, provider command fallback after 3 attempts only with `--retry-transient-failures`, missing external-send confirmation fail-closed behavior, and empty response nonzero fallback without calling a real provider.
- `output/generated-skills/kimi-native-skills/scripts/validate_kimi_native_skills.py` passed for the independent Kimi-native skills root.
- `kimi --skills-dir ".../output/generated-skills/kimi-native-skills" --help` confirmed the local CLI accepts the native skills root flag without sending a prompt.
- `audit_skill_lifecycle.py` passed with 301 scanned skills, 0 blockers, 0 warnings.
- Portable/Live parity for changed Skill trees passed after mirror. Full
  `audit_portable_runtime.py` may still fail for separate durable memory drift
  outside this Kimi/visual package.

## Known Boundary

This package does not send a Kimi prompt and does not verify Kimi token/quota availability. Kimi CLI prompt execution is allowed only after current-task external-send approval and still requires Codex/PAISHU source reconciliation, local materialization, and QA before final files are delivered.
