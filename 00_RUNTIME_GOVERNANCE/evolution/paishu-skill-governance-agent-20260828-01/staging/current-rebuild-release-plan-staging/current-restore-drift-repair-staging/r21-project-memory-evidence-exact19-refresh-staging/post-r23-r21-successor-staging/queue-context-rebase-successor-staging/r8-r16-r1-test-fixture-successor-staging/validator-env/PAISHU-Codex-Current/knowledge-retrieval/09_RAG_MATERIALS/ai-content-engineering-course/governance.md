# AI内容工坊课程知识库治理说明

## Read When

- 修改本知识库结构、课程模块、案例、术语、问答、SOP 或源材料时。
- 准备把本知识库用于 RAG、对外内容生产、课程复盘或技能编译前。

## Owner

- PAISHU
- Knowledge Base Architect

## Update Trigger

- 方法论、SOP、案例、课程安排、讲师备注、工具、平台经验、复盘指标或术语口径发生变化。
- 新增课程材料或项目实战反馈。
- 检索问答出现误召回、重复条目或过期结论。

## Validation

- `kb/` 正文保持干净，只保留可复用知识、执行口径和治理信息。
- `source/` 与 `kb/` 分离；日常检索入口只指向 `kb/`。
- 当前来源优先级为 PPTX > 同版 PDF > 2026-07-08 结构化来源。
- 条目缺少负责人、授权或复审状态时标记为待补充。

## 维护规则

- 初次审校：重点审 `kb/gaps/course-gap-register.md`、`kb/evidence-register.yml` 和 `kb/cards/heuristic-register.md`。
- 平台、工具、养号和算法经验：每 30 天复审。
- 课程结构、练习与 SOP：每 90 天复审。
- 稳定方法论、术语：每 180 天复审。
- 低频期：90 天未调用的条目标记为待验证。
- 废弃：不静默删除；在来源映射或治理记录中标记 deprecated/superseded，并从默认检索中停用。

## 来源与版本治理

- 桌面 PPTX/PDF 只读保留，不复制大型二进制进入项目知识根。
- `source/course-material-current-20260729.json` 是当前文本投影；旧 `course-material-text.json` 保留历史 ACE 编号和版本差异。
- 当前版删除的 `ACE-006`、`ACE-007` 不再进入当前模块投影，但历史来源继续可追溯。
- PDF 与 PPTX 页数一致不等于所有文本完全等价；排版顺序差异不作为知识冲突，内容缺页和实质差异才进入缺口登记。

## 负责人确认与对外事实治理

- 内容负责人：PAISHU。
- 负责人已于 2026-07-15 确认课程模块可用于对外事实和宣传承诺。
- 该确认是使用授权，不是对每一项数字完成独立事实核验的替代。数字、案例、平台数据和功效相关内容必须在 `kb/evidence-register.yml` 中登记来源、口径和核验状态。
- `owner-asserted`：负责人确认可使用，但原始证据尚未附在当前项目源资产中；对外使用时不得扩写、夸大或改变统计口径。
- `source-backed`：当前项目有可回溯来源，可按登记口径使用。
- `needs-refresh`：来源可能过期，必须更新后再使用。

## 课程特有风险门

- 模块 C 原课件正文仍缺失；`kb/modules/module-c-ai-knowledge-base.md` 是 PAISHU 批准补入的课程扩展版，禁止改写成“当前 PPT/PDF 原文”。
- 案例②缺少正文，保持【待补充】，禁止根据标题生成“仿课程案例过程”。
- 客户、GMV、ROI、曝光、内容量、团队规模等数字默认 `owner-asserted`，除非证据登记升级为 `source-backed`。
- 儿童营养、食品、功效、健康相关案例只可作为运营案例，不能改写成医疗或功效承诺。
- “养号三天、500播放、独立设备/网络、SEO权重”等内容属于课程经验或平台时效信息，必须复核后才能对外称为当前规则。
- Claude、豆包、巨量算数、爱搜、Seedance、可灵、Image 2 等名称只表示课件当时使用的工具，不形成独家依赖或当前能力保证。

## 当前待办

- 逐条补充关键数字、案例和平台数据的证据文件或内部记录引用。
- 若需要恢复原始课件口径，补交模块 C 的正式课件、讲师原稿或课堂录音转写，并与当前扩展版做来源对照。
- 补写案例②的过程、证据、结果和可复用判断。
- 发生方法、指标或平台规则变化时，先更新 `metadata.yml`、`kb/evidence-register.yml` 和对应模块，再重新生成向量投影。
- IMA 提示词资产不属于本课程授权范围，继续按其独立 draft 治理。

Copyright © 2026 by PAISHU. All rights reserved.

<!-- PAISHU_META updated_at=2026-07-29T20:56+08:00 last_verified_at=2026-07-29T20:56+08:00 authority_scope=project source_hash=sha256:a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f freshness_status=current supersedes=none -->
