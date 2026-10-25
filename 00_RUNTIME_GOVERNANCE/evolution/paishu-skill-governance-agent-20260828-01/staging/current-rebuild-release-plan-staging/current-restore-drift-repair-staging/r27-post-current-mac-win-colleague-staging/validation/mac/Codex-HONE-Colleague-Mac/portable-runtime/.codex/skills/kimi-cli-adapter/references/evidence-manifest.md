# Evidence Manifest

Every run writes `kimi_cli_manifest.json`.

Required fields:

- `schema`: `paihang-kimi-cli-manifest/v1`.
- `created_at_utc`.
- `command`: argv list without secrets.
- `kimi_path`.
- `kimi_version`.
- `skills_dirs`: absolute Kimi-native skills directories passed through with
  repeated `--skills-dir`, or an empty list.
- `formal_carriers`: HTML/PPTX/PDF carrier labels for formal or near-final
  Kimi-first runs.
- `agent_contexts`: wrapper caller context, such as `host`, `sub-agent`,
  `agentswarm`, `cluster-agent`, or `background-agent`.
- `agent_inheritance_policy`: formal HTML/PPTX/PDF runs inherit the same
  Kimi-first route and `K3-256k` / thinking `high` defaults across sub-agent,
  AgentSwarm, cluster-agent, and background-agent contexts unless the current
  task explicitly overrides them.
- `carrier_defaults`: <UserName> default carrier model/thinking policy and whether
  defaults were applied.
- `visual_plan_access`: whether the run may include the complete approved
  visual plan in the prompt envelope, including layout, typography, font
  families, font sizes, color palette, spacing grid, PPTX layout specification,
  document visual design contract, motion/static fallback, and <UserName>-ppt visual
  rules. Kimi still cannot read local files directly or receive prohibited
  data.
- `visual_generation_chain`: the actual visual generation owner chain. It must
  state that <UserName>-ppt plus <UserName> visual plans provide the visual capability
  semantics, Kimi K3 performs first-pass carrier generation when available, and
  Codex/<UserName> performs local materialization and QA. It must also state that
  `guizang-ppt` was not called, owned, or used as execution evidence.
- `selected_model`: selected Kimi model. Formal or near-final HTML/PPTX/PDF
  runs default to <UserName> semantic model `K3-256k` unless explicitly overridden.
- `cli_model`: installed Kimi CLI model alias passed to `--model`, such as
  `kimi-code/k3-256k` when the local Kimi config exposes that alias.
- `model_resolution`: sanitized model-resolution evidence from
  `kimi provider list --json`, including requested model, CLI alias, display
  name, model id, context size, supported efforts, default effort, source, and
  resolution error when lookup failed. Do not record provider secrets.
- `selected_thinking`: selected Kimi thinking level. Formal or near-final
  HTML/PPTX/PDF runs default to `high` unless explicitly overridden.
- `thinking_cli_supported`: whether the installed Kimi CLI help surface exposes
  a `--thinking` flag.
- `thinking_passed_to_cli`: true only when the wrapper passed an available
  `--thinking` CLI flag.
- `thinking_delivery`: `cli-flag`, `prompt-envelope`, or `none`.
- `prompt_file`.
- `prompt_sha256`.
- `response_file`.
- `stderr_file`.
- `exit_code`.
- `timeout_seconds`: bounded Kimi execution timeout, 1-600 seconds.
- `max_attempts`: maximum provider prompt attempts, 1-3. This is a ceiling,
  not a required attempt count.
- `retry_transient_failures`: whether timeout, empty-response, and provider
  command errors may retry up to `max_attempts`. Auth/token/quota failures
  remain terminal.
- `attempt_count`: number of Kimi prompt attempts actually run.
- `fallback_after_attempts`: number of attempts actually run before
  Codex/<UserName> local fallback is recommended.
- `stop_reason`: `success`, `terminal-provider-failure`, or
  `attempts-exhausted`.
- `attempts`: per-attempt exit code, timeout flag, failure class, response
  file, and stderr file.
- `timed_out`: true when the wrapper killed a timed-out prompt run.
- `failure_class`: null, `empty-response`, `provider-auth-token-or-quota`,
  `timeout`, or `provider-command-error`.
- `fallback_recommended`: true when Codex/<UserName> local fallback is required.
- `data_leaves_device`: always `true` for `kimi -p`.
- `confirmation`: must be `confirm-external-send`.
- `mutation_authority`: always `false`.
- `provider_mutation`: always `false`.
- `notes`.

The manifest proves execution shape, not factual correctness of Kimi output.
