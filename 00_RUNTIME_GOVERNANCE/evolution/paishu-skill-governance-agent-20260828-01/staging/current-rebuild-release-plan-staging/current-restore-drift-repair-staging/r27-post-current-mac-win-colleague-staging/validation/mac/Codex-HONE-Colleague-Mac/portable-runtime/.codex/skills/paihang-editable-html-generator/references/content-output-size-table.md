# <UserName> 内容文件输出尺寸表与智能调用合同

Read When: 生成、导出或验收 PDF、DOCX、打印型 HTML、普通 HTML、Web Deck、PPTX、PNG 或 UI 页面时读取。

Owner: `paihang-editable-html-generator` 尺寸实现层；上游内容与视觉权威仍为 `paihang-content-file-design/references/final-output-rule.md`。

Machine Source: [size-profile-registry.json](size-profile-registry.json)。人工表格与机器注册表冲突时停止生成并修复候选，不静默选择。

## 1. 调用原则

优先级固定为：

```text
用户明确宽高与单位
→ 用户明确 profile
→ 用户明确方向
→ 已核验的平台规格或客户模板
→ 载体与内容意图
→ 内容结构启发式
→ 系统默认
```

自动选择必须返回 `profile_id`、`selection_basis`、`warnings` 和 `requires_user_confirmation`。普通 HTML/UI 默认响应式，不因为用户说“横版”就强制锁成一张位图画布；只有打印型 HTML、Deck、海报/卡片等固定画布载体才固定宽高。

## 2. PDF、DOCX 与打印型 HTML

| Profile | 方向 | 成品尺寸 | DOCX `w:pgSz` | 默认用途 |
|---|---|---:|---:|---|
| `print_a4_portrait` | 竖版 | 210×297mm | 11906×16838 twip | 正文、报告、方案、合同、手册，默认 |
| `print_a4_landscape` | 横版 | 297×210mm | 16838×11906 twip | 宽表、仪表板、甘特图、横向流程 |
| `print_letter_portrait` | 竖版 | 8.5×11in | 12240×15840 twip | 美加纸张，必须由对象/用户约束触发 |
| `print_letter_landscape` | 横版 | 11×8.5in | 15840×12240 twip | 美加横版，必须由对象/用户约束触发 |
| `print_a3_portrait` | 竖版 | 297×420mm | 16838×23811 twip | 大型图纸、折页、大图 |
| `print_a3_landscape` | 横版 | 420×297mm | 23811×16838 twip | 大型宽表和宽图 |
| `print_a5_portrait` | 竖版 | 148×210mm | 8391×11906 twip | 小册子、紧凑手册 |
| `print_a5_landscape` | 横版 | 210×148mm | 11906×8391 twip | 横版小册子 |

默认 A4 安全区为上/左/右 20mm、下 22mm；印刷出血是独立印前合同，不能从电子 PDF 自动推断。A4 与 Letter 不得在同一文件内静默混排。混合方向 PDF 需要逐页页型，混合方向 DOCX 需要分节；当前浏览器按钮只生成单一全局方向。

智能判断：

- `prose/report/article/contract/manual` → A4 竖版。
- `wide_table/dashboard/gantt/wide_process/comparison` → A4 横版。
- 表格最大列数 ≥6、最小内容宽度 >900 CSS px 或图表比例 ≥1.65，可在 `orientation=auto` 时触发横版。
- 用户显式方向或 profile 永远优先于启发式。

## 3. PPTX 与 Web Deck

| Profile | 方向 | PPTX 尺寸 | HTML/Web Deck 逻辑画布 | 用途 |
|---|---|---:|---:|---|
| `deck_16_9_landscape` | 横版 | 13.333×7.5in | 1920×1080 CSS px | 默认演示、培训、提案 |
| `deck_9_16_portrait` | 竖版 | 7.5×13.333in | 1080×1920 CSS px | 手机演示、故事页、竖屏大屏 |
| `deck_4_3_landscape` | 横版 | 10×7.5in | 1440×1080 CSS px | 老投影、明确客户模板 |
| `deck_3_4_portrait` | 竖版 | 7.5×10in | 1080×1440 CSS px | 明确要求的竖版 4:3 |

默认安全区为四边 6%。一个 PPTX 文件只能使用一种页面尺寸；混合比例必须拆成不同文件。横竖变化属于重新排版，不是无损缩放。PPTX 与 Web Deck 使用相同 profile，但仍分别生成原生 PPTX 对象和原生 HTML 交互。

## 4. PNG 内容版本

