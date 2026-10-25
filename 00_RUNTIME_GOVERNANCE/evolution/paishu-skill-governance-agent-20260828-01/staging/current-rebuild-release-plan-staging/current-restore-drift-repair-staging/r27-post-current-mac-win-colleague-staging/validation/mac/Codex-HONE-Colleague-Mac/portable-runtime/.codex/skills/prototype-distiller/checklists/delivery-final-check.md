# Checklist · 交付前终检

> E05 裁决通过后、交付前的最后一道闸。任一 P0 未过 → 不交付。

---

## §1 · 链路完整性(P0)

```
☐ 链路诚实(防 AP-01):FULL → Step1→2→3 每步产出确为下一步输入;CONVERT → 只走四条声明边、跳层处已挂"未经方法论提炼"标注、反向边每条回指真实条目
☐ 无凭空新增变量:方法论/条目里的变量均可追溯到原型卡
☐ 对象类型已确认(模糊时已先确认再继续)
```

## §2 · 迁移性 + 防幻觉(P0)

```
☐ 三层迁移性自检全过(原型/方法论/知识库),换同类对象仍成立(防 AP-03)
☐ D4 迁移性 ≥ 3(否则一票否决)
☐ 信息不足处标"待补充/信息不足",无虚构案例或变量(防 AP-02/04)
```

## §3 · 结构质量(P1)

```
☐ 本质定义 ≤ 30 字 / 关键变量 3-7 / 关系用 →/⊣ 表达
☐ 操作步骤三件齐(动词+对象+标准)
☐ 失败模式带早期信号
☐ Module C 含"不适用场景";Module D 含反向案例(或待补充)
```

## §4 · 语域 + 格式(P0/P1)

```
☐ 去AI味:无"非常重要/关键在于/综上所述"等空泛套话(防 AP-05/12)
☐ 去痕:无内部迭代标记残留(TODO/草稿痕/调试语)
☐ 输出区块标题规范:▌Step N · [步骤名]
☐ TQS 六维评分已给(Standard/Pro 档)
```

## §5 · 资产格式(P0,仅打包成 .skill 时)

```
☐ 包格式 = ZIP 且扩展名 = .skill(前4字节 PK\x03\x04)(防 AP-34)
☐ 每个非归档 .md 带 v2 footer,无死链/孤儿/循环(防 AP-59~61)
☐ 版权署名:<UserName> + 许可证
```

---

**Version**: v1.0 · Genesis Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:终检层 · checklists/delivery-final-check　|　回主控校准 → SKILL.md
> 契约回执:终检已过 → 交付 / 回主控收尾

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 终检发现 P0 → 查反模式打回点 | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| 要打包成 .skill | → [`../scripts/package_skill.py`](../scripts/package_skill.py) |
| 回质量门复裁 | → [`../engines/e05-quality-gate.md`](../engines/e05-quality-gate.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → [`../SKILL.md`](../SKILL.md)(回主控重新校准) |
