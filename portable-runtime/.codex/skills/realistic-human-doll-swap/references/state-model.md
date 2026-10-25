# 状态与变量规范

## 1. 顶层认识

不要把任务理解成“衣服变量”。正确理解是：

`固定主体 + 指定变化项 + 非目标保留 + 连续操作 + 时间线`。

因此，衣服、杯子、杯中液体、花束、手机、椅子、后方墙面、整套环境，都只是“变化项”的不同类型。

## 2. 顶层字段

| 字段 | 含义 |
|---|---|
| `identity_anchor` | 唯一成年真人娃娃身份锚点。 |
| `camera_contract` | 机位、画幅、取景和连续镜头约束。 |
| `operator` | 默认同一只巨大成年女性右手。 |
| `initial_state` | 初始穿着、持物、环境及对象关系。 |
| `replacement_plan` | 本次变化清单。 |
| `preserve_set` | 明确保留的对象和属性。 |
| `action_plan` | 每个变化项的具体实现路径。 |
| `timeline` | 15–30 秒时间线。 |

## 3. 每个变化项最小结构

| 字段 | 说明 |
|---|---|
| `id` | 本次唯一标识。 |
| `relation` | 与人物或场景的关系，例如 held_by_right_hand、worn_on_upper_body。 |
| `operation` | replace / add / remove / modify。 |
| `scope` | object / property / set / environment。 |
| `before` | 初始状态。 |
| `after` | 目标状态。 |
| `source_type` | uploaded_reference 或 text_defined。 |
| `source` | `@目标图` 或文字描述。 |
| `mechanism` | direct_physical / staged_swap / scene_reconstruction。 |
| `dependencies` | 必须先解决的占用、支撑或层次关系。 |

## 4. 目标来源类型

### uploaded_reference
适用于用户上传的目标物图片，例如 `@目标包包`、`@目标饮料`。

### text_defined
适用于非上传物，只由文字定义，例如：
- “透明玻璃杯装七成橙汁”
- “浅蓝色复古行李箱”
- “铺有木栈道和白色栏杆的海边露台”

只要文字足够具体，`text_defined` 就是合法来源，不得因为没图就自动拒绝或乱补。

## 5. 差分原则

记初态为 `S0`，用户批准的变化为 `Δ`，终态为 `S1`：

`S1 = 在 S0 上应用 Δ，并保留 Δ 范围以外的对象身份与关键属性。`

这个规则决定：
- 只换杯子，不换围巾。
- 只换背景，不换人物脸和服装。
- 只换杯中液体，不换容器。

## 6. 简例

```yaml
identity_anchor:
  source: "@真人娃娃"
replacement_plan:
  - id: right_drink
    relation: held_by_model_right_hand
    operation: replace
    scope: object
    before: "白色陶瓷咖啡杯及咖啡"
    after: "透明玻璃杯及橙汁"
    source_type: text_defined
    source: "透明直筒玻璃杯，七成橙汁，无吸管"
    mechanism: direct_physical
preserve_set:
  - "同一人物身份与发型"
  - "原穿着、围巾、厨房、桌面早餐"
```
