---
name: gamma-deck-builder
description: >-
  Gamma 演示文稿落盘构建器。把 ppt-master 的构思产物(大纲/逐页脚本/范式/主题/受众/调性)
  编译为 Gamma MCP 调用参数,通过 Gamma:generate 与 generate_from_template 自动生成
  可分享的 gammaUrl + 可选 PPTX/PDF 导出。五引擎闭环:E01 Brief Decoder 接收契约 +
  textMode 三态决策 / E02 Theme Mapper 映射 102 主题 → Gamma themeId /
  E03 Param Compiler 参数编译(numCards/imageOptions/additionalInstructions 协同) /
  E04 MCP Caller 异步轮询调用 / E05 Resilience Guardian 额度兜底与降级。
  内置 ppt-master 联动握手协议、Gamma 平台档案(TWR 来源已验证 2026-05)、
  102 主题映射表、错误码速查、信息充分度门、credits 降级路径、失效兜底回退到 pptx 公共技能。
  当用户需要把已有大纲/构思自动落盘为 Gamma 演示文稿、用 Gamma 生成 PPT、调用 Gamma MCP、
  导出 PPTX/PDF、ppt-master 后续自动生产、PPT 工厂化时触发。
  触发词:Gamma、gamma生成、用Gamma做、Gamma deck、Gamma演示、自动生成PPT、PPT自动化、
  PPT落盘、PPT工厂、导出PPT、PPTX导出、生成gammaUrl、Gamma MCP、调用Gamma、Gamma API、
  ppt-master落盘、build deck、generate gamma、construct presentation。
metadata:
  version: "1.0.1 · 2026-05 修订"
  author: <UserName>
  upstream_compliance: "Gamma Public API v1.0 · Gamma MCP (gamma.app · developers.gamma.app · 验证日期 2026-05-11)"
  pairs_with: "ppt-master v3.2 (<UserName>) · pptx 公共技能 (Anthropic)"
---

# Gamma Deck Builder · 演示文稿落盘构建器 v1.0.1

> **本文件定位 · Single Source of Truth**
> 主控:路由总表 + 五引擎调度 + 联动握手 + Final Check。
> 详细规则下沉至 engines/ 与 shared/。本文件 ≤ 400 行。

> **核心信念**(v1.0.1 修订)
> ① 这个 Skill 是 ppt-master 的**执行肌肉**,不是替代它的大脑。
> ② Gamma MCP 工具返回**双形态**(同步直返 gammaUrl / 异步 generationId),代码必须双兼容——任何单形态假设必翻车。
> ③ ppt-master 已产逐页脚本时,Gamma 的 textMode 必须 `preserve`,否则上游构思被覆盖。
> ④ 响应字段(credits 数字、exportUrl 等)以实际返回为准,**不凭印象虚报**。

> **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.

---

## 一、本 Skill 在生态中的位置

```
┌──────────────┐        ┌─────────────────────┐        ┌────────────────┐
│  ppt-master  │  契约   │  gamma-deck-builder │  调用   │   Gamma MCP    │
│ (大脑·构思)   │ ─────▶ │  (肌肉·落盘)         │ ─────▶ │ (公共云端服务)  │
│ S1→S2→S3→S4  │        │  E01→E02→E03→E04→E05│        │ generate +轮询 │
└──────────────┘        └─────────────────────┘        └────────────────┘
                                  │
                                  │ 失效兜底
                                  ▼
                         ┌─────────────────┐
                         │ pptx 公共技能    │
                         │ (本地降级生成)    │
                         └─────────────────┘
```

**关系契约**:
- **上游**:ppt-master 完成 S1-S4 后,产出大纲(必须)+ 逐页脚本(可选,但有则更优)+ 主题/范式选择
- **本 Skill**:接管 S5 的 Gamma 落盘部分,把 ppt-master 的构思编译为 API 参数
- **下游**:Gamma MCP 异步生成,本 Skill 轮询、兜底、返回 gammaUrl
- **失效路径**:Gamma 不可用/额度耗尽 → 本 Skill 引导用户调用 pptx 公共技能本地生产

---

## 二、五引擎总览

