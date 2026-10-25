# Kimi K3｜视觉提升任务（完整内容外发已获用户授权）

你是资深中文演示视觉总监。请对下方三份 HTML Web Deck 方案做**视觉风格美化与排版优化**，但绝对不能改动内容。

这是一次纯文本的视觉评审问答：不要读取、写入、创建或修改任何本地文件；不要调用任何工具；不要提出本地落地步骤。请直接在最终回复中输出所需 JSON，供外部调用方保存和实施。

## 任务边界（不可违背）
1. 输入中所有 A、B、C 的标题、主张、正文、表格、数字、来源说明、页序、免责声明，必须逐字保留；不得删减、改写、合并、补写、纠错、重排或新造任何内容。
2. 此任务只输出视觉系统、CSS、版式与每页视觉编排建议，供本地 HTML 生成器实施；不要返回改写后的方案正文。
3. 画布固定 1920×1080（16:9）。最终用于会议演示，文字远读、信息层级和单页焦点优先。
4. A/B/C 共享同一母 IP 的视觉 DNA，但必须分别适配：A=内部股东决策，B=文化中心联合共建，C=战略出资与长期合作。
5. 湛江文化中心必须使用实际照片的潮流化处理，不得替换为其他建筑。不得暗示未确认客流、品牌、收入、政策、官方背书或落地结果。
6. 若你的运行环境实际发现可调用的 `guizang-ppt` skill，请优先使用；若未发现，请在 `execution_note` 如实写 `guizang-ppt:not_callable`，不可虚称已调用。

## 你需要输出的唯一格式
只输出一个无 Markdown 围栏的 JSON 对象，schema 必须为 `kimi-k3-visual-upgrade/v1`，字段如下：
`execution_note`、`shared_visual_system`、`decks`（A/B/C）、`css_patch`、`component_specs`、`slide_layout_plan`、`accessibility_and_motion`、`content_lock_acknowledgement`。

- `css_patch` 必须是可直接嵌入现有 HTML 的完整 CSS 文本，且仅影响视觉，不以伪元素替换正文。
- `slide_layout_plan` 必须覆盖下面的全部 slide id；每页只给 `slide_id`、`layout_family`、`visual_focus`、`density`、`text_placement`、`data_visual`，不得复述或改动页面文字。
- `content_lock_acknowledgement` 必须写明：`content_changed:false`。

