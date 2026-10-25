# Gamma MCP Tools Reference · 工具完整参数表

> **本文件定位**:Gamma MCP 7 个工具的权威参数 schema。E03 编译参数时必查。
> **信源声明**:基于 developers.gamma.app/mcp/mcp-tools-reference + 用户环境实际暴露的工具 schema(2026-05-11 验证)。

---

## 工具一:`Gamma:generate` (从零生成)

**用途**:从文本 / 大纲 / 长文档生成 Gamma 演示文稿、文档、网页、社交内容。
**调用模式**:**异步**——立即返回 `generationId`,需轮询 `get_generation_status`。

### 参数表

| 字段 | 类型 | 必填 | 默认 | 说明 |
|------|------|-----|------|------|
| `inputText` | string | ✅ | - | 内容主体。最长 ~400,000 字符(100K token) |
| `textMode` | enum | - | "generate" | `generate`(扩写)/ `condense`(压缩)/ `preserve`(保留) |
| `format` | enum | - | "presentation" | `presentation` / `document` / `webpage` / `social` |
| `themeId` | string | - | Gamma 自选 | 调 `get_themes` 查到的 id |
| `numCards` | int | - | Gamma 自定 | 1-60(Pro/Teams/Business)/ 1-75(Ultra)。document 模式无效 |
| `additionalInstructions` | string | - | - | 1-5000 字符。版式 / 配色 / 风格指令 |
| `cardOptions.dimensions` | enum | - | 视 format | 见 platform-profile §6 |
| `cardOptions.headerFooter` | object | - | - | 高级:header/footer 配置(慎用) |
| `imageOptions.source` | enum | - | Gamma 默认 | <UserName> 编译时只允许 `noImages` / `placeholder` |
| `imageOptions.model` | enum | - | - | <UserName> 禁止传入;不允许 Gamma 选择静态生图模型 |
| `imageOptions.style` | string | - | - | <UserName> 禁止传入;风格由 GPT-Image-2 垂直 Skill 持有 |
| `imageOptions.stylePreset` | enum | - | - | <UserName> 禁止传入 |
| `textOptions.amount` | enum | - | "medium" | `brief` / `medium` / `detailed` / `extensive` |
| `textOptions.audience` | string | - | - | 受众描述 |
| `textOptions.tone` | string | - | - | 调性描述 |
| `textOptions.language` | enum | - | "en" | 语言代码,见 platform-profile §9 |
| `exportAs` | enum | - | - | `pptx` / `pdf`(**v1.0.1 注**:仅这两值,不含 png——png 仅 `generate_from_template` 支持) |
| `folderIds` | array<string> | - | - | 工作区文件夹 id 数组 |
| `sharingOptions` | object | - | 工作区默认 | **慎用**,见 §sharingOptions |

### sharingOptions 子结构

```yaml
sharingOptions:
  workspaceAccess: "noAccess" | "view" | "comment" | "edit" | "fullAccess"
  externalAccess: "noAccess" | "view" | "comment" | "edit"
  emailOptions:
    recipients: ["..."]
    access: "view" | "comment" | "edit" | "fullAccess"
```

> 隐私红线:本 Skill **禁止主动设置** sharingOptions,除非用户明确请求。

### 返回(v1.0.1 修订:双形态)

**MCP 工具调用**可能直接返回两种形态之一,客户端必须双兼容(详见 E04 §五):

```json
// 形态 A · 同步直返(优先期望)
{ "gammaUrl": "https://gamma.app/docs/...", "exportUrl": "...", "credits": {...}, ... }

// 形态 B · 异步(兜底)
{ "generationId": "gen_abc123..." }
```

> **字段名警示**:`exportUrl` / `credits` 等具体字段命名**未经实际响应样本验证**。E04 §八定义了容错提取的优先级顺序——找不到字段则**不向用户虚报数字**。

---

## 工具二:`Gamma:generate_from_template` (模板复刻)

**用途**:基于已有 Gamma 模板生成新内容。模板结构默认保留,prompt 控制如何改造。
**关键约束**:模板 Gamma 必须**只有一页**(template Gamma must contain exactly one Page)。

### 参数表

| 字段 | 类型 | 必填 | 默认 | 说明 |
|------|------|-----|------|------|
| `gammaId` | string | ✅ | - | 模板 Gamma 的 id |
| `prompt` | string | ✅ | - | 改造指令。最长 400,000 字符,实际受模板 token 占用影响 |
| `themeId` | string | - | 沿用模板 | - |
| `folderIds` | array<string> | - | - | - |
| `exportAs` | enum | - | - | `pptx` / `pdf` / `png` |
| `imageOptions` | object | - | 沿用模板 | <UserName> 强制覆盖为 `noImages` 或 `placeholder`,不沿用模板外部生图 |
| `sharingOptions` | object | - | - | 同 generate |

### 返回

```json
{ "generationId": "gen_abc123..." }
```

---

## 工具三:`Gamma:get_generation_status` (轮询状态)

**用途**:查询异步生成的状态。每 5 秒轮询一次,直到 `completed` 或 `failed`。

### 参数表

