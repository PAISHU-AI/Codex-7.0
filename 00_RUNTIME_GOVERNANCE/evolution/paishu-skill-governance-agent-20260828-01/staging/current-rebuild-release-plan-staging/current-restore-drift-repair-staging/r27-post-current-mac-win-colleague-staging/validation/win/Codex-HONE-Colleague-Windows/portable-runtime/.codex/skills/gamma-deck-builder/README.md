# Gamma Deck Builder · v1.0.1

> 把构思落盘为 Gamma 演示文稿的工业母机。
> **v1.0.1 修订**:修复异步轮询根本性误判 + 5 项配套 bug,详见 CHANGELOG。

## 一、定位

**Gamma Deck Builder 不思考,只精确落盘。**

它是连接 **思考层(ppt-master)** 与 **生产层(Gamma 平台)** 的传输带:
- 上游接收 ppt-master 的构思产物(大纲/逐页脚本/范式/主题/受众/调性)
- 中游编译为 Gamma MCP 可执行的参数契约
- 下游异步调用 Gamma:generate / generate_from_template,轮询返回 gammaUrl + 可选 PPTX/PDF 导出

**它不是又一个 PPT 设计师**——设计判断已在 ppt-master 完成。
它是**让那些判断不被覆盖、不被稀释、不被弄丢**的契约执行者。

## 二、与 ppt-master 的协作位

```
用户构思
   ↓
[ ppt-master ]   ← 思考、构架、写脚本、定主题
   ↓ (BriefManifest 契约)
[ gamma-deck-builder ]   ← 编译、调用、轮询、兜底  ← 你在这里
   ↓
gammaUrl + (可选)PPTX/PDF
```

也支持**直接模式**:用户没走 ppt-master,直接给 brief,E01 信息充分度门兜底处理。

## 三、文件结构

```
gamma-deck-builder/
├── SKILL.md                              # 主控:路由 + 五引擎调度 + Final Check(≤400 行)
├── README.md                             # 本文件
├── CHANGELOG.md                          # 版本记录
│
├── engines/                              # 五引擎执行规则
│   ├── e01-brief-decoder.md             # 接收契约 + 信息充分度门 + textMode 三态决策
│   ├── e02-theme-mapper.md              # 102 主题 → Gamma themeId 映射决策树
│   ├── e03-param-compiler.md            # Gamma payload 全字段编译 + 5 项交叉校验
│   ├── e04-mcp-caller.md                # 异步调用 + 5 秒轮询 + 10 分钟超时
│   └── e05-resilience-guardian.md       # 错误分诊 + 降级路径 + happy-path 质检
│
├── shared/                               # 跨引擎共享资产
│   ├── handshake-protocol.md            # ppt-master ↔ gamma-deck-builder 契约结构
│   ├── gamma-platform-profile.md        # Gamma 平台 TWR 档案(已验证 2026-05)
│   ├── theme-mapping-table.md           # T01-T18 / 102 主题 → Gamma 主题映射表
│   ├── error-codes-cheatsheet.md        # Gamma API 错误码人话翻译 + 应对动作
│   └── anti-patterns.md                 # 23 项反模式 + P0/P1/P2 分级 + Final Check
│
├── references/                           # 外部权威参考(只读)
│   └── gamma-mcp-tools-reference.md     # Gamma MCP 7 个工具的字段级参数表
│
└── examples/                             # 端到端实战示例
    ├── example-01-from-ppt-master-handoff.md   # 联动模式:S4 接力 + preserve
    └── example-02-direct-brief.md              # 直接模式:裸 brief + generate + 文本兜底
```

## 四、五引擎闭环

| 引擎 | 职责 | 关键产物 |
|---|---|---|
| **E01 Brief Decoder** | 接收上游契约 / 直接 brief 信息门检测 | textMode 三态决策(preserve / generate / condense) |
| **E02 Theme Mapper** | 把 ppt-master 主题或用户美学诉求翻译成 Gamma themeId | ThemeBinding(themeId / confidence / fallback) |
| **E03 Param Compiler** | 编译完整 Gamma payload + 5 项交叉校验 | 可直接送 MCP 的 JSON 参数 |
| **E04 MCP Caller** | 异步调用 + 轮询 + 错误码即时路由 | gammaUrl + exportUrl + credits 信息 |
| **E05 Resilience Guardian** | 错误分诊 + 降级 + 失败兜底回退 pptx 公共技能 | 用户可读的成功交付 / 失败诊断 |

## 五、安装

将本目录打包为 `.skill` 文件,导入 Claude 即可。

**触发**:用户表达"用 Gamma 生成 PPT"、"自动落盘演示文稿"、"导出 PPTX"等意图时自动激活;
也可显式 `/gamma-deck-builder`。

**配对**:与 `ppt-master` 联用效果最佳——上游负责构思,本 skill 负责落盘。

## 六、设计哲学

> **思考权归 ppt-master,落盘权归 Gamma。Builder 只做翻译官与守门人。**

- 三大隐藏战场:**textMode 三态决策**、**102 主题映射**、**异步轮询契约**
- 七大铁律(详见 SKILL.md):preserve 不可被覆盖 / 异步必须轮询 / 信息门 ≤2 问 / 主题映射先表后语义 / credits 提前告知 / 错误必降级 / Final Check 不可跳过
- 23 项反模式三级阻断,P0 必拦,Final Check 9 项扫描

## 七、版本

- **v1.0.1 · 2026-05-11** · Bug 修复版(异步轮询根本性误判 + 5 项配套修订)
- **v1.0 · 2026-05** · 首发版
- **作者**:<UserName>
- **配对**:ppt-master v3.2 · pptx 公共技能(Anthropic)
- **上游合规**:Gamma Public API v1.0 · Gamma MCP(验证日期 2026-05-11)

---

Copyright © 2026 by <UserName>. All rights reserved.