## 视觉与内容合同（必须遵守，SHA-256: 81d52b226032325a89df3739e75bbaaf9b0a68d319b03e1441bf8ac153e7c4bb）
<VISUAL_CONTENT_CONTRACT>
{
  "schema_version": "paishu-content-file-design/document-visual-design-contract-v1",
  "owner": "paishu-content-file-design",
  "visual_direction": {
    "frozen": true,
    "theme": "潮耀港城·光启新年｜潮汐光轨×港湾夜色×当代非遗肌理",
    "scenario_engine": "A决策驾驶舱 / B公共文化场馆共建 / C长期共建伙伴产品",
    "visual_skin": "高审美、潮流炫酷、16:9会议演示；A/C深海夜色，B青蓝公共文化界面",
    "colors_background": "深海墨蓝、湛江海湾青、流光电紫、暖金点亮；B保留公共文化深蓝层次",
    "main_visual_strategy": "以用户提供的湛江文化中心真实照片潮流化处理为母视觉，正文使用原生图形、信息结构和经核验现有资产；不得替换为其他建筑。",
    "chart_skin": "细线网格、半透明数据卡、潮汐连接线、暖金编号；保持远读与可编辑性。",
    "design_source": {
      "path": "A/B/C HTML Web Deck（本包根目录）",
      "role": "HTML 先行视觉设计源与可编辑交付格式；PPTX/DOCX 原生重建，不把截图作为 PPTX 页面。",
      "validation": "内容源 SHA-256 915234e2abd7e9a3b7bb15832923152fa2efd47660a7ddd44d58e411568c6b0f；HTML、Word、PPTX 均从同一 master-content.json 映射。"
    },
    "carriers": [
      "html",
      "web_deck",
      "docx",
      "pptx"
    ]
  },
  "cross_format_conversion": {
    "single_authoritative_output_rule": true,
    "legacy_rules_absorbed": true,
    "legacy_rules_non_authoritative": true,
    "legacy_rule_files_removed": true,
    "design_source_required": true,
    "output_formats_by_user_need": true,
    "no_parallel_format_standards": true,
    "shared_content_source": true,
    "shared_visual_contract": true,
    "native_carrier_generation": true,
    "html_not_universal_layout_master": true,
    "pdf_from_validated_html_print_source": true,
    "docx_native_word_structure": true,
    "pptx_independent_editable_deck": true,
    "pptx_requires_web_deck": true,
    "theme_skin_not_fixed_to_single_style": true,
    "design_source_artifact": {
      "path": "A/B/C HTML Web Deck",
      "role": "可编辑视觉源与交付载体",
      "also_delivery_format": true,
      "basic_render_check": true
    },
    "conversion_principle": "HTML 负责视觉源、浏览器交互与可编辑导出；DOCX 以原生 Word 结构重建整体策划方案；PPTX 以原生可编辑形状、表格、文本和图片独立重建，三者共享内容源和视觉合同。",
    "carrier_roles": {
      "html": "本地可编辑 HTML 与单页视觉设计源",
      "web_deck": "16:9 横向翻页会议演示",
      "docx": "整体策划方案的原生 Word 正式文稿",
      "pptx": "A/B/C 三份原生可编辑会议演示文件"
    }
  },
  "typography_layout_specification": {
    "typographic_hierarchy": "封面 102px / 正文标题 64px / 主张 26px / 正文 21–24px / 数据与注释 12–17px；Word 与 PPTX 按可读比例原生复现。",
    "font_policy": "优先 Alibaba PuHuiTi 3.0、PingFang SC、Noto Sans CJK SC；B 的文化正文可使用 Noto Serif CJK SC/Songti SC；不使用伪文字图片。",
    "line_height_policy": "标题 0.98–1.12，正文 1.38–1.55；中文优先整词整句，避免孤行与强行断裂。",
    "spacing_policy": "12px/24px/48px 模块节奏，保留可读呼吸，不以大面积空白掩盖信息不足。",
    "grid_policy": "HTML 1920×1080 与 PPTX 13.333 × 7.5 共享安全区和栏网；Word 采用纵向章节卡片和表格。",
    "pagination_policy": "Web Deck 一页一屏横向翻页；Word 保证章节连续；PPTX 每页一个独立决策焦点。",
    "carrier_typography": {
      "html": "网页源字体策略与 16:9安全区",
      "web_deck": "远读优先与键盘/触控翻页",
      "docx": "原生 Word 标题、段落、表格与分页控制",
      "pptx": "原生文本框、表格、形状和备注可编辑"
    }
  },
  "pptx_layout_specification": {
    "slide_size": {
      "aspect_ratio": "16:9",
      "width_in": 13.333,
      "height_in": 7.5,
      "design_pixels": "1920 × 1080"
    },
    "page_types": {
      "cover": {
        "purpose": "建立主题与受众定位",
        "layout": "实景主视觉 + 左侧安全文字区",
        "title_rule": "主标题至多两行",
        "body_rule": "四个以内核心点",
        "header_footer_rule": "简洁年份与视觉说明",
        "visual_rule": "真实文化中心潮流化主视觉"
      },
      "table_of_contents": {
        "purpose": "目录或章节索引",
        "layout": "编号网格",
        "title_rule": "章节名清晰",
        "body_rule": "不堆砌正文",
        "header_footer_rule": "统一页码",
        "visual_rule": "细线与色块导视"
      },
      "section_divider": {
        "purpose": "切换叙事阶段",
        "layout": "大标题 + 关键主张",
        "title_rule": "主标题可两行",
        "body_rule": "少量高密度要点",
        "header_footer_rule": "保留来源口径",
        "visual_rule": "潮汐光轨或可信资产"
      },
      "body": {
        "purpose": "承载论点、数据与行动边界",
        "layout": "表格/时间线/分栏三种版式",
        "title_rule": "标题与主张分层",
        "body_rule": "不以截图替换文字",
        "header_footer_rule": "来源与页码固定",
        "visual_rule": "原生编辑图形与事实资产"
      },
      "closing": {
        "purpose": "收束决策与下一步",
        "layout": "主视觉 + 行动框",
        "title_rule": "一句明确行动",
        "body_rule": "三条以内下一步",
        "header_footer_rule": "页码与口径",
        "visual_rule": "深海光束收束"
      }
    },
    "header_footer_policy": "顶部分割线、页面 kicker、来源口径与页码保持统一，且不侵占正文安全区。",
    "body_layout_policy": "表格最多五行，时间线最多五节点；超量内容拆页或使用可读分栏。",
    "title_policy": "标题是每页唯一视觉锚点，禁止把多个结论并列为伪标题。",
    "font_policy": "PPTX 使用原生中文字体栈并保存为文本，不将正文烘焙进图片。",
    "font_size_policy": "标题 35–62pt，正文 15–24pt，来源 8–10pt，按页内容自动收缩前先重排。",
    "color_theme_policy": "A/C 为深海夜色决策皮肤，B 为公共文化青蓝皮肤；结构、媒体、强调和信息密度均有区分，非仅改色。",
    "theme_policy": "潮流炫酷但克制；所有政策、客流、品牌、收益和许可表达保持条件化。"
  },
  "pptx_visual_enrichment": {
    "enabled_by_default": true,
    "beautification_stage": "先冻结视觉合同与 HTML，再原生重建 PPTX；新增图像需求只走 GPT-Image-2 指定链路。",
    "visual_asset_budget": {
      "cover": "1 个实景主视觉",
      "table_of_contents": "0–1 个导视资产",
      "section_divider": "0–1 个概念/实景资产",
      "body": "0–1 个经核验资产，必要时原生图形优先",
      "closing": "1 个收束主视觉"
    },
    "realistic_style_policy": "真实文化中心必须用用户提供实景照片的潮流化版本；概念图不冒充已落地场景、客流或品牌。",
    "gpt_image_2_pipeline": {
      "vertical_owner": "gpt-image-2-ppt-expert",
      "engine": "gpt-image-2-visual-engine",
      "execution_path": "system-built-in-gpt-image-2",
      "external_or_code_fallback_allowed": false
    },
    "image_slot_policy": "每页为事实资产、概念氛围或原生图形明确角色；本轮复用已核验文化中心实景资产，不生成替代建筑。",
    "no_text_image_policy": "标题、正文、表格、数字、来源与免责声明全部使用原生文本，图像不承载不可编辑正文。",
    "editable_layer_boundary": "文本、表格、图形、遮罩、渐变、页码和图像槽均可编辑；图片本体除外。",
    "factual_integrity_policy": "湛江文化中心实景照片为建筑事实锚点；所有效果处理仅为视觉渲染，不能改变建筑身份或暗示已获审批。",
    "qa_policy": "逐页检查 PPTX -> PDF -> 全部页面图像，并核对内容映射、越界、重叠和可编辑层。"
  },
  "web_deck_layout_specification": {
    "design_aspect_ratio": "16:9",
    "viewport_policy": "1920×1080 设计基准，缩放保持比例与文本安全区。",
    "page_track_policy": "一页一屏、横向轨道、当前页唯一激活。",
    "navigation_policy": "支持键盘、滚轮、触控、分页点和 Home/End。",
    "overview_policy": "ESC 打开页面总览，保持页序清楚。",
    "motion_fallback_policy": "尊重 prefers-reduced-motion，关闭动态入场。",
    "asset_delivery_policy": "随 HTML 包含本地视觉资产路径；事实资产与概念资产带说明。",
    "qa_policy": "逐页检查 16:9、导航、所有可见文本、编辑、导出与溢出。"
  },
  "html_edit_mode_specification": {
    "enabled": true,
    "module_marker": "PAISHU_HTML_EDIT_MODE_V1",
    "html_delivery_mode": "local_editable",
    "toggle_position": "top_right",
    "toolbar_buttons": [
      "文字编辑",
      "替换素材",
      "导出海报",
      "导出 Word",
      "导出 MD",
      "下载 PDF",
      "保存新版 HTML"
    ],
    "editable_text_scope": "all_generated_visible_text",
    "asset_replacement_policy": "点击“替换素材”选择本地图片，保持图片槽位比例并在写入新版 HTML 前提示事实资产核验。",
    "save_policy": "browser_local_storage",
    "export_policy": "download_new_html_with_assets",
    "multi_export_policy": "支持 MD、Word/DOCX、海报/PNG 与 PDF 导出；导出文本以当前可编辑内容为准。",
    "export_exclusion_policy": "导出时排除工具栏、编辑模式开关、状态提示与文件选择器。",
    "poster_pdf_visual_policy": "海报与 PDF 仅截取背景、内容、素材、颜色、排版与 HTML 视觉快照，不包含操作控件。",
    "canvas_fallback_policy": "Canvas 用于海报 PNG 与 PDF 视觉快照导出，不能取代网页原生文本。",
    "canvas_text_fit_policy": "Canvas 使用自动换行、自动缩小字号和容器边界控制；发生省略或重叠即标记 QA 失败。",
    "document_identity_policy": "每份 A/B/C 使用独立 documentId；导出文件名跟随方案类型。",
    "editor_chrome_exclusion_policy": "所有编辑工具通过 data-paishu-editor-chrome 标记并在导出中排除。",
    "qa_policy": "逐页核验文字可编辑、素材替换、本地保存、HTML/MD/Word/海报/PDF 导出与工具栏排除。"
  },
  "pages": [
    {
      "page_id": "A-A01",
      "archetype": "cover",
      "layout_system": "full-bleed factual-venue hero with left text safe zone",
      "title_text": "潮耀港城·光启新年",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.27
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.42
      },
      "title_line_break_lock": [
        "潮耀港城·光启新年"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜INTERNAL DECISION / v7.0｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A01",
        "html": "A HTML｜A01",
        "web_deck": "A Web Deck｜A01",
        "docx": "整体策划方案原生 Word 章节映射｜A01",
        "pptx": "A 原生可编辑 PPTX｜A01"
      }
    },
    {
      "page_id": "A-A02",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "今天要投的不是一晚热闹，而是一项长期组织能力",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "今天要投的不是一晚热闹，而是一项长期组织能力"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜01 / THE REAL DECISION｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A02",
        "html": "A HTML｜A02",
        "web_deck": "A Web Deck｜A02",
        "docx": "整体策划方案原生 Word 章节映射｜A02",
        "pptx": "A 原生可编辑 PPTX｜A02"
      }
    },
    {
      "page_id": "A-A03",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "一个主场，三市客群",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "一个主场，三市客群"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜02 / REGION LOCK｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A03",
        "html": "A HTML｜A03",
        "web_deck": "A Web Deck｜A03",
        "docx": "整体策划方案原生 Word 章节映射｜A03",
        "pptx": "A 原生可编辑 PPTX｜A03"
      }
    },
    {
      "page_id": "A-A04",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "经济在修复，消费决策仍然谨慎",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "经济在修复，消费决策仍然谨慎"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜03 / MARKET REALITY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A04",
        "html": "A HTML｜A04",
        "web_deck": "A Web Deck｜A04",
        "docx": "整体策划方案原生 Word 章节映射｜A04",
        "pptx": "A 原生可编辑 PPTX｜A04"
      }
    },
    {
      "page_id": "A-A05",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "一夜首秀，365天共创",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "一夜首秀，365天共创"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜04 / STRATEGIC PIVOT｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A05",
        "html": "A HTML｜A05",
        "web_deck": "A Web Deck｜A05",
        "docx": "整体策划方案原生 Word 章节映射｜A05",
        "pptx": "A 原生可编辑 PPTX｜A05"
      }
    },
    {
      "page_id": "A-A06",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "母IP、旗舰、年度篇章与子项目各有职责",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "母IP、旗舰、年度篇章与子项目各有职责"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜05 / IP ARCHITECTURE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A06",
        "html": "A HTML｜A06",
        "web_deck": "A Web Deck｜A06",
        "docx": "整体策划方案原生 Word 章节映射｜A06",
        "pptx": "A 原生可编辑 PPTX｜A06"
      }
    },
    {
      "page_id": "A-A07",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "跨年只是四方建立协作机制的第一件事",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "跨年只是四方建立协作机制的第一件事"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜06 / COALITION｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A07",
        "html": "A HTML｜A07",
        "web_deck": "A Web Deck｜A07",
        "docx": "整体策划方案原生 Word 章节映射｜A07",
        "pptx": "A 原生可编辑 PPTX｜A07"
      }
    },
    {
      "page_id": "A-A08",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "股东不先出钱，也不能只挂名",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "股东不先出钱，也不能只挂名"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜07 / SHAREHOLDER ROLE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A08",
        "html": "A HTML｜A08",
        "web_deck": "A Web Deck｜A08",
        "docx": "整体策划方案原生 Word 章节映射｜A08",
        "pptx": "A 原生可编辑 PPTX｜A08"
      }
    },
    {
      "page_id": "A-A09",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "把“我有资源”改成一张可追责的资源账",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "把“我有资源”改成一张可追责的资源账"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜08 / RESOURCE LEDGER｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A09",
        "html": "A HTML｜A09",
        "web_deck": "A Web Deck｜A09",
        "docx": "整体策划方案原生 Word 章节映射｜A09",
        "pptx": "A 原生可编辑 PPTX｜A09"
      }
    },
    {
      "page_id": "A-A10",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "一座主场，三城客源",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "一座主场，三城客源"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜09 / YUEXI AUDIENCE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A10",
        "html": "A HTML｜A10",
        "web_deck": "A Web Deck｜A10",
        "docx": "整体策划方案原生 Word 章节映射｜A10",
        "pptx": "A 原生可编辑 PPTX｜A10"
      }
    },
    {
      "page_id": "A-A11",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "海丝不是古装布景，而是一条“出发与归港”的情绪线",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "海丝不是古装布景，而是一条“出发与归港”的情绪线"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜10 / CULTURAL MOTHER SOURCE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A11",
        "html": "A HTML｜A11",
        "web_deck": "A Web Deck｜A11",
        "docx": "整体策划方案原生 Word 章节映射｜A11",
        "pptx": "A 原生可编辑 PPTX｜A11"
      }
    },
    {
      "page_id": "A-A12",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "零点前180秒：从海丝启航，到今夜归港",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "零点前180秒：从海丝启航，到今夜归港"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜11 / SIGNATURE RITUAL｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A12",
        "html": "A HTML｜A12",
        "web_deck": "A Web Deck｜A12",
        "docx": "整体策划方案原生 Word 章节映射｜A12",
        "pptx": "A 原生可编辑 PPTX｜A12"
      }
    },
    {
      "page_id": "A-A13",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "跨年旗舰由现场六层与线上内容共同托底",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "跨年旗舰由现场六层与线上内容共同托底"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜12 / EVENT SYSTEM｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A13",
        "html": "A HTML｜A13",
        "web_deck": "A Web Deck｜A13",
        "docx": "整体策划方案原生 Word 章节映射｜A13",
        "pptx": "A 原生可编辑 PPTX｜A13"
      }
    },
    {
      "page_id": "A-A14",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "海丝篇章进入全年内容，不扩张成重资产综合体",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "海丝篇章进入全年内容，不扩张成重资产综合体"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜13 / 365-DAY PLATFORM｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A14",
        "html": "A HTML｜A14",
        "web_deck": "A Web Deck｜A14",
        "docx": "整体策划方案原生 Word 章节映射｜A14",
        "pptx": "A 原生可编辑 PPTX｜A14"
      }
    },
    {
      "page_id": "A-A15",
      "archetype": "section_divider",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "跨年是年度旗舰，全年非遗活态演艺是第二条运营线",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "跨年是年度旗舰，全年非遗活态演艺是第二条运营线"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜全年第二引擎 / YEAR-ROUND LINE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A15",
        "html": "A HTML｜A15",
        "web_deck": "A Web Deck｜A15",
        "docx": "整体策划方案原生 Word 章节映射｜A15",
        "pptx": "A 原生可编辑 PPTX｜A15"
      }
    },
    {
      "page_id": "A-A16",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "把“按周游街”做成可持续的IP游园巡游产品",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "把“按周游街”做成可持续的IP游园巡游产品"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜首年节奏 / WEEKLY MVP RHYTHM｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A16",
        "html": "A HTML｜A16",
        "web_deck": "A Web Deck｜A16",
        "docx": "整体策划方案原生 Word 章节映射｜A16",
        "pptx": "A 原生可编辑 PPTX｜A16"
      }
    },
    {
      "page_id": "A-A16X",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "每周一主题、日常可运营、季度可巡演",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "每周一主题、日常可运营、季度可巡演"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜周频机制 / WEEKLY RHYTHM｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A16X",
        "html": "A HTML｜A16X",
        "web_deck": "A Web Deck｜A16X",
        "docx": "整体策划方案原生 Word 章节映射｜A16X",
        "pptx": "A 原生可编辑 PPTX｜A16X"
      }
    },
    {
      "page_id": "A-A17",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "七项非遗先进入内容库，再按条件进入节目",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "七项非遗先进入内容库，再按条件进入节目"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜内容库 / CULTURAL LIBRARY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A17",
        "html": "A HTML｜A17",
        "web_deck": "A Web Deck｜A17",
        "docx": "整体策划方案原生 Word 章节映射｜A17",
        "pptx": "A 原生可编辑 PPTX｜A17"
      }
    },
    {
      "page_id": "A-A18",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "政策不是口号，要拆成可办理的任务包",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "政策不是口号，要拆成可办理的任务包"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜14 / POLICY TASK MAP｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A18",
        "html": "A HTML｜A18",
        "web_deck": "A Web Deck｜A18",
        "docx": "整体策划方案原生 Word 章节映射｜A18",
        "pptx": "A 原生可编辑 PPTX｜A18"
      }
    },
    {
      "page_id": "A-A19",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "三年只做三件事：站住、复用、扩散",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "三年只做三件事：站住、复用、扩散"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜15 / THREE-YEAR ROADMAP｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A19",
        "html": "A HTML｜A19",
        "web_deck": "A Web Deck｜A19",
        "docx": "整体策划方案原生 Word 章节映射｜A19",
        "pptx": "A 原生可编辑 PPTX｜A19"
      }
    },
    {
      "page_id": "A-A20",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "收入要多元，权利边界要更清楚",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "收入要多元，权利边界要更清楚"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜16 / BUSINESS MODEL｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A20",
        "html": "A HTML｜A20",
        "web_deck": "A Web Deck｜A20",
        "docx": "整体策划方案原生 Word 章节映射｜A20",
        "pptx": "A 原生可编辑 PPTX｜A20"
      }
    },
    {
      "page_id": "A-A21",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "外部资金办活动，股东资源建平台",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "外部资金办活动，股东资源建平台"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜17 / FUNDING BOUNDARY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A21",
        "html": "A HTML｜A21",
        "web_deck": "A Web Deck｜A21",
        "docx": "整体策划方案原生 Word 章节映射｜A21",
        "pptx": "A 原生可编辑 PPTX｜A21"
      }
    },
    {
      "page_id": "A-A22",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "一个理事会、一个PMO、四本账",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "一个理事会、一个PMO、四本账"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜18 / GOVERNANCE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A22",
        "html": "A HTML｜A22",
        "web_deck": "A Web Deck｜A22",
        "docx": "整体策划方案原生 Word 章节映射｜A22",
        "pptx": "A 原生可编辑 PPTX｜A22"
      }
    },
    {
      "page_id": "A-A23",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "先设置停止条件，再谈宏大愿景",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "先设置停止条件，再谈宏大愿景"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜19 / RISK GATES｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A23",
        "html": "A HTML｜A23",
        "web_deck": "A Web Deck｜A23",
        "docx": "整体策划方案原生 Word 章节映射｜A23",
        "pptx": "A 原生可编辑 PPTX｜A23"
      }
    },
    {
      "page_id": "A-A24",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "未来30天只购买证据，不购买规模",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "未来30天只购买证据，不购买规模"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜20 / FIRST 30 DAYS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A24",
        "html": "A HTML｜A24",
        "web_deck": "A Web Deck｜A24",
        "docx": "整体策划方案原生 Word 章节映射｜A24",
        "pptx": "A 原生可编辑 PPTX｜A24"
      }
    },
    {
      "page_id": "A-A25",
      "archetype": "closing",
      "layout_system": "closing hero and next-action field",
      "title_text": "建议通过：有限验证，不通过：整场执行",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "建议通过：有限验证，不通过：整场执行"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "A｜SHAREHOLDER RESOLUTION｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "A HTML 视觉源｜A25",
        "html": "A HTML｜A25",
        "web_deck": "A Web Deck｜A25",
        "docx": "整体策划方案原生 Word 章节映射｜A25",
        "pptx": "A 原生可编辑 PPTX｜A25"
      }
    },
    {
      "page_id": "B-B01",
      "archetype": "cover",
      "layout_system": "full-bleed factual-venue hero with left text safe zone",
      "title_text": "让文化中心成为粤西新年的第一束光",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.27
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.42
      },
      "title_line_break_lock": [
        "让文化中心成为粤西新年的第一束光"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜VENUE CO-CREATION / v7.0｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B01",
        "html": "B HTML｜B01",
        "web_deck": "B Web Deck｜B01",
        "docx": "整体策划方案原生 Word 章节映射｜B01",
        "pptx": "B 原生可编辑 PPTX｜B01"
      }
    },
    {
      "page_id": "B-B02",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "一场跨年，为场馆带来三类长期回报",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "一场跨年，为场馆带来三类长期回报"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜01 / THREE OUTCOMES｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B02",
        "html": "B HTML｜B02",
        "web_deck": "B Web Deck｜B02",
        "docx": "整体策划方案原生 Word 章节映射｜B02",
        "pptx": "B 原生可编辑 PPTX｜B02"
      }
    },
    {
      "page_id": "B-B03",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "拟议联合共建方，不是被动房东",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "拟议联合共建方，不是被动房东"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜02 / PARTNERSHIP RESET｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B03",
        "html": "B HTML｜B03",
        "web_deck": "B Web Deck｜B03",
        "docx": "整体策划方案原生 Word 章节映射｜B03",
        "pptx": "B 原生可编辑 PPTX｜B03"
      }
    },
    {
      "page_id": "B-B04",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "2026是文化中心建立运营心智的关键窗口",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "2026是文化中心建立运营心智的关键窗口"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜03 / OPENING WINDOW｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B04",
        "html": "B HTML｜B04",
        "web_deck": "B Web Deck｜B04",
        "docx": "整体策划方案原生 Word 章节映射｜B04",
        "pptx": "B 原生可编辑 PPTX｜B04"
      }
    },
    {
      "page_id": "B-B05",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "把文化中心打造为粤西跨年赴约目的地",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "把文化中心打造为粤西跨年赴约目的地"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜04 / REGIONAL CATCHMENT｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B05",
        "html": "B HTML｜B05",
        "web_deck": "B Web Deck｜B05",
        "docx": "整体策划方案原生 Word 章节映射｜B05",
        "pptx": "B 原生可编辑 PPTX｜B05"
      }
    },
    {
      "page_id": "B-B06",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "公共价值不是免费开放，而是可设计、可核量、可报告",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "公共价值不是免费开放，而是可设计、可核量、可报告"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜05 / PUBLIC VALUE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B06",
        "html": "B HTML｜B06",
        "web_deck": "B Web Deck｜B06",
        "docx": "整体策划方案原生 Word 章节映射｜B06",
        "pptx": "B 原生可编辑 PPTX｜B06"
      }
    },
    {
      "page_id": "B-B07",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "共同利益来自三本价值账，而不是一句“流量共享”",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "共同利益来自三本价值账，而不是一句“流量共享”"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜06 / COMMON INTEREST｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B07",
        "html": "B HTML｜B07",
        "web_deck": "B Web Deck｜B07",
        "docx": "整体策划方案原生 Word 章节映射｜B07",
        "pptx": "B 原生可编辑 PPTX｜B07"
      }
    },
    {
      "page_id": "B-B08",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "联合委员会管边界，PMO管每天的事",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "联合委员会管边界，PMO管每天的事"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜07 / JOINT GOVERNANCE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B08",
        "html": "B HTML｜B08",
        "web_deck": "B Web Deck｜B08",
        "docx": "整体策划方案原生 Word 章节映射｜B08",
        "pptx": "B 原生可编辑 PPTX｜B08"
      }
    },
    {
      "page_id": "B-B09",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "场馆承载的是一套年度内容系统",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "场馆承载的是一套年度内容系统"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜08 / PROGRAM SYSTEM｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B09",
        "html": "B HTML｜B09",
        "web_deck": "B Web Deck｜B09",
        "docx": "整体策划方案原生 Word 章节映射｜B09",
        "pptx": "B 原生可编辑 PPTX｜B09"
      }
    },
    {
      "page_id": "B-B10",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "文化中心完成一次“出发—归港—再启航”",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "文化中心完成一次“出发—归港—再启航”"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜09 / THE 180-SECOND RITUAL｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B10",
        "html": "B HTML｜B10",
        "web_deck": "B Web Deck｜B10",
        "docx": "整体策划方案原生 Word 章节映射｜B10",
        "pptx": "B 原生可编辑 PPTX｜B10"
      }
    },
    {
      "page_id": "B-B11",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "先联合踏勘，再讨论售票人数与舞台效果",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "先联合踏勘，再讨论售票人数与舞台效果"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜10 / SPACE INTERFACE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B11",
        "html": "B HTML｜B11",
        "web_deck": "B Web Deck｜B11",
        "docx": "整体策划方案原生 Word 章节映射｜B11",
        "pptx": "B 原生可编辑 PPTX｜B11"
      }
    },
    {
      "page_id": "B-B12",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "场馆资产保护写进设计，不留到撤场验收",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "场馆资产保护写进设计，不留到撤场验收"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜11 / ASSET & SAFETY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B12",
        "html": "B HTML｜B12",
        "web_deck": "B Web Deck｜B12",
        "docx": "整体策划方案原生 Word 章节映射｜B12",
        "pptx": "B 原生可编辑 PPTX｜B12"
      }
    },
    {
      "page_id": "B-B13",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "散场体验决定场馆口碑",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "散场体验决定场馆口碑"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜12 / CROWD & MOBILITY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B13",
        "html": "B HTML｜B13",
        "web_deck": "B Web Deck｜B13",
        "docx": "整体策划方案原生 Word 章节映射｜B13",
        "pptx": "B 原生可编辑 PPTX｜B13"
      }
    },
    {
      "page_id": "B-B14",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "让海丝篇章成为场馆年度内容，不只是一晚舞美",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "让海丝篇章成为场馆年度内容，不只是一晚舞美"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜13 / ANNUAL CALENDAR｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B14",
        "html": "B HTML｜B14",
        "web_deck": "B Web Deck｜B14",
        "docx": "整体策划方案原生 Word 章节映射｜B14",
        "pptx": "B 原生可编辑 PPTX｜B14"
      }
    },
    {
      "page_id": "B-B15",
      "archetype": "section_divider",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "跨年旗舰与全年活态演艺，共用母IP但分别运行",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "跨年旗舰与全年活态演艺，共用母IP但分别运行"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜场馆角色 / CIVIC PLATFORM｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B15",
        "html": "B HTML｜B15",
        "web_deck": "B Web Deck｜B15",
        "docx": "整体策划方案原生 Word 章节映射｜B15",
        "pptx": "B 原生可编辑 PPTX｜B15"
      }
    },
    {
      "page_id": "B-B16",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "文化中心可承接“日常 + 按周巡游 + 驻场 + 巡演孵化 + 共创”五类产品",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "文化中心可承接“日常 + 按周巡游 + 驻场 + 巡演孵化 + 共创”五类产品"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜场馆产品 / VENUE PRODUCTS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B16",
        "html": "B HTML｜B16",
        "web_deck": "B Web Deck｜B16",
        "docx": "整体策划方案原生 Word 章节映射｜B16",
        "pptx": "B 原生可编辑 PPTX｜B16"
      }
    },
    {
      "page_id": "B-B16X",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "让每周巡游成为场馆可复购的公共文化节点",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "让每周巡游成为场馆可复购的公共文化节点"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜场馆周频运行 / WEEKLY VENUE RHYTHM｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B16X",
        "html": "B HTML｜B16X",
        "web_deck": "B Web Deck｜B16X",
        "docx": "整体策划方案原生 Word 章节映射｜B16X",
        "pptx": "B 原生可编辑 PPTX｜B16X"
      }
    },
    {
      "page_id": "B-B17",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "常态化前必须通过文化、权利、空间、安全四重门",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "常态化前必须通过文化、权利、空间、安全四重门"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜四重门 / FOUR GATES｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B17",
        "html": "B HTML｜B17",
        "web_deck": "B Web Deck｜B17",
        "docx": "整体策划方案原生 Word 章节映射｜B17",
        "pptx": "B 原生可编辑 PPTX｜B17"
      }
    },
    {
      "page_id": "B-B18",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "一张票根，把场馆人流送进城市，也把城市客流带回场馆",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "一张票根，把场馆人流送进城市，也把城市客流带回场馆"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜14 / TICKET-STUB LOOP｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B18",
        "html": "B HTML｜B18",
        "web_deck": "B Web Deck｜B18",
        "docx": "整体策划方案原生 Word 章节映射｜B18",
        "pptx": "B 原生可编辑 PPTX｜B18"
      }
    },
    {
      "page_id": "B-B19",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "传播主角是场馆真实建筑，文化叙事必须经得起核验",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "传播主角是场馆真实建筑，文化叙事必须经得起核验"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜15 / CITY VISIBILITY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B19",
        "html": "B HTML｜B19",
        "web_deck": "B Web Deck｜B19",
        "docx": "整体策划方案原生 Word 章节映射｜B19",
        "pptx": "B 原生可编辑 PPTX｜B19"
      }
    },
    {
      "page_id": "B-B20",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "利益共同体需要一张看得懂的结算表",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "利益共同体需要一张看得懂的结算表"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜16 / BENEFIT & SETTLEMENT｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B20",
        "html": "B HTML｜B20",
        "web_deck": "B Web Deck｜B20",
        "docx": "整体策划方案原生 Word 章节映射｜B20",
        "pptx": "B 原生可编辑 PPTX｜B20"
      }
    },
    {
      "page_id": "B-B21",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "谁负责、谁批准、谁协作，必须能落到名字",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "谁负责、谁批准、谁协作，必须能落到名字"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜17 / RACI｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B21",
        "html": "B HTML｜B21",
        "web_deck": "B Web Deck｜B21",
        "docx": "整体策划方案原生 Word 章节映射｜B21",
        "pptx": "B 原生可编辑 PPTX｜B21"
      }
    },
    {
      "page_id": "B-B22",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "建议先谈清五个条件，再谈舞美和阵容",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "建议先谈清五个条件，再谈舞美和阵容"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜18 / CO-DESIGN CONDITIONS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B22",
        "html": "B HTML｜B22",
        "web_deck": "B Web Deck｜B22",
        "docx": "整体策划方案原生 Word 章节映射｜B22",
        "pptx": "B 原生可编辑 PPTX｜B22"
      }
    },
    {
      "page_id": "B-B23",
      "archetype": "closing",
      "layout_system": "closing hero and next-action field",
      "title_text": "建议启动一次联合踏勘 + 一次合作条款工作坊",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "建议启动一次联合踏勘 + 一次合作条款工作坊"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "B｜NEXT STEP / JOINT WORKSHOP｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "B HTML 视觉源｜B23",
        "html": "B HTML｜B23",
        "web_deck": "B Web Deck｜B23",
        "docx": "整体策划方案原生 Word 章节映射｜B23",
        "pptx": "B 原生可编辑 PPTX｜B23"
      }
    },
    {
      "page_id": "C-C01",
      "archetype": "cover",
      "layout_system": "full-bleed factual-venue hero with left text safe zone",
      "title_text": "不是赞助一场晚会，而是共同进入粤西年度场景",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.27
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.42
      },
      "title_line_break_lock": [
        "不是赞助一场晚会，而是共同进入粤西年度场景"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜STRATEGIC CAPITAL & CO-BUILDING / v7.0｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "factual-venue-stylized",
          "purpose": "湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确",
          "placement": "封面或正文右侧视觉槽位",
          "evidence_method": "共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C01",
        "html": "C HTML｜C01",
        "web_deck": "C Web Deck｜C01",
        "docx": "整体策划方案原生 Word 章节映射｜C01",
        "pptx": "C 原生可编辑 PPTX｜C01"
      }
    },
    {
      "page_id": "C-C02",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "2026年的企业，不缺一次曝光，缺的是可持续发生合作的场景",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "2026年的企业，不缺一次曝光，缺的是可持续发生合作的场景"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜01 / BEYOND MEDIA BUY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C02",
        "html": "C HTML｜C02",
        "web_deck": "C Web Deck｜C02",
        "docx": "整体策划方案原生 Word 章节映射｜C02",
        "pptx": "C 原生可编辑 PPTX｜C02"
      }
    },
    {
      "page_id": "C-C03",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "一个公开支点，连接本地经营与线上对外表达",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "一个公开支点，连接本地经营与线上对外表达"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜02 / INVESTMENT THESIS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C03",
        "html": "C HTML｜C03",
        "web_deck": "C Web Deck｜C03",
        "docx": "整体策划方案原生 Word 章节映射｜C03",
        "pptx": "C 原生可编辑 PPTX｜C03"
      }
    },
    {
      "page_id": "C-C04",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "合作不是围着投资人转，而是让每一方都有可验证收益",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "合作不是围着投资人转，而是让每一方都有可验证收益"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜03 / STAKEHOLDER COALITION｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C04",
        "html": "C HTML｜C04",
        "web_deck": "C Web Deck｜C04",
        "docx": "整体策划方案原生 Word 章节映射｜C04",
        "pptx": "C 原生可编辑 PPTX｜C04"
      }
    },
    {
      "page_id": "C-C05",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "企业得到的是政策议题的合规参与能力，不是“关系通道”",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "企业得到的是政策议题的合规参与能力，不是“关系通道”"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜04 / POLICY-READY, NOT POLICY-PROMISED｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C05",
        "html": "C HTML｜C05",
        "web_deck": "C Web Deck｜C05",
        "docx": "整体策划方案原生 Word 章节映射｜C05",
        "pptx": "C 原生可编辑 PPTX｜C05"
      }
    },
    {
      "page_id": "C-C06",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "经营半径锁定粤西，文化表达可以面向世界",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "经营半径锁定粤西，文化表达可以面向世界"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜05 / MARKET FOCUS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C06",
        "html": "C HTML｜C06",
        "web_deck": "C Web Deck｜C06",
        "docx": "整体策划方案原生 Word 章节映射｜C06",
        "pptx": "C 原生可编辑 PPTX｜C06"
      }
    },
    {
      "page_id": "C-C07",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "优先寻找三类能一起做事的伙伴",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "优先寻找三类能一起做事的伙伴"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜06 / PARTNER ARCHETYPES｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C07",
        "html": "C HTML｜C07",
        "web_deck": "C Web Deck｜C07",
        "docx": "整体策划方案原生 Word 章节映射｜C07",
        "pptx": "C 原生可编辑 PPTX｜C07"
      }
    },
    {
      "page_id": "C-C08",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "从一场合作，到全年共同经营",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "从一场合作，到全年共同经营"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜07 / PARTNER PRODUCT LADDER｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C08",
        "html": "C HTML｜C08",
        "web_deck": "C Web Deck｜C08",
        "docx": "整体策划方案原生 Word 章节映射｜C08",
        "pptx": "C 原生可编辑 PPTX｜C08"
      }
    },
    {
      "page_id": "C-C09",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "创始共建伙伴参与“定义问题”，不只是挑权益",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "创始共建伙伴参与“定义问题”，不只是挑权益"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜08 / FOUNDING CO-BUILDER｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C09",
        "html": "C HTML｜C09",
        "web_deck": "C Web Deck｜C09",
        "docx": "整体策划方案原生 Word 章节映射｜C09",
        "pptx": "C 原生可编辑 PPTX｜C09"
      }
    },
    {
      "page_id": "C-C10",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "年度席位的价值在“持续发生”",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "年度席位的价值在“持续发生”"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜09 / YEAR-ROUND SCENE SEAT｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C10",
        "html": "C HTML｜C10",
        "web_deck": "C Web Deck｜C10",
        "docx": "整体策划方案原生 Word 章节映射｜C10",
        "pptx": "C 原生可编辑 PPTX｜C10"
      }
    },
    {
      "page_id": "C-C11",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "港城未来场景实验室：把海丝文化变成可验证内容原型",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "港城未来场景实验室：把海丝文化变成可验证内容原型"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜10 / FUTURE SCENE LAB｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C11",
        "html": "C HTML｜C11",
        "web_deck": "C Web Deck｜C11",
        "docx": "整体策划方案原生 Word 章节映射｜C11",
        "pptx": "C 原生可编辑 PPTX｜C11"
      }
    },
    {
      "page_id": "C-C12",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "六个有地域记忆、也能让伙伴参与的玩法",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "六个有地域记忆、也能让伙伴参与的玩法"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜11 / MEMORABLE PLAYS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C12",
        "html": "C HTML｜C12",
        "web_deck": "C Web Deck｜C12",
        "docx": "整体策划方案原生 Word 章节映射｜C12",
        "pptx": "C 原生可编辑 PPTX｜C12"
      }
    },
    {
      "page_id": "C-C13",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "海丝与非遗不是贴纸，是需要考据、共创与授权的资产",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "海丝与非遗不是贴纸，是需要考据、共创与授权的资产"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜12 / LOCAL CONTENT RIGHTS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C13",
        "html": "C HTML｜C13",
        "web_deck": "C Web Deck｜C13",
        "docx": "整体策划方案原生 Word 章节映射｜C13",
        "pptx": "C 原生可编辑 PPTX｜C13"
      }
    },
    {
      "page_id": "C-C14",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "全年非遗活态演艺，把日常经营与按周IP游园巡游变成可验收产品",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "全年非遗活态演艺，把日常经营与按周IP游园巡游变成可验收产品"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜共建产品 / CO-CREATION PRODUCTS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C14",
        "html": "C HTML｜C14",
        "web_deck": "C Web Deck｜C14",
        "docx": "整体策划方案原生 Word 章节映射｜C14",
        "pptx": "C 原生可编辑 PPTX｜C14"
      }
    },
    {
      "page_id": "C-C14X",
      "archetype": "section_divider",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "伙伴支持周频巡游，换取长期真实服务节点",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "伙伴支持周频巡游，换取长期真实服务节点"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜长期绑定点 / WEEKLY SERVICE NODES｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C14X",
        "html": "C HTML｜C14X",
        "web_deck": "C Web Deck｜C14X",
        "docx": "整体策划方案原生 Word 章节映射｜C14X",
        "pptx": "C 原生可编辑 PPTX｜C14X"
      }
    },
    {
      "page_id": "C-C15",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "伙伴可以买共建席位，不能买文化审查权与公共资源",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "伙伴可以买共建席位，不能买文化审查权与公共资源"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜伙伴边界 / PARTNER BOUNDARY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C15",
        "html": "C HTML｜C15",
        "web_deck": "C Web Deck｜C15",
        "docx": "整体策划方案原生 Word 章节映射｜C15",
        "pptx": "C 原生可编辑 PPTX｜C15"
      }
    },
    {
      "page_id": "C-C16",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "资金只跨越已经通过验证的门",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "资金只跨越已经通过验证的门"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜阶段资金 / STAGED CAPITAL｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C16",
        "html": "C HTML｜C16",
        "web_deck": "C Web Deck｜C16",
        "docx": "整体策划方案原生 Word 章节映射｜C16",
        "pptx": "C 原生可编辑 PPTX｜C16"
      }
    },
    {
      "page_id": "C-C17",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "把伙伴的客户与员工变成参与者，而非看台上的观众",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "把伙伴的客户与员工变成参与者，而非看台上的观众"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜13 / PEOPLE ACTIVATION｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C17",
        "html": "C HTML｜C17",
        "web_deck": "C Web Deck｜C17",
        "docx": "整体策划方案原生 Word 章节映射｜C17",
        "pptx": "C 原生可编辑 PPTX｜C17"
      }
    },
    {
      "page_id": "C-C18",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "每个合作周期都要留下可继续使用的资产",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "每个合作周期都要留下可继续使用的资产"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜14 / ASSET PACKAGE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C18",
        "html": "C HTML｜C18",
        "web_deck": "C Web Deck｜C18",
        "docx": "整体策划方案原生 Word 章节映射｜C18",
        "pptx": "C 原生可编辑 PPTX｜C18"
      }
    },
    {
      "page_id": "C-C19",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "投资的不是活动终点，而是区域项目发现入口",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "投资的不是活动终点，而是区域项目发现入口"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜15 / THREE-YEAR OPPORTUNITY PIPELINE｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C19",
        "html": "C HTML｜C19",
        "web_deck": "C Web Deck｜C19",
        "docx": "整体策划方案原生 Word 章节映射｜C19",
        "pptx": "C 原生可编辑 PPTX｜C19"
      }
    },
    {
      "page_id": "C-C20",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "资金按阶段进入，按用途可追踪",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "资金按阶段进入，按用途可追踪"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜16 / USE OF FUNDS｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C20",
        "html": "C HTML｜C20",
        "web_deck": "C Web Deck｜C20",
        "docx": "整体策划方案原生 Word 章节映射｜C20",
        "pptx": "C 原生可编辑 PPTX｜C20"
      }
    },
    {
      "page_id": "C-C21",
      "archetype": "body",
      "layout_system": "editorial decision canvas / asymmetric split",
      "title_text": "30万元专项池，重构为6席年度文化篇章共创",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "30万元专项池，重构为6席年度文化篇章共创"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜17 / DRONE SPECIAL PROJECT｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C21",
        "html": "C HTML｜C21",
        "web_deck": "C Web Deck｜C21",
        "docx": "整体策划方案原生 Word 章节映射｜C21",
        "pptx": "C 原生可编辑 PPTX｜C21"
      }
    },
    {
      "page_id": "C-C22",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "四本账让长期合作可被信任",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "四本账让长期合作可被信任"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜18 / TRANSPARENCY｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C22",
        "html": "C HTML｜C22",
        "web_deck": "C Web Deck｜C22",
        "docx": "整体策划方案原生 Word 章节映射｜C22",
        "pptx": "C 原生可编辑 PPTX｜C22"
      }
    },
    {
      "page_id": "C-C23",
      "archetype": "body",
      "layout_system": "data-table / 3–4 column editorial grid",
      "title_text": "合作可以升级，也必须可以体面退出",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.53
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "合作可以升级，也必须可以体面退出"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜19 / MAKE-GOOD & EXIT｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C23",
        "html": "C HTML｜C23",
        "web_deck": "C Web Deck｜C23",
        "docx": "整体策划方案原生 Word 章节映射｜C23",
        "pptx": "C 原生可编辑 PPTX｜C23"
      }
    },
    {
      "page_id": "C-C24",
      "archetype": "body",
      "layout_system": "weekly-rhythm / connected timeline grid",
      "title_text": "先共同尽调，再锁年度合作",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.46
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "先共同尽调，再锁年度合作"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜20 / 60-DAY DEAL PATH｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C24",
        "html": "C HTML｜C24",
        "web_deck": "C Web Deck｜C24",
        "docx": "整体策划方案原生 Word 章节映射｜C24",
        "pptx": "C 原生可编辑 PPTX｜C24"
      }
    },
    {
      "page_id": "C-C25",
      "archetype": "closing",
      "layout_system": "closing hero and next-action field",
      "title_text": "先选一个角色，再一起把第一件事做成",
      "density_budget": {
        "min": 0.12,
        "max": 0.72,
        "actual": 0.38
      },
      "whitespace_budget": {
        "intent": "以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。",
        "max_unassigned_ratio": 0.56,
        "actual_unassigned_ratio": 0.31
      },
      "title_line_break_lock": [
        "先选一个角色，再一起把第一件事做成"
      ],
      "text_safe_zone": {
        "left": 0.056,
        "top": 0.054,
        "right": 0.944,
        "bottom": 0.895
      },
      "visual_metaphor": "C｜CALL TO CO-BUILD｜港湾潮汐、光轨、非遗肌理与清晰决策界面",
      "assets": [
        {
          "type": "native-shapes-and-licensed-visual-asset",
          "purpose": "以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级",
          "placement": "正文信息区或分栏视觉槽位",
          "evidence_method": "共享视觉资产与原生可编辑形状；不以文字图片替代正文"
        }
      ],
      "editable_layers": [
        "title",
        "body",
        "data",
        "tables",
        "charts",
        "shapes",
        "masks",
        "gradients",
        "overlays",
        "page_number"
      ],
      "carrier_mappings": {
        "design_source": "C HTML 视觉源｜C25",
        "html": "C HTML｜C25",
        "web_deck": "C Web Deck｜C25",
        "docx": "整体策划方案原生 Word 章节映射｜C25",
        "pptx": "C 原生可编辑 PPTX｜C25"
      }
    }
  ],
  "theme_distinction": {
    "comparison_required": true,
    "color_only": false,
    "structure_distinct": true,
    "difference_axes": [
      "layout_system",
      "audience_decision_task",
      "visual_asset_emphasis",
      "information_density"
    ]
  },
  "continuity": {
    "sentence_fragmentation": false,
    "paragraph_fragmentation": false,
    "page_continuity_failure": false,
    "accidental_blank_space": false
  },
  "quality_target": 90
}

