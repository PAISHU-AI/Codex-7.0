# S05 PPT 切片组件库

> 三轨形态各自的版式套件 + 完整 component_type 枚举与渲染规范。
> **核心信念**：组件不是装饰，是知识在 PPT 平面上的语法。每个组件对应一种"知识动作"。
> **作者**：<UserName> | **版本**：Pro v2.0

---

## 总览

E08 切片大纲中每页必填 `component_type` 字段。该字段必须在本文件枚举内，否则 E09 拒绝渲染。

**组件总数 25 个**，分四大族：
- 🟦 **结构族**（5个）：cover / agenda / section_cover / summary / thanks
- 🟨 **内容族**（8个）：concept / framework / list_takeaway / data_dense / image_anchor / comparison / process_flow / matrix_2x2
- 🟥 **故事族**（5个）：hook_story / case_setup / case_climax / case_insight / quote_hero
- 🟩 **温度族**（4个）：reflection / instructor_note / cta / data_hero
- 🟪 **培训专属族**（3个）：learning_objective / discussion_prompt / homework

---

## 组件详细规范

### 🟦 结构族（适用全形态）

#### 1. `cover`（封面页）
| 字段 | 规范 |
|------|------|
| 版式 | 主题居中 + 副标题下方 + 讲者底部 + 大留白 |
| 标题字号 | 讲解 60pt / 培训 54pt / 路演 84pt |
| 留白比例 | ≥50% |
| 必含 | title / subtitle / speaker |
| 可选 | date / occasion / decorative_motif |

#### 2. `agenda`（议程目录）
| 字段 | 规范 |
|------|------|
| 版式 | 左侧大数字（01-05）+ 右侧章节标题 + 整体网格对齐 |
| 章节数 | 3-5 个最佳，超过 5 个分两栏 |
| 必含 | sections[] (each: number, title, optional duration) |
| 适用 | 讲解型必有 / 培训型必有 / 路演型可省略 |

#### 3. `section_cover`（章节封面）
| 字段 | 规范 |
|------|------|
| 版式 | 章节编号大字 + 章节标题 + 一句话核心论点 |
| 必含 | section_number / section_title / core_thesis |
| 装饰 | 可加分隔线/几何元素，主题色调强调 |

#### 4. `summary`（章节小结/全篇小结）
| 字段 | 规范 |
|------|------|
| 版式 | 3 个 takeaway，序号大字（01/02/03），每条 ≤20 字 |
| 必含 | takeaways[] (3-5条) |
| 字号 | 序号 ≥48pt，takeaway ≥28pt |

#### 5. `thanks`（致谢页）
| 字段 | 规范 |
|------|------|
| 版式 | 简洁署名 + 联系方式 + 留白 |
| 必含 | speaker_name / signature |
| 可选 | contact / qr_code / next_step |

---

### 🟨 内容族（讲解/培训为主，路演慎用）

#### 6. `concept`（核心概念页）
| 字段 | 规范 |
|------|------|
| 版式 | 标题左上 + 核心论点居中（一句话）+ 右侧比喻或图示 |
| 正文字数 | 讲解≤30字 / 培训≤50字 / 路演≤20字 |
| 必含 | title / core_statement |
| 强烈推荐 | metaphor / icon |

#### 7. `framework`（框架/模型页）
| 字段 | 规范 |
|------|------|
| 版式 | 中央放置框架图（金字塔/同心圆/流程图等）+ 周边短注释 |
| 必含 | framework_name / framework_type / nodes[] |
| 适用 | 讲解型/培训型常用，路演型仅在核心论据时用 |

#### 8. `list_takeaway`（要点列表）
| 字段 | 规范 |
|------|------|
| 版式 | 3-5 条要点，每条配 icon + 短句 |
| 字数 | 每条 ≤15 字 |
| 必含 | items[] (each: title, optional sub) |

#### 9. `data_dense`（数据密集页）
| 字段 | 规范 |
|------|------|
| 版式 | 1-2 张图表 + 解读小字 |
| 必含 | chart_type / chart_data / interpretation |
| 警告 | 路演型禁用，路演型用 `data_hero` 代替 |

