# E03 · Param Compiler · Gamma MCP 参数编译器

> **本引擎定位**:把 BriefManifest + ThemeBinding 编译为 Gamma MCP 工具的最终调用 payload。是流水线最关键的"翻译层"。
> **加载时机**:E01/E02 完成后,载入 E03。

---

## 一、引擎使命

E03 不创造内容,只做**翻译与协同校验**。

输入:`BriefManifest` + `ThemeBinding`
输出:`GammaPayload`(可直接喂给 `Gamma:generate` 或 `Gamma:generate_from_template` 的参数对象)

> **核心信念**:Gamma API 有 20+ 参数,每个都能改变成品命运。E03 不是粘字段,是设计参数之间的**协同**——一个错位,整个生成跑偏。

---

## 二、调用通道选择

| 场景 | 调用工具 | 关键参数 |
|------|---------|---------|
| 从零生成 | `Gamma:generate` | `inputText`(必填) |
| 从模板复刻 | `Gamma:generate_from_template` | `gammaId` + `prompt`(必填) |

**判定**:`BriefManifest.template_gamma_id` 非空 → `generate_from_template`;否则 `generate`。

---

## 三、参数编译核心规则

### 3.1 inputText (P0 必填)

| textMode | inputText 编译策略 |
|----------|-------------------|
| **preserve** | ppt-master 逐页脚本拼接,每页用 `## Page N: <title>` 分隔 |
| **generate** | 大纲转结构化要点,每页一个 `bullet point` |
| **condense** | 保留原长文,Gamma 自己压缩 |

**字符上限**:100,000 token ≈ 400,000 字符。E01 已估算并校验。
**模板调用时**:此字段对应 `prompt`,内容是"如何改造模板"的指令(如"重写为非技术受众版本"),非内容主体。

### 3.2 textMode (P0 必填)

直接采用 E01 决策结果。**不允许 E03 改写**——AP-02 P0 阻断。

### 3.3 format

```
"presentation"  ← 99% 场景默认
"document"      ← 长文档报告
"webpage"       ← 网页/落地页
"social"        ← 社交媒体单图/卡片
```

来自 BriefManifest.format。

### 3.4 themeId

直接采用 ThemeBinding.themeId。若为 null → 该字段省略,改用 fallback_instructions。

### 3.5 numCards

| 计划等级 | 范围 |
|---------|------|
| Pro / Teams / Business | 1-60 |
| Ultra | 1-75 |

> **注**:文档(document)模式下此字段无效;网页(webpage)模式下此字段无意义。

### 3.6 cardOptions.dimensions

| format | 可选值 | 默认 |
|--------|-------|------|
| presentation | fluid / 16x9 / 4x3 | fluid |
| document | fluid / pageless / letter / a4 | fluid |
| social | 1x1 / 4x5 / 9x16 | 4x5 |
| webpage | 不适用 | - |

> 16x9 是商务路演首选;4x3 用于政府/学术正式场合;fluid 用于内容驱动的灵活布局。

### 3.7 imageOptions

| 字段 | 选项 | 推荐策略 |
|------|------|---------|
| `source` | `noImages` / `placeholder` | 默认 `noImages`;需要预留版位时用 `placeholder` |
| `model` | 禁止传入 | PAISHU 静态图只走由 `softwareAgent.name = ChatGPT`、`softwareAgent.version = gpt-image` 标识的系统内置图像能力 |
| `style` | 禁止传入 | 视觉风格由上游 `gpt-image-ppt-expert` 编译 |

> Gamma 只负责页面生成与排版。静态视觉资产必须先经 `gpt-image-ppt-expert` →
> `gpt-image-visual-engine` 生成,再在 Gamma 或最终 PPTX 中人工/受控插入。

### 3.8 textOptions

```yaml
amount: "brief" | "medium" | "detailed" | "extensive"
audience: "<string>"           # 来自 BriefManifest.audience
tone: "<string>"               # 来自 BriefManifest.tone
language: "<ISO code>"         # zh-cn / en / en-gb / 等
```

### 3.9 additionalInstructions

**最强大也最易翻车的字段**。1-5000 字符。

E03 在此字段塞入:
1. ThemeBinding.fallback_instructions(若 themeId=null)
2. 范式视觉描述(来自 ppt-master.theme_ref.paradigm)
3. 用户特殊偏好
4. **若 textMode=preserve,严禁加任何"重写/扩展/修改"指令**(AP-02 P0)

**模板**:
```
[Style] <ThemeBinding 文字描述>
[Layout] <范式视觉描述,如 "Bento Grid layout with varied cell sizes">
[Visual rules] <配图风格,如 "consistent isometric illustration style">
[Avoid] <反向描述,如 "no clip art, no rainbow gradients">
```

### 3.10 exportAs(v1.0.1 修订:两个工具不同 enum)

