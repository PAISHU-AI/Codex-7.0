# 打包协议 · .skill Packaging

> **角色**：本 Skill 的打包规范。所有交付以 ZIP 格式 + `.skill` 扩展名落盘。
> **读序**：⚪ 可选 · 打包时加载。

---

## §0 · 格式铁律

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   📦 打包格式 = ZIP
   📛 扩展名   = .skill
   两者必须同时成立
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

`.skill` 本质是改名的 ZIP，Anthropic 平台可直接导入。验证：首 4 字节 = `PK\x03\x04`，文件名以 `.skill` 结尾。

---

## §1 · 打包结构

```text
ad-copywriter.skill (ZIP)
├── SKILL.md
├── README.md / CHANGELOG.md / LICENSE
├── engines/        (E01~E05)
├── references/     (4 弹药库)
├── shared/         (anti-patterns + 本协议)
├── templates/
├── workflows/
├── examples/
└── scripts/        (audit_next_read.py)
```

排除：`__pycache__` / `.DS_Store` / `.git` / `*.pyc`。

---

## §2 · 打包前 Final Check

```
☐ 链式自检通过（python scripts/audit_next_read.py，0 P0）
☐ name ≤64 / description ≤1024 / SKILL.md body ≤500 行
☐ 所有相对路径有效，无死链/孤儿/环路
☐ 署名 + license 齐全
☐ 文件名 = ad-copywriter.skill
```

---

**版本**：v1.0 · Ogilvy-Triad Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：共享层 · shared/packaging-protocol　|　回主控校准 → SKILL.md
> 契约回执：已知打包规范 → 跑链式自检后落盘

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 看反模式 | → `shared/anti-patterns.md` |
| 回主控 | → `SKILL.md` |
