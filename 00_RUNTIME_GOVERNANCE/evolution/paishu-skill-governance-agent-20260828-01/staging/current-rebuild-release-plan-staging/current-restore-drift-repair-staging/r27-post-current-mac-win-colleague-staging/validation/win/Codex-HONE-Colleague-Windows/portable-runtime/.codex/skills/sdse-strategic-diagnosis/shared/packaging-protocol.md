# 打包协议 · Packaging Protocol

> **角色**：本 Skill 重新分发时的打包规则。继承 skill-forge 的 ZIP/.skill 铁律。

---

## §0 · 铁律（不可覆盖）

```
📦 包格式 = ZIP    📛 扩展名 = .skill
两者必须同时成立，任一违反 = AP-34 P0 Blocker
```

- 用户要 `.zip` / `.tar.gz` / `.7z` → 拒绝，引用本节
- `.skill` 本质是改了扩展名的 ZIP，Anthropic 平台可直接导入
- 校验：首 4 字节须为 ZIP magic `PK\x03\x04`；文件名须 `.skill` 结尾

## §1 · 排除项

```
evals/  __pycache__/  .DS_Store  .git/  node_modules/  *.pyc  *.log  *.tmp
```

## §2 · 打包命令

```bash
cd /path/to/parent
zip -r sdse-strategic-diagnosis.skill sdse-strategic-diagnosis/ \
  -x "*__pycache__*" -x "*.pyc" -x "*.DS_Store" -x "*evals*"
# 验证
python3 -c "assert open('sdse-strategic-diagnosis.skill','rb').read(4)==b'PK\x03\x04'"
```

---

**Version**: v1.2 · 2026-06 ｜ **Author**: <UserName> ｜ **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：共享层 · shared/packaging-protocol　|　回主控校准 → SKILL.md
> 契约回执：打包规则已读 → 打包 / 校验

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 打包后要自检链式导航 | → `scripts/audit_next_read.py` |
| 出货前终检 | → `checklists/final-check.md` |
| 查 AP-34 反模式 | → `shared/anti-patterns.md` |
| 回主控 | → `SKILL.md` |
