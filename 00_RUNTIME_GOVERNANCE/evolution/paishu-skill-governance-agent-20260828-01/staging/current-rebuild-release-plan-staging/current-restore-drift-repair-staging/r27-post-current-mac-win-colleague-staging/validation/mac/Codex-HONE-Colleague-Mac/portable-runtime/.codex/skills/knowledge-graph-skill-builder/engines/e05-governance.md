# E05 · 治理 Governance

> 让 KG-as-Skill 不腐烂。继承 knowledge-base-architect 治理协议,在图谱语境下落地为产物的 `governance.md`。

---

## governance.md 五块

### 1. 版本
- 库级 version + 每次结构变更记一行 changelog(改了哪些节点/边)。
- 节点级可选 rev,重大修订建 `refines` 边连旧版而非覆盖。

### 2. 时效与信源(详见 `references/source-recency-protocol.md`)
- **信源分级**:每节点挂 `source_ref` + `source_tier`(一手/二手/三手);优先一手,只有三手标待交叉验证。
- **时效分级 + freshness 状态机**:时效敏感节点必挂 `last_verified`;按对今天的龄分 fresh(≤6月)/ aging(6-12月,附 verified 日期)/ stale(>12月,标【待复核】+ 检索附「可能过期」)。
- **信源时效铁律**:正向/现状结论须近 6-12 月一手或二手源;无新鲜源标【待补充】向用户索要,不硬凑。
- **冲突信源**:建 `contradicts` 边呈现分歧,标各自 tier + 日期,不静默取一。
- `validate_graph.py` 自动报:时效敏感节点缺 last_verified 或 >12 月。

### 3. 密级与权限
- 节点级密级:公开 / 内部 / 机密。
- 检索协议可读密级,机密节点在低权限上下文中**返回存在性但不展开**,或脱敏。

### 4. 审核态
- 三档标记继承 KBA:【待补充】(缺专有数据)/【待审核】(AI 推断,挂置信度)/ 已确认。
- 检索命中【待审核】节点时,答案附置信度提示。

### 5. 冲突与去重
- 两节点讲同一实体 → 合并 + 建别名;讲冲突结论 → 建 `contradicts` 边,**不静默删**,让检索能呈现分歧。

---

## 与检索的咬合

治理字段不是摆设——它们进入检索答案:
```
命中节点 → 附 source_ref(溯源)+ last_verified(时效)+ 审核态(可信度)
```
这让产物的回答天然可信、可审计——企业级知识库技能的底线。

---

## 📍 下一步

> 🧭 你在这:E05 治理 · governance.md 就绪
> 契约回执:版本/时效/密级/审核态/冲突 → 全套产物可打包
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 全部就绪,打包 | → `scripts/package_skill.py` |
| 交付前总检 | → `checklists/pre-delivery-check.md` |
| 回看质量门 | → `engines/e04-quality-gate.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
