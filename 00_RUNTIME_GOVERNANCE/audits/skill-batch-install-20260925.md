# 13 个本地 Skill ZIP 批量安装回执

- 时间：2026-09-25T14:46:10+08:00
- 授权范围：用户指定的 13 个本地 ZIP；仅新增缺失 Skill，不覆盖已有 Skill。
- 目标：Canonical Portable `portable-runtime/.codex/skills/` 与 Live `$HOME/.codex/skills/`。
- 结果：新增 7，跳过 6；7 个新增目录及安装索引在 Portable/Live 字节一致。
- 安装适配：新增包使用显式调用，保留原 ZIP；本地副本补充执行边界与 `license: Unspecified`，不启用第二路由。
- 权限与分发：7 个新 ZIP 未含 LICENSE；本机使用已安装，向 Current 或他人再分发须单独核权。

| 来源 ZIP | 声明的 Skill 名 | 处理 | ZIP SHA-256 |
|---|---|---|---|
| `creative-content-production.zip` | `creative-content-production` | 已安装，跳过 | `4adbf24cad1253d207d9d8a45f2ea670fb82f62b3efc9e967184f19b43608f9e` |
| `llm-whisperer-pro-max.zip` | `llm-whisperer-pro` | 已安装，跳过 | `04f049c9e70b95a5e4073a0c9a48f4d58b86ddd2a477e5b06942a332264d8bba` |
| `realistic-human-doll-swap.zip` | `realistic-human-doll-swap` | 新增并同步 Live | `c2b96e44df38a75e76b1cdf43013c3f212bd5fdb21b7d5b0b3d205abae3e28a6` |
| `seedance-boyfriend-pov-prompter.zip` | `seedance-boyfriend-pov-prompter` | 新增并同步 Live | `f404d6100ffab159f0c67dfec9747e53d05f5fdb4e4c99506d14fef8f59f994c` |
| `visual-asset-card-Pro.zip` | `visual-asset-card` | 已安装，跳过 | `5bc56f8b44962b2a29687111d53e56da416a9a7a6680b2e42f3492c43f444839` |
| `color-adjustment-pro.zip` | `color-adjustment-pro` | 新增并同步 Live | `06e03af837f0d6e1fa90f2411f308b9f8baf174bb536447f29ba0414111510f4` |
| `professional-cutout.zip` | `professional-cutout` | 已安装，跳过 | `f9d93f92f8d1322a849bca14df013fb77f2f1c7ce14266a0d16f660f200b293e` |
| `script-to-seedance-production.zip` | `script-to-seedance-production` | 新增并同步 Live | `3586cbe62f9fcebba381fd329048a52a832edc6381cf21614fda5a2fce6ef945` |
| `visual-corrector.zip` | `visual-corrector` | 新增并同步 Live | `883963f9d5361b8cb91904f74421949a88e304fbe6548c6e94338806c35b27bb` |
| `omnichannel-gmv-marketing-expert.zip` | `omnichannel-gmv-marketing-expert` | 新增并同步 Live | `c8a555bba8eae596f25abebda58ffd252ef395d7677b5d5e40f1fc140040106b` |
| `verifying-information-sources.zip` | `verifying-information-sources` | 已安装，跳过 | `3e78a5fae052c15a187eed9fa96ab26b030f237f97950d30a91d1ea26edfb191` |
| `socrates.zip` | `socrates` | 新增并同步 Live | `549d44334bbf4a4524a04be09a532f4a1bb8ca0ad53a42f073e00ea8871d4cf1` |
| `agent-workflow-navigator.zip` | `agent-workflow-navigator` | 已安装，跳过 | `548d6fa02128c99960280b278c38dc12ca3d89fcf2dad6a50317761970825e29` |

## 验证

- 13 个 ZIP 的 CRC 检查通过；新包无路径穿越或符号链接。
- 严格 frontmatter：356/356 有效；execution tier：356 active、62 explicit-only；新增 7 项生命周期扫描 0 阻断、0 警告。
- Live 包内检查：GMV 单元测试 3/3；Seedance 包验证与行为审查通过；两个自带 SHA 清单与实际文件一致；visual-corrector 诊断预检返回 `no_edit`。
- ZIP 编码导致 `script-to-seedance-production` 的一个中文素材文件名乱码，已在 Portable/Live 更正；新增 7 个 Skill 的本地 Markdown 链接均可解析。
- `color-adjustment-pro` 需要 NumPy、SciPy、Pillow 等依赖；本轮未安装依赖，也未运行图像处理。
- 路由验证仅报告旧文件 `content-asset-production-style.md` 的未解析引用 `and`，未报告新增 Skill 缺失、重名或无效。
- 6 个跳过项的 Portable/Live 源文件一致；其中 3 个 Live 目录有额外 `.pyc`，未因本轮安装而清理。
- 新会话 Host 发现及实际任务触发未在本轮验证；Current/package 未重建。

<!-- PAISHU_META updated_at=2026-09-25T14:49:08+08:00 last_verified_at=2026-09-25T14:49:08+08:00 authority_scope=project source_hash=sha256:70d7c8f8c1f85c2111501ff8cd2715277158207c8e5b8a257bc85c0cb3dd1b64 freshness_status=current supersedes=none superseded_by=none -->
