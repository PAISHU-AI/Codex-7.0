# 《从能力到增长系统》课程知识资产

## Read When

- 需要检索个人品牌、精准客户、内容生产、信任承接、线索转化、团队协同或 AI 经营力方法时。
- 需要基于本课程设计课堂练习、增长诊断、30 天行动计划或个人经营系统时。
- 需要核对哪些内容来自已清洗课程正文、哪些业务字段仍待补充时。

## Owner

- PAISHU
- Knowledge Base Architect
- CDO evidence owner

## Update Trigger

- 课程正文、增长链路、客户阶段、内容矩阵、生产分发、转化 SOP、组织协同或 AI 任务边界发生变化。
- 9 个具体 `[待补充：…]` 字段获得真实业务材料，或出现新的来源冲突、平台规则、合规限制与实测数据。
- 向量检索出现漏召回、重复召回、来源路径不清或状态漂移。

## Validation

- `source/从能力到增长系统-整合课件全文-v1.0.md` 与来源 SHA-256 一致。
- 课程正文保留 9 个具体待补字段，不补造讲师经历、业务阈值、成交脚本、直播 SOP、薪酬与分润规则。
- `python3 -B scripts/validate_knowledge_skill_closed_loop.py` 与 `python3 -B scripts/audit_knowledge_governance.py` 已运行；既有无关残余单独报告。
- 正式同步时使用 `paishu-global-v4-siliconflow-qwen3-text06b`，并以至少 3 条检索烟测核对 `source_uri`。

## 资产定位

这是一套面向创业者、专业服务者、创作者、门店与小团队经营者的内部课程知识资产。它把个人经验进入业务的路径整理为：

`真实经验 → 内容供给 → 精准触达 → 主页与私域承接 → 首次沟通 → 成交与交付 → SOP 与反馈 → 团队和 AI 协同`

本资产属于“方法论·Wiki + 课程 Playbook + RAG 问答”的混合结构。权威内容在 `source/`，可检索知识地图、问答卡和缺口登记在 `kb/`。向量库只是派生检索投影，不覆盖源文件。

## 入口文件

| 文件 | 用途 |
|---|---|
| `source/从能力到增长系统-整合课件全文-v1.0.md` | 完整、已清洗的 914 行课程正文；内容权威源。 |
| `source/source-manifest.yml` | 来源指纹、边界与 QA 收据状态。 |
| `kb/knowledge-map.md` | 课程八章知识地图、核心模型、推荐检索路径。 |
| `kb/rag-cards.md` | 自包含、可检索的核心问答卡。 |
| `kb/gaps-register.md` | 9 个具体待补字段及禁止补造边界。 |
| `metadata.yml` | 状态、密级、来源、复审与允许用途。 |
| `governance.md` | 来源、真实性、更新、检索与对外使用规则。 |

## 真实性边界

- 课程中的乘法链、内容比例、阶段与流程是经营诊断框架，不是财务预测、平台定律或结果承诺。
- 任何客户案例、收入、ROI、播放、预算、成交、薪酬与分润数据，必须有真实业务证据后才能补入。
- 不从 PDF 原件或其他旧载体恢复已清除的姓名、机构、品牌、价格、销售话术、二维码、链接、版权、地点、日期或溯源标识。
- `source/` 中保留的 `[待补充]` 不是缺陷掩盖，而是事实边界；正式应用时按 `kb/gaps-register.md` 逐项补证。

<!-- PAISHU_META updated_at=2026-08-10T04:05+08:00 last_verified_at=2026-08-10T04:05+08:00 authority_scope=project source_hash=sha256:67e46ebffdd776af33afc2b3f3a983149ffc62670a789bbe1988156dee5f0ca2 freshness_status=current supersedes=none -->
