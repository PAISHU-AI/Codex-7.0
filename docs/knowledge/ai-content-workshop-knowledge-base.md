# AI内容工坊课程知识库

## Read When

准备检索、扩展、授课、复盘或更新“AI内容工坊课程”，以及需要区分原课内容、课程经验、平台规则、工具能力、案例证据和待补章节时。

## Owner

知识库负责人：PAISHU。
运营维护角色：Knowledge Base Architect + PAISHU Knowledge Steward + 课程负责人。

## Update Trigger

课程 PPTX/PDF、讲师备注、模块 C、案例证据、第 3—4 天交付流程、平台/工具经验、课程验收标准或注册知识根 marker 的活动投影发生变化。

## Validation

```bash
python3 -B scripts/build_vector_publish_root.py
python3 -B scripts/audit_knowledge_governance.py
paishu-kb health
```

并对四天课程、模块 C 完整度、案例 2 证据和平台经验阈值执行源支持检索。

## 本次扩容结论

本次没有新建一套重复知识库，而是在既有
`knowledge-retrieval/09_RAG_MATERIALS/ai-content-engineering-course/`
上完成版本升级。当前直接源是 2026-07-29 的 227 页 PPTX/PDF；PPTX
包含 171 个备注页结构，但只有 23 张幻灯片有实际讲师备注文本。

当前课件相较既有 229 条结构化源删除了原团队介绍页 `ACE-006`、
`ACE-007`。新结构化源保留其余稳定 ACE 标识，避免课程知识、引用和
向量文档无谓重编号。

## 扩容后的知识层

| 层 | 资产 | 作用 |
|---|---|---|
| 源与版本层 | `source/current-source-manifest.yml`、`source/course-material-current-20260729.json` | 记录文件哈希、页数、备注、权威顺序和版本差异 |
| 课程架构层 | `kb/course-architecture.md`、`kb/knowledge-map.md` | 连接四天项目制、两天核心课、模块合同和系统主链 |
| 教学交付层 | `kb/sop/training-delivery-playbook.md` | 定义主讲、助教、教练、学员以及“讲—示—练—评—收” |
| 业务实战层 | `kb/sop/execution-playbook.md` | 把洞察、知识、选词、脚本、素材、分发、复盘和回流写成执行合同 |
| 模块 C 扩展层 | `kb/modules/module-c-ai-knowledge-base.md`、`source/module-c-owner-authored-20260729.md` | 补齐 AI知识库搭建教学正文，保留 owner-authored 扩展版来源边界 |
| 案例层 | `kb/cases/course-case-index.md` | 区分四个主案例、补充案例、可复用模式和证据边界 |
| 经验与工具层 | `kb/cards/heuristic-register.md`、`kb/cards/tool-platform-register.md` | 把阈值与工具从通用方法中分离，设置时效和替代规则 |
| 检索层 | `kb/chunks/course-knowledge.md`、`kb/qa/rag-qa-seeds.md`、`kb/cards/glossary.md` | 提供父块、20 个问答种子和课程术语 |
| 证据与缺口层 | `kb/evidence-register.yml`、`kb/gaps/course-gap-register.md` | 区分 source-backed、owner-asserted、needs-refresh 和 gap-declared |

## 课程主链

```text
用户洞察
→ 知识库
→ 选词
→ 脚本
→ 素材
→ 分发
→ 数据复盘
→ 知识库回流
```

## 当前必须保留的缺口

- 模块 C“AI知识库搭建”在课表和课程地图中存在；当前 227 页 PPTX/PDF 仍没有完整原始正文，但 PAISHU 已补入 `kb/modules/module-c-ai-knowledge-base.md` 作为课程扩展版 v1.0。引用时必须说清它是 owner-authored extension，不是 PPTX/PDF 原文。
- 案例 2“谢晶 IP 商业”只有概览卡，缺少背景、步骤、输入、输出、指标和复盘。
- 第 3 天个体辅导与第 4 天提案/压力测试只有总体安排，缺少正式表单、评分表和异常流程。
- 客户数、内容量、GMV、ROI、曝光、询盘、成本、产能等课程数字仍以 `owner-asserted` 为主。
- 养号天数、播放量、完播率、设备/网络、账号关联、关键词密度等属于课程经验或历史口径，不是平台官方规则。

## 工具与平台边界

课程方法按能力合同保存；Claude、豆包、飞书、巨量算数、DSO114、
抖音生意经、image2/banana、Seedance2.0、可灵、HappyHorse 等是可替换
实现，不是方法论本身。工具版本、可用性、价格、权限、隐私和数据条款
发生变化时，应替换工具并重新验证输入输出。

淘宝/天猫、京东、抖音、小红书等平台可共享用户、商品、证据和内容
资产，但平台词库、内容形态、交易路径、账号权限、发布规则和指标口径
必须分别适配，不能直接混用。

## 当前投影边界

- 唯一活动 collection：`paishu-global-v4-siliconflow-qwen3-text06b`，由 `knowledge-retrieval/.paishu-knowledge-root.json` 解析，不在本文硬编码为发布参数。
- `knowledge-retrieval/` 是权威源，向量 collection 是可重建派生投影。
- 未经精确 provider 授权，不执行 embedding、重建或发布；合格源资产只记录 `projection_pending`。
- 当前全库规模与健康状态必须读取当次服务审计/health 证据，不沿用下方 2026-07-29 课程同步数字。

## 2026-07-29 v2 历史同步快照

- 当日 collection：`paishu-global-v2`
- 当日源文档：84
- 当日数据库文档：138
- 当日默认可检索文档：51
- 当日禁用历史文档：54
- 当日活跃分块：718
- 当日缺失文档：0
- 当日内容漂移：0
- 当日启用态多余项：0

课程对应稳定向量文档 `04`—`11` 保持不重编号；新增稳定向量文档 `84`
为 `AI内容工程化课程_C模块_AI知识库搭建扩展版_待审核.md`。本次同步只
更新 `04` 号课程总图修订并新增 `84` 号 C模块扩展版；未删除、启用、禁用或
新建集合。这一段只解释 2026-07-29 的历史同步，不是当前发布指令。

当前证据：
`docs/memory/evidence/audits/20260729-ai-content-workshop-module-c-extension-vector-sync.json`。

<!-- PAISHU_META
created_at: 2026-07-29
updated_at: 2026-09-17T22:16:41+08:00
last_verified_at: 2026-08-13
authority_scope: project
freshness_status: current
source_hash: sha256:d44b9abf1e4d4a556bf7af5de1bb239efbaff1aad85558ddc56c86e91cf5d7c3
supersedes: none
-->
