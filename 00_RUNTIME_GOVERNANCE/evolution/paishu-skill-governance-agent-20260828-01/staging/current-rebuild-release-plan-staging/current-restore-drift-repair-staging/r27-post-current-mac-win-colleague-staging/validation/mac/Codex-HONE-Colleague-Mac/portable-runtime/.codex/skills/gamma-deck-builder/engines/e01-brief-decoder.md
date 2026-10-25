# E01 · Brief Decoder · 契约接收与 textMode 三态决策

> **本引擎定位**:把上游(ppt-master 或用户直传)的混沌输入编译为标准化 `BriefManifest`,并锁定 Gamma 调用的核心决策——`textMode` 三态。
> **加载时机**:本 Skill 触发即载入 E01。E01 是不可绕过的入口。

---

## 一、引擎使命

**在 E01,我们做三件事**:
1. **接收**:从上下文捕获 ppt-master 输出 / 用户直传 brief / 模板 ID
2. **过门**:走信息充分度门(7 字段必填 + 5 字段可选),≤2 问补齐
3. **决策**:锁定 `textMode`(preserve/generate/condense)——这是整条流水线的命门

> **核心信念**:你以为最难的是调 API,其实最难的是想清楚"上游已经说过的话,Gamma 该不该再说一遍"。`textMode` 决策错了,前面 ppt-master 全白费。

---

## 二、上游识别协议

### 2.1 ppt-master 输出特征(自动识别)

如果上下文中存在以下任一标志,判定为 **联动模式**(Handshake Mode):

| 信号 | 强度 | 说明 |
|------|------|------|
| 显式署名 "ppt-master" / "PPT 全流程大师 v3.x" | 强 | 直接判定 |
| 出现 "S1/S2/S3/S4/S5" 阶段标记 | 强 | 直接判定 |
| 出现 14 引擎名(E01 路演/E02 汇报/.../E14 庆典) | 强 | 直接判定 |
| 出现 18 范式名(T01-T18 / Apple 风/Linear 风/...) | 中 | 复合其他信号判定 |
| 出现 102 主题名(Aurora/Aurum/Editoria/...) | 中 | 复合其他信号判定 |
| 出现"逐页脚本/视觉规范/标准输出格式"等 ppt-master 术语 | 中 | 复合其他信号判定 |

### 2.2 直传模式

无 ppt-master 信号 + 用户给出 brief → **直传模式**(Direct Mode)。

此时**强烈建议**询问一次:
```
"我可以直接走 Gamma 自动生成(快、Gamma 全自由发挥),
 也可以先用 ppt-master 构思骨架(慢一步,但你的逻辑/受众/调性会落到位)。
 你选哪种?"
```

用户选"直接走" → 进 generate 通道(textMode=generate)。
用户选"先构思" → 提示用户调用 ppt-master,本 Skill 暂停等待。

---

## 三、信息充分度门

### 3.1 必填字段(7 项)

任一缺失 → 阻断 → 走询问协议。

| 字段 | 用途 | 缺失时的询问示例 |
|------|------|------|
| `outline` 或 `slides_content` | Gamma `inputText` 主体 | "你想做的 PPT 内容主体是?可以是大纲、要点、长文档,任意一种" |
| `audience` | Gamma `textOptions.audience` | "PPT 给谁看?投资人 / 老板 / 客户 / 学员 / 评委?" |
| `tone` | Gamma `textOptions.tone` | "调性是?正式 / 商务 / 极简 / 庄重 / 文艺?" |
| `language` | Gamma `textOptions.language` | "用什么语言?中文 / 英文 / 双语?" |
| `format` | Gamma `format` | "presentation / document / webpage / social,哪个?(默认 presentation)" |
| `numCards` (估算) | Gamma `numCards` | "想要多少页?(Pro/Teams/Business 1-60,Ultra 1-75)" |
| `export_target` | Gamma `exportAs` | "只要 gammaUrl 就够了,还是同时导出 PPTX/PDF?" |

### 3.2 可选字段(5 项)

缺失不阻断,但会影响成品质量。**最多追问 1 次合并补全**:

| 字段 | 用途 |
|------|------|
| `theme_ref` | ppt-master 主题名 / 范式名,用于 E02 主题映射 |
| `dimensions` | 16x9(默认) / 4x3 / fluid |
| `image_options` | `noImages`(默认) / `placeholder`;静态视觉先由 `gpt-image-2-ppt-expert` 生成,不启用 Gamma 生图 |
| `additional_style_notes` | 配色 / 字体 / 视觉特殊偏好 |
| `folder_id` | 想保存到哪个 Gamma 工作区文件夹 |