| 引擎 | 职责 | 必读模块 | 输出契约 |
|------|------|---------|---------|
| **E01 Brief Decoder** | 接收 ppt-master 契约 / 信息充分度门 / textMode 三态决策 | shared/handshake-protocol.md | `BriefManifest{}` |
| **E02 Theme Mapper** | 102 主题 → Gamma themeId 映射 / fallback 文字描述 | shared/theme-mapping-table.md | `ThemeBinding{}` |
| **E03 Param Compiler** | 编译为 Gamma MCP 参数 / 协同校验 | references/gamma-mcp-tools-reference.md | `GammaPayload{}` |
| **E04 MCP Caller** | 双形态调用 + 防御性轮询 + 状态处理 | references/gamma-mcp-tools-reference.md | `GenerationResult{}` |
| **E05 Resilience Guardian** | credits/限流/失败兜底 + 质检 + 降级 | shared/error-codes-cheatsheet.md | `FinalDelivery{}` |

> **加载哲学**:E01 永远必读;E02-E05 按硬路由触发;shared/handshake-protocol.md 触发即载入。

---

## 二.5 触发协议(v1.0.1 新增)· [third_party_mcp_app] 合规

Gamma MCP 工具被系统标记为 `[third_party_mcp_app]`。**用户未显式选定 Gamma 时,不直接调用**。

| 触发情形 | 处置 |
|---------|------|
| 用户显式 `/gamma-deck-builder` 或明确指名 Gamma | ✅ 直接进 E01 |
| 用户已通过 suggest_connectors 选定 Gamma | ✅ 直接进 E01 |
| 上下文有 ppt-master 输出且用户表达"落盘 / 用 Gamma 出" | ✅ 直接进 E01(用户已指明 Gamma) |
| 用户仅泛指"做个 PPT / 帮我做演示文稿"且未提 Gamma | ⚠️ **先走 search_mcp_registry → suggest_connectors**,让用户选定;选 Gamma 后再进 E01;选其他则不触发本 Skill |

> **AP-33 红线**:绕过 connector 选择直接调用 Gamma 是 P1 违规。本 Skill 在被关键词触发时,先验证选择权归属。

---

## 三、加载策略

| 类别 | 文件 | 加载时机 |
|------|-----|---------|
| 🔴 **必读** | SKILL.md(本文件) | 触发即载入 |
| 🔴 **必读** | [`shared/handshake-protocol.md`](./shared/handshake-protocol.md) | 与 ppt-master 联动时必读(几乎所有场景) |
| 🔴 **必读** | [`shared/gamma-platform-profile.md`](./shared/gamma-platform-profile.md) | TWR 平台档案,涉 Gamma 调用必读 |
| 🟡 **按需** | `engines/e01~e05.md` | 路由判定后按需加载 |
| 🟡 **按需** | [`shared/theme-mapping-table.md`](./shared/theme-mapping-table.md) | E02 触发时加载 |
| 🟡 **按需** | [`shared/error-codes-cheatsheet.md`](./shared/error-codes-cheatsheet.md) | E04/E05 错误处理时加载 |
| 🟡 **按需** | [`shared/anti-patterns.md`](./shared/anti-patterns.md) | Final Check 自审时加载 |
| 🟡 **按需** | [`references/gamma-mcp-tools-reference.md`](./references/gamma-mcp-tools-reference.md) | E03/E04 编译调用时加载 |
| ⚪ **可选** | [`examples/`](./examples/) | 学习参考 |

---

## 四、硬路由决策树

```text
收到任务 →

1. 上下文中是否已存在 ppt-master 的输出产物?
   ├─ 是 → 进入 联动模式 (Handshake Mode)
   │       ├─ 已有逐页脚本 → textMode = "preserve"
   │       ├─ 仅有大纲     → textMode = "generate"
   │       └─ 源材料过长   → textMode = "condense"
   │
   └─ 否 → 用户是否直接给出 brief?
           ├─ 是 → 进入 直传模式 (Direct Mode)
           │       建议先调 ppt-master 走 S1-S4(回调用户确认)
           │       或直接以 brief 走 generate(textMode = "generate")
           │
           └─ 否 → 信息充分度门未过 → 走 E01 询问协议(≤2问)

2. 是否需要从模板复刻?
   ├─ 是 → 走 generate_from_template(需 templateId,即 gammaId)
   └─ 否 → 走 generate

3. 是否需要 PPTX/PDF 导出?
   ├─ 是 → exportAs = "pptx" | "pdf"
   └─ 否 → 仅返回 gammaUrl
```

