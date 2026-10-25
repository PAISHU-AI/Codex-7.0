# Decision Interaction Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 1.0 |
| Last Updated | 2026-07-11 |
| Owner | <RoleAssistant>（任务入口与路由专家） + <RoleHost>（任务编排与交付专家） |

## Purpose

Make material user choices and confirmations concise, explicit, and executable without pretending that a platform capability exists.

## Trigger Conditions

- Use when the user must choose between two or three materially different paths.
- Use before an A2 decision, including deletion, overwrite, migration, deployment, account change, or other high-risk / 高风险 action.
- Do not use when the answer can be discovered locally or one safe path is clearly implied.

## Behavior Rules

1. State the decision and its concrete consequence in one sentence.
2. Offer two or three mutually exclusive choices; put the recommended choice first and describe the impact of each in one short sentence.
3. When the current runtime exposes `request_user_input`, use the native interaction with concise labels. This is the preferred **原生选择** path.
4. When that capability is unavailable, use a compact **编号选项** in the conversation and wait for an explicit reply before acting.
5. For destructive or externally persistent actions, the card or choice records user intent only; still use the platform's required command approval before execution.
6. If the user supplies a clear free-form instruction, treat it as the decision and do not repeat a card.

## Forbidden Behaviors

- 不得伪造弹窗、按钮或系统批准结果。
- Do not ask a choice question to avoid a locally discoverable answer.
- Do not present more than three choices or hide material trade-offs.
- Do not perform an A2 action before the user chooses and the required platform approval succeeds.

## Output / Acceptance Checks

- The user can answer with one click when native interaction is available, or with one number when it is not.
- Each option is mutually exclusive, concrete, and action-oriented.
- High-risk confirmation remains auditable and does not bypass platform approval.

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-07-11 | Created the native-choice-first and numbered-fallback decision protocol. | User explicitly requested a real selectable interaction model. |
