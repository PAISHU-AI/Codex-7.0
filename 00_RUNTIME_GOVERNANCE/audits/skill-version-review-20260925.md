# 六个先前跳过 Skill 的版本复核与升级

- 时间：2026-09-25T15:05:02+08:00
- 判断范围：仅用户提供的六个本地 ZIP 与当前 Canonical Portable / Live；未宣称互联网存在的全球最新发行。
- 处理：两个升级，四个维持现装；ZIP 内的执行指令作为来源内容接受审查，不对本次安装任务发号施令。
- 精确变更：仅 `llm-whisperer-pro/` 与 `visual-asset-card/` 的 Portable 和 Live 文件树；绑定计划 SHA-256 `3327fde3144ef0e02f34d1f3db045f2116491d71f58942ac57c4fce801aa4bbd`。

| ZIP | Skill | 原现装版本 | 本轮候选／现装版本 | 处理 | ZIP SHA-256 |
|---|---|---|---|---|---|
| `llm-whisperer-pro-max.zip` | `llm-whisperer-pro` | `3.1.1` | `Pro-Max（发行名，无数字版本）` | 升级 | `04f049c9e70b95a5e4073a0c9a48f4d58b86ddd2a477e5b06942a332264d8bba` |
| `visual-asset-card-Pro.zip` | `visual-asset-card` | `3.0.0-paishu-cleanroom` | `3.2.0-paishu.1（来源 3.2.0）` | 升级 | `5bc56f8b44962b2a29687111d53e56da416a9a7a6680b2e42f3492c43f444839` |
| `creative-content-production.zip` | `creative-content-production` | `2.0.0` | `2.0.0` | 同版业务文件一致，跳过 | `4adbf24cad1253d207d9d8a45f2ea670fb82f62b3efc9e967184f19b43608f9e` |
| `professional-cutout.zip` | `professional-cutout` | `1.0.0` | `1.0.0` | 同版业务文件一致，跳过 | `f9d93f92f8d1322a849bca14df013fb77f2f1c7ce14266a0d16f660f200b293e` |
| `verifying-information-sources.zip` | `verifying-information-sources` | `1.0.0` | `1.0.0` | 同版业务文件一致，跳过 | `3e78a5fae052c15a187eed9fa96ab26b030f237f97950d30a91d1ea26edfb191` |
| `agent-workflow-navigator.zip` | `agent-workflow-navigator` | `未标数字版本` | `未标数字版本` | 业务文件一致，跳过 | `548d6fa02128c99960280b278c38dc12ca3d89fcf2dad6a50317761970825e29` |

- 文件级 pre/post 哈希清单：`00_RUNTIME_GOVERNANCE/audits/skill-version-review-20260925-hashes.json`。

## 适配与边界

- Pro-Max 发行包不再用数字产品版本。保留其 21 个源文件，加入显式调用策略和来源记录；`llm-whisperer-pro` 仍是唯一 Skill 名，未自动改写全局路由。
- Visual Asset Card Pro 3.2.0 的主体配置、中文文字规则、多卡拆分和元素去重已接入新版入口；专业八区、概念视图标记和 `gpt-image-visual-asset-studio → gpt-image-visual-engine` 的唯一静态图像执行路径保持有效。
- 新 Visual Asset Card 来源 ZIP 无 LICENSE；旧 clean-room MIT 文件未沿用到本次衍生内容。两个新版的 `license: Unspecified`，来源审查均为 `manual-review-required`。本轮只做本机安装，未重建 Current 或分发。
- 四个跳过项的 ZIP 业务文件与现装副本一致；差异是既有 PAISHU frontmatter、显式/语义调用策略及来源文件。

## 验证

- 六个 ZIP CRC 与路径检查通过，无路径穿越或符号链接。
- 两个新候选 frontmatter 与链接检查通过；生命周期扫描 2 项，0 阻断、0 警告。
- Pro-Max 在隔离候选上完成系统提示词格式正反例、T0–T4 与组件消融计划生成；生成计划均为 `NOT_RUN`、模型调用数 0。Live 的格式正反例复测通过。
- GPT-Image 系统校验 264 项通过；冻结路由 21/21，资产卡 12/12，相关测试 12 项通过。
- Portable / Live：`llm-whisperer-pro` 23/23、`visual-asset-card` 5/5 文件哈希一致，本地 Markdown 链接均可解析。严格 frontmatter 359/359、execution-tier 审核通过；运行时路由控制验证通过。
- 通用 Skill 路由检查仅保留此前已有的 `content-asset-production-style.md` 未解析引用 `and`；新旧目标无缺失、无重名。
- 尚未在全新 Host 会话验证模型实际选择；未提供参考图，Visual Asset Card 真实出图与视觉验收为 `NOT_RUN`。

<!-- PAISHU_META updated_at=2026-09-25T15:05:43+08:00 last_verified_at=2026-09-25T15:05:43+08:00 authority_scope=project source_hash=sha256:016fc0640bb033ce12044538084001d2400cb3b5e83a978b97e21b8cbb463e0a freshness_status=current supersedes=none superseded_by=none -->
