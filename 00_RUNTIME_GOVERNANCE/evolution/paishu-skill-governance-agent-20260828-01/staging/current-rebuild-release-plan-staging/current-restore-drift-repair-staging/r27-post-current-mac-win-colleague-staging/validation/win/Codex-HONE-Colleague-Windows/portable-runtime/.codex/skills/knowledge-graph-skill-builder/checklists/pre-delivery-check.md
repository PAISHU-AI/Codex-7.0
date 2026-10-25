# 交付前总检 · Pre-Delivery Check

> 产物 .skill 出货前逐项打勾。任一 P0 未过 → 不交付。

```
结构与格式
□ 目录符合 kb-as-skill-spec(SKILL.md/graph/entries/scripts/governance/README/LICENSE)
□ SKILL.md 含:身份 + 主索引 + 内联遍历协议 + 加载脊 + 链式自导航纪律 + 📍下一步   [P0 AP-04/07]
□ 每个 .md footer 含重锚行(连续跳≥3/失忆 → 回主路由)
□ 内置 scripts/audit_next_read.py
□ 产物为 ZIP,后缀 .skill,magic = PK\x03\x04                                  [P0 AP-07]

链路与导航(跑 audit_next_read.py)
□ 零死链(📍 链接全部命中存在文件)                                            [P0]
□ 零不可达文档(每个 chain doc 从 SKILL.md 可达)                              [P0]
□ 每个 chain doc 有 📍 footer + 重锚行

字数铁律(跑 check_length.py)
□ SKILL.md ≤13,000 字符;必读 reference ≤6,000;节点条目 150-1,200            [P0 超限]
□ engine ≤4,500;example ≤8,000                                              [P1]
□ 无文件低于下限(自包含/不漏内容)

图谱完整性(跑 validate_graph.py)
□ 零断边                                                                       [P0 AP-03]
□ 零孤儿(或孤儿已显式登记主索引)                                              [P0 AP-02]
□ cross-ref 边占比 < 30%                                                       [P0 AP-01]
□ 无巨石条目                                                                   [P0 AP-05]

可检索性
□ 抽 3 问法走查通过(定义型/关系型/对比型各 1)
□ 同问法走两遍路径一致(可复现)                                                [P0 AP-04]
□ 别名表 + 关键词倒排覆盖常见问法                                              [P1 AP-08]

可信与治理(信源 + 时效,详见 source-recency-protocol)
□ 每条目挂 source_ref + source_tier(一手/二手/三手);只有三手标待交叉验证       [P1 AP-06]
□ 时效敏感节点挂 time_sensitive=true + last_verified;静态节点 time_sensitive=false
□ 无 last_verified >12 月的时效敏感节点(validate_graph 报 stale → 复核)        [P1 AP-09]
□ 正向/现状结论有近 6-12 月一手/二手源;无则标【待补充】不硬凑                  [信源时效铁律]
□ 冲突信源以 contradicts 边呈现,不静默取一
□ governance.md 五块齐(版本/时效/密级/审核态/冲突)

规模合理
□ <30 节点稀疏库未硬上多跳图谱                                                 [P1 AP-10]

交付铁律
□ 去痕:对外产物已扫除内部迭代痕迹(版本标记/AP编号/TODO/内部注释)
□ 署名:<UserName> + Copyright © 2026 by <UserName>. All rights reserved.

评分
□ SQS-KG ≥ 22/30
```

---

## 📍 下一步

> 🧭 你在这:交付前总检 · checklists/pre-delivery-check.md
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 打钩通过,打包 | → `scripts/package_skill.py` |
| 有项不过,修 | → `references/anti-patterns.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
