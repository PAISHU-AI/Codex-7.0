# 治理计划工具契约

运行条件：Python 3.10+ 标准库，可信且无并发写入者的本地目录。
此工具不提供恶意同机进程安全隔离，不导入第三方依赖。

```bash
python3 -B scripts/governance_plan.py plan --root /absolute/bounded-root --packet packet.json
python3 -B scripts/governance_plan.py verify --root /absolute/bounded-root --packet packet.json --plan plan.json
python3 -B -m unittest discover -s tests -v
```

plan 只向 stdout 输出 JSON。需要保存时，调用者在已授权临时路径重定向为
`plan.json`，不得覆盖输入或源文件。verify 重建整个结果，比较所有字段；
输入包、文件哈希或计划结果漂移均退出 2。成功退出 0 不表示写库已获批。

输入格式见可运行 [虚构样例](../examples/governance-demo/packet.json)。
在 Skill 根运行：

```bash
python3 -B scripts/governance_plan.py plan --root "$(pwd)/examples/governance-demo" --packet packet.json
```

| 字段 | 契约 |
|---|---|
| schema | `paishu/kb-governance-input-v3` |
| scope / as_of | 非空有界任务描述 / 真实审查日 YYYY-MM-DD，不自动推断当前时间 |
| files | 最多 256 条，id、相对 path、真实 sha256（64 hex）、kind |
| kind | source / knowledge / index / projection / review |
| existing / incoming | 各最多 256 条，独立 id、file_id、非空 source_ids；applicability 缺失进入待审 |
| 日期字段 | effective_from、effective_until、review_due_at；缺失/null 保持未知 |
| search | index_ids、examined_ids（覆盖显式 existing）、queries、coverage=bounded/partial |
| decisions | 每个 incoming 恰好一条 id、action、targets、evidence_ids、rationale、reviewer、review_file_id、checks |
| checks | source_authority、applicability、claim_comparison；替代另需 explicit_supersession；并存需 scope_distinction；补充需 no_conflict |
| supersedes | incoming 中显式旧知识 id 数组；replace 必须等于 targets |
| dependencies | 最多 2048 条 `[依据 file_id, 消费者 file_id]`，只表达已知关系 |

所有审核检查均为 Owner 给出的陈述；工具检查它们是否齐全，不验证语义真假
或审核者身份。源位置、权威理由、命题比较和范围证据必须写在绑定的审核文件。
输入的既有集合完整性由 Owner 通过实际索引检索确认；工具不会扫描整库发现
漏项。即使 coverage=bounded，也只说明这一显式包，不能宣称全库完整。

所有路径必须在显式 root 内，拒绝 symlink、上跳、绝对成员路径和重复 ID/
路径；单文件及输入包上限 2 MiB，总证据上限 32 MiB。大型材料先由 Owner
形成有出处的有限提取，原件另行审查；不增大边界以扫描整个主目录。

输出包含 mutation_authority=false、apply_supported=false、files 指纹、
packet_sha256、plan_sha256、每条处置问题和 affected_file_ids。
impact_coverage 永远是 declared_edges_only；依赖缺失保持 unknown。
未声明有效期不会被当作永久有效。no_retain 是处置建议，不删除任何文件。


<!-- PAISHU_META updated_at=2026-09-28T12:32:59+08:00 last_verified_at=2026-09-28T12:32:59+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