#### 10. `image_anchor`（视觉锚点页）
| 字段 | 规范 |
|------|------|
| 版式 | 全屏主图 + 一句话标题（叠加或下方） |
| 必含 | image_description / overlay_text |
| 适用 | 路演型常用（每 3-5 页一个视觉锚点） |

#### 11. `comparison`（对比页）
| 字段 | 规范 |
|------|------|
| 版式 | 左右两栏对照（A vs B），中间分隔线 |
| 必含 | left_column / right_column / comparison_dimension |

#### 12. `process_flow`（流程页）
| 字段 | 规范 |
|------|------|
| 版式 | 横向 3-7 步流程，箭头连接 |
| 必含 | steps[] (each: number, title, optional desc) |

#### 13. `matrix_2x2`（2x2 矩阵）
| 字段 | 规范 |
|------|------|
| 版式 | 经典四象限 + 双轴标签 + 各象限案例 |
| 必含 | x_axis_label / y_axis_label / quadrants[4] |

---

### 🟥 故事族（核心温度载体，全形态都强制配比）

#### 14. `hook_story`（开场钩子）
| 字段 | 规范 |
|------|------|
| 版式 | 大字标题 + 一段 ≤30 字钩子 + 视觉锚点 |
| 钩子类型 | 反常识 / 悬念 / 数据冲击 / 个人故事 |
| 必含 | hook_text / hook_type |
| 位置 | 通常 P2（紧接封面后） |

#### 15. `case_setup`（案例铺垫页）
| 字段 | 规范 |
|------|------|
| 版式 | 人物名+背景+遇到的困境 |
| 字数 | ≤50 字 |
| 必含 | character / context / dilemma |

#### 16. `case_climax`（案例冲突页）
| 字段 | 规范 |
|------|------|
| 版式 | 关键决策瞬间 + 视觉张力 |
| 字数 | ≤50 字 |
| 必含 | turning_point / decision / emotion |

#### 17. `case_insight`（案例启发页）
| 字段 | 规范 |
|------|------|
| 版式 | 启发金句 + 1-2 行解读 |
| 字数 | 启发金句独立大字 + 解读 ≤30 字 |
| 必含 | insight_quote / interpretation |
| 衔接 | case_setup → case_climax → case_insight 三页连续，构成一个案例的完整故事弧 |

#### 18. `quote_hero`（金句大字报）
| 字段 | 规范 |
|------|------|
| 版式 | **仅一句话** + 出处底部 |
| 字号 | 讲解/培训≥72pt / 路演≥96pt |
| 留白 | ≥60% |
| 必含 | quote / source |
| 频率 | 讲解每章≥1 / 培训每章≥1 / 路演≥3 |

---

### 🟩 温度族（情感落点）

#### 19. `reflection`（读后感/编者按）
| 字段 | 规范 |
|------|------|
| 版式 | 标题"读后感" + 多段对话感文字 |
| 字数 | 全篇结尾页可放 100-200 字（培训型可分多页） |
| 必含 | reflection_title / paragraphs[] (≥3段) |
| 频率 | 讲解全篇 1 个 / 培训每章 1 个 + 全篇 1 个 / 路演用金句承担温度 |

#### 20. `instructor_note`（讲师寄语，仅培训型）
| 字段 | 规范 |
|------|------|
| 版式 | "讲师说"标识 + 短段落 |
| 字数 | 50-100 字 |
| 必含 | note_text |
| 频率 | 培训型每章 1 个 |

#### 21. `cta`（行动召唤）
| 字段 | 规范 |
|------|------|
| 版式 | 行动召唤一句话 + 视觉箭头/呼吸动效 |
| 字数 | ≤20 字 |
| 必含 | cta_text |
| 适用 | 路演型必有，讲解/培训可选 |

#### 22. `data_hero`（数据冲击页，路演型核心）
| 字段 | 规范 |
|------|------|
| 版式 | **仅一个数字** + 单位 + 解释小字 |
| 字号 | 数字≥120pt |
| 必含 | hero_number / unit / context_line |
| 适用 | 路演型核心论据页 |