| 字段 | 类型 | 必填 | 说明 |
|------|------|-----|------|
| `generationId` | string | ✅ | generate / generate_from_template 返回的 id |

### 返回

**生成中**:
```json
{ "status": "pending" }
```

**完成**:
```json
{
  "status": "completed",
  "gammaUrl": "https://gamma.app/docs/<slug>-<id>",
  "exportUrl": "https://gamma.app/export/<...>",
  "credits": { "deducted": 10, "remaining": 90 }
}
```

**失败**:
```json
{
  "status": "failed",
  "error": "<message>"
}
```

---

## 工具四:`Gamma:get_themes` (列主题)

**用途**:列出工作区主题(自定义)+ Gamma 标准库主题。

### 参数表

| 字段 | 类型 | 必填 | 说明 |
|------|------|-----|------|
| `query` | string | - | 按主题名搜索(可选) |

### 返回

```json
{
  "themes": [
    {
      "id": "theme_abc",
      "name": "Modern Professional",
      "type": "standard" | "custom",
      "colorKeywords": ["blue", "corporate"],
      "toneKeywords": ["professional", "clean"]
    }
  ]
}
```

---

## 工具五:`Gamma:get_folders` (列文件夹)

**用途**:列出工作区文件夹。`folderIds` 参数的 id 来源。

### 参数表

| 字段 | 类型 | 必填 | 说明 |
|------|------|-----|------|
| `query` | string | - | 按名称搜索 |

### 返回

```json
{
  "folders": [{ "id": "fold_abc", "name": "Marketing" }]
}
```

---

## 工具六:`Gamma:get_gammas` (列已有 gamma + 模板)

**用途**:浏览或搜索已有 gamma。`type="template"` 过滤模板用于 generate_from_template。

### 参数表(基于联网验证)

| 字段 | 类型 | 必填 | 说明 |
|------|------|-----|------|
| `query` | string | - | 按名称搜索 |
| `type` | enum | - | `template` 或不传(返回所有) |
| `after` | string | - | 游标分页,传上次的 nextCursor |

### 返回

```json
{
  "gammas": [{ "id": "g_abc", "name": "...", "type": "template", "updatedAt": "..." }],
  "hasMore": true,
  "nextCursor": "..."
}
```

---

## 工具七:`Gamma:read_gamma` (读 gamma 内容)

**用途**:读已有 Gamma 的文本内容。**只读**,不能编辑。

### 参数表

| 字段 | 类型 | 必填 | 说明 |
|------|------|-----|------|
| `gammaIdOrUrl` | string | ✅ | gammaId(如 `g5aykcic8ujm71s`)或完整 URL |

### 返回

格式化文本:
```
Title: <gamma title>

=== Page 1: <page title> ===
<page content>

=== Page 2: <page title> ===
<page content>
```

---

## 字段交叉约束(easy-to-miss)

| 约束 | 说明 |
|------|------|
| `format=document` 时 `numCards` **无效** | document 模式无 card 概念 |
| `format=webpage` 时 `numCards` 与 `cardOptions.dimensions` 都**无效** | webpage 是单页 |
| <UserName> 编译器只允许 `imageOptions.source=noImages|placeholder` | `model`、`style`、`stylePreset` 一律省略 |
| `textMode=preserve` 时 `textOptions.amount` **效果弱化** | preserve 不重写,amount 影响小 |
| `cardOptions.dimensions=fluid` 时,实际比例由内容决定 | 不能强制比例 |

---

## 速查:典型 payload 范例

### 范例 1:商务路演(preserve)

```json
{
  "inputText": "## Page 1: 公司介绍\n...(ppt-master 逐页脚本)\n## Page 2: 市场机会\n...",
  "textMode": "preserve",
  "format": "presentation",
  "themeId": "Sequoia",
  "numCards": 12,
  "cardOptions": { "dimensions": "16x9" },
  "imageOptions": {
    "source": "noImages"
  },
  "textOptions": {
    "audience": "investors",
    "tone": "professional",
    "language": "en"
  },
  "additionalInstructions": "[Layout] Bento Grid for data-heavy slides. [Avoid] no clip art.",
  "exportAs": "pptx"
}
```

### 范例 2:模板复刻(generate_from_template)

```json
{
  "gammaId": "g_template_abc123",
  "prompt": "Adapt this pitch deck for a non-technical audience. Replace technical jargon with simple analogies. Add an FAQ section at the end.",
  "themeId": "Modern Professional",
  "exportAs": "pdf"
}
```

---

## 信源验证

- 主页 + API 概览:https://developers.gamma.app/(2026-05-11 web_search)
- MCP 工具完整参数表:https://developers.gamma.app/mcp/mcp-tools-reference(2026-05-11 web_search)
- generate 端点参数:https://developers.gamma.app/guides/generate-api-parameters-explained(2026-05-11 web_search)
- generate_from_template 端点:https://developers.gamma.app/guides/create-from-template-api-parameters-explained(2026-05-11 web_search)
- API 选型指南:https://developers.gamma.app/get-started/understanding-the-api-options(2026-05-11 web_search)
- 用户环境实际暴露的工具 schema(MCP 注入)

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