### 3.3 询问铁律

- **最多 2 问**(必填+可选合并提)
- 每问给 2-4 个选项,降低用户回答负担
- 上下文已暗示的字段,**禁止再问**

---

## 四、textMode 三态决策树(核心命门)

```text
ppt-master 阶段 stage_completed = ?

├─ S3 已完成(逐页脚本就绪) ────────────▶ textMode = "preserve"  🔒
│   理由:上游已做精细化构思,Gamma 不应二次发挥。
│   行为:Gamma 保留原文,仅做版式分配与配图。
│
├─ S2 已完成(仅大纲就绪) ───────────────▶ textMode = "generate"
│   理由:上游给了骨架,需要 Gamma 扩写血肉。
│   行为:Gamma 基于大纲生成详细 slides 内容。
│
├─ S1 已完成(只有需求诊断) ─────────────▶ textMode = "generate"
│   理由:上游只定了方向,需要 Gamma 全程生成。
│   建议:此时优先回 ppt-master 走 S2-S3 再来。
│
├─ Direct Mode + 短 brief(<500 字符) ──▶ textMode = "generate"
│
└─ Direct Mode + 长 brief / 长文档(>2000 字) ▶ textMode = "condense"
    理由:用户给了原始材料,需要 Gamma 压缩为幻灯片。
```

> **AP-02 P0 阻断**:S3 阶段强制 `preserve`,任何写成 `generate` 的代码必须立即修正。

---

## 五、textMode 与其他参数的协同

| textMode | numCards | additionalInstructions | 注意 |
|----------|----------|------------------------|------|
| **preserve** | 必须等于 ppt-master 已产页数 | 仅传"版式偏好"等元信息,**禁止传内容指令** | 内容已锁,任何"请扩写"指令都会破坏 preserve 语义 |
| **generate** | 用户指定页数 | 可传内容指令(如"每页加 KPI 数字") | 默认通道 |
| **condense** | 用户指定页数(通常远少于源材料体量) | 应传"压缩偏好"(如"每页 30 字内") | 注意 inputText ≤ 100K token |

---

## 六、输出契约(BriefManifest)

E01 的产物必须是结构化的 `BriefManifest`,交给 E02:

```yaml
# 必填
source: "ppt-master" | "direct-brief" | "template-clone"
stage_completed: "S1" | "S2" | "S3" | "S4" | "direct"
text_mode: "preserve" | "generate" | "condense"   # E01 决策结果
input_text: |
  <如果 preserve: ppt-master 逐页脚本拼接>
  <如果 generate: 大纲 / brief 描述>
  <如果 condense: 长源材料原文>
format: "presentation" | "document" | "webpage" | "social"
num_cards: <int>
audience: <string>
tone: <string>
language: <ISO code>
export_target: ["gammaUrl"] | ["gammaUrl", "pptx"] | ["gammaUrl", "pdf"]

# 可选
theme_ref:
  ppt_master_theme: <string|null>      # 102 主题名
  paradigm: <string|null>              # T01-T18
dimensions: "16x9" | "4x3" | "fluid" | ...
image_options:
  source: <string>
  style: <string|null>
folder_id: <string|null>
template_gamma_id: <string|null>       # 仅 template-clone 时

# 元数据
inputText_token_estimate: <int>        # 用于 100K 上限校验
predicted_credits: <int|"unknown">     # 用于额度告知
```

---

## 七、Final Check (E01 出口)

- [ ] `text_mode` 已锁定且符合三态决策树
- [ ] 7 必填字段全部就位
- [ ] `inputText` token 估算 < 95,000(留 5K 缓冲)
- [ ] 询问次数 ≤ 2
- [ ] 若 `text_mode = preserve`,`additionalInstructions` 不含内容性指令
- [ ] 若 Direct Mode,已征求"是否先调 ppt-master"

任一未过 → 不允许进 E02。

---

## 八、反模式

| AP | 触发 | 处置 |
|----|-----|------|
| **AP-01** | 上下文已含 ppt-master 输出却走 direct-brief | 回退,提取 ppt-master 契约 |
| **AP-02 P0** | S3 阶段强制 preserve 但代码写了 generate | **立即阻断**,改为 preserve |
| AP-06 | inputText 超 100K token 仍直冲 | 改 condense 或拆批生成 |

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
