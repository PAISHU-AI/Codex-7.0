# 第七阶段三份旧契约知识本地修订回执

负责人：PAISHU。执行日期：2026-09-24（Asia/Shanghai）。本次仅完成本地来源登记、三份 `review` 知识的新 Markdown 版本及其四索引/全局目录对账；未作负责人有效性核验、激活或向量写入。

## 版本与状态

| 知识 | 当前版本 | 新版 SHA-256 | 旧版 |
|---|---|---|---|
| `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-RAG-CARDS-F616B08FDF48` | `rag-cards-f616b08fdf48__20260924.md` / 1.1 | `378d4d4c7be48b38bcdd4541fad1f4a3835492f43390fd552250d3e49a242e36` | 1.0 保留、字节未改 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42` | `06-paragraph-evidence-index-ff501d657f42__20260924.md` / 1.1 | `6a30b59085fe9afa0e6b5ddd8ec109f2f61ba7e372493d4324fc3dcc02856cec` | 1.0 保留、字节未改 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-04-PROGRESSIVE-SUMMARIZATION-AND-RAG-605FD4383776` | `04-progressive-summarization-and-rag-605fd4383776__20260924.md` / 1.1 | `0a4bee678e5f9a77491d2f17d18c4fde11c1811bb374fb7927c10ba03674a535` | 1.0 保留、字节未改 |

三份保持原 `knowledge_id`、`owner: PAISHU`、`access_tier: internal`、`status: review`、`freshness_status: pending_review`、`last_verified_at: null`。旧版列为非当前版本；新版 `supersedes` 逐份指向旧文件。旧版仍可溯源，但知识根 G10 活动元数据扫描精确排除这三条旧版路径，不排除任何当前知识。

## 来源与索引

- 新增 4 份逐字节规范快照（3 个 SOURCE 批次），原文件名保留；2 份 `README.md` 的 SHA-256 均为 `13da8d7d8a4507e3df669085ec70bef99fb0cbd5b6e42d7298d94479ce3ac658`，2 份 `markdown-first-knowledge-ingestion-standard.md` 均为 `ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551`。与当前项目权威文件逐字节一致，旧 SOURCE 未修改。
- 三个资产的 SOURCE_INDEX、KNOWLEDGE_INDEX、VERSION_INDEX、TAG_INDEX 已同步；SOURCE_INDEX 额外把已有 Forte Labs 概念核验记录关联到修订后的第 12 份知识，原件字节未变。
- 全局当前知识仍为 763 个稳定 ID；版本文件为 766，来源为 852；全局目录摘要 `sha256:fcb7e6f13b0db9e54bac9cd056b07725feaceb5720ed4f36fd844463940b9794`。状态仍为 93 active、658 review、12 deprecated。
- 全局目录构建器已修正为以 KNOWLEDGE_INDEX 与 VERSION_INDEX 双重一致的 `current_file` 建当前文档集合；历史版本保留在 VERSION_INDEX，不再次占用一个当前知识 ID。20 项目录相关单测通过，改动前目录结果与原目录逐项一致。

## 验收与边界

| 检查 | 结果 |
|---|---|
| Markdown-first 全库 | 80 资产、852 来源、766 版本 MD、320 资产索引、0 错误 |
| 旧版与来源保护 | 3 份旧版 SHA-256 与修订前一致；4 份新快照与原文件字节一致 |
| 当前版本排除 | 知识根 marker 恰好排除 VERSION_INDEX 中 3 条非当前 MD；当前 763 份被排除数为 0 |
| G10 本地及服务只读审计 | Finding 0、Repair Plan 0；活动清单 80，数据库 1403，缺失 0，已启用额外 0，1323 份为 disabled extras |
| 向量清单 | SHA-256 仍为 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；本次未写入数据库或向量 |

精确排除旧版路径是现有 G10 文件 glob 审计的兼容方式，不是通用版本发现机制；未来新增版本时必须同步核对 marker 的历史版本排除，或在另获授权的运行时治理工作中让 G10 直接读取 VERSION_INDEX。不能把本次 G10 零 Finding 解释为三份知识内容已由 PAISHU 核验或准予投影。

<!-- PAISHU_META updated_at=2026-09-24T03:56:45+08:00 last_verified_at=2026-09-24T03:56:45+08:00 authority_scope=project source_hash=sha256:fcb7e6f13b0db9e54bac9cd056b07725feaceb5720ed4f36fd844463940b9794 freshness_status=current supersedes=none superseded_by=none -->