</VISUAL_CONTENT_CONTRACT>

## 锁定内容（完整外发，SHA-256: 915234e2abd7e9a3b7bb15832923152fa2efd47660a7ddd44d58e411568c6b0f）
<LOCKED_CONTENT_JSON>
{
  "meta": {
    "version": "v7.0",
    "generated_date": "2026-08-16",
    "event_title": "潮耀港城·光启新年｜2027湛江文化中心跨年电音节",
    "subproject_title": "光影港城·逐梦新年500架无人机跨年光影秀",
    "regional_position": "粤西年度跨年主场｜湛江、茂名、阳江",
    "platform_name": "港城未来场景实验室",
    "co_creation_name": "粤西城市节庆互宣互送客机制（拟议）",
    "annual_cultural_chapter": "海丝新航线·今夜归港",
    "annual_cultural_chapter_note": "2027年度文化创意篇章，不构成历史地位认定或已获官方授权。",
    "ritual_phrase": "海，是粤西人出发的方向，也是跨年夜共同归港的情绪坐标。",
    "event_time": "拟于2026年12月31日至2027年1月1日举办，具体时间待场地、审批与交通方案确认",
    "venue": "湛江文化中心及经联合踏勘、书面确认和依法审批的配套区域",
    "planning_note": "本稿为合作与决策深化稿，不等同于政府批复、投资承诺、场地合同、供应商报价、许可文件或收益保证。"
  },
  "visual": {
    "master_name": "万潮归港 · WESTERN GUANGDONG TIDAL SIGNAL",
    "master_statement": "以粤西海湾潮线、港口坐标、红树林根系和粤西来客航线构成共同视觉DNA；A为深海决策舱，B为公共建筑共建，C为文化科技伙伴产品。",
    "palette": {
      "deep_ocean": "#031522",
      "cobalt": "#0B5CFF",
      "electric_cyan": "#18D8FF",
      "champagne": "#D8A84E",
      "mist": "#EEF4F3",
      "architectural_blue": "#0A4770",
      "charcoal": "#090D12",
      "coral": "#FF6548",
      "mangrove": "#4FB58B"
    },
    "fonts": {
      "sans": "Noto Sans CJK SC",
      "serif": "Noto Serif CJK SC",
      "mono": "Noto Sans Mono",
      "fallback": "Microsoft YaHei, PingFang SC, Arial"
    }
  },
  "sources": {
    "S01": {
      "label": "湛江市2026年政府工作报告",
      "publisher": "湛江市人民政府",
      "period": "2026",
      "url": "https://www.zhanjiang.gov.cn/zwgk/zwzt/lh2026/bg/content/post_2153017.html",
      "use": "经济、旅游、广湛高铁、文化中心、夜间消费、非遗与水上运动政策背景"
    },
    "S02": {
      "label": "2025年湛江市国民经济和社会发展统计公报",
      "publisher": "湛江市人民政府",
      "period": "2025",
      "url": "https://www.zhanjiang.gov.cn/zwgk/sjfb/tjgb/content/mpost_2172272.html",
      "use": "GDP、人口与城镇化背景"
    },
    "S03": {
      "label": "湛江市2026年上半年经济运行情况",
      "publisher": "湛江市人民政府/统计部门",
      "period": "2026上半年",
      "url": "https://www.zhanjiang.gov.cn/zjsfw/bmdh/tjxxw/zwgk/tjsjzl/tjfx/content/mpost_2206158.html",
      "use": "社零、餐饮、收入与消费环境"
    },
    "S04": {
      "label": "湛江市文化广电旅游体育局2026年预算资料",
      "publisher": "湛江市文化广电旅游体育局",
      "period": "2026",
      "url": "https://www.zhanjiang.gov.cn/whgdlytyj/attachment/0/274/274069/2159023.pdf",
      "use": "文化中心运营目标和宣传预算语境，不构成项目资金承诺"
    },
    "S05": {
      "label": "湛江市促进服务消费高质量发展若干措施",
      "publisher": "湛江市人民政府",
      "period": "2025",
      "url": "https://www.zhanjiang.gov.cn/zjswj/gkmlpt/content/2/2095/post_2095509.html",
      "use": "餐饮、住宿、文娱、旅游、体育、数字与会展消费协同"
    },
    "S06": {
      "label": "湛江市国民经济和社会发展第十五个五年规划纲要",
      "publisher": "湛江市人民政府",
      "period": "2026-2030",
      "url": "https://www.zhanjiang.gov.cn/attachment/0/279/279968/2181927.pdf",
      "use": "夜间经济、海洋文化、红树林、节庆与区域文旅方向"
    },
    "S07": {
      "label": "鲜美湛江城市品牌公开资料",
      "publisher": "湛江市人民政府",
      "period": "公开资料",
      "url": "https://www.zhanjiang.gov.cn/zwgk/zwzt/cw/gj/content/post_1962217.html",
      "use": "海洋、生态、五岛一湾与红树林之城地域表达"
    },
    "S08": {
      "label": "湛江城市品牌建设政策",
      "publisher": "湛江市人民政府",
      "period": "公开政策",
      "url": "https://www.zhanjiang.gov.cn/gkmlpt/content/1/1877/post_1877751.html",
      "use": "三鲜三美和社会资本参与文旅品牌共建语境"
    },
    "S09": {
      "label": "湛江跨年美食活动公开信息",
      "publisher": "湛江市人民政府相关部门",
      "period": "2025-2026",
      "url": "https://www.zhanjiang.gov.cn/zjsfw/bmdh/swj/zwgk/gzdt/content/post_2133334.html",
      "use": "跨年餐饮消费场景及差异化联动提示"
    },
    "S10": {
      "label": "广东省城镇空间发展格局公开资料",
      "publisher": "广东省人民政府",
      "period": "公开资料",
      "url": "https://www.gd.gov.cn/gdywdt/gdyw/content/post_2540205.html",
      "use": "粤西范围为湛江、茂名、阳江"
    },
    "S11": {
      "label": "湛茂都市圈发展规划",
      "publisher": "广东省发展和改革委员会",
      "period": "公开规划",
      "url": "https://drc.gd.gov.cn/attachment/0/539/539545/4324733.pdf",
      "use": "粤西文旅合作与区域文化品牌语境"
    },
    "S12": {
      "label": "粤西非物质文化遗产公开资料",
      "publisher": "湛江市人民政府",
      "period": "公开资料",
      "url": "https://www.zhanjiang.gov.cn/zdlyxxgk/whjg/whg/content/post_1720912.html",
      "use": "雷剧、人龙舞、醒狮、雷州石狗、傩舞、吴川飘色、木偶戏和年例"
    },
    "S13": {
      "label": "广东省推动消费品以旧换新和消费场景创新相关政策",
      "publisher": "广东省人民政府",
      "period": "公开政策",
      "url": "https://www.gd.gov.cn/gkmlpt/content/4/4289/post_4289277.html",
      "use": "区域消费中心、数字场景、夜间经济与文化IP方向"
    },
    "S14": {
      "label": "提振消费专项行动方案",
      "publisher": "国家有关部门公开文本",
      "period": "2025",
      "url": "https://www.mee.gov.cn/zcwj/zyygwj/202503/t20250316_1104111.shtml",
      "use": "文旅体消费和跨业态服务场景政策语境"
    },
    "S15": {
      "label": "文化和旅游部夜间文旅消费相关计划",
      "publisher": "文化和旅游部",
      "period": "2025",
      "url": "https://zwgk.mct.gov.cn/zfxxgkml/cyfz/202504/t20250429_959714.html",
      "use": "夜间灯光、无人机、演艺、体育和非遗融合方向"
    },
    "S16": {
      "label": "广东票根经济公开信息",
      "publisher": "文化和旅游部转载广东信息",
      "period": "2026",
      "url": "https://www.mct.gov.cn/whzx/qgwhxxlb/gd/202603/t20260318_965049.htm",
      "use": "票根联动机制和省级奖补语境，不构成项目可得资金"
    },
    "S17": {
      "label": "广东旅游发展相关公开资料",
      "publisher": "广东省文化和旅游厅",
      "period": "公开资料",
      "url": "https://whly.gd.gov.cn/open_newqtwj/content/post_2795521.html",
      "use": "以湛江为中心的粤西滨海休闲圈与景区加演艺方向"
    },
    "S18": {
      "label": "大型群众性活动安全管理条例",
      "publisher": "国家法律法规数据库/司法行政机关",
      "period": "现行文本，以报批时最新版本为准",
      "url": "https://xzfg.moj.gov.cn/front/law/detail?LawID=204&Query=大型群众性活动安全管理条例",
      "use": "1000人以上活动的安全许可、容量、疏散和申请周期"
    },
    "S19": {
      "label": "无人驾驶航空器飞行管理暂行条例相关公开信息",
      "publisher": "中国民用航空局",
      "period": "现行文本，以申报时最新口径为准",
      "url": "https://www.caac.gov.cn/PHONE/XXGK_17/XXGK/FLFG/202401/t20240115_222642.html",
      "use": "集群表演与人员聚集场所上空飞行边界"
    },
    "S20": {
      "label": "上海2026跨年活动公开信息",
      "publisher": "上海市人民政府",
      "period": "2026",
      "url": "https://www.shanghai.gov.cn/nw31406/20260104/3780b20855314e07b3b94277e1ae4a80.html",
      "use": "多场景、全龄层、商旅文体展联动与城市仪式案例"
    },
    "S21": {
      "label": "北京2026跨年活动公开信息",
      "publisher": "北京市人民政府",
      "period": "2026",
      "url": "https://www.beijing.gov.cn/ywdt/yaowen/202601/t20260104_4395693.html",
      "use": "双主场、城市舞台与地域文化符号案例"
    },
    "S22": {
      "label": "香港旅游发展局年度报告与跨年资料",
      "publisher": "香港旅游发展局",
      "period": "2024-2026",
      "url": "https://www.discoverhongkong.com/eng/about-hktb/annual-report/annual-report-20242025/driving-events-plus-tourism.html",
      "use": "多观景点、短时高光、全球传播与景区全年IP嵌入案例"
    },
    "S23": {
      "label": "香港新年倒数公开资料",
      "publisher": "香港旅游发展局",
      "period": "公开资料",
      "url": "https://www.discoverhongkong.com/eng/events/new-year-countdown.html",
      "use": "城市地标倒数与游客服务案例"
    },
    "S24": {
      "label": "徐闻古港海上丝绸之路历史资料",
      "publisher": "广东省人民政府文史研究馆",
      "period": "公开资料",
      "url": "https://www.gdwsw.gov.cn/wsbl/content/post_33067.html",
      "use": "徐闻古港为汉代海上丝绸之路始发港之一的审慎史实口径"
    },
    "S25": {
      "label": "湛江2026年元旦假期文旅数据与活动信息",
      "publisher": "南方日报·南方+",
      "period": "2026",
      "url": "https://www.nfnews.com/content/lyKmV9PV65.html",
      "use": "88.48万人次与约4.4亿元为全市元旦假期总量，只作市场背景，不归因于本项目"
    },
    "S26": {
      "label": "茂名市2026年政府工作报告公开文本",
      "publisher": "茂名市人民政府公开信息转载",
      "period": "2026",
      "url": "https://static.mm111.net/files/app/maoming/html/News/202602/09/99296361.html",
      "use": "山海城市、票根经济、夜间消费与粤西区域消费协同语境；不构成本项目支持承诺"
    },
    "S27": {
      "label": "湛江茂名阳江文旅联合宣传推介活动",
      "publisher": "湛江市人民政府",
      "period": "2022",
      "url": "https://www.zhanjiang.gov.cn/zjsfw/bmdh/whgdj/zwgk/gzdt/content/post_1663359.html",
      "use": "三市文旅联合推介与客源互送的既有协作先例；不代表本项目已获支持"
    },
    "S28": {
      "label": "湛江茂名阳江暖冬精品线路联合推介",
      "publisher": "湛江市文化广电旅游体育局",
      "period": "2023",
      "url": "https://www.zhanjiang.gov.cn/whgdlytyj/gkmlpt/content/1/1729/post_1729955.html",
      "use": "三市合作框架与联合线路先例；仅用于论证拟议互宣互送客机制的可讨论性"
    },
    "S29": {
      "label": "广东省文化和旅游发展公开报告",
      "publisher": "广东省文化和旅游厅",
      "period": "公开报告",
      "url": "https://whly.gd.gov.cn/attachment/0/527/527496/4227617.pdf",
      "use": "粤西三市文旅惠民卡等区域协同先例；不等于本项目渠道、客流或政策承诺"
    },
    "U01": {
      "label": "用户提供的无人机专项招商草案",
      "publisher": "用户材料",
      "period": "本轮输入",
      "url": "",
      "use": "30万元专项成本池、6席各5万元及交付构想；均按草案口径重构"
    },
    "U02": {
      "label": "用户提供的AI+XR综合体参考材料",
      "publisher": "用户材料",
      "period": "本轮输入",
      "url": "",
      "use": "仅抽象长期场景平台、年度事件激活与多方协同思想；不复刻名称、结构、数据或表达"
    },
    "U03": {
      "label": "用户确认的全年非遗活态演艺计划母模块",
      "publisher": "用户材料",
      "period": "本轮确认",
      "url": "",
      "use": "日常活态经营、按周IP游园巡游/经审批街区游街、驻场演艺、可巡演节目、产业承接及权利安全门禁；不构成任何落地承诺"
    },
    "U04": {
      "label": "用户累计指令：日常活态经营与按周游街",
      "publisher": "用户材料",
      "period": "本轮累积澄清",
      "url": "",
      "use": "按周IP游园巡游、经审批街区游街、全年全国文旅游客吸引、文化传承激活与粤西产业承接；明确为对既有方案的增加，不替换既有内容"
    }
  },
  "assumptions": [
    "A01｜核心线下客群与活动宣传锁定粤西三市，不把大湾区等远途客源写入基本盘。",
    "A02｜股东侧以资源组织和治理投入为主，当前不预设现金注资义务；资源需登记、估值、交付和替代。",
    "A03｜文化中心是拟议联合共建方，联合发起、收益、权利和责任均须另行协商并形成书面文件。",
    "A04｜所谓政策盘活，指合规匹配、项目申报准备、部门协同议题和政策目标对齐，不代表补贴、批复或政策倾斜。",
    "A05｜所有人数、场地边界、节目、艺人、票价、成本、收入和权益均待场勘、许可、报价、需求测试和合同确认。",
    "A06｜500架、30万元专项成本池与6席各5万元来自用户草案；需以技术报价、审批、安全边界和合作伙伴尽调复核。",
    "A07｜无人机取消、气象不适航或审批变化时，必须由地面灯光、屏幕、音乐、合唱和倒数系统完成零点主体验。",
    "A08｜地方文化元素须由传承人、专业机构或权利人共同创作并取得授权，避免把非遗当作视觉贴纸。",
    "A09｜数据采集坚持自愿、最小化、目的限定和授权使用，不把观众数据作为默认可售资产。",
    "A10｜“海丝新航线·今夜归港”是2027年度文化创意篇章，不替代母IP，也不构成历史地位认定或官方授权。",
    "A11｜客群半径锁定粤西，文化叙事可以面向世界；国际表达只做双语数字内容与线上传播，不纳入线下客流基本盘。",
    "A12｜湛江文化中心是本届活动唯一拟议现场主场；茂名、阳江不设置同步点或分会场。‘三城联动’仅指拟议的长期互宣互送客机制，所有官方协同、渠道、交通服务和客源引导均以逐项书面确认为准。",
    "A13｜跨年旗舰的基本盘仍锁定粤西三市；全年非遗活态演艺线可面向全国文旅游客，但不把远程跨年客流、收入或政策支持写成保底承诺。",
    "A14｜按周IP游园巡游是全年线的明确运营方向；涉及街区游街、道路、广场、交通或特殊动态节目时，须在文化、权利、空间、安全、天气、场馆同意及属地许可逐项具备后实施。"
  ],
  "decks": {
    "A": {
      "name": "内部股东长期化与资源协同决策方案",
      "audience": "内部股东与核心决策层",
      "purpose": "决定是否把跨年做成长期城市文化IP、如何组织非现金资源、如何引入外部资金并设置治理与止损边界",
      "slides": [
        {
          "id": "A01",
          "type": "cover",
          "kicker": "INTERNAL DECISION / v7.0",
          "title": "潮耀港城·光启新年",
          "claim": "2027文化篇章｜海丝新航线·今夜归港",
          "bullets": [
            "核心客群｜湛江本地·茂名·阳江",
            "年度支点｜2027跨年旗舰",
            "内部命题｜资源兑现、外部融资、治理止损",
            "创意声明｜年度文化表达，不替代母IP或构成历史认定"
          ],
          "visual": "venue",
          "source_ids": []
        },
        {
          "id": "A02",
          "type": "statement",
          "kicker": "01 / THE REAL DECISION",
          "title": "今天要投的不是一晚热闹，而是一项长期组织能力",
          "claim": "股东无需先承诺现金；必须先确认是否愿意共同搭建城市级资源网络。",
          "bullets": [
            "同意：进入有限成本的可行性验证，不等于批准整场执行",
            "不同意：停止对外承诺，不消耗场馆与政府协同信用",
            "待定：只保留资料研究，不进入供应商和伙伴锁定"
          ],
          "visual": "section",
          "source_ids": []
        },
        {
          "id": "A03",
          "type": "metrics",
          "kicker": "02 / REGION LOCK",
          "title": "一个主场，三市客群",
          "claim": "超出粤西不纳入保守客流模型；传播可以有外溢，但经营不依赖远途高铁客。",
          "metrics": [
            [
              "3城",
              "湛江·茂名·阳江"
            ],
            [
              "1主场",
              "湛江文化中心"
            ],
            [
              "0依赖",
              "不以大湾区长途客为基本盘"
            ]
          ],
          "bullets": [
            "粤西是可反复经营的共同生活圈",
            "三市以拟议互宣互送客机制形成长期协作，不同步办节",
            "香港与一线城市只借玩法，不借客群假设"
          ],
          "source_ids": [
            "S10",
            "S11",
            "S27",
            "S28"
          ]
        },
        {
          "id": "A04",
          "type": "metrics",
          "kicker": "03 / MARKET REALITY",
          "title": "经济在修复，消费决策仍然谨慎",
          "claim": "2026年上半年湛江社零同比下降2.4%，活动不能靠高票价和乐观售罄自我说服。",
          "metrics": [
            [
              "3952.9亿",
              "2025年湛江GDP"
            ],
            [
              "-2.4%",
              "2026上半年社零"
            ],
            [
              "+5.9%",
              "2026上半年居民收入"
            ]
          ],
          "bullets": [
            "跨年应提供高情绪价值与清晰服务保障",
            "资金结构要以活动前可用现金为准",
            "所有扩容建立在预售、场地和审批证据上"
          ],
          "source_ids": [
            "S01",
            "S02",
            "S03"
          ]
        },
        {
          "id": "A05",
          "type": "feature",
          "kicker": "04 / STRATEGIC PIVOT",
          "title": "一夜首秀，365天共创",
          "claim": "跨年是启动器；年度文化篇章是内容引擎，全年平台负责持续经营。",
          "bullets": [
            "母IP保持不变，每年以一个地域文化篇章更新表达",
            "2027以“启航—远行—归港—光启新年”组织公共记忆",
            "季度场景验证文化、科技、消费与伙伴产品",
            "年度复盘沉淀场地模型、伙伴网络、内容权利和供应商等级"
          ],
          "visual": "sponsor",
          "source_ids": [
            "U02",
            "S24"
          ]
        },
        {
          "id": "A06",
          "type": "table",
          "kicker": "05 / IP ARCHITECTURE",
          "title": "母IP、旗舰、年度篇章与子项目各有职责",
          "claim": "海丝是2027内容引擎，不是另起一个活动名称。",
          "table": {
            "headers": [
              "层级",
              "名称",
              "经营作用"
            ],
            "rows": [
              [
                "母IP",
                "潮耀港城",
                "年度城市文化与潮流内容总品牌"
              ],
              [
                "年度旗舰",
                "光启新年",
                "每年跨年夜的公众主场"
              ],
              [
                "2027文化篇章",
                "海丝新航线·今夜归港",
                "把海丝母体转译为出发、归港与再启航"
              ],
              [
                "付费产品",
                "潮耀电音现场",
                "青年音乐、社交与票务核心"
              ],
              [
                "全年平台",
                "港城未来场景实验室",
                "季度共创、场景首发与伙伴续约"
              ]
            ]
          },
          "bullets": [
            "子项目｜光影港城·逐梦新年500架无人机跨年光影秀",
            "三市协作聚焦拟议互宣互送客，不建设跨城分会场"
          ],
          "source_ids": [
            "S24",
            "S27",
            "S28"
          ]
        },
        {
          "id": "A07",
          "type": "table",
          "kicker": "06 / COALITION",
          "title": "跨年只是四方建立协作机制的第一件事",
          "claim": "政府部门、场馆、协会、资本各取所需，但必须把公共权力与商业权益分开。",
          "table": {
            "headers": [
              "参与方",
              "核心收益",
              "不可越界"
            ],
            "rows": [
              [
                "文旅体主管部门",
                "公共文化、城市品牌、消费与安全治理",
                "不承诺批复、补贴或定向政策"
              ],
              [
                "湛江文化中心",
                "人流、地标影响、年度运营与内容资产",
                "资产安全和公共服务不让位于商业"
              ],
              [
                "湛江广告协会",
                "产业组织、客户网络、内容与传播协同",
                "不替代项目公司承担无限责任"
              ],
              [
                "战略资金伙伴",
                "全年场景、区域网络与合作机会管线",
                "不购买公共资源排他权"
              ],
              [
                "项目运营主体",
                "执行、数据、交付和风险闭环",
                "接受透明账本与审计"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S05",
            "S08",
            "U02"
          ]
        },
        {
          "id": "A08",
          "type": "statement",
          "kicker": "07 / SHAREHOLDER ROLE",
          "title": "股东不先出钱，也不能只挂名",
          "claim": "股东侧以资源组织和治理投入为主，每项资源都要可登记、可兑现、可替代。",
          "bullets": [
            "关系资源：能否形成正式会面、材料流转与明确结论",
            "客户资源：能否转化为尽调通过的合作意向与回款计划",
            "媒体资源：能否形成可核验的渠道、内容和排期",
            "供应链资源：能否形成合格报价、履约担保和备选方案",
            "治理资源：能否承担决策、监督、冲突处理与止损责任"
          ],
          "visual": "section",
          "source_ids": []
        },
        {
          "id": "A09",
          "type": "table",
          "kicker": "08 / RESOURCE LEDGER",
          "title": "把“我有资源”改成一张可追责的资源账",
          "claim": "资源没有责任人、截止日、估值方法和替代方案，就不能计入项目资本。",
          "table": {
            "headers": [
              "资源项",
              "交付证据",
              "内部Owner",
              "未兑现处理"
            ],
            "rows": [
              [
                "政府与行业协同",
                "会议纪要/材料回执/合规意见",
                "待股东会指定",
                "不纳入政策进度"
              ],
              [
                "场馆合作",
                "联合踏勘/界面清单/合作要点",
                "待股东会指定",
                "切换规模或场地"
              ],
              [
                "战略伙伴",
                "意向函/尽调/付款节点",
                "待股东会指定",
                "缩盘并暂停锁定支出"
              ],
              [
                "媒体传播",
                "排期/版位/内容验收口径",
                "待股东会指定",
                "改为可采购渠道"
              ],
              [
                "供应链",
                "两家以上报价/资质/备份",
                "待股东会指定",
                "不得签不可退大额订金"
              ]
            ]
          },
          "bullets": [
            "账本只登记可验证交付，不登记模糊人脉",
            "资源估值不等于会计出资，合同责任另行界定"
          ],
          "source_ids": []
        },
        {
          "id": "A10",
          "type": "split",
          "kicker": "09 / YUEXI AUDIENCE",
          "title": "一座主场，三城客源",
          "claim": "湛江文化中心承载全部现场体验；茂名、阳江是重点客源市场，不是同步活动节点。",
          "bullets": [
            "湛江｜本地主场居民、青年、家庭及企业客群",
            "茂名｜‘山海并茂·跨城来电’拟议邀约",
            "阳江｜滨海生活、制造业员工与文化社群邀约",
            "长期机制｜建议推动节庆信息互推、服务信息互换与客源引导",
            "当前边界｜所有部门支持、渠道、交通产品和客源量待书面确认"
          ],
          "visual": "venue",
          "source_ids": [
            "S10",
            "S11",
            "S26",
            "S27",
            "S28"
          ]
        },
        {
          "id": "A11",
          "type": "table",
          "kicker": "10 / CULTURAL MOTHER SOURCE",
          "title": "海丝不是古装布景，而是一条“出发与归港”的情绪线",
          "claim": "海，是粤西人出发的方向，也是跨年夜共同归港的情绪坐标。",
          "table": {
            "headers": [
              "文化母体",
              "当代转译",
              "核验门槛"
            ],
            "rows": [
              [
                "徐闻古港与海丝",
                "航线、帆影、海上坐标与启航信号",
                "只用“始发港之一”等审慎口径"
              ],
              [
                "港湾与城市建设者",
                "船笛、港口节拍、城市灯火与归港画面",
                "声音、设施和人物权利审查"
              ],
              [
                "雷州声音与非遗",
                "唱腔、鼓点、队形进入电音与光影",
                "传承人/权利人共创授权"
              ],
              [
                "粤西跨城赴约",
                "来自三地观众的授权祝福、城市家书与重新出发",
                "不借年例或农历返乡情绪包装公历跨年"
              ],
              [
                "线上对外表达",
                "双语明信片、短片、字幕与直播切片",
                "翻译、渠道与使用期限核验"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S12",
            "S24",
            "S27",
            "S28"
          ]
        },
        {
          "id": "A12",
          "type": "timeline",
          "kicker": "11 / SIGNATURE RITUAL",
          "title": "零点前180秒：从海丝启航，到今夜归港",
          "claim": "无人机只是天空层；地面灯光、音乐、合唱与屏幕必须独立完成仪式。",
          "bullets": [
            "23:57｜潮起启航：帆影、船笛与古港坐标唤醒海上路径",
            "23:58｜海丝新航：光线沿航路远行，连接当代港城与建设者",
            "23:59｜粤西共赴：来自湛江、茂名、阳江观众的授权祝福汇入主场",
            "23:59:50｜今夜归港：海上光路回到文化中心与观众心愿",
            "00:00｜光启新年：2027主画面、全场合唱与新一程启航",
            "00:01｜鲜美第一口：合规餐饮与票根伙伴承接新年消费"
          ],
          "source_ids": [
            "S07",
            "S09",
            "S12",
            "S20",
            "S21",
            "S22",
            "S24"
          ]
        },
        {
          "id": "A13",
          "type": "timeline",
          "kicker": "12 / EVENT SYSTEM",
          "title": "跨年旗舰由现场六层与线上内容共同托底",
          "claim": "客群锁定粤西；双语数字内容负责对外表达，不承担线下客流目标。",
          "bullets": [
            "T-7至T-1｜粤西跨年护照、交通服务与数字明信片上线",
            "18:00-21:00｜城市共创市集、本地音乐与人群渐进到场",
            "21:00-23:30｜潮耀电音现场、伙伴场景与粤西客群欢迎互动",
            "23:30-00:05｜今夜归港零点仪式与500架无人机子项目",
            "00:05-00:30｜新年第一支舞与分区散场准备",
            "T+1至T+30｜票根消费、双语短片、伙伴交付与复盘"
          ],
          "source_ids": [
            "S16",
            "S20",
            "S21",
            "S22",
            "S24"
          ]
        },
        {
          "id": "A14",
          "type": "table",
          "kicker": "13 / 365-DAY PLATFORM",
          "title": "海丝篇章进入全年内容，不扩张成重资产综合体",
          "claim": "每季度验证一类轻资产场景，跨年负责年度汇总与公共发布。",
          "table": {
            "headers": [
              "季度",
              "建议场景",
              "可沉淀资产"
            ],
            "rows": [
              [
                "Q1",
                "跨年复盘+海丝史实与权利工作坊",
                "资料索引、风险清单、年度议题"
              ],
              [
                "Q2",
                "港城声音×非遗科技共创周",
                "授权声音、青年作品、教育内容"
              ],
              [
                "Q3",
                "海洋生活与数字航线内容实验",
                "场景原型、商户网络、双语内容"
              ],
              [
                "Q4",
                "粤西跨年共创季",
                "节目、票根、内容与伙伴交付总装"
              ]
            ]
          },
          "bullets": [
            "不新建永久设施，先以季度活动和临时场景验证",
            "国际表达仅做线上内容包，渠道和效果逐项确认"
          ],
          "source_ids": [
            "S05",
            "S06",
            "S13",
            "S24",
            "U02"
          ]
        },
        {
          "type": "statement",
          "kicker": "全年第二引擎 / YEAR-ROUND LINE",
          "title": "跨年是年度旗舰，全年非遗活态演艺是第二条运营线",
          "claim": "两条线共享“潮耀港城”母IP与文化资源，但分别核算、分别授权、分别报批、分别验收。",
          "bullets": [
            "“光启新年”继续专属于12月31日至1月1日跨年旗舰。",
            "“全年非遗活态演艺计划”负责周期性游园、驻场演艺、巡演产品研发与产业承接。",
            "跨年夜只选择已经通过验证的节目片段或年度成果进入旗舰。",
            "全年线不改变跨年主题、唯一主场及粤西客群边界。",
            "可巡演表示具备标准化复制能力，不表示已有巡演场次。"
          ],
          "visual": "venue",
          "source_ids": [
            "S12",
            "U03"
          ],
          "id": "A15"
        },
        {
          "type": "table",
          "kicker": "首年节奏 / WEEKLY MVP RHYTHM",
          "title": "把“按周游街”做成可持续的IP游园巡游产品",
          "claim": "“按周”是明确节奏，不是每周复制同一路线；以场馆游园为基础，经批准后再叠加街区游街段与定点高光。",
          "table": {
            "headers": [
              "产品",
              "首阶段边界",
              "放大条件"
            ],
            "rows": [
              [
                "按周IP游园巡游 / 经审批街区游街段",
                "每周一主题、一条短路线、两个定点高光；场馆游园与经批准街区段协同",
                "排期、文化/权利、空间、安全、天气与道路许可（如涉及）齐备"
              ],
              [
                "驻场演艺",
                "戏剧、木偶为叙事骨架，动态非遗作为高光",
                "样演、场馆、成本和观众反馈通过"
              ],
              [
                "可巡演节目",
                "精华版、标准版、扩展版及技术骑手",
                "完成异地测试、独立许可和真实订单验证"
              ],
              [
                "产业承接",
                "演出采购、传习工坊、研学、授权内容、企业共创与粤西产业服务承接",
                "每项单独授权、合同、预算和验收"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S12",
            "U03",
            "U04"
          ],
          "id": "A16"
        },
        {
          "id": "A16X",
          "type": "timeline",
          "kicker": "周频机制 / WEEKLY RHYTHM",
          "title": "每周一主题、日常可运营、季度可巡演",
          "claim": "借鉴迪士尼的“角色—仪式—路线—打卡”游园机制，与千古情的“地域叙事—驻场—巡演”产品化方法；只借鉴方法，不复制任何IP、节目或商业条款。",
          "bullets": [
            "日常：传习、排练开放、数字互动、文创、研学与“鲜美湛江”等服务承接，激活传承人与城市产业的日常连接。",
            "每周：一条主题线、一支主角队伍、两处定点高光和一次可收集的城市印记；场馆游园为基础，街区游街段逐项报批。",
            "首个4周：先用可复盘的短路线测试内容、客流组织、停留时长、服务转化、投诉与成本，再调整下一周期。",
            "季度：把通过验证的雷剧、南派粤剧、木偶戏等叙事模块与动态高光组合成驻场样演和可巡演节目包。",
            "全年：可面向全国文旅游客吸引力建设；不把远程跨年客流写入粤西基本盘，也不把全国客源写成已实现结果。"
          ],
          "source_ids": [
            "S12",
            "U03",
            "U04"
          ]
        },
        {
          "type": "split",
          "kicker": "内容库 / CULTURAL LIBRARY",
          "title": "七项非遗先进入内容库，再按条件进入节目",
          "claim": "每期只选经授权且适配场景的组合，不设置“七项全部登场”指标。",
          "bullets": [
            "内容库：湛江人龙舞、遂溪醒狮、吴川飘色、湛江傩舞、雷剧、吴川粤剧南派艺术、湛江木偶戏。",
            "戏剧叙事组：雷剧、南派粤剧、木偶戏；核验剧本、曲谱、编导、表演、录播和传播权。",
            "动态高光组：人龙舞、醒狮；核验专业团队、地面与器械、缓冲区、彩排、医疗和熔断条件。",
            "谨慎限定组：吴川飘色、湛江傩舞；分别核验高空结构、未成年人保护，以及仪式语境、禁忌、拍摄和商业转译边界。",
            "日常由雷剧、南派粤剧、木偶戏等低风险叙事模块支撑；人龙舞、醒狮等动态高光按周进入已批准场次。",
            "文化底册、权利底账、安全底账、订单与成本证据任一不过门，不进入全年排期。"
          ],
          "visual": "section",
          "source_ids": [
            "S12",
            "U03",
            "U04"
          ],
          "id": "A17"
        },
        {
          "id": "A18",
          "type": "table",
          "kicker": "14 / POLICY TASK MAP",
          "title": "政策不是口号，要拆成可办理的任务包",
          "claim": "每一条政策方向只对应“可做什么、找谁确认、拿什么证据”，不写成资金承诺。",
          "table": {
            "headers": [
              "政策方向",
              "项目动作",
              "证据/边界"
            ],
            "rows": [
              [
                "公共文化与文化中心运营",
                "设计公益内容和商业演出协同",
                "场馆书面界面与主管部门意见"
              ],
              [
                "夜间消费与票根经济",
                "联动餐饮、住宿、交通、景区和商圈",
                "商户清单、核销规则与数据协议"
              ],
              [
                "数字/AI场景",
                "季度场景实验和互动内容",
                "技术安全、内容审核、个人信息最小化"
              ],
              [
                "非遗与城市品牌",
                "传承人共创、鲜美湛江内容体系",
                "授权、文化审核与品牌规范"
              ],
              [
                "低空与无人机",
                "建立飞行、气象、隔离和替代方案",
                "正式许可、供应商资质与Go/No-Go"
              ]
            ]
          },
          "bullets": [
            "预算条目和奖补政策只作为公开背景，不推定本项目可获得",
            "先做政策适配说明，再决定是否申报具体项目"
          ],
          "source_ids": [
            "S04",
            "S05",
            "S06",
            "S13",
            "S14",
            "S15",
            "S16",
            "S19"
          ]
        },
        {
          "id": "A19",
          "type": "timeline",
          "kicker": "15 / THREE-YEAR ROADMAP",
          "title": "三年只做三件事：站住、复用、扩散",
          "claim": "不承诺一次成功就复制全国，先把粤西的组织与内容做深。",
          "bullets": [
            "2026 H2｜组建共建联盟、完成场勘、许可路径、需求测试与报价",
            "2027跨年｜首届旗舰试办，验证安全、场馆、票务、伙伴和内容系统",
            "2027全年｜四个季度场景活动，形成续约和新项目机会管线",
            "2028｜跨年产品迭代，经协议确认的互宣、票根与客源服务网络常态化",
            "2029｜在不稀释主场的前提下，输出标准、内容联名或区域协作",
            "每年2月｜由证据决定续办、缩盘、暂停或升级"
          ],
          "source_ids": [
            "S27",
            "S28",
            "S29"
          ]
        },
        {
          "id": "A20",
          "type": "table",
          "kicker": "16 / BUSINESS MODEL",
          "title": "收入要多元，权利边界要更清楚",
          "claim": "不把政策资金、应收赞助或股东资源估值当作活动前现金。",
          "table": {
            "headers": [
              "引擎",
              "收入/价值来源",
              "闸门"
            ],
            "rows": [
              [
                "票务与体验",
                "电音现场、套票、企业接待",
                "容量、票价测试、退款与阵容风险"
              ],
              [
                "年度共建伙伴",
                "全年场景席位、内容共创、企业激活",
                "合同、回款、权益可交付性"
              ],
              [
                "票根与商户联动",
                "核销合作、联合营销、服务组合",
                "数据口径、消费者权益与结算"
              ],
              [
                "公共文化协同",
                "公益内容、城市品牌与公共服务价值",
                "不能折算为可自由支配现金"
              ],
              [
                "内容与方法资产",
                "授权素材、运营标准和复盘能力",
                "版权、隐私与跨年后的使用边界"
              ]
            ]
          },
          "bullets": [
            "最终预算以两家以上有效报价和正式场地条件为基础",
            "先锁资金来源，再锁不可退成本"
          ],
          "source_ids": []
        },
        {
          "id": "A21",
          "type": "feature",
          "kicker": "17 / FUNDING BOUNDARY",
          "title": "外部资金办活动，股东资源建平台",
          "claim": "这是建议的责任切分，不是对任何一方的既定承诺。",
          "bullets": [
            "股东会｜批准验证预算上限、资源清单和关键谈判边界",
            "项目公司/承办主体｜合同、收支、采购、交付和责任承担",
            "战略资金伙伴｜按阶段投入，资金用途专账、里程碑放款",
            "场馆与公共机构｜在各自权责内提供场地、运营或公共价值协同",
            "不得用未落地关系资源替代履约保障",
            "重大合同、关联交易和预算变更进入决策委员会"
          ],
          "visual": "sponsor",
          "source_ids": []
        },
        {
          "id": "A22",
          "type": "table",
          "kicker": "18 / GOVERNANCE",
          "title": "一个理事会、一个PMO、四本账",
          "claim": "长期绑定靠透明治理，不靠模糊承诺。",
          "table": {
            "headers": [
              "治理工具",
              "记录内容",
              "谁可查看"
            ],
            "rows": [
              [
                "年度共创理事会",
                "战略议题、年度日历、重大合作边界",
                "按章程确定的共建方"
              ],
              [
                "项目执行办公室PMO",
                "进度、风险、合同接口和变更",
                "项目授权团队"
              ],
              [
                "公共价值账",
                "公益场次、城市内容、服务与传播",
                "相关公共与场馆方"
              ],
              [
                "项目资金账",
                "预算、回款、支出、应收和结算",
                "投资与授权监督方"
              ],
              [
                "伙伴权益账",
                "每项权益、证据、补偿和到期日",
                "对应伙伴与项目方"
              ],
              [
                "安全审批账",
                "许可、演练、风险阈值和现场事件",
                "主管、场馆和责任主体"
              ]
            ]
          },
          "bullets": [],
          "source_ids": []
        },
        {
          "id": "A23",
          "type": "table",
          "kicker": "19 / RISK GATES",
          "title": "先设置停止条件，再谈宏大愿景",
          "claim": "关键证据不过门，就缩盘、延后或停止；不能靠最后阶段加钱补时间。",
          "table": {
            "headers": [
              "风险门",
              "通过证据",
              "未通过动作"
            ],
            "rows": [
              [
                "场地与容量",
                "联合踏勘、有效面积、动线和设备界面",
                "缩小售票区或改期"
              ],
              [
                "许可与安全",
                "许可矩阵、主管预沟通、申请材料可用",
                "不公开售票、不锁定高额不可退成本"
              ],
              [
                "资金与回款",
                "阶段资金到账、现金流覆盖关键订金",
                "缩盘或暂停签约"
              ],
              [
                "供应链",
                "资质、报价、履约与备份供应商",
                "替换或取消高风险模块"
              ],
              [
                "市场需求",
                "粤西意向测试、预售节奏与伙伴尽调",
                "调整产品、价格与规模"
              ],
              [
                "气象与无人机",
                "量化阈值、飞行许可和地面替代台本",
                "取消飞行但保留零点仪式"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S18",
            "S19"
          ]
        },
        {
          "id": "A24",
          "type": "timeline",
          "kicker": "20 / FIRST 30 DAYS",
          "title": "未来30天只购买证据，不购买规模",
          "claim": "把海丝史实、文化权利与双语表达纳入验证，再提交完整执行预算。",
          "bullets": [
            "D1-D3｜冻结品牌层级、资源清单、验证预算上限与禁区",
            "D4-D10｜文化中心联合踏勘；建立空间、设备、运营与结算界面",
            "D5-D15｜主管部门许可路径预沟通；形成政策任务图和材料清单",
            "D7-D18｜完成海丝史实、文化顾问、非遗/音乐/地图权利核验",
            "D10-D25｜茂名、阳江需求测试、有关部门书面沟通结论、双语内容样片与首批伙伴尽调",
            "D26-D30｜用证据更新规模、现金流、风险门并提交下一次决议"
          ],
          "source_ids": [
            "S18",
            "S19",
            "S24",
            "S27",
            "S28"
          ]
        },
        {
          "id": "A25",
          "type": "closing",
          "kicker": "SHAREHOLDER RESOLUTION",
          "title": "建议通过：有限验证，不通过：整场执行",
          "claim": "先授权PMO取得真实场地、许可、报价、需求与资金证据；未过闸门不进入大额承诺。",
          "bullets": [
            "决议一｜确认“粤西年度跨年主场+全年共建平台”方向",
            "决议二｜确认股东资源投入清单与责任人",
            "决议三｜批准30天验证预算上限与谈判权限",
            "决议四｜设定下一次Go/No-Go日期与停止条件"
          ],
          "visual": "closing",
          "source_ids": []
        }
      ]
    },
    "B": {
      "name": "湛江文化中心联合共建与年度运营合作方案",
      "audience": "湛江文化中心管理与运营决策团队",
      "purpose": "把跨年从一次场租项目转为兼顾公共文化、城市影响、经营转化与资产安全的年度共建机制",
      "slides": [
        {
          "id": "B01",
          "type": "cover",
          "kicker": "VENUE CO-CREATION / v7.0",
          "title": "让文化中心成为粤西新年的第一束光",
          "claim": "2027文化篇章｜海丝新航线·今夜归港",
          "bullets": [
            "湛江唯一现场主场",
            "三城互宣互送客机制（拟议）",
            "联合共建须待书面确认",
            "创意篇章不构成历史认定"
          ],
          "visual": "venue",
          "source_ids": []
        },
        {
          "id": "B02",
          "type": "metrics",
          "kicker": "01 / THREE OUTCOMES",
          "title": "一场跨年，为场馆带来三类长期回报",
          "claim": "公众来到这里、城市记住这里、合作伙伴全年继续回到这里。",
          "metrics": [
            [
              "人流",
              "形成可管理的年度到访峰值"
            ],
            [
              "影响",
              "建立粤西跨年地标心智"
            ],
            [
              "运营",
              "导入季度内容与商业合作"
            ]
          ],
          "bullets": [
            "所有规模以场地有效容量和许可为准",
            "不以虚高曝光替代场馆真实价值"
          ],
          "source_ids": []
        },
        {
          "id": "B03",
          "type": "statement",
          "kicker": "02 / PARTNERSHIP RESET",
          "title": "拟议联合共建方，不是被动房东",
          "claim": "联合品牌、公共价值、空间秩序、资产保护与经营结果须协商并书面确认。",
          "bullets": [
            "场馆保留安全、资产、内容与公共服务底线",
            "项目方承担专业执行、供应商与交付责任",
            "重大变更共同评审，避免活动日多头指挥",
            "未签合作文件前，不对外使用联合发起或主办口径"
          ],
          "visual": "venue",
          "source_ids": []
        },
        {
          "id": "B04",
          "type": "metrics",
          "kicker": "03 / OPENING WINDOW",
          "title": "2026是文化中心建立运营心智的关键窗口",
          "claim": "公开预算资料显示年度运营同时包含公益与商业演出目标；跨年可成为连接两者的旗舰场景。",
          "metrics": [
            [
              "10场",
              "公开资料中的公益演出目标"
            ],
            [
              "20场",
              "公开资料中的商业演出目标"
            ],
            [
              "30场",
              "合计运营目标语境"
            ]
          ],
          "bullets": [
            "以上是公开运营背景，不代表本项目已获得预算或场次",
            "跨年项目需单独走合作、审批、合同和安全程序"
          ],
          "source_ids": [
            "S04"
          ]
        },
        {
          "id": "B05",
          "type": "split",
          "kicker": "04 / REGIONAL CATCHMENT",
          "title": "把文化中心打造为粤西跨年赴约目的地",
          "claim": "湛江文化中心是唯一现场主场；茂名、阳江作为重点客源市场，建议通过互宣互送客机制向湛江集中。",
          "bullets": [
            "湛江｜场馆只承接湛江现场活动与本地主场客群",
            "茂名｜‘山海并茂·跨城来电’面向青年、情侣好友与企业客群",
            "阳江｜滨海生活、制造业员工与文化社群邀约",
            "外市支持｜拟争取活动信息、出行服务、文旅内容和客源引导",
            "确认边界｜未获书面确认，不列部门名称、Logo、排期或客流贡献"
          ],
          "visual": "venue",
          "source_ids": [
            "S10",
            "S11",
            "S17",
            "S26",
            "S27",
            "S28",
            "S29"
          ]
        },
        {
          "id": "B06",
          "type": "table",
          "kicker": "05 / PUBLIC VALUE",
          "title": "公共价值不是免费开放，而是可设计、可核量、可报告",
          "claim": "公益内容、公共观演和城市仪式都必须与安全容量、服务标准同时成立。",
          "table": {
            "headers": [
              "公共价值模块",
              "建议交付",
              "衡量方式"
            ],
            "rows": [
              [
                "城市零点仪式",
                "不被单一品牌占据的倒数与祝福",
                "准点率、内容审查、公众反馈"
              ],
              [
                "粤西来客共鸣",
                "传承人、青年和来自三地观众的授权内容进入节目",
                "授权数量、共创参与和内容质量"
              ],
              [
                "公共服务",
                "清晰交通、无障碍、医疗、失散与信息服务",
                "投诉、响应、无障碍检查"
              ],
              [
                "公益观演",
                "经核容量的独立公共区域或配套活动",
                "预约、峰值、人流与安全记录"
              ],
              [
                "城市传播",
                "场馆作为真实地标进入官方高光与复盘",
                "有效内容、媒体采用与素材归档"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S12",
            "S18"
          ]
        },
        {
          "id": "B07",
          "type": "table",
          "kicker": "06 / COMMON INTEREST",
          "title": "共同利益来自三本价值账，而不是一句“流量共享”",
          "claim": "场馆、项目和公众的收益可以并行，但必须事前写清。",
          "table": {
            "headers": [
              "价值账",
              "文化中心获得",
              "项目方承担"
            ],
            "rows": [
              [
                "场馆品牌",
                "年度旗舰、媒体内容、城市地标心智",
                "联合品牌规范、内容品质与复盘"
              ],
              [
                "运营经营",
                "空间与服务结算、后续活动机会",
                "真实客流、伙伴导入和履约"
              ],
              [
                "公共文化",
                "公益内容、非遗共创与市民服务",
                "资源组织、授权与安全交付"
              ],
              [
                "资产安全",
                "场地边界、设备接口、复原标准",
                "踏勘、保护、押金/保险与验收"
              ],
              [
                "长期平台",
                "季度活动日历和共建伙伴网络",
                "PMO、项目管线与透明账本"
              ]
            ]
          },
          "bullets": [],
          "source_ids": []
        },
        {
          "id": "B08",
          "type": "table",
          "kicker": "07 / JOINT GOVERNANCE",
          "title": "联合委员会管边界，PMO管每天的事",
          "claim": "合作结构必须在活动前就能处理冲突、变更和紧急停机。",
          "table": {
            "headers": [
              "机制",
              "文化中心角色",
              "项目方角色"
            ],
            "rows": [
              [
                "联合决策委员会",
                "场馆、安全、品牌与公共价值审批",
                "预算、商业与项目交付提案"
              ],
              [
                "联合PMO",
                "运营、设备、档期和场内协调",
                "进度、供应商、许可和伙伴接口"
              ],
              [
                "现场指挥体系",
                "场馆运行与资产应急接口",
                "活动总控和专业分组指挥"
              ],
              [
                "变更委员会",
                "评估场地和安全影响",
                "提交成本、工期与替代方案"
              ],
              [
                "T+30复盘",
                "验收场馆价值与问题整改",
                "提交数据、结算、素材和改进计划"
              ]
            ]
          },
          "bullets": [
            "最终指挥权与法定责任按许可、合同和应急预案明确",
            "不得因联合品牌模糊各自责任"
          ],
          "source_ids": []
        },
        {
          "id": "B09",
          "type": "table",
          "kicker": "08 / PROGRAM SYSTEM",
          "title": "场馆承载的是一套年度内容系统",
          "claim": "长期母IP、年度篇章、现场产品和季度场景彼此分工。",
          "table": {
            "headers": [
              "内容单元",
              "场馆意义",
              "运营节奏"
            ],
            "rows": [
              [
                "潮耀港城",
                "长期城市文化母IP",
                "全年统一品牌资产"
              ],
              [
                "光启新年",
                "粤西年度跨年旗舰",
                "每年12月"
              ],
              [
                "海丝新航线·今夜归港",
                "2027文化创意篇章",
                "研究、共创、展映与零点呈现"
              ],
              [
                "潮耀电音现场",
                "青年付费产品",
                "跨年夜主舞台"
              ],
              [
                "港城未来场景实验室",
                "文化、科技、消费共创",
                "季度活动"
              ],
              [
                "粤西跨年护照",
                "场馆与城市消费连接器",
                "T-7至T+30"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S05",
            "S06",
            "S16",
            "S24",
            "U02"
          ]
        },
        {
          "id": "B10",
          "type": "timeline",
          "kicker": "09 / THE 180-SECOND RITUAL",
          "title": "文化中心完成一次“出发—归港—再启航”",
          "claim": "真实建筑、现场观众、粤西来客航线和天空共同完成今夜归港。",
          "bullets": [
            "潮起启航｜帆影、船笛和古港坐标从建筑声场出发",
            "海丝新航｜建筑立面与地面光脉呈现当代港城航路",
            "粤西共赴｜来自三地观众的授权祝福在湛江主场集中呈现",
            "今夜归港｜海上光路回到文化中心与现场人群",
            "光启新年｜无人机、建筑灯光、屏幕与合唱完成倒数",
            "静态回退｜任何飞行取消都不影响零点完整体验"
          ],
          "source_ids": [
            "S07",
            "S12",
            "S20",
            "S21",
            "S22",
            "S24"
          ]
        },
        {
          "id": "B11",
          "type": "table",
          "kicker": "10 / SPACE INTERFACE",
          "title": "先联合踏勘，再讨论售票人数与舞台效果",
          "claim": "所有功能区以有效面积、疏散、设备和场馆运营界面为起点。",
          "table": {
            "headers": [
              "空间模块",
              "需共同确认",
              "暂不承诺"
            ],
            "rows": [
              [
                "票务核心区",
                "有效面积、舞台朝向、出入口、厕所与无障碍",
                "容量与票数"
              ],
              [
                "公共观演/配套区",
                "预约方式、广播、医疗、围挡与退出",
                "无限开放"
              ],
              [
                "品牌与票根区",
                "电力、消防、食品、装卸与营业时间",
                "任意搭建"
              ],
              [
                "无人机起降区",
                "净空、隔离、通信、电磁与应急通道",
                "固定架次与飞行时长"
              ],
              [
                "后台与装卸",
                "车辆、荷载、保护、进退场和复原",
                "临时占用未确认空间"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S18",
            "S19"
          ]
        },
        {
          "id": "B12",
          "type": "table",
          "kicker": "11 / ASSET & SAFETY",
          "title": "场馆资产保护写进设计，不留到撤场验收",
          "claim": "结构、地面、设备、噪音、用电、消防和复原都要形成前后对照证据。",
          "table": {
            "headers": [
              "风险面",
              "前置控制",
              "交付证据"
            ],
            "rows": [
              [
                "建筑与地面",
                "荷载、锚固、保护层、禁入区",
                "进场前影像和撤场验收"
              ],
              [
                "舞台与临电",
                "图纸复核、资质、检测和备份",
                "报告、巡检与值守记录"
              ],
              [
                "消防与疏散",
                "容量、通道、广播、演练和封控阈值",
                "许可、演练与现场日志"
              ],
              [
                "噪音与周边",
                "声场设计、监测点和时段管理",
                "监测与投诉处置"
              ],
              [
                "保险与责任",
                "公众责任、设备、雇主与第三方责任",
                "保单、被保险人和免责边界"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S18"
          ]
        },
        {
          "id": "B13",
          "type": "timeline",
          "kicker": "12 / CROWD & MOBILITY",
          "title": "散场体验决定场馆口碑",
          "claim": "把00:00后的90分钟作为独立运营项目。",
          "bullets": [
            "到场前｜分时入场、交通建议、天气提示与禁限物清单",
            "高峰期｜票区、公共区与城市空间分开计数和广播",
            "零点前｜停止非必要换场，释放应急与医疗能力",
            "00:05起｜分区单向放行，公共区与票区错峰",
            "00:15起｜接驳、网约车、出租与步行路径分离",
            "T+1｜场地复原、失物招领、投诉闭环和周边影响复核"
          ],
          "source_ids": [
            "S18"
          ]
        },
        {
          "id": "B14",
          "type": "table",
          "kicker": "13 / ANNUAL CALENDAR",
          "title": "让海丝篇章成为场馆年度内容，不只是一晚舞美",
          "claim": "先以轻资产研究、共创与展映试验，再依据运营数据决定扩大。",
          "table": {
            "headers": [
              "时段",
              "共建内容",
              "场馆收益"
            ],
            "rows": [
              [
                "1-2月",
                "跨年复盘与年度伙伴会",
                "复盘报告、续约与项目管线"
              ],
              [
                "4-5月",
                "海丝史实×非遗科技共创周",
                "公共教育、青年参与与授权内容"
              ],
              [
                "7-8月",
                "港城声音与数字航线展映",
                "暑期到访、数字内容与双语素材"
              ],
              [
                "10-11月",
                "粤西跨年共创季",
                "三地客源宣传、票根商户与节目预热；渠道以书面确认为准"
              ],
              [
                "12月31日",
                "光启新年旗舰",
                "年度传播、人流与经营总汇演"
              ]
            ]
          },
          "bullets": [
            "活动频次须与场馆档期、人员和设备承载匹配",
            "季度项目独立评估，不自动打包成长期排他"
          ],
          "source_ids": [
            "S05",
            "S06",
            "S13",
            "S24",
            "S27",
            "S28",
            "U02"
          ]
        },
        {
          "type": "statement",
          "kicker": "场馆角色 / CIVIC PLATFORM",
          "title": "跨年旗舰与全年活态演艺，共用母IP但分别运行",
          "claim": "文化中心可成为全年内容的拟议共建平台，但每个项目仍须逐项确认。",
          "bullets": [
            "2027跨年仍以湛江文化中心为唯一拟议现场主场。",
            "全年计划以独立内容日历进入场馆，不自动形成长期驻场或排他合作。",
            "文化中心参与内容标准、公共价值、场地界面、资产保护和安全审查。",
            "每个项目分别确认档期、空间、服务、成本、结算、许可与责任。",
            "通过年度试点沉淀的成熟节目，才可进入下一次跨年旗舰。"
          ],
          "visual": "venue",
          "source_ids": [
            "S12",
            "U03"
          ],
          "id": "B15"
        },
        {
          "type": "table",
          "kicker": "场馆产品 / VENUE PRODUCTS",
          "title": "文化中心可承接“日常 + 按周巡游 + 驻场 + 巡演孵化 + 共创”五类产品",
          "claim": "公共文化、场地利用与项目经营必须在每个产品单元内分别定义；按周巡游以场馆游园为基础，街区段另行审批。",
          "table": {
            "headers": [
              "产品",
              "文化中心角色",
              "明确边界"
            ],
            "rows": [
              [
                "日常活态经营",
                "共创传习、排练开放、互动、研学、文创和服务界面",
                "档期、公益/经营、人员、数据和收入分别核算"
              ],
              [
                "按周IP游园巡游 / 经审批街区游街段",
                "共创场内路线、定点节目、公共服务与可回访体验",
                "街区、道路或广场段须逐项取得场馆/属地许可，不预设默认占用"
              ],
              [
                "驻场演艺",
                "提供拟议排练、舞台、运营和验收界面",
                "不预设独家、永久或全年排期"
              ],
              [
                "巡演孵化",
                "承担样演、技术验收和内容档案",
                "外地演出另行签约、许可和验收"
              ],
              [
                "教育、产业与巡演共创",
                "传习、研学、企业共创、授权内容与样演/巡演孵化",
                "公益与商业边界、数据及收入分别核算"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S12",
            "U03",
            "U04"
          ],
          "id": "B16"
        },
        {
          "id": "B16X",
          "type": "timeline",
          "kicker": "场馆周频运行 / WEEKLY VENUE RHYTHM",
          "title": "让每周巡游成为场馆可复购的公共文化节点",
          "claim": "文化中心提供真实舞台、秩序界面与客流服务；街区游街只在许可、天气、空间和安保条件完备时联动。",
          "bullets": [
            "平日：传习、排练开放、展陈、数字互动和研学，形成低扰动、可预约的场馆日常。",
            "每周：一条可控游园动线、两处定点高光、一个主题打卡，让市民形成周末再访理由。",
            "T+1复盘：场次、参与、服务、投诉、设备、文化表达与空间保护全部留痕；未达标即修改、降级或暂停。",
            "每月：通过验证的节目升级为驻场样演；文化中心保有档期、空间、服务、公共价值与资产保护的审查界面。",
            "全年：成熟节目进入跨年旗舰与外部巡演孵化；跨场馆合作、收入、权利与责任均另行书面确认。"
          ],
          "source_ids": [
            "S12",
            "U03",
            "U04"
          ]
        },
        {
          "type": "table",
          "kicker": "四重门 / FOUR GATES",
          "title": "常态化前必须通过文化、权利、空间、安全四重门",
          "claim": "飘色、人龙舞、高桩醒狮及涉及仪式语境的傩舞均执行专项门禁。",
          "table": {
            "headers": [
              "门禁",
              "必备证据",
              "未通过处理"
            ],
            "rows": [
              [
                "文化审查",
                "保护单位、传承人或专业顾问书面意见",
                "修改、降级或撤下模块"
              ],
              [
                "权利审查",
                "表演、改编、录播、肖像、音乐、传播授权",
                "不演出、不拍摄、不招商"
              ],
              [
                "空间安全",
                "承载、疏散、结构、器械、人群、天气、医疗方案",
                "改静态展示、换空间或停止"
              ],
              [
                "运营验证",
                "档期、人员、成本、观众反馈、复原和投诉机制",
                "保持单次试点，不进入常态日历"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S12",
            "U03"
          ],
          "id": "B17"
        },
        {
          "id": "B18",
          "type": "table",
          "kicker": "14 / TICKET-STUB LOOP",
          "title": "一张票根，把场馆人流送进城市，也把城市客流带回场馆",
          "claim": "票根联动以可核销、可统计、消费者看得懂为底线。",
          "table": {
            "headers": [
              "节点",
              "可联动对象",
              "数据边界"
            ],
            "rows": [
              [
                "到场前",
                "酒店、交通、餐饮和景区",
                "只收集完成服务所需信息"
              ],
              [
                "活动当晚",
                "场馆店铺、市集和周边商圈",
                "统一规则、明示优惠和结算"
              ],
              [
                "次日",
                "博物馆、美术馆、滨海与城市文化路线",
                "避免虚构联合权益"
              ],
              [
                "T+30",
                "复购、问卷和内容回看",
                "自愿授权、匿名统计、可撤回"
              ]
            ]
          },
          "bullets": [
            "省级票根政策可作为机制参考，不推定奖补可得",
            "文化中心可成为票根服务与城市内容的核心节点"
          ],
          "source_ids": [
            "S05",
            "S16"
          ]
        },
        {
          "id": "B19",
          "type": "feature",
          "kicker": "15 / CITY VISIBILITY",
          "title": "传播主角是场馆真实建筑，文化叙事必须经得起核验",
          "claim": "不用错误建筑、不制造虚假客流、不用“全国首个”透支公信力。",
          "bullets": [
            "主视觉只使用文化中心真实照片的经授权艺术化版本",
            "海丝史实、地图、译文与非遗内容须经权威资料或专家审核",
            "媒体分为自有、合作、付费、直播与二次转载五类口径",
            "双语数字内容只作线上对外表达，不暗示海外资源已落地",
            "联合署名、指导单位和领导出席须以正式确认稿为准"
          ],
          "visual": "venue",
          "source_ids": [
            "S24"
          ]
        },
        {
          "id": "B20",
          "type": "table",
          "kicker": "16 / BENEFIT & SETTLEMENT",
          "title": "利益共同体需要一张看得懂的结算表",
          "claim": "共同收益不等于共同背负不清晰的成本和风险。",
          "table": {
            "headers": [
              "项目",
              "建议写法",
              "需协商变量"
            ],
            "rows": [
              [
                "场地与服务",
                "明确空间、时段、人员、设备和税费",
                "固定/浮动/组合结算"
              ],
              [
                "票务与商户",
                "明确核销、平台费、退票和分账口径",
                "结算周期与坏账责任"
              ],
              [
                "联合招商",
                "明确可售权益、审核权和履约方",
                "收入归属与冲突品类"
              ],
              [
                "公共内容",
                "明确场次、容量、传播和服务标准",
                "成本承担与验收"
              ],
              [
                "全年项目",
                "逐项立项或框架下年度确认",
                "优先协商权而非永久排他"
              ]
            ]
          },
          "bullets": [
            "建议采用1+1+1续约或三年框架、逐年确认",
            "所有金额在场勘、报价与法务审核后进入正式条款"
          ],
          "source_ids": []
        },
        {
          "id": "B21",
          "type": "table",
          "kicker": "17 / RACI",
          "title": "谁负责、谁批准、谁协作，必须能落到名字",
          "claim": "最终RACI需随许可、合同和现场指挥体系一起冻结。",
          "table": {
            "headers": [
              "工作包",
              "文化中心",
              "项目方",
              "共同"
            ],
            "rows": [
              [
                "空间与资产",
                "批准/运营接口",
                "设计/保护/复原",
                "联合踏勘与验收"
              ],
              [
                "内容与品牌",
                "场馆规范审核",
                "节目制作与伙伴交付",
                "城市公共内容评审"
              ],
              [
                "安全与许可",
                "场馆条件与应急接口",
                "申报材料和专业执行",
                "演练与Go/No-Go"
              ],
              [
                "票务与人流",
                "场馆服务界面",
                "系统、客服和计数",
                "容量与散场决策"
              ],
              [
                "结算与复盘",
                "场馆验收与数据接口",
                "财务、报告和素材归档",
                "T+30联合复盘"
              ]
            ]
          },
          "bullets": [],
          "source_ids": []
        },
        {
          "id": "B22",
          "type": "table",
          "kicker": "18 / CO-DESIGN CONDITIONS",
          "title": "建议先谈清五个条件，再谈舞美和阵容",
          "claim": "条件明确，双方才可能成为真正的长期伙伴。",
          "table": {
            "headers": [
              "议题",
              "文化中心需提供",
              "项目方需提交"
            ],
            "rows": [
              [
                "可用界面",
                "空间、档期、设备、人员和禁限清单",
                "初步总图、技术需求与保护方案"
              ],
              [
                "合作模式",
                "联合品牌、服务与结算偏好",
                "角色、权益、预算和责任草案"
              ],
              [
                "安全路径",
                "场馆应急、消防与主管接口",
                "许可矩阵、安保交通与气象机制"
              ],
              [
                "区域互宣",
                "经审批可用的场馆与城市公共信息",
                "三地传播素材包、书面确认清单与市场化备选渠道"
              ],
              [
                "评估方式",
                "场馆KPI与验收标准",
                "数据、素材、结算和复盘模板"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S27",
            "S28"
          ]
        },
        {
          "id": "B23",
          "type": "closing",
          "kicker": "NEXT STEP / JOINT WORKSHOP",
          "title": "建议启动一次联合踏勘 + 一次合作条款工作坊",
          "claim": "用真实空间、真实运营条件和双方价值账，形成可签署的合作要点。",
          "bullets": [
            "场馆资料包｜空间、档期、设备、服务、资产与限制",
            "项目资料包｜内容架构、初步总图、许可矩阵、预算框架",
            "共同产出｜边界清单、RACI、结算口径、区域互宣确认清单与下一节点",
            "未取得书面确认，不对外列任何外市部门名称、Logo、排期或客流承诺"
          ],
          "visual": "closing",
          "source_ids": []
        }
      ]
    },
    "C": {
      "name": "战略出资与年度共建伙伴方案",
      "audience": "实际出资的战略资金伙伴与长期产业合作方",
      "purpose": "用年度场景席位、区域合作网络和透明资金机制，替代一次性广告位招商",
      "slides": [
        {
          "id": "C01",
          "type": "cover",
          "kicker": "STRATEGIC CAPITAL & CO-BUILDING / v7.0",
          "title": "不是赞助一场晚会，而是共同进入粤西年度场景",
          "claim": "2027文化篇章｜海丝新航线·今夜归港",
          "bullets": [
            "区域｜只做粤西基本盘",
            "周期｜跨年首秀+全年场景",
            "机制｜资金透明+权益可验+进退有门",
            "表达｜双语线上内容，不承诺全球线下获客"
          ],
          "visual": "sponsor",
          "source_ids": []
        },
        {
          "id": "C02",
          "type": "statement",
          "kicker": "01 / BEYOND MEDIA BUY",
          "title": "2026年的企业，不缺一次曝光，缺的是可持续发生合作的场景",
          "claim": "广告位可以买到注意力；长期共建席位要回答客户、员工、内容、技术与项目机会如何被持续激活。",
          "bullets": [
            "不把Logo面积当作核心产品",
            "不承诺政策倾斜、公共资源排他或保底回报",
            "不要求伙伴为无法验收的“声量”买单",
            "每一项权益都绑定场景、时间、证据、替代和到期日"
          ],
          "visual": "section",
          "source_ids": []
        },
        {
          "id": "C03",
          "type": "feature",
          "kicker": "02 / INVESTMENT THESIS",
          "title": "一个公开支点，连接本地经营与线上对外表达",
          "claim": "跨年夜建立区域信任，全年平台把信任转化为项目、内容与合作。",
          "bullets": [
            "城市价值｜粤西共同的新年仪式与地域文化内容",
            "场馆价值｜年度旗舰、人流与季度运营项目",
            "企业价值｜客户接待、员工激活、场景验证与内容资产",
            "线上价值｜双语短片、数字明信片与可授权内容包",
            "资本纪律｜里程碑放款、专账用途、权益审计与退出机制"
          ],
          "visual": "sponsor",
          "source_ids": [
            "S24",
            "U02"
          ]
        },
        {
          "id": "C04",
          "type": "table",
          "kicker": "03 / STAKEHOLDER COALITION",
          "title": "合作不是围着投资人转，而是让每一方都有可验证收益",
          "claim": "公共部门、场馆、协会和资本的权利不能互相代售。",
          "table": {
            "headers": [
              "参与方",
              "贡献",
              "合作伙伴可获得的连接"
            ],
            "rows": [
              [
                "文旅体主管部门",
                "政策目标、公共价值和安全治理接口",
                "合规议题协同与项目申报准备，不含批复承诺"
              ],
              [
                "湛江文化中心",
                "真实场景、运营能力和地标影响",
                "经书面授权的场景共创与客户活动"
              ],
              [
                "湛江广告协会",
                "区域企业、传播与行业组织网络",
                "伙伴招募、内容协同和本地服务连接"
              ],
              [
                "战略资金伙伴",
                "资金、技术、渠道和产业资源",
                "年度席位、共创项目与后续合作优先洽谈"
              ],
              [
                "项目运营主体",
                "合同、交付、数据和风险管理",
                "透明账本、权益证据和复盘机制"
              ]
            ]
          },
          "bullets": [],
          "source_ids": []
        },
        {
          "id": "C05",
          "type": "table",
          "kicker": "04 / POLICY-READY, NOT POLICY-PROMISED",
          "title": "企业得到的是政策议题的合规参与能力，不是“关系通道”",
          "claim": "政策价值表现为更懂方向、更早准备、更规范协同。",
          "table": {
            "headers": [
              "政策议题",
              "可共创动作",
              "明确边界"
            ],
            "rows": [
              [
                "夜间消费",
                "票根护照、商户联动、餐饮与住宿服务",
                "不保证奖补或入选"
              ],
              [
                "文化科技",
                "AI/XR互动、数字内容和季度场景测试",
                "需内容、数据与技术安全审核"
              ],
              [
                "非遗活化",
                "传承人共创、青年创作和城市内容",
                "不得擅自商业化文化符号"
              ],
              [
                "城市品牌",
                "鲜美湛江、海洋与红树林叙事",
                "遵守城市品牌和联合署名规范"
              ],
              [
                "低空场景",
                "500架无人机表演与安全运营",
                "许可、气象和飞行安全优先"
              ]
            ]
          },
          "bullets": [
            "项目方可提供政策适配说明、材料清单和协同议程",
            "政府决策、许可、补贴和公共资源配置独立进行"
          ],
          "source_ids": [
            "S05",
            "S06",
            "S08",
            "S13",
            "S14",
            "S15",
            "S16",
            "S19"
          ]
        },
        {
          "id": "C06",
          "type": "metrics",
          "kicker": "05 / MARKET FOCUS",
          "title": "经营半径锁定粤西，文化表达可以面向世界",
          "claim": "区域密度支撑生意；双语数字内容扩大文化表达，但不进入保守客流模型。",
          "metrics": [
            [
              "3城",
              "湛江·茂名·阳江"
            ],
            [
              "1主场",
              "湛江文化中心"
            ],
            [
              "2层价值",
              "本地经营+线上表达"
            ]
          ],
          "bullets": [
            "企业客户、员工和商户网络进入全年场景",
            "双语短片与数字明信片按授权在线分发",
            "价格、规模和转化必须通过粤西需求测试验证",
            "三城互宣互送客仍处拟议阶段，不计入保底客流或保底回报"
          ],
          "source_ids": [
            "S03",
            "S10",
            "S11",
            "S24",
            "S27",
            "S28"
          ]
        },
        {
          "id": "C07",
          "type": "table",
          "kicker": "06 / PARTNER ARCHETYPES",
          "title": "优先寻找三类能一起做事的伙伴",
          "claim": "是否匹配，不以行业名气决定，而以资源互补、合规与长期协作能力决定。",
          "table": {
            "headers": [
              "伙伴类型",
              "适配价值",
              "典型参与方式"
            ],
            "rows": [
              [
                "粤西龙头企业",
                "员工、客户、供应链与地方深耕",
                "创始共建、员工新年计划、区域服务"
              ],
              [
                "科技/AI/XR/低空企业",
                "可落地技术与场景产品",
                "场景实验、联合首发、无人机与数字互动"
              ],
              [
                "消费/文旅/金融/生活服务",
                "用户、门店、权益与核销能力",
                "票根护照、联名服务、客户接待和内容共创"
              ]
            ]
          },
          "bullets": [
            "伙伴需通过品牌、合规、履约和品类冲突尽调",
            "公共敏感行业和高风险产品从严审核"
          ],
          "source_ids": []
        },
        {
          "id": "C08",
          "type": "table",
          "kicker": "07 / PARTNER PRODUCT LADDER",
          "title": "从一场合作，到全年共同经营",
          "claim": "每一级对应不同投入、参与深度和可验收资产，不卖不存在的公共资源。",
          "table": {
            "headers": [
              "伙伴产品",
              "核心价值",
              "边界"
            ],
            "rows": [
              [
                "创始共建伙伴",
                "年度议题、旗舰共创、全年优先协商与复盘席位",
                "不含公共资源排他和政府决策权"
              ],
              [
                "年度场景伙伴",
                "季度场景+跨年权益+客户/员工激活",
                "按年度确认项目与交付"
              ],
              [
                "文化内容伙伴",
                "海丝/非遗共创、双语短片与数字内容",
                "史实、翻译、授权和渠道逐项核验"
              ],
              [
                "城市服务伙伴",
                "票根、交通、住宿、餐饮、支付等服务节点",
                "按核销与服务质量验收"
              ],
              [
                "无人机文化共创席",
                "年度篇章节点、直播/短片和替代权益",
                "内容审核、飞行许可与天气优先"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S24"
          ]
        },
        {
          "id": "C09",
          "type": "feature",
          "kicker": "08 / FOUNDING CO-BUILDER",
          "title": "创始共建伙伴参与“定义问题”，不只是挑权益",
          "claim": "在首年共同确定区域议题、场景方向和衡量方法。",
          "bullets": [
            "进入年度共创理事会的企业席位，具体权限以章程为准",
            "参与全年场景议题工作坊和伙伴项目优先洽谈",
            "获得跨年旗舰中经审核的高价值内容共创",
            "获得客户、员工与供应链的定制参与机制",
            "获得T+30完整权益证据与年度合作复盘",
            "不获得审批、补贴、公共场馆或观众数据的控制权"
          ],
          "visual": "sponsor",
          "source_ids": []
        },
        {
          "id": "C10",
          "type": "table",
          "kicker": "09 / YEAR-ROUND SCENE SEAT",
          "title": "年度席位的价值在“持续发生”",
          "claim": "至少一个公开高光、若干季度验证和一次年度复盘，形成可迭代合作链。",
          "table": {
            "headers": [
              "阶段",
              "伙伴参与",
              "可验收产出"
            ],
            "rows": [
              [
                "Q1 定题",
                "提出业务、客户或城市服务问题",
                "年度场景简报与KPI"
              ],
              [
                "Q2 共创",
                "非遗、科技或青年内容实验",
                "原型、活动与授权资产"
              ],
              [
                "Q3 验证",
                "客户、员工或用户场景测试",
                "参与、反馈和运营数据"
              ],
              [
                "Q4 放大",
                "跨年旗舰公开呈现",
                "现场交付、内容和传播证据"
              ],
              [
                "T+30 续约",
                "审阅价值、风险与下一项目",
                "年度报告和项目管线"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "U02"
          ]
        },
        {
          "id": "C11",
          "type": "feature",
          "kicker": "10 / FUTURE SCENE LAB",
          "title": "港城未来场景实验室：把海丝文化变成可验证内容原型",
          "claim": "先用临时场景和季度活动验证，不把首年计划包装成永久综合体。",
          "bullets": [
            "港口×文化｜海丝史实、港城声音与当代归港叙事",
            "文化×科技｜非遗声音、数字影像、互动航线",
            "城市×服务｜票根、交通、支付、餐饮与游客服务",
            "企业×用户｜客户活动、员工共创与数字明信片",
            "线上×表达｜双语短片、字幕与授权内容包",
            "通过验证的场景，才进入下一年度放大或独立项目"
          ],
          "visual": "section",
          "source_ids": [
            "S13",
            "S14",
            "S24",
            "U02"
          ]
        },
        {
          "id": "C12",
          "type": "table",
          "kicker": "11 / MEMORABLE PLAYS",
          "title": "六个有地域记忆、也能让伙伴参与的玩法",
          "claim": "玩法先服务粤西情感，再设计品牌进入方式。",
          "table": {
            "headers": [
              "玩法",
              "公众记忆",
              "伙伴切入"
            ],
            "rows": [
              [
                "潮起启航",
                "帆影、船笛与海上坐标启动年度篇章",
                "文化、音乐与技术共创"
              ],
              [
                "粤西共赴湛江",
                "茂名、阳江客群跨城赴约，在湛江唯一主场完成新年仪式",
                "市场化门店、员工与社群邀约，不代售政府渠道"
              ],
              [
                "数字海丝明信片",
                "自愿生成双语新年祝福并在线分享",
                "内容、翻译与数字技术"
              ],
              [
                "零点前180秒",
                "启航、远行、归港与2027再出发",
                "舞台、无人机与场馆光影"
              ],
              [
                "粤西跨年护照",
                "T-7至T+30城市任务与消费",
                "交通、住宿、餐饮、支付与商户"
              ],
              [
                "365天共创",
                "季度场景连续发生",
                "技术、客户、员工和项目管线"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S09",
            "S12",
            "S16",
            "S24",
            "S27",
            "S28"
          ]
        },
        {
          "id": "C13",
          "type": "table",
          "kicker": "12 / LOCAL CONTENT RIGHTS",
          "title": "海丝与非遗不是贴纸，是需要考据、共创与授权的资产",
          "claim": "品牌进入文化内容，必须接受史实、传承人、内容权利人与项目审核。",
          "table": {
            "headers": [
              "文化线索",
              "可共创内容",
              "品牌限制"
            ],
            "rows": [
              [
                "徐闻古港/海丝",
                "航线、帆影、地图与启航叙事",
                "不得使用“唯一/首个”等未经核实结论"
              ],
              [
                "雷剧/雷州声音",
                "人声、唱腔与节奏引子",
                "不得擅自改词或制造猎奇"
              ],
              [
                "人龙舞/醒狮",
                "鼓点、队形与运动轨迹",
                "安全与文化语境优先"
              ],
              [
                "港口/工业",
                "建设者、供应链与未来感",
                "涉及人物、企业或设施须授权"
              ],
              [
                "粤西跨城赴约",
                "授权祝福、城市家书与重新出发",
                "不借年例或农历返乡情绪包装公历跨年"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S12",
            "S24"
          ]
        },
        {
          "type": "table",
          "kicker": "共建产品 / CO-CREATION PRODUCTS",
          "title": "全年非遗活态演艺，把日常经营与按周IP游园巡游变成可验收产品",
          "claim": "伙伴投入对应可审计的产品、证据与边界，而非单纯Logo曝光；街区游街仅在逐项许可后进入合作范围。",
          "table": {
            "headers": [
              "产品",
              "伙伴参与价值",
              "可验收交付",
              "边界"
            ],
            "rows": [
              [
                "日常活态经营",
                "客户、员工和公众参与",
                "场次资料、参与反馈、权益证据",
                "不保证客流"
              ],
              [
                "按周IP游园巡游 / 经审批街区游街段",
                "交通、住宿、餐饮、支付、商圈与产业服务共创",
                "服务节点、权益证据、复盘与独立结算",
                "不承诺公共资源、默认占道或政策优待"
              ],
              [
                "驻场样演",
                "内容共创与客户活动",
                "经审核节目、影像、复盘报告",
                "不购买文化审查权"
              ],
              [
                "巡演产品",
                "技术、服务与文化内容输出",
                "技术骑手、权利包、执行手册",
                "不承诺全国巡演"
              ],
              [
                "产业共创",
                "传习、研学、数字内容、文创试制",
                "原型、授权、合同与验收记录",
                "不等于政府采购或产业项目落地"
              ]
            ]
          },
          "bullets": [],
          "source_ids": [
            "S12",
            "U03",
            "U04"
          ],
          "id": "C14"
        },
        {
          "id": "C14X",
          "type": "statement",
          "kicker": "长期绑定点 / WEEKLY SERVICE NODES",
          "title": "伙伴支持周频巡游，换取长期真实服务节点",
          "claim": "长期合作的价值在可持续服务、内容共创与能力沉淀，不在一次性广告曝光或未获授权的公共资源。",
          "bullets": [
            "品牌可选择支持经审核的交通、住宿、餐饮、支付、商圈、产业服务、研学或数字内容节点，并获得对应的真实交付与复盘。",
            "每周巡游把“参与—服务—反馈—再访”沉淀为可追踪的合作接口；不承诺客流、销售、媒体曝光或政策回报。",
            "文化内容、传承人权益、节目改编、拍摄传播、数据和安全仍由相应权利人与专业主体逐项审查。",
            "符合条件的成熟服务模块可进入跨年旗舰、场馆活动或粤西互宣互送客机制；每一项另签合同、预算和验收。",
            "面向全国游客的全年传播与渠道合作须先验证产品、服务、成本与承接能力，不等于全国巡演或全国市场承诺。"
          ],
          "visual": "sponsor",
          "source_ids": [
            "S12",
            "U03",
            "U04"
          ]
        },
        {
          "type": "statement",
          "kicker": "伙伴边界 / PARTNER BOUNDARY",
          "title": "伙伴可以买共建席位，不能买文化审查权与公共资源",
          "claim": "共建的价值在长期能力和真实服务节点，不在公共资源排他或未授权流量。",
          "bullets": [
            "文化内容由项目方、保护单位、传承人或专业顾问、具体权利人及场馆共同审核。",
            "品牌只能进入经批准的服务、内容或支持节点，不得改写仪式核心和文化原义。",
            "政府名称、标识、渠道、指导或协同必须逐项书面确认。",
            "不出售公共资源排他、政府决策权、观众个人信息或未授权影像。",
            "品类排他须限定地域、期限和具体产品，不得覆盖公共文化资源。"
          ],
          "visual": "sponsor",
          "source_ids": [
            "S12",
            "U03"
          ],
          "id": "C15"
        },
        {
          "type": "timeline",
          "kicker": "阶段资金 / STAGED CAPITAL",
          "title": "资金只跨越已经通过验证的门",
          "claim": "未通过验证的阶段只能修改或停止，不能用后续预算掩盖前置缺口。",
          "bullets": [
            "权利清理：交付文化底册、权利矩阵和禁改清单；未通过则不制作。",
            "原型样演：交付脚本、彩排、安全检查和观众测试；未通过则修改或停止。",
            "付费试点：交付合同、运营、投诉、结算和权益证据；未通过则不进入常态日历。",
            "巡演订单验证：逐场确认场馆、采购方、技术、许可和结算；未通过不得对外销售巡演。",
            "所有金额、票价、收益率、回收周期和政府合作均待报价、测试、合同及书面确认。"
          ],
          "source_ids": [
            "S12",
            "U03"
          ],
          "id": "C16"
        },
        {
          "id": "C17",
          "type": "table",
          "kicker": "13 / PEOPLE ACTIVATION",
          "title": "把伙伴的客户与员工变成参与者，而非看台上的观众",
          "claim": "可设计的参与比无法证明的曝光更接近企业真实需求。",
          "table": {
            "headers": [
              "对象",
              "场景产品",
              "衡量"
            ],
            "rows": [
              [
                "关键客户",
                "共创观礼、城市路线、闭门交流与服务包",
                "到场、满意度、后续洽谈"
              ],
              [
                "企业员工",
                "粤西赴湛邀约、志愿者、心愿与家庭参与",
                "参与率、反馈和内部内容"
              ],
              [
                "合作商户",
                "票根护照、服务承诺和联合内容",
                "核销、客诉和复购"
              ],
              [
                "供应链伙伴",
                "年度伙伴日、案例交流和城市共创",
                "参与、项目线索和履约"
              ],
              [
                "公众用户",
                "互动、内容、服务与共创投票",
                "自愿参与和匿名统计"
              ]
            ]
          },
          "bullets": [],
          "source_ids": []
        },
        {
          "id": "C18",
          "type": "table",
          "kicker": "14 / ASSET PACKAGE",
          "title": "每个合作周期都要留下可继续使用的资产",
          "claim": "内容、数据和案例只能在约定语言、地域、渠道和期限内使用。",
          "table": {
            "headers": [
              "资产",
              "交付形式",
              "权利边界"
            ],
            "rows": [
              [
                "双语内容资产",
                "高光片、字幕短片、数字明信片、城市空镜与文案",
                "翻译、音乐、肖像、场馆、地域和期限授权"
              ],
              [
                "场景资产",
                "互动原型、服务流程、活动脚本与运营SOP",
                "不自动转让第三方技术和商业秘密"
              ],
              [
                "数据资产",
                "入场、核销、参与、满意度与权益交付摘要",
                "匿名、最小化、目的限定"
              ],
              [
                "合作资产",
                "伙伴地图、项目机会清单与复盘决议",
                "仅在授权参与方范围共享"
              ],
              [
                "品牌资产",
                "联合标识、文化篇章节点与案例表达",
                "不得暗示政府背书、海外落地或永久合作"
              ]
            ]
          },
          "bullets": [],
          "source_ids": []
        },
        {
          "id": "C19",
          "type": "timeline",
          "kicker": "15 / THREE-YEAR OPPORTUNITY PIPELINE",
          "title": "投资的不是活动终点，而是区域项目发现入口",
          "claim": "三年路径只深化粤西平台与线上表达，不预售全球线下扩张。",
          "bullets": [
            "2026 H2｜盘点场馆、城市服务、文化内容与企业问题",
            "2027跨年｜验证旗舰活动、文化篇章、伙伴交付和公众接受度",
            "2027全年｜季度场景实验，形成可独立立项的技术/服务/内容项目",
            "2028｜放大通过验证的项目，形成经书面协议确认的传播、票根及客源服务网络",
            "2029｜形成粤西城市文化科技方法与双语数字内容资产",
            "每个项目｜单独尽调、预算、合同、许可和退出，不自动打包"
          ],
          "source_ids": [
            "S24",
            "S27",
            "S28",
            "S29",
            "U02"
          ]
        },
        {
          "id": "C20",
          "type": "table",
          "kicker": "16 / USE OF FUNDS",
          "title": "资金按阶段进入，按用途可追踪",
          "claim": "具体总额和比例待场勘、报价与投资结构确认；本页先锁资金纪律。",
          "table": {
            "headers": [
              "资金阶段",
              "主要用途",
              "放款条件"
            ],
            "rows": [
              [
                "验证期",
                "场勘、设计、许可咨询、报价与需求测试",
                "股东决议、预算上限和交付清单"
              ],
              [
                "锁定期",
                "核心场地、关键供应商、保险与必要订金",
                "场地/许可路径/伙伴资金达到门槛"
              ],
              [
                "生产期",
                "节目、舞台、内容、无人机、营销与运营",
                "合同、进度、验收与现金流滚动审核"
              ],
              [
                "活动期",
                "现场安全、人员、交通、服务与应急",
                "演练、许可、保险和Go/No-Go"
              ],
              [
                "收口期",
                "结算、素材、伙伴报告、复盘与下一项目",
                "权益验收、应收跟踪和风险结清"
              ]
            ]
          },
          "bullets": [
            "不得将应收合同额当作可用现金",
            "关联采购和重大变更进入决策程序"
          ],
          "source_ids": []
        },
        {
          "id": "C21",
          "type": "metrics",
          "kicker": "17 / DRONE SPECIAL PROJECT",
          "title": "30万元专项池，重构为6席年度文化篇章共创",
          "claim": "金额来自用户草案，须以技术报价、审批和伙伴尽调复核，不是已售权益。",
          "metrics": [
            [
              "500架",
              "待审批策划目标"
            ],
            [
              "30万元",
              "拟用于专项成本池"
            ],
            [
              "6×5万元",
              "拟设六个共创席位"
            ]
          ],
          "bullets": [
            "无人机叙事：潮起启航—海丝新航—粤西共赴—今夜归港—光启新年",
            "取消连续品牌画面与烟花同步，文化内容和飞行安全优先",
            "主持鸣谢、直播字幕、定制短片与干净航拍母版均须经审核",
            "素材、翻译、音乐、场馆和飞行画面权利逐项合同化",
            "天气/许可取消时触发地面替代内容与等价权益"
          ],
          "source_ids": [
            "U01",
            "S19",
            "S24"
          ]
        },
        {
          "id": "C22",
          "type": "table",
          "kicker": "18 / TRANSPARENCY",
          "title": "四本账让长期合作可被信任",
          "claim": "伙伴看到该看的证据，但不突破个人信息、商业秘密与其他伙伴保密边界。",
          "table": {
            "headers": [
              "账本",
              "伙伴可见内容",
              "保护边界"
            ],
            "rows": [
              [
                "资金账",
                "投入、约定用途、里程碑、支出类别与结算状态",
                "供应商商业秘密按合同处理"
              ],
              [
                "权益账",
                "每项权益、交付证据、替代、补偿与到期",
                "其他伙伴保密权益不横向披露"
              ],
              [
                "公共价值账",
                "公益、文化、服务和城市传播结果",
                "不冒用政府评价"
              ],
              [
                "安全审批账",
                "关键许可状态、演练、风险门与事件摘要",
                "敏感安保细节限授权人员"
              ],
              [
                "机会管线",
                "已获授权的后续合作议题与阶段",
                "不把政府事项或他方项目当作投资回报承诺"
              ]
            ]
          },
          "bullets": [],
          "source_ids": []
        },
        {
          "id": "C23",
          "type": "table",
          "kicker": "19 / MAKE-GOOD & EXIT",
          "title": "合作可以升级，也必须可以体面退出",
          "claim": "退出不是失败，而是保护长期信用的必要机制。",
          "table": {
            "headers": [
              "情形",
              "处理原则",
              "伙伴保障"
            ],
            "rows": [
              [
                "天气/无人机取消",
                "执行已审核的地面替代台本",
                "等价内容、素材或后续场景补偿"
              ],
              [
                "许可/场地重大变化",
                "停止不合规模块并重排交付",
                "按合同退款、延期或替代"
              ],
              [
                "权益无法交付",
                "在约定期限内补交或换同等级权益",
                "证据化确认与争议处理"
              ],
              [
                "伙伴违约/合规风险",
                "暂停品牌呈现和敏感合作",
                "按违约条款结算，不影响公共安全"
              ],
              [
                "年度不续约",
                "完成数据、素材、结算和权利到期管理",
                "保留已授权资产，不暗示持续合作"
              ]
            ]
          },
          "bullets": [
            "品类排他、期限和地域必须写窄",
            "重大争议不得影响现场安全决策"
          ],
          "source_ids": []
        },
        {
          "id": "C24",
          "type": "timeline",
          "kicker": "20 / 60-DAY DEAL PATH",
          "title": "先共同尽调，再锁年度合作",
          "claim": "把历史事实、内容权利、翻译与线上渠道纳入交易前核验。",
          "bullets": [
            "D1-D7｜确认伙伴类型、商业目标、合规禁区与决策链",
            "D8-D20｜参加场景共创工作坊，匹配跨年与全年项目",
            "D15-D30｜开放经授权的场地、预算、许可与交付资料室",
            "D20-D35｜核验海丝史实、文化权利、翻译与线上渠道边界",
            "D35-D50｜冻结资金用途、里程碑、权益、替代和退出条款",
            "D51-D60｜签署阶段协议并按条件首笔放款；未过门不锁排他"
          ],
          "source_ids": [
            "S24"
          ]
        },
        {
          "id": "C25",
          "type": "closing",
          "kicker": "CALL TO CO-BUILD",
          "title": "先选一个角色，再一起把第一件事做成",
          "claim": "建议用一次30天共创尽调，判断我们是否适合成为长期伙伴。",
          "bullets": [
            "创始共建伙伴｜共同定义年度议题与治理机制",
            "年度场景伙伴｜跨年+季度项目持续激活",
            "技术共创伙伴｜把技术放进真实城市场景验证",
            "城市服务伙伴｜连接票根、交通、住宿、餐饮与用户服务",
            "无人机城市共创席｜文化优先、专账透明、可替代交付"
          ],
          "visual": "closing",
          "source_ids": []
        }
      ]
    }
  }
}

</LOCKED_CONTENT_JSON>
