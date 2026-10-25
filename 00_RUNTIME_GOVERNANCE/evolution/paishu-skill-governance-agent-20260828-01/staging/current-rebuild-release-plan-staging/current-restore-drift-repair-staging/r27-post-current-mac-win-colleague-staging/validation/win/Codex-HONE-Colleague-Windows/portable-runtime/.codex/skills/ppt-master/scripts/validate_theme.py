#!/usr/bin/env python3
"""
PPT-Master Skill · 主题数据专用验证器
增删主题时跑此脚本,保证 theme-library.json 永远干净

用法:
    python3 scripts/validate_theme.py            # 验证全部
    python3 scripts/validate_theme.py aurora     # 单主题
    python3 scripts/validate_theme.py --strict   # 严格模式(MINOR 也阻断)

退出码:
    0 = 通过
    1 = 有错(严格模式下也包含 MINOR)

Copyright (c) 2026 by <UserName>. All rights reserved.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSON_PATH = ROOT / "shared/theme-library.json"
HEX_RE = re.compile(r'^#[0-9a-fA-F]{6}$')
SEMANTIC_KEYS = ["bg", "surface", "brand", "accent", "fg"]
VALID_MODES = {"light", "dark", "colorful"}
KEY_RE = re.compile(r'^[a-z][a-z0-9\-]+$')


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def luminance(hex_color):
    """WCAG 相对亮度"""
    r, g, b = hex_to_rgb(hex_color)
    def chan(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(c1, c2):
    """WCAG 对比度"""
    l1, l2 = luminance(c1), luminance(c2)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def validate_theme(t):
    """单主题验证,返回 (errors, warnings)"""
    errors, warnings = [], []
    key = t.get("key", "?")

    # 必备字段
    for f in ["key", "name", "gammaThemeId", "mode", "tones", "colors", "semantic", "useCase"]:
        if f not in t:
            errors.append(f"缺字段:{f}")

    # key 格式
    if "key" in t and not KEY_RE.match(t["key"]):
        errors.append(f"key='{t['key']}' 格式非法,需匹配 ^[a-z][a-z0-9\\-]+$")

    # mode 枚举
    if t.get("mode") not in VALID_MODES:
        errors.append(f"mode='{t.get('mode')}' 不在枚举 {VALID_MODES}")

    # colors 数量与格式
    colors = t.get("colors", [])
    if len(colors) != 5:
        errors.append(f"colors 数量={len(colors)} ≠ 5")
    for i, c in enumerate(colors):
        if not HEX_RE.match(c):
            errors.append(f"colors[{i}]='{c}' 非合法 #RRGGBB")

    # semantic 完整性
    semantic = t.get("semantic", {})
    for sk in SEMANTIC_KEYS:
        if sk not in semantic:
            errors.append(f"semantic 缺 token:{sk}")
        elif not HEX_RE.match(semantic[sk]):
            errors.append(f"semantic.{sk}='{semantic[sk]}' 非合法 #RRGGBB")

    # 语义一致性:semantic 必须是 colors 的子集
    if len(colors) == 5 and len(semantic) == 5:
        for sk, sv in semantic.items():
            if sv not in colors:
                warnings.append(f"semantic.{sk}='{sv}' 不在 colors 中(非必错,但破坏数据一致性)")

    # 对比度检查:bg vs fg 至少 4.5:1 (WCAG AA 正文)
    if "bg" in semantic and "fg" in semantic and HEX_RE.match(semantic["bg"]) and HEX_RE.match(semantic["fg"]):
        ratio = contrast_ratio(semantic["bg"], semantic["fg"])
        if ratio < 4.5:
            warnings.append(f"bg/fg 对比度 {ratio:.2f}:1 < WCAG AA 4.5:1,正文阅读吃力")
        elif ratio < 3.0:
            errors.append(f"bg/fg 对比度 {ratio:.2f}:1 严重不足,基本不可读")

    # tones 非空
    if not t.get("tones"):
        warnings.append("tones 为空,无法触发气质路由")

    # useCase 长度
    if "useCase" in t and len(t["useCase"]) < 5:
        warnings.append(f"useCase '{t['useCase']}' 过短,缺乏调用提示力")

    return errors, warnings


def main():
    target_key = None
    strict = False
    for arg in sys.argv[1:]:
        if arg == "--strict":
            strict = True
        elif not arg.startswith("--"):
            target_key = arg

    try:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"❌ 找不到 {JSON_PATH}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ JSON 解析失败:{e}")
        sys.exit(1)

    themes = data.get("themes", [])
    if target_key:
        themes = [t for t in themes if t.get("key") == target_key]
        if not themes:
            print(f"❌ 未找到 key='{target_key}'")
            sys.exit(1)

    print(f"验证 {len(themes)} 主题{'(strict)' if strict else ''}\n")

    total_e, total_w = 0, 0
    for t in themes:
        errors, warnings = validate_theme(t)
        if errors or warnings:
            print(f"  {t.get('key', '?'):20s} | {t.get('mode', '?'):8s} | E:{len(errors)} W:{len(warnings)}")
            for e in errors:
                print(f"    ❌ {e}")
            for w in warnings:
                print(f"    ⚠  {w}")
            total_e += len(errors)
            total_w += len(warnings)

    print("\n" + "═" * 60)
    if total_e == 0 and total_w == 0:
        print(f"🎯 全部通过 ({len(themes)} 主题,0 错 0 警)")
        sys.exit(0)
    print(f"汇总:{total_e} 错 / {total_w} 警")
    if total_e > 0 or (strict and total_w > 0):
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
