# Schema · 原型卡(Prototype Card)

> Step 1 产出契约。E02 产出,作为 E03 的强制输入。

---

## 字段

```yaml
prototype_card:
  object_name: "对象名称"
  essence: "本质定义 —— 核心价值交换/运作逻辑, ≤ 30 字, 无专有名词也成立"
  key_variables:            # 3-7 个, 少于3=AP-07, 多于7=混入表象
    - name: "变量名(加粗)"
      note: "简短说明, 必须可观测/可判定, 不是空泛词"
  structure:                # 变量间关系, 每个变量至少进入1条
    - "变量A → 变量B"        # 驱动
    - "变量A ⊣ 变量C"        # 制约
```

## 渲染模板(对外)

```
▌Step 1 · 原型提炼

本质定义:<≤30字>

关键变量:
- **变量1** —— 说明
- **变量2** —— 说明
- **变量3** —— 说明

结构关系:
变量1 → 变量2(驱动)
变量1 ⊣ 变量3(制约)
```

## 校验项

```
☐ 本质定义 ≤ 30 字, 且抹掉专有名词仍成立(防 AP-06)
☐ 关键变量 3-7 个(防 AP-07)
☐ 每个变量可观测/可判定, 无"很重要/关键"类空泛词(防 AP-05)
☐ 每个变量至少进入 1 条 →/⊣ 关系(防 AP-08)
☐ 换同类对象, 全部变量仍成立(防 AP-03)
```

---

**Version**: v1.0 · Genesis Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:协议层 · schemas/prototype-card　|　回主控校准 → SKILL.md
> 契约回执:原型卡协议已对照 → 下一步写方法论框架

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 回原型引擎 | → [`../engines/e02-prototype.md`](../engines/e02-prototype.md) |
| 下一步写方法论 | → [`methodology-framework.schema.md`](./methodology-framework.schema.md) |
| 回协议索引 | → [`INDEX.md`](./INDEX.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → [`../SKILL.md`](../SKILL.md)(回主控重新校准) |
