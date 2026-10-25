# Anti-Patterns · gamma-deck-builder 反模式清单

> **本文件定位**:本 Skill 的"红线护栏"。26 项反模式(v1.0.1),Final Check 时全量扫描。
> **触发逻辑**:任一 P0 阻断 → 立即停手;P1 警告 → 修正后继续;P2 提示 → 记录但不阻断。

---

## 一、反模式分级

| 级别 | 含义 | 处置 |
|------|------|------|
| **P0** | 阻断级,违反核心契约 | 立即停手,必须修正 |
| P1 | 警告级,影响交付质量 | 修正后继续 |
| P2 | 提示级,小瑕疵 | 记录但不阻断 |

---

## 二、E01 域反模式(Brief Decoder)

| AP | 级别 | 名称 | 触发 | 处置 |
|----|------|------|-----|------|
| AP-01 | P1 | 上下文盲视 | 上下文已含 ppt-master 输出,却走 direct-brief 流程 | 回退,提取 ppt-master 契约重走 |
| **AP-02** | **P0** | **上游构思覆盖** | ppt-master S3 已产逐页脚本,textMode 仍写成 generate | **立即阻断**,改 preserve;Final Check 必查 |
| AP-19 | P1 | 契约源错判 | source 字段填错(direct-brief 当成 ppt-master) | 重新识别 |
| AP-20 | P0 | stage_completed 误判 | S3 阶段误标为 S2 → 触发 generate 而非 preserve | 阻断,重新核对 ppt-master 阶段 |
| AP-21 | P1 | 模板模式缺 prompt | template-clone 模式下未给改造指令 | 阻断,询问用户改造意图 |

---

## 三、E02 域反模式(Theme Mapper)

| AP | 级别 | 名称 | 触发 | 处置 |
|----|------|------|-----|------|
| AP-03 | P1 | 主题双空 | themeId 与 fallback_instructions 都为空 | 阻断,补 fallback |
| AP-04 | P0 | themeId 编造 | 写出未经 get_themes 验证的 themeId | **AP-TWR-01 P0**,改走 get_themes |
| AP-22 | P0 | 编造不存在的 Gamma 主题名 | 凭印象写"假设有这个主题" | 阻断 |
| AP-23 | P1 | 文字降级超量 | additionalInstructions 文字降级超 800 字符 | 压缩到 800 内 |

---

## 四、E03 域反模式(Param Compiler)

| AP | 级别 | 名称 | 触发 | 处置 |
|----|------|------|-----|------|
| AP-05 | P1 | numCards 超限 | numCards 超出计划档位上限 | 截断到上限 + 告知用户 |
| AP-06 | P0 | inputText 超长 | inputText 超 100K token | 阻断,回 E01 改 condense 或拆批 |
| AP-07 | P2 | additionalInstructions 缺范式信息 | ppt-master 提供了 paradigm 但未传给 Gamma | 警告,补传 |
| AP-10 | P1 | format-numCards 不兼容 | document 模式传了 numCards | 移除该字段 |
| AP-11 | P1 | dimensions-format 不兼容 | 16x9 用在 social 模式 | 改回兼容值 |
| AP-12 | P0 | Gamma 生图越界 | `imageOptions.source` 不是 `noImages`/`placeholder`,或传入 `model/style` | 阻断;静态图转 `gpt-image-2-ppt-expert` |
| AP-24 | P0 | preserve 模式塞内容指令 | preserve + additionalInstructions 含 "expand"/"rewrite"/"扩展"/"重写" | **AP-02 衍生 P0**,清洗指令 |
| AP-25 | P0 | sharingOptions 越权 | 用户未明确请求,代为设置共享或加邮箱 | 阻断,移除 sharingOptions |

---

## 五、E04 域反模式(MCP Caller)

| AP | 级别 | 名称 | 触发 | 处置 |
|----|------|------|-----|------|
| **AP-08** | **P0**(v1.0.1 修订) | **响应形态盲视** | 不对响应做双形态检测(同步直返 vs 异步 generationId),假设单一行为——要么强行轮询(响应已含 gammaUrl,画蛇添足),要么强行直返(响应仅含 generationId,提前结束) | **立即阻断**,补 §五形态检测代码 |
| AP-13 | P1 | 轮询过频 | 轮询间隔 < 3 秒 | 改回 5 秒 |
| AP-14 | P1(v1.0.1 修订) | **轮询超窗硬等** | 轮询超过 6 次(~30 秒)仍硬等,早已过 MCP framework 连接窗口 | 转 generationId 给用户作追溯,转 E05 §7 |
| AP-15 | P1 | 错误码混淆 | 把终止性错误当可重试错误循环 | 用错误码映射表 |
| AP-26 | P2 | 节奏告知缺失 | T=0 未告知用户预估时长 | 警告,补告知 |
| **AP-31** | **P1**(v1.0.1 新增) | **响应字段虚报** | 向用户报 credits 数字或 exportUrl,但响应中并不含对应字段(凭印象编) | 阻断,改用 E04 §八容错提取;找不到则**不报具体数字**,只说"会消耗 credits,以工作区显示为准" |
| **AP-32** | **P1**(v1.0.1 新增) | **credits 预估虚报** | E03/E04 在 T=0 给用户"预估 ~N credits"具体数字,但 Gamma 没有公开预估端点 | 改用区间("通常 30-80 credits 之间")或"会消耗一定 credits,以返回值为准" |

