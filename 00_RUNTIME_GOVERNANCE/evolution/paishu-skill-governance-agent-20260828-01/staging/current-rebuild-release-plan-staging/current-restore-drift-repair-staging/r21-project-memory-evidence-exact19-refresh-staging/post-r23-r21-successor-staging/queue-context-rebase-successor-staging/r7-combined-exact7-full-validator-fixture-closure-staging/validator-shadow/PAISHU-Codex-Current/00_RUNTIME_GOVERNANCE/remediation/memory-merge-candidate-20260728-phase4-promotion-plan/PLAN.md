# Phase 4 Portable Promotion Frozen Plan

生成时间：2026-07-28T22:08:38.179374+08:00

## 结论

- 计划状态：`blocked_plan_only_no_apply_ready`
- `mutation_authority=false`
- `apply_authorized=false`
- 本阶段没有执行任何 Portable / Live / `$HOME` 写入，也没有重建 Current。
- 两个 Phase 3 skill candidate 已进入 exact-target 计划描述，但当前均不应直接 apply。

## Exact Targets

| Item | Action | Exact target | Target pre-hash | Candidate hash | Status |
|---|---|---|---|---|---|
| `phase4-promote-skill-01` | `replace_exact_file` | `portable-runtime/.codex/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md` | `MISSING` | `sha256:d2e5554d21ba6eb658b388400394133adf1676e5e3cbf6a456b6e33b27e92a50` | `blocked_target_missing_for_replace_exact_file` |
| `phase4-promote-skill-02` | `replace_exact_file` | `portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md` | `sha256:c109a2bf0840033222922b2fa953b1a180e14a7a6bf3e9feac624620e6a0cbfa` | `sha256:0503613218fa2e34b3a3ed1dc0101eff6987b70a837f15636c21e93a920aab71` | `blocked_target_pre_hash_drift_from_phase3_source` |

## 阻断说明

- `portable-runtime/.codex/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`：The requested Portable exact target does not exist, so replace_exact_file cannot be safely planned as an apply-ready operation. Owner must either locate the correct existing target or authorize a separate create_exact_file plan.
- `portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md`：The current Portable target pre-hash differs from the Phase 3 source Portable hash. Replacing it with the Phase 3 candidate could discard current Portable-owned content; regenerate a candidate against the current target before apply.

## 验证命令（仅供后续已授权 apply 后执行）

```bash
# 1. 对每个已授权 target 复查当前 hash 必须等于 plan 中的 target_pre_sha256
python3 - <<'PY'
from pathlib import Path
import hashlib
p = Path('portable-runtime/.codex/skills/knowledge-gated-ecommerce-article-delivery/SKILL.md')
print('exists=', p.exists())
print('sha256:' + hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else 'MISSING')
PY
python3 - <<'PY'
from pathlib import Path
import hashlib
p = Path('portable-runtime/.codex/skills/paishu-content-file-design/SKILL.md')
print('exists=', p.exists())
print('sha256:' + hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else 'MISSING')
PY

# 2. 已授权替换后再跑 Portable/runtime 验证
python3 -B scripts/audit_portable_runtime.py
python3 -B scripts/validate_paishu_ceo_agent.py
python3 -B scripts/validate_paishu_cleaner_agent.py
```

## 风险边界

- `replace_exact_file` 只能在下一阶段重新授权后，对 hash 完全匹配的 exact target 执行。
- `knowledge-gated-ecommerce-article-delivery` 当前 Portable target 缺失，因此不能用 replace 语义 apply；如要纳入 Portable，需要新建独立 `create_exact_file` 计划。
- `paishu-content-file-design` 当前 Portable target 已比 Phase 3 来源更新且内容更多；直接替换会有丢失当前 Portable 治理内容的风险，应先基于当前 target 重新生成 no-loss 候选。
- Live mirror、fresh-session discovery、Current rebuild、package freshness、checksum 和 release gate 都不属于本计划，后续仍需单独授权和单独执行。
