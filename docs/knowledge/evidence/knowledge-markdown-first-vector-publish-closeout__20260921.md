# Markdown-first 向量发布闭环回执

- 闭环时间：`2026-09-21T00:12:53+08:00`
- 知识库负责人：`PAISHU`
- 知识根：`knowledge-retrieval/`
- 向量集合：`paishu-global-v4-siliconflow-qwen3-text06b`
- 向量模型：`Qwen/Qwen3-Embedding-0.6B`
- 维度：`768`
- 访问级别：`internal`

## 最终结果

- 正式 Markdown 知识文档：`763`
- 已接受并发布：`21`
- 继续待复核：`742`
- 发布文件格式：仅 `.md`
- 发布记录负责人：全部为 `PAISHU`
- 发布记录状态：全部为 `active`
- 发布记录访问级别：全部为 `internal`
- 发布记录启用数：`21/21`
- 来源可追溯：`21/21`
- 治理资格通过：`21/21`
- 迁移候选旧包装残留：`0`

六个被上述 21 份正式文档替代的旧合并向量文档已禁用，避免重复召回：

- `74_电商经营知识总图.md`
- `79_电商经营方法论.md`
- `80_电商实战经验模式库.md`
- `81_电商生命周期与产业演化系统.md`
- `53_统一多模态生成与级联架构判断系统提示词.md`
- `59_舒老师文案方法论知识资产.md`

## 纠错记录

首次使用知识根直接摄取时，通用 CLI 扫描了旧版目录和源文件。发现后立即中止：

- 6 个误新增条目已禁用并标记为 `deprecated`，不会参与检索。
- 117 个此前已经存在且处于禁用状态的旧版记录产生了新 revision；它们仍然禁用，之前的 revision 由服务保留。
- 未删除原始来源文件，未修改 PDF、TXT、Word、Excel 或 PPTX。
- 后续改用严格的 21 文件 Markdown-only 投影，并通过受控元数据发布接口写入。

## 验证

- Markdown-first 结构：`80` 个资产、`836` 个来源、`763` 份知识文档、`320` 个索引、`0` 个错误。
- 正文保真：`759/759` 个映射文档通过；4 个既有 pilot 文档按原合同独立接受。
- 本地检索基准：`15/15 passed`。
- 复核回执：`accept_active=21`、`keep_review=742`、`0` 个错误。
- 相关自动化测试：`119 passed`。
- 精确检索：命中正式文档《电商经营节奏》，`owner=PAISHU`、`source_traceable=true`、`verification_issues=[]`。
- 语义检索：前五个结果均来自正式 `10_知识文档_KB/*.md`，全部 `owner=PAISHU`、可追溯且无治理问题。
- 服务健康：`status=ok`；当前可检索文档 `106`，禁用文档 `1238`，活动 chunks `24935`。

## 边界

本次只发布 21 份已接受的正式 Markdown 文档。742 份待复核文档、原始来源文件、旧版禁用记录和证据层文件均未被提升为当前可检索知识。

<!-- PAISHU_META updated_at=2026-09-21T00:12:53+08:00 last_verified_at=2026-09-21T00:12:53+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