---

## 六、E05 域反模式(Resilience Guardian)

| AP | 级别 | 名称 | 触发 | 处置 |
|----|------|------|-----|------|
| AP-09 | P1 | 错误黑盒 | 失败时只丢 "Failed",未告知具体原因 | 阻断,改写人话错误说明 |
| AP-16 | P0 | 死循环重试 | 把 401 / 402 当可重试错误循环 | 阻断,识别为终止性错误 |
| AP-17 | P1 | export 过期未告 | exportUrl 未附带"~7 天后失效"提示 | 警告,补提示 |
| AP-18 | P1 | 降级移交残缺 | 降级到 pptx 时未传 BriefManifest | 阻断,补移交包 |
| AP-27 | P2 | 降级前未询问 | 服务不可用直接转 pptx,未给用户选择 | 警告,询问后再转 |

---

## 七、TWR 域反模式(平台档案)

| AP | 级别 | 名称 | 触发 | 处置 |
|----|------|------|-----|------|
| **AP-TWR-01** | **P0** | **凭空捏造平台信息** | 写出未在 platform-profile 验证过的 URL / 工具名 / 字段名 | **立即阻断**,删除该段,走联网验证或询问用户 |
| AP-TWR-02 | P1 | 来源未标注 | 平台信息使用未注明"来源:..." | 警告,补标注 |
| AP-TWR-03 | P1 | 失效兜底缺失 | 未写 Gamma 不可用时的降级路径 | 警告,补段落 |

---

## 八、跨域反模式(系统级)

| AP | 级别 | 名称 | 触发 | 处置 |
|----|------|------|-----|------|
| AP-28 | P1 | 协议-实现偏离 | E03 编译的 payload 与 platform-profile 字段定义不符 | 阻断,以 platform-profile 为准 |
| AP-29 | P1 | 暴露调度过程 | 向用户暴露"我激活了 E0X""分域路由到..." | 改用静默执行 |
| AP-30 | P2 | 模板感强 | 输出语言机械生硬,像填空表 | 改写自然表达 |
| **AP-33** | **P1**(v1.0.1 新增) | **越过连接器协议直接调用** | 用户仅泛指"做个 PPT"未点名 Gamma,本 Skill 被关键词触发后**绕过 search_mcp_registry → suggest_connectors 流程**直接调 Gamma:generate | 阻断,先走 connector 选择流程,用户明确选 Gamma 后再进 E01 |
| **AP-34** | **P2**(v1.0.1 新增) | **API 资格事前硬筛** | 在 E01 阶段就以"用户可能没 Pro 计划"为由拒绝执行 | 取消事前筛选,以 401/403 实际响应作为资格信号 |

---

## 九、Final Check 扫描清单(v1.0.1)

任何调用前,必查以下 P0 阻断项(全过 → 放行;任一未过 → 阻断):

```
[ ] AP-02      stage_completed=S3 → textMode=preserve?
[ ] AP-04      themeId 全部经过 get_themes 或 mapping-table 验证?
[ ] AP-06      inputText 未超 100K token?
[ ] AP-08      generate 调用后已做响应形态检测(同步直返 / 异步轮询双兼容)?
[ ] AP-16      未对 401/402 死循环重试?
[ ] AP-22      所有 Gamma 主题名经验证?
[ ] AP-24      preserve 模式 additionalInstructions 不含内容指令?
[ ] AP-25      sharingOptions 仅在用户明确请求时设置?
[ ] AP-TWR-01  所有平台信息有可验证来源?
```

P1 关键提醒(非阻断,但 Final Delivery 前必扫):
```
[ ] AP-31      响应字段提取走容错优先级,未虚报数字?
[ ] AP-32      credits 未承诺具体数字(改用区间或省略)?
[ ] AP-33      已遵守 [third_party_mcp_app] 协议(用户已选定 Gamma)?
```

---
**版本**:v1.0.1 · 26 项反模式 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
