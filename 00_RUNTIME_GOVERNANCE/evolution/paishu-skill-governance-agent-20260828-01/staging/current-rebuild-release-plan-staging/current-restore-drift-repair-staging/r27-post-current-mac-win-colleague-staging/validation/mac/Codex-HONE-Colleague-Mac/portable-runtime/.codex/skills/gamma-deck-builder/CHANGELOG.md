# Changelog · Gamma Deck Builder

本项目遵循语义化版本规范。所有重大变更均记录于此。

---

## [1.0.1] · 2026-05-11 · Bug 修复版

诚实暴露 v1.0 的五个必修 bug 并完成修复。

### 🔴 修订 #1 · 异步轮询的根本性误判(P0)

**问题**:v1.0 E04 整章建立在"MCP 工具返回 generationId,客户端必须每 5s 轮询"的假设上。该假设来自 Gamma REST API 文档,但与 MCP 工具的实际行为不一致——MCP 服务器通常已在内部封装异步细节,直接返回最终 gammaUrl。

**修复**:
- E04 重写为**双形态状态机**:形态 A 同步直返优先,形态 B 异步 generationId 兜底。
- 轮询窗口从 600 秒下调至 ~30 秒(6 次 × 5s),与 MCP framework 连接窗口兼容。
- AP-08 P0 红线从"调 generate 后必须轮询"重定义为"必须做响应形态检测,不假设单一行为"。
- AP-14 P1 重新定义为"轮询超 6 次硬等"(原"10 分钟硬等")。
- 核心信念 ② 从"异步即异步"改为"双形态兼容"。
- 铁律 #2 同步调整。

### 🟡 修订 #2 · 响应字段名虚报防御

**问题**:v1.0 example 与 E04 输出契约直接写 `status_resp["exportUrl"]` / `credits.deducted` / `credits.remaining` 作为确定字段,但这些字段名未经实际响应样本验证。

**修复**:
- E04 §八新增「字段提取约定(防御性命名)」:每个目标信息给出 3-4 个候选字段名,按优先级试探。
- 新增 AP-31 P1「响应字段虚报」:找不到的字段绝不凭印象编。
- 新增 AP-32 P1「credits 预估虚报」:不承诺具体数字,改用区间或"以返回为准"。
- 新增铁律 #4「不虚报数字」。
- 所有 example 的交付文案模板改为条件化模板,credits/exportUrl 有则报、无则告知用户工作区查看。
- platform-profile §5.1 加显著警示标注响应字段名为推断结构。

### 🟡 修订 #3 · 权限模型混淆修正

**问题**:v1.0 platform-profile 把"Gamma REST API 仅 Pro+ 可用"的限制套到本 Skill 的 MCP 连接器路径上,导致 Free/Plus 用户可能被误判为不可用。

**修复**:
- platform-profile §二 拆分为「路径 A · MCP 连接器(全计划开放)」与「路径 B · REST API(Pro+ 限定)」。
- §三调用前置检查取消事前计划档位硬筛,改以 401/403 实际响应作为资格信号。
- 新增 AP-34 P2「API 资格事前硬筛」。
- SKILL.md §九版本与兼容性表的"触发条件"措辞修正。

### 🟡 修订 #4 · credits 预估口径

**问题**:v1.0 在 T=0 让 Claude 告知用户"预估 ~N credits"具体数字,但 Gamma 没有公开的 credits 预估端点,credits 实际取决于配图次数与模型选择,事前不可精确。

**修复**:
- E04 T=0 告知文案改为"会消耗一定 credits,以返回值为准"或区间("通常 30-80 credits 之间")。
- E03 Final Check 与 E05 Happy-path 质检同步修订。
- 所有 example 中"~N credits"具体数字改为防御性表述。

### 🟢 修订 #5 · [third_party_mcp_app] 协议合规

**问题**:Gamma MCP 工具被系统标记为 `[third_party_mcp_app]`,用户未显式选定 Gamma 时,Claude 应先走 `search_mcp_registry → suggest_connectors`,不能直接调用。v1.0 的 SKILL.md 没明示这一点,可能在关键词触发时违反 Anthropic 协议。

**修复**:
- SKILL.md 新增 §二.5「触发协议」专章,定义四种触发情形与处置。
- Final Check #9 改为"用户已显式选定 Gamma 路径(connector 协议合规)"。
- 新增 AP-33 P1「越过连接器协议直接调用」。

