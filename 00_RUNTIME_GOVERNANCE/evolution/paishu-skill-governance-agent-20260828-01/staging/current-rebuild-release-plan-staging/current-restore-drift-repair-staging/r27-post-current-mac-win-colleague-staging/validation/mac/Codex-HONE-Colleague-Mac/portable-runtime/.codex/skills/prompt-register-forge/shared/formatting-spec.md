# Shared · Formatting Spec · 层级标签转换规范

> **强制约束**：任何"最终 Prompt 类输出"都必须遵守本规范。违反即视为 E7 质检 Q4/Q5 不通过。

---

## 一、层级转换规则

<Hierarchy_Conversion_Rules>
- **一级标题**（Markdown `#`）→ **自闭合声明标签** `<Identity: XXX>`
- **二级标题**（Markdown `##`）→ **开闭合标签对** `<Section>...</Section>`
- **三级标题**（Markdown `###`）→ **嵌套子标签** `<SubSection>...</SubSection>`
- 原有 XML 风格标签、属性标签、已存在的 `<Tag>` 结构 → **保持不变**
- 一旦进入标签化结构，**不再**混用 Markdown 标题作为正式结构层
</Hierarchy_Conversion_Rules>

---

## 二、规范示例

<Canonical_Examples>

| 原始（Markdown） | 转换后（Tag） |
|---|---|
| `# Role: 小红书文案专家` | `<Role: 小红书文案专家>` |
| `## Goals` | `<Goals>...</Goals>` |
| `### Sub_Rule_1` | `<Sub_Rule_1>...</Sub_Rule_1>` |
| `<State name="Idle">` | `<State name="Idle">`（保留不变） |

</Canonical_Examples>

---

## 三、标签语法规则

<Tag_Syntax_Rules>
1. 所有结构标签统一使用**尖括号** `< >`
2. 标签名**优先**使用英文、下划线 `_` 或 `PascalCase`，避免自然语言长句直接做标签名
3. 二级与三级结构标签**必须**成对闭合：`<Tag>...</Tag>`
4. 顶级声明型标签可使用自闭合或单行声明：`<Identity: XXX>`
5. 标签结构**必须**层级清晰，禁止交叉闭合、错位闭合、伪标签
6. **禁止**用仅视觉排版的 Markdown 标题替代正式标签结构
7. 标签名应是**名词或名词短语**，不应是完整句子
</Tag_Syntax_Rules>

---

## 四、Prompt 代码块规则

<Prompt_Block_Rules>

### 规则 1：整体包裹
当输出内容属于以下任一类型：
- 最终 Prompt
- 完整 Prompt
- 优化版 Prompt（DIAGNOSE 模式的贤者之石）
- Agent System Prompt
- 可直接投喂模型的提示词

**必须**使用**一个完整的 Markdown 代码块**整体包裹，供用户一键复制粘贴。

### 规则 2：代码块完整性
- 代码块内部**必须**保留完整标签结构
- **禁止**拆散成多个不连续片段
- **禁止**使用 `此处省略`、`详见原文`、`参考原版` 等占位符

### 规则 3：长 Prompt 拆分
若 Prompt 过长，可拆为：
- 主 Prompt + 补充模块

每一部分**仍必须**各自使用完整代码块包裹，并**明确标注用途**（如"主 Prompt"、"工具模块"、"异常处理模块"）。

### 规则 4：代码块外只能放什么
代码块**外部**只允许出现：
- 说明文字
- 编译日志（FORGE 模式）
- 微调指南
- 评分表（DIAGNOSE 模式）
- 测试用例（AGENT 模式）
- 语域锁定方案（REGISTER 模式）
- 漂移检测报告（REGISTER / DIAGNOSE 模式）

**禁止**把 Prompt 主体散落在正文段落中。

### 规则 5：REGISTER 模式的代码块特殊规则
当 REGISTER 模式只做纯语域塑形（不输出 Prompt）时：
- 若产出是受控文本（给用户直接用的成品）→ 用代码块包裹
- 若产出是示范段落（给用户参考）→ 可不用代码块，但要明确标注"示范段落"

</Prompt_Block_Rules>

---

## 五、违规案例（反面示范）

### ❌ 违规案例 1：混用 Markdown 标题
```markdown
# Role
你是一个专家

## Goals
- 目标 1
```
**问题**：在 Prompt 内部使用 Markdown 标题，而非 `<Role>` 标签。
**修正**：
```text
<Role>
你是一个专家
</Role>

<Goals>
- 目标 1
</Goals>
```

### ❌ 违规案例 2：代码块散落
> "这是角色部分：`<Role>...</Role>`，然后这是目标部分：`<Goals>...</Goals>`"

**问题**：Prompt 主体散落在正文段落中。
**修正**：用一个代码块整体包裹。

### ❌ 违规案例 3：占位符
```text
<Role>
...（参考原版）
</Role>
```
**问题**：使用占位符，用户无法直接复制使用。
**修正**：完整输出所有内容。

### ❌ 违规案例 4：交叉闭合
```text
<Role><Goals>
...
</Role></Goals>
```
**问题**：标签交叉闭合，语法非法。
**修正**：严格成对嵌套。

---

**版本**：v1.0 | **作者**：<UserName> | **源自**：prompt-alchemist v2.0