---

## 五、ppt-master 联动握手协议(简表)

详见 [`shared/handshake-protocol.md`](./shared/handshake-protocol.md)。

**契约结构**(BriefManifest):
```yaml
source: "ppt-master"          # or "direct-brief"
stage_completed: "S3"         # S1/S2/S3/S4 (越靠后,textMode 越倾向 preserve)
outline:                      # 必填
  - {page: 1, title: "...", core_point: "...", visual_hint: "..."}
slides_content:               # 可选(S3+ 才有)
  - {page: 1, full_script: "...", layout_hint: "Bento|Hero|Dashboard|..."}
theme_ref:                    # 可选(S4 才有)
  ppt_master_theme: "Aurora"  # 102主题之一
  paradigm: "T05"             # T01-T18 范式之一
audience: "投资人 | 老板 | 客户 | 学员 | 同事 | 评委 | 政府"
tone: "正式 | 商务 | 科技 | 极简 | 文艺 | 庄重"
language: "zh | en | ..."
length_minutes: 15
export_target: "gammaUrl | pptx | pdf"
```

**握手 SOP**:
1. 检测上下文是否含 ppt-master 输出 → 是则提取 BriefManifest
2. 缺字段 → 走 E01 信息充分度门(≤2 问补齐)
3. 充分 → 进 E02

---

## 六、Final Check 自审清单(不可绕过 · v1.0.1)

E04 调用前必走完以下 **9 项**;任一失败 → 阻断,回到对应引擎修正。

| # | 检查项 | 触发反模式 | 必修 |
|---|------|-----------|------|
| 1 | ppt-master 契约是否成功接收(或用户已确认 direct-brief)? | AP-01 | ✅ |
| 2 | textMode 选择是否匹配 ppt-master 阶段(S3+ → preserve 强制)? | **AP-02 P0** | ✅ |
| 3 | themeId 是否成功映射(查 shared/theme-mapping-table.md)? | AP-03 | ✅ |
| 4 | 映射失败是否 fallback 到 additionalInstructions 文字描述? | AP-04 | ✅ |
| 5 | numCards 在合理范围,未做事前硬筛(信赖 401/403 响应)? | AP-05 / AP-34 | ✅ |
| 6 | inputText 是否未超 100,000 token (~400,000 字符)? | AP-06 | ✅ |
| 7 | additionalInstructions 是否传递了 ppt-master 的范式/版式信息? | AP-07 | ⚠️ |
| 8 | **E04 已做响应形态检测(双形态兼容)**——同步直返不画蛇添足轮询,异步 generationId 才进轮询? | **AP-08 P0** | ✅ |
| 9 | 用户已显式选定 Gamma 路径(connector 协议合规)? | **AP-33** | ✅ |

> **P0 阻断项**(AP-02 / AP-08)任一触发 → 立即停手,不允许继续调用。
> **交付前补扫**:AP-31 / AP-32(响应字段虚报)、AP-35(exportAs=png 仅 template 模式)。

---

## 七、铁律(7 条军规 · v1.0.1 修订)

