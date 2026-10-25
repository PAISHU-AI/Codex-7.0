# Schema · 知识库条目(Knowledge Base Entry)

> Step 3 产出契约。E04 产出,经 E05 质量门裁决后交付。输入 = Step 1 原型卡 + Step 2 方法论框架。

---

## 四模块字段

```yaml
kb_entry:
  module_a_template: |        # 可填空标准化模板
    - 对象名称:[填写]
    - 本质定义:[填写]
    - 关键变量:[变量1]_[变量2]_[变量3]...
    - 执行步骤:[Step1]→[Step2]→[Step3]...
    - 核心决策点:[条件]→[动作]
  module_b_checklist:         # 执行前/中/后, 每阶段 3-5 条
    before: ["☐ ...", "☐ ..."]
    during: ["☐ ...", "☐ ..."]
    after:  ["☐ ...", "☐ ..."]
  module_c_boundary:
    strong: ["强适用场景 + 匹配原因"]        # 2-3
    weak:   ["弱适用场景 + 需调整的变量"]      # 1-2
    not_applicable: ["不适用场景 + 根本冲突"]  # 1-2, 必填
  module_d_cases:             # 无真实案例则"待补充", 禁虚构
    positive: ["案例名 → 匹配的原型变量 → 验证的方法论步骤"]
    negative: ["案例名 → 失效的变量 → 触发的失败模式"]
```

## 渲染模板(对外)

```
▌Step 3 · 知识库条目

【Module A · 标准化模板】
- 对象名称:[填写]  - 本质定义:[填写]
- 关键变量:[ ]_[ ]_[ ]   - 执行步骤:[ ]→[ ]→[ ]   - 核心决策点:[ ]→[ ]

【Module B · 检查清单】
执行前:☐ … ☐ …   执行中:☐ … ☐ …   执行后:☐ … ☐ …

【Module C · 适用边界】
强适用:…(因…)  弱适用:…(需调整…)  不适用:…(冲突在…)

【Module D · 案例索引】
正向:案例 → 匹配变量 → 验证步骤
反向:案例 → 失效变量 → 触发失败模式
(无真实案例 → 待补充)
```

## 校验项

```
☐ 四模块齐全(模板/清单/边界/案例)
☐ Module C 含"不适用场景"(防 AP-10 滥用)
☐ Module D 无虚构, 缺则"待补充"(防 AP-04)
☐ Module D 含反向案例(防 AP-11)
☐ 模板字段映射前两步产出, 未引入新变量
```

## CONVERT 变体:原型 → 知识库(直推边 ③)

当本条目由 **E04 §4.6 原型直推子协议**从原型卡直接封装(跳过方法论层)而来时:

```
☐ 头部强制挂标注:"⚠️ 本条目由原型直推生成,未经方法论层提炼……"(缺标 = AP-01 伪造,冻结)
☐ Module A 模板 = 原型 key_variables 列成待填字段(✅ 能直推)
☐ Module C 边界 = 原型制约关系反推(✅ 能直推)
☐ Module B 清单 = 弱版(变量到位核对,无方法论步骤);方法论步骤类内容一律留空标"待补充",禁止用原型变量充数(防 AP-01 + AP-05)
☐ Module D 案例 = 原型卡自带则填,无则"待补充"
```

E05 按"它该是什么"评分(D5 不因缺方法论步骤扣分),前提是诚实挂了标注。详见 [`../engines/e05-quality-gate.md`](../engines/e05-quality-gate.md) §2.4 CONVERT 评分调校。

---

**Version**: v1.0 · Genesis Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:协议层 · schemas/knowledge-base-entry　|　回主控校准 → SKILL.md
> 契约回执:条目协议已对照 → 下一步过质量门或拿空白模板

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 回知识库引擎 | → [`../engines/e04-knowledge-base.md`](../engines/e04-knowledge-base.md) |
| 拿空白模板填 | → [`../templates/knowledge-base-entry.template.md`](../templates/knowledge-base-entry.template.md) |
| 过质量门裁决 | → [`../engines/e05-quality-gate.md`](../engines/e05-quality-gate.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → [`../SKILL.md`](../SKILL.md)(回主控重新校准) |