| Profile | 像素 | 比例 | 默认用途 |
|---|---:|---:|---|
| `png_square` | 1080×1080 | 1:1 | 方形内容卡 |
| `png_feed_portrait` | 1080×1350 | 4:5 | 竖版信息流 |
| `png_editorial_portrait` | 1080×1440 | 3:4 | 知识卡、编辑内容页 |
| `png_story_portrait` | 1080×1920 | 9:16 | 故事页、竖屏海报 |
| `png_landscape_hd` | 1920×1080 | 16:9 | 横版封面、演示预览 |
| `png_landscape_compact` | 1200×675 | 16:9 | 轻量横图、预览 |
| `png_banner_wide` | 1920×600 | 16:5 | 网页 Banner/Hero |
| `png_wechat_cover` | 900×383 | 约 2.35:1 | 公众号封面；发布前重新核验平台 |
| `png_wechat_secondary` | 200×200 | 1:1 | 公众号次条；发布前重新核验平台 |
| `png_a4_300dpi_portrait` | 2480×3508 | A4 | A4 竖版 300dpi 预览 |
| `png_a4_300dpi_landscape` | 3508×2480 | A4 | A4 横版 300dpi 预览 |
| `png_longform` | 1080×动态高度 | 动态 | 文章长图、报告长图 |

智能判断：卡片→1:1，信息流→4:5，知识卡→3:4，故事/竖屏→9:16，演示封面→16:9，Banner→16:5，打印海报→A4 300dpi，文章/报告→1080px 宽长图。

长图软上限 12000px，高度硬上限 16000px，同时受 Canvas 2400 万像素总预算约束。超限必须分页或明确失败；不得输出空图、伪图或把文字压缩到不可读。

## 5. UI 与普通 HTML

| Profile | CSS viewport | 用途 |
|---|---:|---|
| `ui_stress_narrow` | 320×568 | 极窄压力测试 |
| `ui_mobile_primary` | 375×812 | 必测移动端 |
| `ui_mobile_wide` | 430×932 | 大屏手机 |
| `ui_tablet_portrait` | 768×1024 | 平板竖屏 |
| `ui_tablet_landscape` | 1024×768 | 平板横屏 |
| `ui_laptop` | 1280×800 | 小笔电 |
| `ui_desktop_primary` | 1440×900 | 必测桌面端 |
| `ui_desktop_fhd` | 1920×1080 | 大屏扩展 |

普通 HTML：

- `html_responsive`：流式宽度；长文 680–760px，通用内容页 960–1200px，产品/营销外壳 1200–1280px。
- `html_document_portrait`：794×1123 CSS px，用于 A4 竖版打印预览。
- `html_document_landscape`：1123×794 CSS px，用于 A4 横版打印预览。
- CSS px 与位图 px 分开；例如 375 CSS px @2x 才对应 750 位图像素。
- 最低必测 375、768、1440；正式背景连续性还应检查 430 和 1920。

## 6. 机器请求与返回

请求示例：

```json
{
  "schema": "paihang-size-route-request-v1",
  "carrier": null,
  "intent": "wide_table",
  "orientation": "auto",
  "size_profile": "auto",
  "carrier_profiles": {},
  "target_platform": null,
  "content_metrics": {
    "table_max_columns": 8,
    "minimum_content_width_css_px": 1080
  },
  "overrides": {
    "width": null,
    "height": null,
    "unit": null,
    "dpi": null,
    "margins": null,
    "fit_mode": "paginate"
  }
}
```

返回示例：

```json
{
  "schema": "paihang-size-route-result-v1",
  "profile_id": "print_a4_landscape",
  "carrier": "pdf",
  "orientation": "landscape",
  "selection_basis": "intent:wide_table",
  "physical_box": { "width": 297, "height": 210, "unit": "mm" },
  "safe_area": { "top": 20, "right": 20, "bottom": 22, "left": 20, "unit": "mm" },
  "fit_mode": "paginate",
  "warnings": [],
  "requires_user_confirmation": false
}
```

保存新版 HTML 时必须保留 `[data-paihang-size-request]`、`[data-paihang-size-registry]` 和 `[data-paihang-size-plan]`，保证离线重开后重复导出仍使用相同规则。

## 7. 不可承诺边界

- 没有 DPI 时，CSS px 不能无条件换算成印刷毫米。
- `cover` 可能裁切；`contain` 可能留白；`reflow` 会改变换行和分页。
- Word、WPS、LibreOffice 和不同字体环境可能导致 DOCX 重新分页。
- 竖版 PPTX 在旧 Office 或第三方查看器中的一致性必须实测后再声明。
- 平台图片规格可能变化；明确平台发布时要重新核验。
- 浏览器 Canvas PNG 不等于 CMYK 印刷文件，不自动包含出血和裁切标记。
- 任意长 HTML 不能同时保证像素级复刻和全部 PPTX 元素原生可编辑。

<!-- <UserName>_META updated_at=2026-08-30T03:05+08:00 last_verified_at=2026-08-30T03:05+08:00 authority_scope=isolated-candidate source_hash=unknown freshness_status=intake-candidate supersedes=none -->
