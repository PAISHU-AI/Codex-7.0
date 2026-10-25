# G11 Remaining Closure Plan

## Read When

- Before attempting to close G11 Plugins / MCP / Apps / Tools after the
  2026-07-24 fresh-session discovery probe.
- Before invoking any provider, connector, App surface, MCP external service,
  or remote E2E check for PAISHU Runtime governance.

## Owner

Rule Governor + Runtime Agent Expert.

## Update Trigger

- G11 provider authorization, protected App state, remote E2E, or fresh-session
  discovery evidence changes.
- The user grants a new bounded A2 authorization for provider/App/remote checks.
- A refreshed G01-G15 audit replaces the historical manual_check artifact.

## Validation

- Read-only local validation: `python3 -B scripts/validate_paishu_ceo_agent.py`
  and `python3 -B scripts/validate_paishu_cleaner_agent.py`.
- G11 source evidence:
  `00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260723-054746/EVIDENCE-INDEX.jsonl`
  record `EV-G11-11`.
- No `GLOBAL_CLOSED` claim unless a fresh queue records every required gate.

## Current Evidence

- Fresh-session Codex task `019f901a-2515-7851-af28-00dc71470dee` completed a
  read-only probe.
- The fresh task confirmed project rules and user-skills were discoverable.
- `paishu-ceo-agent` local carrier and Live mirror validation passed:
  `ok=true`, `live_parity=true`, `live_resource_parity=true`.
- `paishu-cleaner-agent` local carrier and Live mirror validation passed:
  `ok=true`, `live_parity=true`.
- Cleaner validation still reports `fresh_session_discovery=manual_check`.
- Catalog task `VERIFY-REGISTRY-DISCOVERY` is owned by
  `manual-user-action`, has `handler=null`, and allows either verified discovery
  or a recorded `manual_check`.

## Local Subitems That Can Be Treated As Pass

- Project rules and user-skills are discoverable in a newly created Codex task.
- Local custom-Agent carrier files are present and valid.
- Live custom-Agent mirrors are byte-parity clean for the local validators.
- No provider, connector, App, or remote action was needed for these local
  subitems.

## Remaining G11 Manual Items

1. Provider authorization inventory.
   - Required authority: explicit provider/connector read authorization.
   - Evidence needed: installed/available/authenticated/unauthenticated status
     per provider without reading secrets.
   - Pass condition: capability state is one of
     `available-authorized`, `available-unauthorized`, `missing`, or `unknown`
     with evidence and no silent login/setup.

2. Protected App state.
   - Required authority: explicit App inspection authorization.
   - Evidence needed: App surface availability and protected-state behavior
     without changing account, workspace, permissions, or content.
   - Pass condition: protected state is read back or recorded as unavailable /
     unauthorized / manual_check.

3. Remote E2E behavior.
   - Required authority: explicit remote E2E authorization for exact target
     provider/App/resource.
   - Evidence needed: bounded read-only request/response or a truthful
     unavailable/unauthorized result.
   - Pass condition: external data boundary, account/project scope, cost,
     mutation=false, and independent read-back are recorded.

4. Full fresh-session Custom Agent discovery closure.
   - Required authority: either a platform-native fresh-session discovery receipt
     that marks discovery pass, or acceptance that this subitem remains
     `manual_check`.
   - Evidence needed: result from a new task or platform-provided discovery
     surface that does not rely only on static file presence.
   - Pass condition: discovery is proved by runtime behavior, not just file
     validation.

## Forbidden In This Plan

- Do not call a provider/App/connector/MCP external service without a new
  explicit authorization naming the target and action.
- Do not log in, install, upgrade, broaden scopes, spend money, upload data, or
  change remote resources.
- Do not sync Live.
- Do not rebuild Current.
- Do not write Queue status or claim `GLOBAL_CLOSED`.
- Do not treat provider/App unavailable or unauthorized status as a failure when
  it is the truthful bounded result.

## Recommended Next Authorization

```text
授权执行 G11 provider/App/remote 只读能力盘点：只允许读取当前已安装/已授权 connector、App、MCP/tool surface 的 availability/auth 状态并记录 available-authorized / available-unauthorized / missing / unknown；不登录、不安装、不上传、不写远端、不执行 remote E2E，不同步 Live，不重建 Current，不声明 GLOBAL_CLOSED。
```

## Optional Later Authorization

```text
授权执行 G11 remote E2E 只读探测：仅针对我随后列出的 exact provider/App target，执行 mutation=false 的最小 read-only E2E；不登录新账号、不扩大权限、不写远端、不同步 Live，不重建 Current，不声明 GLOBAL_CLOSED。
```
