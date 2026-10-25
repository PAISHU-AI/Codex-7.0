# 已知错误主张的当前检索隔离验收

- 检查时间：2026-09-28 11:40（Asia/Shanghai）。
- 对象：三份仍为 `review/internal`、已有有界审计指出错误或误导性原句的历史报告。此记录只测试当前正式投影的查询面；不重新计作来源审计，不修订历史转写或正式知识。
- 前态：`paishu-kb health` 返回 `status=ok`，当前集合 `paishu-global-v4-siliconflow-qwen3-text06b` 有 80 份 enabled 文档、1323 份 disabled 历史文档；当前正式发布清单 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。[在线 G10 验收](ONLINE_VECTOR_G10_ACCEPTANCE__20260928.md)为 0 Finding、0 mutation、80/80 对账一致。

## 精确定向查询

| 目标／问题 | 查询模式 | 查询词 | 当前结果 |
|---|---|---|---:|
| `KB-71-HEALTH-REPORT-67F52163C493` | exact | 完整 knowledge ID | 0 |
| 同一报告的错误单位 | lexical | `2317家保健品生产厂商` | 0 |
| `KB-71-HEALTH-REPORT-CA061C585F1C` | exact | 完整 knowledge ID | 0 |
| 同一报告的错误增幅 | lexical | `71003 97746 31.13%` | 0 |
| `KB-71-HEALTH-REPORT-3DE1CA153433` | exact | 完整 knowledge ID | 0 |
| 同一报告的发行者误标 | lexical | `罗兰贝格 研报 发布机构` | 0 |

六次调用均由服务报告 `requested_mode=resolved_mode`、`requires_embedding=false`、`fallback=null`、`results=[]`；仅对单次 localhost 命令取消终端代理环境变量，未改系统代理、Provider 或集合。查询未发送到外部 embedding 服务。

## 判定边界

当前 exact／lexical 路径没有把这三份 `review` 历史报告或所列特定错误措辞作为正式结果返回。这是**所测查询的负向验收**，不是所有可能同义问法、semantic/hybrid 路径、其他知识文件或未来时点的全称证明；也不代表错误原文已被修正。三份正式 MD 的勘误与版本链仍须按 Markdown-first 契约单独修订，保持原始转写证据与 `review` 状态；有界审计见 [健康 r17 第十五项报告](HEALTH_R17_NEXT15_INTEGRATED_ACCEPTANCE__20260927.md)及[健康 r19 审计](HEALTH_R19_NEXT24_INTEGRATED_ACCEPTANCE__20260927.md)。

`67F52163C493` 的窄事实来自当前仍可直读的[湖北省药监局《2017年度食品药品监管统计年报》](https://mpa.hubei.gov.cn/bmdt/zjdt/201910/t20191031_175811.shtml)：正文第 57–59 行为截至 2017 年 11 月底全国保健食品生产许可证 **2317 件**，不是生产厂商 **2317 家**。该官方页面只支持这一历史口径，不证明旧证券报告整文或现时市场规模。其他两项目标沿用既有有界报告的风险定位，本次未重核其外部原始来源。

本次未修改正式 KB、SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live 或 Current；不产生正式激活或发布资格。

<!-- PAISHU_META created_at=2026-09-28T11:40:46+08:00 updated_at=2026-09-28T11:40:46+08:00 last_verified_at=2026-09-28T11:40:46+08:00 authority_scope=project-governance-evidence source_hash=sha256:178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90 freshness_status=current supersedes=none superseded_by=none -->