| 调用工具 | 允许值 |
|---------|-------|
| `Gamma:generate` | `pptx` / `pdf` |
| `Gamma:generate_from_template` | `pptx` / `pdf` / `png` |

```
未指定 → 不传(只返回 gammaUrl)
传入   → 生成 exportUrl(签名 URL,约 7 天后失效)
```

> **校验红线**:走 `generate` 模式时**不允许传 png**——会被 schema 拒。若用户要 png,建议先 generate 拿 gammaUrl,再让用户在 Gamma 工作区导出 png。
> **用户告知**:exportUrl 是临时签名,必须告知尽快下载。

### 3.11 sharingOptions(谨慎)

```yaml
workspaceAccess: "noAccess" | "view" | "comment" | "edit" | "fullAccess"
externalAccess: "noAccess" | "view" | "comment" | "edit"
emailOptions:                  # 慎用
  recipients: ["..."]
  access: "view" | "comment" | "edit" | "fullAccess"
```

> **隐私红线**:`sharingOptions` 不在用户明确请求下**禁止设置**——默认让 Gamma 走工作区默认权限。
> `emailOptions.recipients` 任何邮箱地址必须来自用户明确授权,**禁止从上下文推测**。

### 3.12 folderIds

来自 BriefManifest.folder_id(可选)。多文件夹用数组。
未提供 → 省略字段,Gamma 走默认文件夹。

---

## 四、协同校验(6 项,v1.0.1 修订)

E03 出口前必跑:

| # | 校验 | 触发反模式 |
|---|-----|-----------|
| 1 | `textMode = preserve` 时,`additionalInstructions` 不含内容性动词("expand", "rewrite", "summarize", "扩展", "重写") | AP-02 / AP-24 |
| 2 | `format ≠ presentation` 时,`numCards` 字段不应传(document 模式无效;social/webpage 不适用) | AP-10 |
| 3 | `cardOptions.dimensions` 与 `format` 兼容(参 §3.6 表) | AP-11 |
| 4 | `imageOptions.source` 只能是 `noImages` 或 `placeholder`,且不传 `model/style` | AP-12 |
| 5 | `numCards` 在计划许可范围内(MCP 连接器路径不做事前硬筛,容错由 401/403 兜底) | AP-05 / AP-34 |
| 6 | **(v1.0.1 新增)** 走 `generate` 模式时 `exportAs` 不为 `"png"` | AP-35 |

---

## 五、输出契约(GammaPayload)

```python
# 调用 Gamma:generate 的最终对象
payload = {
    "inputText": "...",                    # P0
    "textMode": "preserve|generate|condense",  # P0
    "format": "presentation",
    "themeId": "Sequoia",                  # 可省
    "numCards": 12,
    "cardOptions": {"dimensions": "16x9"},
    "imageOptions": {
        "source": "noImages"
    },
    "textOptions": {
        "amount": "medium",
        "audience": "investors",
        "tone": "professional",
        "language": "en"
    },
    "additionalInstructions": "[Style] ...\n[Layout] ...",
    "exportAs": "pptx",                    # 可省
    "folderIds": ["fold_abc"]              # 可省
    # sharingOptions 默认不传
}
```

---

## 六、Final Check(E03 出口 · v1.0.1 修订)

- [ ] `inputText` 或 `prompt`(template-clone 时)已就位
- [ ] `textMode` 与 E01 决策一致,未被 E03 改写
- [ ] 6 项协同校验全过(§四)
- [ ] credits 表述已规范:**不承诺具体数字**,改用"通常 30-80 credits"区间或"会消耗一定 credits,以返回为准"
- [ ] `sharingOptions` 默认不传(除用户明确请求)

任一失败 → 阻断,回 E01/E02 修正。

---

## 七、反模式

| AP | 触发 | 处置 |
|----|-----|------|
| **AP-02 P0** | preserve 模式 additionalInstructions 含内容指令 | 阻断,清洗指令 |
| AP-05 | numCards 超出计划范围 | 截断到上限 + 告知用户 |
| AP-06 | inputText 超 100K token | 退 E01 改 condense 或拆批 |
| AP-10 | document 模式传 numCards | 移除该字段 |
| AP-11 | dimensions 与 format 不兼容 | 改回兼容值 |
| AP-12 | Gamma 生图被启用,或传入 `imageOptions.model/style` | 阻断,改为 `noImages`/`placeholder`,静态图走 GPT-Image 体系 |
| **AP-32** | credits 预估给具体数字 | 改用区间或"以返回为准" |
| **AP-35**(v1.0.1 新增) | 走 generate 模式且 exportAs=png | 阻断,告知用户该值仅 generate_from_template 支持 |

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:PAISHU | **版权**:Copyright © 2026 by PAISHU. All rights reserved.