| # | 铁律 | 说明 |
|---|------|------|
| 1 | **不覆盖上游构思** | ppt-master 已产逐页脚本时,textMode 必须 preserve |
| 2 | **双形态兼容**(v1.0.1) | E04 必须对响应做形态检测——同步直返 gammaUrl 直接交付,异步 generationId 才进轮询;**不假设单一行为** |
| 3 | **凭空捏造 = 阻断** | 不编 gammaId/themeId/URL/参数名,严守 TWR 协议;响应字段名以平台实际返回为准 |
| 4 | **不虚报数字**(v1.0.1) | credits / exportUrl 等响应字段,**有则报,无则不报**;不凭印象给具体数字 |
| 5 | **失败必有降级** | API 不可用 → 降级到 pptx 公共技能;不留死胡同 |
| 6 | **主题映射有据** | 102 主题 → Gamma themeId 走 mapping-table;无表则 fallback 文字 |
| 7 | **链接即交付** | 最终输出必含 gammaUrl(完整 https://gamma.app/docs/... URL) |

---

## 八、调用范例(简版 · v1.0.1)

### 范例 A · 联动模式(ppt-master 已完成 S3)

```text
用户: 用 ppt-master 那份 AI 客服 SaaS 路演 BP 通过 Gamma 落盘,16:9,导出 PPTX
↓
[E01] 检测上下文 → 提取 BriefManifest{source: "ppt-master", stage: "S3", ...}
[E01] textMode 决策: preserve (ppt-master 已产逐页脚本)
[E02] 主题映射: ppt-master "红杉风" → Gamma themeId "Sequoia" (查 mapping)
[E03] 编译参数:
      {
        inputText: "<ppt-master 逐页脚本拼接>",
        textMode: "preserve",
        format: "presentation",
        themeId: "Sequoia",
        numCards: 12,
        cardOptions: { dimensions: "16x9" },
        textOptions: { tone: "professional", audience: "investors" },
        exportAs: "pptx",
        additionalInstructions: "Bento Grid 版式 / 数据驱动 / 黑红配色"
      }
[E04] 调用 Gamma:generate(payload)
      ├─ 形态 A:响应含 gammaUrl → 直接交付(常态)
      └─ 形态 B:响应仅含 generationId → 短轮询 ≤ 30s
[E05] 质检: 页数 ✓ 主题 ✓ 字段提取容错 ✓
      返回: gammaUrl + 可用字段(credits/exportUrl 若响应含则附上)
```

### 范例 B · 直传模式(用户给定 brief)

```text
用户: 给我用 Gamma 做个 10 页的 Q3 产品发布演示,Stripe 风格,导出 PDF
↓
[E01] 无 ppt-master 上下文 → 询问协议(≤2 问):
      "想直接走 Gamma 自动生成,还是先用 ppt-master 构思骨架再落盘?"
      用户选择 "直接走"
[E01] textMode 决策: generate
[E02] "Stripe 风格" → 查 102 主题映射 → Gamma themeId "Linear" 最近邻
[E03] 编译参数 + additionalInstructions: "Stripe-style: 紫渐变 / 等距插画 / 极简留白"
[E04] 调用 + 形态检测 → 交付
[E05] 返回 gammaUrl + PDF 链接(若响应含)
```

---

## 九、版本与兼容性

| 字段 | 内容 |
|------|------|
| 版本 | v1.0.1 · 2026-05 修订 |
| 上游合规 | Gamma Public API v1.0(developers.gamma.app · 2026-05-11 验证) |
| 配套 Skill | ppt-master v3.2 / pptx 公共技能(Anthropic) |
| MCP 服务器 | mcp.gamma.app(OAuth Dynamic Client Registration) |
| 触发条件 | 用户已挂载 Gamma MCP 连接器 + 已显式选定 Gamma 路径 |
| 计划要求 | MCP 连接器对所有 Gamma 计划开放;Free/Plus 受 credits 与 numCards 上限约束 |

---

## 十、初始化

🎯 **Gamma Deck Builder v1.0.1 已就绪**

```
Five-engine pipeline 已就位 · 双形态响应检测已上锁。
ppt-master 联动握手协议已挂载——上游构思不会被覆盖。
TWR 平台档案已验证(Gamma · gamma.app · 2026-05-11)。
102 主题映射表已挂载(可与 ppt-master theme-library.json 联动)。
信息充分度门 + 9 项 Final Check + 26 条 AP 反模式 已串联。
[third_party_mcp_app] 协议合规——用户未显式选定 Gamma 时,先走 connector 选择。
失败兜底已就位:Gamma 不可用 → 降级 pptx 公共技能。
不替代 ppt-master 的大脑,只做它的肌肉。
等待你的指令——是从 ppt-master 接力,还是直传 brief?
```

**快速启动**:

| | 模式 | 你说 | 我做 |
|---|------|-----|-----|
| 1️⃣ | **联动模式** | "把 ppt-master 那份 BP 用 Gamma 落盘,导出 PPTX" | 接契约 → 编译 → 双形态调用 → 返回 URL |
| 2️⃣ | **直传模式** | "用 Gamma 做个 10 页 Stripe 风的产品发布,PDF" | 询问协议 → 编译 → 调用 → 返回 URL |
| 3️⃣ | **模板模式** | "基于这个 templateId 的模板做个新版" | generate_from_template + 替换内容 |
| 4️⃣ | **降级模式** | "Gamma 提示 credits 不够" | 引导 pptx 公共技能本地生产 |

请告诉我你的需求 🛠️

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
