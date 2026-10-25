# Source Reference

元数据：{id: SRC-GOV-KB-ARCH-001 | owner: PAISHU | status: active | source: local-project-governance | tier: internal}

## Source

本资产来自当前 PAISHU workspace 的本地权威文件和已安装知识库架构 skill，而不是外部网页、未审核导出、原始对话或向量库片段。

Primary sources:

- `knowledge-retrieval/README.md`
- `docs/knowledge/local-knowledge-base-workflow.md`
- `docs/knowledge/knowledge-skill-closed-loop-run-card.md`
- `$HOME/.codex/skills/knowledge-base-architect/SKILL.md`
- 当前用户确认的结构判断：保留 `knowledge-retrieval/` 现有分类目录，以独立专题资产沉淀“知识库架构”元知识。

## Extraction Boundary

本资产只提炼本地知识库架构原则，不复制 secrets、账号、token、私有身份信息、原始对话全文、平台缓存、未授权客户资料或 runtime 可执行变更。

## Useful Extracted Pattern

可复用模式：

1. `knowledge-retrieval/` 是源权威，保存来源、正文、元数据、治理状态和复审责任。
2. `paishu-global-v2` 是派生检索投影，可以重建，不反向覆盖源资产。
3. 正式知识资产使用 `README.md + source/ + kb/ + metadata.yml + governance.md`。
4. AI 读取应先走扁平召回，再回到分类资产和源文件，而不是预加载全库。
5. `.skill` 编译只在 installable / portable / colleague reuse 明确需要时触发。

<!-- PAISHU_META updated_at=2026-07-29T18:50+08:00 last_verified_at=2026-07-29T18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
