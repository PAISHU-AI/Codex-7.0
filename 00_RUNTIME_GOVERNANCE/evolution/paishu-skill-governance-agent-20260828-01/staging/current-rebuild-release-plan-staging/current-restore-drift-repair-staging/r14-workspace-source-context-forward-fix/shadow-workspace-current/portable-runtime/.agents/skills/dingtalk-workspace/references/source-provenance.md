# Source provenance

Reviewed on 2026-07-17. This is a platform-neutral, single-entry adaptation of the official mono skill model; it contains no copied executable code and does not install the CLI.

| Official source | Snapshot | License | Used for |
|---|---|---|---|
| [DingTalk-Real-AI/dingtalk-workspace-cli](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli) | `642e676f792fb0822ce75cbfed56ca5160f03d60` | Apache-2.0 | `dws` discovery model, JSON/dry-run behavior, product surface, authentication boundary, mono vs multi skill design |
| [Official bundled mono SKILL.md](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/blob/main/skills/SKILL.md) | same repository snapshot | Apache-2.0 | Product routing, schema-first command construction, confirmation and batch guardrails |
| [Official Chinese README](https://github.com/DingTalk-Real-AI/dingtalk-workspace-cli/blob/main/README_zh.md) | same repository snapshot | Apache-2.0 | Installation/auth facts and enterprise-admin authorization boundary |

The upstream CLI is discovery-driven and may change commands and parameters. The installed binary's `--help` and `dws schema` output are the runtime authority. Re-check the official release before revising this adapter.