---

### 🟪 培训专属族

#### 23. `learning_objective`（学习目标，仅培训型）
| 字段 | 规范 |
|------|------|
| 版式 | "学完本章你将能..." + 3-5 条具体可衡量目标 |
| 必含 | objectives[] (each: action_verb + outcome) |
| 位置 | 章节开头（紧接 section_cover） |

#### 24. `discussion_prompt`（讨论问题，仅培训型）
| 字段 | 规范 |
|------|------|
| 版式 | 问题大字 + 讨论方式说明（独立思考/小组讨论/角色扮演） |
| 必含 | question / discussion_format / time_limit |

#### 25. `homework`（课后作业，仅培训型）
| 字段 | 规范 |
|------|------|
| 版式 | 作业说明 + 提交方式 + 截止时间 |
| 必含 | task / submission_method / deadline |

---

## 三轨形态组件配比矩阵

| 组件类型 | 讲解型 | 培训型 | 路演型 |
|---------|-------|-------|-------|
| cover | ✅ 必有 | ✅ 必有 | ✅ 必有 |
| agenda | ✅ 必有 | ✅ 必有 | ⚪ 可省 |
| section_cover | ✅ 必有 | ✅ 必有 | ⚪ 可省 |
| concept | ✅ 高频 | ✅ 高频 | ⚪ 慎用 |
| framework | 🟡 中频 | ✅ 高频 | 🟡 仅核心论据 |
| data_dense | 🟡 中频 | 🟡 中频 | ❌ 禁用（用data_hero） |
| data_hero | 🟡 中频 | ⚪ 低频 | ✅ 必有 |
| image_anchor | 🟡 中频 | ⚪ 低频 | ✅ 高频 |
| hook_story | ✅ 必有(P2) | ✅ 必有(P2) | ✅ 必有(P2) |
| case_setup/climax/insight | ✅ 必有(每章≥1案例) | ✅ 必有(每章≥1案例) | ✅ 必有(全篇≥2案例) |
| quote_hero | ✅ 每章≥1 | ✅ 每章≥1 | ✅ 全篇≥3 |
| reflection | ✅ 全篇1个 | ✅ 每章+全篇 | ❌ 禁用（金句承担） |
| instructor_note | ⚪ 可选 | ✅ 每章1个 | ❌ 禁用 |
| cta | 🟡 可选 | ✅ 必有 | ✅ 必有 |
| learning_objective | ❌ 禁用 | ✅ 每章必有 | ❌ 禁用 |
| discussion_prompt | 🟡 可选 | ✅ 高频 | ❌ 禁用 |
| homework | ❌ 禁用 | ✅ 必有(篇尾) | ❌ 禁用 |
| summary | ✅ 每章+全篇 | ✅ 每章+全篇 | ⚪ 仅全篇 |
| thanks | ✅ 必有 | ✅ 必有 | ✅ 必有 |

---

## 渲染规范（给 E09 的施工指令）

E09 在调用 pptx 公共技能或转交 ppt-master 时，按以下顺序应用：

```
1. 确定 component_type
2. 应用主题色彩（来自 s06 主题绑定）
3. 应用字号规范（按形态查上表）
4. 应用版式（按本文件规范）
5. 注入 speaker_notes 到备注栏
6. 检查阻断条件（路演型字数/违禁词）
```

---

## 反模式清单（违反则触发拆页或重做）

| 反模式 | 检测 | 后果 |
|-------|------|------|
| 一页多概念 | concept 页正文 >1 个核心论点 | 拆页 |
| 金句不独立 | quote_hero 与其他内容混排 | 拆页升格独立切片 |
| 案例无故事弧 | case 页只 1 页未铺垫→冲突→启发 | 扩展为 2-3 页 |
| 路演 data_dense | 路演型出现 data_dense | 替换为 data_hero |
| 培训无 learning_objective | 培训型章节无目标页 | 强制补 |
| 反 component_type | 不在 25 类枚举内 | E09 拒绝渲染 |

---

**版本**：Pro v2.0 | **作者**：<UserName>
