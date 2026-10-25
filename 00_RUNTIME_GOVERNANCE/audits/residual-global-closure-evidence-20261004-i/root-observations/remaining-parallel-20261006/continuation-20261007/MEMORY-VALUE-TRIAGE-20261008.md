# 剩余记忆差异实际价值初筛 — 2026-10-08

本次只读比较当前规则范围内的普通文件，未写Host/Portable记忆、Queue或Current；七份旧版本不再追索。正文未复制到报告。不是全局语义验收或宿主原子快照。

| 分类 | 文件数 | 结论与处置 |
|---|---:|---|
| Portable独有 | 184 | 均为现存历史摘要；不是全局丢失，保留，不直接灌入Host |
| Host独有 | 129 | 100个Computer History扩展文件、2个用户注记、27个摘要；保留，不删除或默认外发 |
| 同路径不同 | 19 | 11个摘要仅rollout_path行差异；2个摘要有编译包装或补充；3个聚合文件与3个记忆工作规则需内容审查 |

325个Portable文件、270个Host文件；332个不同路径文件。该口径完全展开目录，不与旧233行直接做增减比较。七份放弃恢复不改变当前文件统计。

## 值得保留并核验的实质差异

- `skills/html-editable-delivery/SKILL.md`：Host记载默认工具栏为编辑模式、保存、导出HTML，额外导出需明确请求；Portable仍描述完整工具栏。
- `skills/office-creative-paishu-execution-layer/SKILL.md`：Host记载内容标准需用户或项目明确选择，Portable旧文本为默认应用。
- `skills/paishu-content-file-design/SKILL.md`：Host增加pypdf文本层验证及CFF/CJK提取限制说明。

以上是memory/skills中的派生记忆，不是canonical专业Skill授权。应对照现行规范确认，不能凭时间或目录归属覆盖另一侧。

`MEMORY.md`、`memory_summary.md`、`raw_memories.md`未逐条语义审查，不声明唯一信息已全部保全。两个带编译标记的摘要不能仅凭包装不同宣称全文等价。Computer History仅做路径/大小/哈希检查，未检查其正文或全局隐私。

## 下一处理范围

先核对上述3项工作规则与当前canonical规范的关系，以及2条Host独有用户注记；再决定是否需要项目级修订提案。184个历史摘要已有Portable副本，100个Computer History文件属于宿主扩展，两类都不以强制字节镜像作为本轮修复手段。仍未放弃其余差异的验收要求。

详细路径、前态哈希及二次读取稳定性见 [JSON清单](MEMORY-VALUE-TRIAGE-20261008.json)。二次读取仅核对已发现的差异路径，不证明期间没有新增路径。

<!-- PAISHU_META updated_at=2026-10-08T00:30:10.037669+05:30 last_verified_at=2026-10-08T00:30:10.037669+05:30 authority_scope=project source_hash=sha256:b56a4e7650847b4651663d089ae2684b80640db6e4b77830604d9097aa10b6c2 freshness_status=current-observation supersedes=none superseded_by=none -->

## 六项重点内容的现行规范核对

- **html-toolbar**：记忆建议简化工具栏；现行正式规则明确完整工具栏。没有已核验的后续用户变更证据，不改正式规则。
- **content-standard-trigger**：记忆建议显式选择；现行content-asset-production-style要求匹配内容任务时应用。保留现行规范，记忆不提升权限或触发规则。
- **pdf-text-extraction**：pypdf文本提取及CFF/CJK限制是有用检查方法。现有记忆仍保存；尚未证明已进入canonical完整验收，不新增强制规则或宣称已晋升。
- **personal-logo**：AGENTS与PAISHU标识README已覆盖原图、选色、适用范围、哈希检查；不重复改写或复制资产。
- **package-authorization**：常设授权说明现存；保留个人/同事本地包与网络分发、第三方许可、精确发布验收的边界。它不是发布回执，不能据此把internal包视为public。
- **bbgc-routing-supplement**：补充中的真实加载量、Gate顺序及权限保持原则在现行AGENTS、runtime manifest与prompt-slimming合同有对应约束。历史过程原文保留，不宣称整个摘要逐字或语义等价。

本次六项核对已完成，不需要为它们恢复或覆盖Host记忆。两项明确冲突按现行canonical执行；PDF方法与包授权注记继续保留为有界参考。不是六项全部字节一致或整个G08通过。三份聚合文件及其他摘要的逐条语义审查仍未完成。

[逐项证据与SHA](MEMORY-AUTHORITY-COVERAGE-20261008.json)。
