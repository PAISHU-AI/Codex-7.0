# 五项旧 Skill 退役回执

日期：2026-09-25。用户指定五项旧通用 Skill 生成工具，要求再次验证并在必要时将能力并入仍在使用的 Skill。执行依据为本目录 `PLAN.json`、`LIVE-RETIREMENT-PLAN.json` 与 `LIVE-TAIL-PLAN.json` 的精确目录和前态哈希。

## 结论

五项旧目录已从 Canonical Portable 与 Live 各移除一次：`skill-forge`、`single-file-skill-forge`、`anthropic-skill-creator`、`superpowers-writing-skills`、`37-skill-distillation-pro`（Skill 名为 `skill-distillation-pro`）。每端精确删除 181 个文件，没有建立工作区内备份或回滚副本。原用户 ZIP、历史来源记录和其他 Skill 的真实血统说明未改写。

## 能力接续

| 原能力 | 当前承担者 |
|---|---|
| 单文件与复杂架构取舍 | `professional-skill-factory/references/architectural-skill-design.md` |
| 通用链式导航审核 | `professional-skill-factory/scripts/audit_next_read.py`；CEO 测试已改读此工具 |
| 无 Skill 基线、正反例、相邻能力诱饵、描述迭代 | `professional-skill-factory/references/evaluation-and-iteration.md`；有冻结任务和评分时由 `skill-optimizer-loop` 定向支持 |
| 长资料提炼多个有来源依据的 Skill | 工厂内的 `ria-tv-plus-workflow.md`、`artifact-contract.md`、`provenance.md`、两份 schema 和 `pipeline_state.py` |
| `source:skill-creator` 显式来源别名 | 活跃来源注册表指向 `professional-skill-factory`；2026-08 历史来源矩阵保留原记录，生成器以当前目标覆盖 |

`skill-optimizer-loop`、知识库 Skill 编译器、治理控制图和 CEO 渐进路由测试中的执行交接已迁到新工厂。三件套 Next-Read 协议与原包的 `3.0.0` 兼容版本保持一致；新工厂标为 PAISHU Revision 2。MIT 上游适配的来源记录和许可告知保留在工厂 `references/provenance.md`。

## 验收与边界

- Portable 与 Live 各有 354 个 Skill，Skill 文件差异 0；Custom Agent 文件差异 0；单一 `PAISHU Source Route` 有效。
- 严格 frontmatter 354/354、执行层、354 条来源审查、88-source 显式别名及运行时路由控制均通过。
- 新工厂 83 项测试中 82 项通过、1 项因本机大小写不敏感文件系统跳过；Portable 与 Live 的三件套检查通过。新版 ZIP CRC 通过，含内部 LICENSE、所需工具和来源许可记录。
- CEO 渐进路由测试 14 项中 3 项仍因旧有四个 policy 源哈希失配失败；迁入的导航审核器相关测试通过，没有新增失败。
- 全局审计仍非全绿：Host/Portable memory 差异 211 条及既有敏感名称复核项在本次范围外。Live 路由扫描器对无关文档的 `and` 误报仍在。
- `skill-inventory-snapshot.json` 留作退役前基线。生命周期扫描识别五项为 removed，但因另四个 Skill 的 7 条待复核发现拒绝自动重建快照；未通过修改 allowlist 掩盖这些发现。
- Current 与同事包未重建，旧派生包可能仍包含退役目录；新会话的语义自动选择仍为 `manual_check`。

交付收尾只生成 `memory_staging/post-delivery/20260925-153404-683540-五项旧Skill退役与新工厂能力接续.md` 记忆提案与 34 条只读残留候选；没有执行残留清理或 Host 记忆同步。

机器回执见 `RETIREMENT-RECEIPT.json`。交付包：`输出/Skill包与插件包/generated-skills/20260925-three-skill-suite-v3.0.0-paishu-r2/`；上一版套件作为同一内容线的上一版本保留。

<!-- PAISHU_META updated_at=2026-09-25T15:33+08:00 last_verified_at=2026-09-25T15:33+08:00 authority_scope=project source_hash=sha256:b33ef53ee1acca041ae9797e11f00ef3cfaad2d84f59089be05f92f9ef9f1db6 freshness_status=current supersedes=three-skill-generator-20260925/INSTALL-RECEIPT.md -->
