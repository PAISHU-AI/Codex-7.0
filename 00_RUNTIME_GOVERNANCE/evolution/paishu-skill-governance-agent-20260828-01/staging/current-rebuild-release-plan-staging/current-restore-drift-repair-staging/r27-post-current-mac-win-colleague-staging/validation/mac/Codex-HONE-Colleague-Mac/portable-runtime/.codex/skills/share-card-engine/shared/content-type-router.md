# shared · 10 种内容类型 → 结构路由表

> 共享约束层 · 供 E02 结构锻造引擎调用。
> 本文件是**路由裁判**,决定一个 `Content_Type` 走向哪个 Pattern。

---

## 1. 路由表(强约束)

| Content_Type | 主推结构 | 第一备选 | 第二备选 |
|---|---|---|---|
| **知识 Knowledge** | Pattern_02 结论前置 | Pattern_04 清单方法 | Pattern_01 反常识 |
| **观点 Opinion** | Pattern_01 反常识 | Pattern_03 冲突对比 | Pattern_02 结论前置 |
| **情绪 Emotion** | Pattern_05 情绪共鸣 | Pattern_09 身份表达 | Pattern_10 金句压缩 |
| **方法 Method** | Pattern_04 清单方法 | Pattern_02 结论前置 | Pattern_07 痛点转化 |
| **故事 Story** | Pattern_03 冲突对比 | Pattern_05 情绪共鸣 | Pattern_02 结论前置 |
| **金句 Quote** | Pattern_10 金句压缩 | Pattern_02 结论前置 | Pattern_01 反常识 |
| **商业分析 Business** | Pattern_06 商业洞察 | Pattern_08 趋势判断 | Pattern_03 冲突对比 |
| **产品表达 Product** | Pattern_07 痛点转化 | Pattern_02 结论前置 | Pattern_04 清单方法 |
| **个人记录 Personal** | Pattern_09 身份表达 | Pattern_05 情绪共鸣 | Pattern_02 结论前置 |
| **科技趋势 Tech_Trend** ⚡ | Pattern_08 趋势判断 | Pattern_01 反常识 | Pattern_06 商业洞察 |

---

## 2. 路由调用规则

```text
Step 1 · E01 解码出 Content_Type
Step 2 · 查主推结构 + 第一备选 + 第二备选(三元组)
Step 3 · E02 基于 Conflict_Level 对主推做修正:
         - Conflict = Low → 主推强制替换为 Pattern_01 反常识 或 Pattern_03 冲突对比
           (backup_1/backup_2 仍保留路由表原始备选)
         - Conflict = Medium/High → 主推照用路由表的原值
Step 4 · E02 将三元组打包为 pattern_pool 交付给下游:
         {
           primary: <主推,可能被 Conflict_Level 修正>,
           backup_1: <路由表第一备选>,
           backup_2: <路由表第二备选>
         }
Step 5 · E05 候选工厂消费 pattern_pool:
         - 对每个 Pattern 各生成 1 个候选(共 3 个)
         - 平台特化候选在主推基础上加 1-2 个
         - 最终 3-5 个候选进入 SCQS 竞争
```

---

## 3. 特殊场景规则

### 规则 A · 跨类型内容处理

当一段内容横跨多个类型(如既是观点又是商业分析),**按社交传播潜力最强的那个类型**走路由。
排序参考:

```text
商业分析 ≈ 观点 > 故事 ≈ 方法 > 金句 ≈ 趋势 > 情绪 ≈ 个人记录 > 知识 > 产品表达
```

### 规则 B · 类型 + 平台交叉约束

| Content_Type | 禁用平台 | 禁用原因 |
|---|---|---|
| 产品表达 | LinkedIn | LinkedIn 算法不奖励硬广 |
| 个人记录 | X / LinkedIn | 受众不对口 |
| 金句 | 公众号封面 | 缺乏判断支撑,无法承担封面责任 |
| 情绪 | LinkedIn | 情绪化降低专业感 |

遇此情况,E03 需强制切换目标平台(或让用户重选)。

### 规则 C · Content_Type = 未指定 或 过于模糊

当 E01 无法明确判定内容类型时:
- 默认走 `观点 Opinion` 路径
- 理由:观点类的 Pattern_01/03 具备最宽泛的适配性

---

## 4. 路由失败场景

| 失败场景 | 处理策略 |
|---|---|
| 内容同时属于 3+ 类型,无法裁决 | 退回 E01 重审,要求用户补充意图 |
| 内容不属于任何 9 类(如纯报价单/广告词) | 拒绝卡片化,返回错误提示 |
| 内容本身就是标题(已经是卡片结果) | 识别为已完成态,建议用户直接使用 |

---

**本模块版本**:v1.0 | **作者**:<UserName>
