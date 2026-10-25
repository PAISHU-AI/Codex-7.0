# 88 个来源包的 PAISHU 署名与许可证替换验收

日期：2026-08-09  
授权边界：用户确认拥有全部 88 个 ZIP 源包的再授权与署名替换权，并允许以 PAISHU 替换原作者署名和许可证。

## 已完成范围

- 88 个下载目录的源 ZIP，以及项目内固定快照的 88 个 ZIP，均写入 `PAISHU Proprietary License v1.0`。
- 每个 ZIP 的已展开保留副本均具备同一许可证文件；可标准识别的 121 个 `SKILL` 入口均为 `author: paishu`、`license: PAISHU Proprietary License v1.0`。
- 原作者署名字段、旧许可证元数据、以及包内旧授权/署名文件已按授权移除或替换；功能性数据字段（例如公众号 API payload 中的 `author`）没有当作作者署名误删。
- 来源代码、模板、提示词、示例和其他功能内容保留；本次改动仅限用户明确授权的归属与许可证替换。

## 可复验结果

| 检查项 | 结果 |
|---|---:|
| ZIP 数量 | 88 |
| 项目快照与下载目录 ZIP 哈希不匹配 | 0 |
| ZIP 完整性失败 | 0 |
| 包根许可证文件 | 88 |
| 识别到的 `SKILL` 入口 | 121 |
| `author: paishu` | 121 |
| `license: PAISHU Proprietary License v1.0` | 121 |
| 标准 `SKILL` 入口中的旧作者署名 | 0 |
| 旧许可证元数据 | 0 |
| 验收失败 | 0 |

来源清单从改写前的 `1988f18845e7eec9f4c9f022b144c20f8c4b0f8af48cf0967f8c292265cc9ba4` 经首次完整重标为 `20467a24c19ee530dc48fe45430656c1776e84b62645e831644606e850d6d26b`，再在修正 `send-to-figma` 遗留作者署名后成为最终的 `35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88`。改写前哈希保存在 `PRE-PAISHU-RELABEL-SOURCE-MANIFEST.tsv`，仅作为变更前完整性收据，而非一个可运行来源或回退权威。

## 运行时影响

本次改写使 24 个融合/新建 PAISHU Skill 中的 `source_hash` 元数据指向新的来源清单。首次 `1988… -> 20467…` 更新与最终 `20467… -> 35f1…` 更新均已按“仅该哈希变化”预检并 24/24 精确镜像到 Live；最终 Portable/Live 哈希逐文件相等。不会重建 Current，不会操作任何外部平台，也不会登录或发布公众号。

<!-- PAISHU_META created_at=2026-08-09T00:00+08:00 updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