### 🟢 修订 #6 · exportAs 在两个工具的差异

**问题**:`Gamma:generate` 的 exportAs 只允许 `["pptx", "pdf"]`,但 `generate_from_template` 支持 `["pptx", "pdf", "png"]`。v1.0 E03 §3.10 一刀切写了三个值。

**修复**:
- E03 §3.10 拆分两个工具的允许值,加红线"走 generate 模式时不允许 png"。
- E03 §四协同校验新增第 6 项。
- 新增 AP-35 P1「generate 模式 exportAs=png」。

### 反模式总数变化

v1.0:23 项 → v1.0.1:**26 项**(新增 AP-31 / AP-32 / AP-33 / AP-34 / AP-35,共 5 项;无删除)。

### 文件改动清单

- 重写:`engines/e04-mcp-caller.md`(整章重写)
- 大改:`shared/gamma-platform-profile.md`(§二、§三、§五.1、§四工具语义)
- 大改:`shared/anti-patterns.md`(AP-08 重定义、AP-14 重写、新增 5 项 AP、Final Check 清单)
- 中改:`engines/e03-param-compiler.md`(§3.10 exportAs、§四协同校验、§六 Final Check、§七反模式)
- 中改:`engines/e05-resilience-guardian.md`(§五质检、§六输出契约、§七 Final Check)
- 中改:`SKILL.md`(核心信念、§二.5 新增、§六 Final Check、§七铁律、§八范例、§九版本表、§十初始化)
- 小改:`examples/example-01-from-ppt-master-handoff.md`(§六调用流程、§七交付文案)
- 小改:`examples/example-02-direct-brief.md`(§五调用流程、§六交付文案)
- 小改:`references/gamma-mcp-tools-reference.md`(exportAs 标注、返回形态说明)
- 文档:`CHANGELOG.md`(本条目)、`README.md`(版本号)

---

## [1.0] · 2026-05-11 · 首发版

### 设计奠基
- 确立**思考-落盘分离**架构:上游(ppt-master)管构思,本 skill 管落盘
- 五引擎闭环:E01 Brief Decoder / E02 Theme Mapper / E03 Param Compiler / E04 MCP Caller / E05 Resilience Guardian
- A2 架构型 Skill,SDE 等级 B(全量状态工程)

### 核心机制
- **textMode 三态决策树**:`preserve`(S3+ ppt-master 强制) / `generate`(直接模式默认) / `condense`(长源材料)
- **102 主题映射协议**:ppt-master `gammaThemeId` 字段优先 → mapping-table 直查 → `Gamma:get_themes` 语义匹配 → `additionalInstructions` 文本兜底
- **异步轮询契约**(v1.0.1 已修订为双形态):见 v1.0.1 修订 #1
- **信息充分度门**:7 项必填 + 5 项可选,缺项触发追问,**最多 2 问**

### ppt-master 联动
- BriefManifest 契约结构(11 字段 YAML 协议)
- T0-T9 时序握手图
- 字段到 Gamma payload 的映射表
- 直接模式与模板克隆的兜底契约

### 平台档案(TWR 验证)
- 验证日期:**2026-05-11**
- 主域:gamma.app · developers.gamma.app · mcp.gamma.app
- API endpoint:`https://public-api.gamma.app/v1.0`(Header `X-API-KEY`,**不是 Bearer**)
- 7 个 MCP 工具完整字段表
- inputText ≤ 100K tokens ≈ 400K chars · additionalInstructions 1-5000 chars · imageOptions.style 1-500 chars
- exportUrl 为签名链接,**约 7 天后失效**

### 已知限制
- 不支持 Gamma 协作(workspace / sharing 权限管理)
- 不主动重做生成结果——引导用户在 Gamma 编辑器内调整或重新触发
- Gamma API 字段如有更新,需触发 `M5 调试` 模式做版本对齐

---

## 路线图(v1.x 计划)

- **v1.1**:增加 `update` 模式——读取已有 gammaId,做局部内容更新而非整体重生成
- **v1.2**:`get_gammas` 集成,支持"参考我之前那份 X"语义召回
- **v1.3**:多语言生成扩展(en/ja/ko/es/fr/de 主调试)
- **v2.0**:与 cinematic-commercial-engine 联动,支持视频化演示文稿

---

**作者**:<UserName>
Copyright © 2026 by <UserName>. All rights reserved.
