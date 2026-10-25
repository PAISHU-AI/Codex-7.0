# AI内容工坊课程知识库

## Read When

- 需要复用 AI 内容工程化、用户洞察、知识沉淀、选词、脚本、素材、分发和复盘方法时。
- 需要设计或交付“AI内容工坊”线下培训、讲师手册、练习、验收或课后落地方案时。
- 需要为内容生产、矩阵运营、RAG 问答、案例检索或课程复盘提供本地知识依据时。

## Owner

- PAISHU
- Knowledge Base Architect

## Update Trigger

- 课程方法、案例、讲师备注、执行 SOP、术语口径或复盘指标发生变化。
- 新增课堂材料、模块 C 原课正文或扩展版正文、案例②正文、项目实践反馈或已验证的执行证据。
- 问答命中率、召回质量或条目时效出现问题。

## Validation

- `kb/` 中正文不保留课件制作痕迹，按知识资产口径直接可读。
- `source/current-source-manifest.yml` 与当前 PPTX/PDF 哈希、页数和权威顺序一致。
- `metadata.yml` 与 `governance.md` 记录状态、密级、复审和维护规则。

## 知识库定位

这套知识库服务于 AI 内容工程化落地与线下教学交付。它不把课件当作一堆幻灯片保存，而是拆成方法、流程、案例、阈值、工具引用、课堂动作、问答和治理检查项。

核心判断：内容生产的竞争不是工具竞争，而是系统竞争。知识库沉淀判断力，选词提供搜索导航，脚本和素材形成产能，分发扩大触达，复盘让经验回流。

## 当前来源结论

- 当前课件：227 页 PPTX + 227 页同版 PDF。
- 当前有效讲师备注：23 页，集中在分发、复盘和结营环节。
- 与 2026-07-08 的 229 条结构化来源高度重合；当前版移除了两页团队介绍，稳定 ACE 编号继续沿用。
- 课件计划包含模块 C“AI知识库搭建”，但当前 PPTX/PDF 只有预告，没有正式正文；本库已补入 `kb/modules/module-c-ai-knowledge-base.md` 作为课程扩展版，不冒充原课件正文。
- 案例②“IP类业务”只有总览卡片，没有展开页；不可从标题推断案例过程或业绩。

## 入口文件

| 文件 | 用途 |
|---|---|
| `kb/knowledge-map.md` | 全局地图、模块判断、推荐阅读路径 |
| `kb/course-architecture.md` | 四天项目结构、两天核心课、模块输入输出和教学验收 |
| `kb/modules/module-c-ai-knowledge-base.md` | C 模块 AI知识库搭建扩展版，承接用户洞察、三层知识、生命周期和平台矩阵 |
| `kb/chunks/course-knowledge.md` | 可检索知识块，适合作为 RAG 父块 |
| `kb/sop/execution-playbook.md` | 执行流程、验收清单、运营动作 |
| `kb/sop/training-delivery-playbook.md` | 线下培训准备、授课、练习、辅导、路演和课后跟进 |
| `kb/cases/course-case-index.md` | 课程案例目录、可复用模式和证据边界 |
| `kb/cards/heuristic-register.md` | 数字阈值、经验规则、适用条件和复审状态 |
| `kb/cards/tool-platform-register.md` | 工具与平台引用、用途、替代原则和时效边界 |
| `kb/qa/rag-qa-seeds.md` | 自包含问答语料 |
| `kb/cards/glossary.md` | 术语卡片和统一口径 |
| `kb/evidence-register.yml` | 对外事实、案例数字和平台数据的核验状态 |
| `kb/gaps/course-gap-register.md` | 缺失模块、缺页、来源冲突和后续补全优先级 |
| `governance.md` | 维护、审核、密级、待补充事项 |

## 对外使用口径

PAISHU 已确认课程模块可以支持对外事实和宣传承诺。该授权只解决使用权限，不替代事实核验：涉及客户数量、内容产量、ROI、曝光、成交、平台规则、工具能力、食品健康或功效相关表述时，必须先读取 `kb/evidence-register.yml`。`owner-asserted` 不表示已经完成第三方独立验证，`needs-refresh` 不得当作当前平台保证。

Copyright © 2026 by PAISHU. All rights reserved.

<!-- PAISHU_META updated_at=2026-07-29T20:56+08:00 last_verified_at=2026-07-29T20:56+08:00 authority_scope=project source_hash=sha256:a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f freshness_status=current supersedes=none -->
