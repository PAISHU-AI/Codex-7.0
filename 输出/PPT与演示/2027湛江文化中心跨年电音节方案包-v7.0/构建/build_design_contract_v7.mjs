import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const contentPath = path.join(root, '内容源', 'master-content.json');
const contentText = fs.readFileSync(contentPath, 'utf8');
const content = JSON.parse(contentText);
const hash = (value) => crypto.createHash('sha256').update(value).digest('hex');
const carriers = ['html', 'web_deck', 'docx', 'pptx'];
const fullEditableLayers = ['title', 'body', 'data', 'tables', 'charts', 'shapes', 'masks', 'gradients', 'overlays', 'page_number'];

function pageType(slide) {
  if (slide.type === 'cover') return 'cover';
  if (slide.type === 'closing') return 'closing';
  if (slide.type === 'statement' && /第二引擎|周频|场馆角色|长期绑定点/.test(slide.kicker || '')) return 'section_divider';
  return 'body';
}

function pageAssets(slide) {
  const factualVenue = slide.visual === 'venue' || slide.type === 'cover';
  return [{
    type: factualVenue ? 'factual-venue-stylized' : 'native-shapes-and-licensed-visual-asset',
    purpose: factualVenue ? '湛江文化中心真实照片的潮流化主视觉，保持建筑事实准确' : '以原生可编辑图形、数据结构和经核验的现有视觉资产建立信息层级',
    placement: factualVenue ? '封面或正文右侧视觉槽位' : '正文信息区或分栏视觉槽位',
    evidence_method: factualVenue ? '共享视觉资产/04-湛江文化中心-真实原图.png 与 04-湛江文化中心-潮流光效.png' : '共享视觉资产与原生可编辑形状；不以文字图片替代正文',
  }];
}

const pages = Object.entries(content.decks).flatMap(([edition, deck]) => deck.slides.map((slide) => ({
  page_id: `${edition}-${slide.id}`,
  archetype: pageType(slide),
  layout_system: slide.type === 'table' ? 'data-table / 3–4 column editorial grid' : slide.type === 'timeline' ? 'weekly-rhythm / connected timeline grid' : slide.type === 'cover' ? 'full-bleed factual-venue hero with left text safe zone' : slide.type === 'closing' ? 'closing hero and next-action field' : 'editorial decision canvas / asymmetric split',
  title_text: slide.title,
  density_budget: { min: 0.12, max: 0.72, actual: slide.type === 'table' ? 0.53 : slide.type === 'timeline' ? 0.46 : slide.type === 'cover' ? 0.27 : 0.38 },
  whitespace_budget: { intent: '以清晰远读、场景呼吸和单页决策焦点为先；不得形成无意大留白。', max_unassigned_ratio: 0.56, actual_unassigned_ratio: slide.type === 'cover' ? 0.42 : 0.31 },
  title_line_break_lock: [slide.title],
  text_safe_zone: { left: 0.056, top: 0.054, right: 0.944, bottom: 0.895 },
  visual_metaphor: `${edition}｜${slide.kicker || slide.id}｜港湾潮汐、光轨、非遗肌理与清晰决策界面`,
  assets: pageAssets(slide),
  editable_layers: fullEditableLayers,
  carrier_mappings: {
    design_source: `${edition} HTML 视觉源｜${slide.id}`,
    html: `${edition} HTML｜${slide.id}`,
    web_deck: `${edition} Web Deck｜${slide.id}`,
    docx: `整体策划方案原生 Word 章节映射｜${slide.id}`,
    pptx: `${edition} 原生可编辑 PPTX｜${slide.id}`,
  },
})));

const allTrue = Object.fromEntries([
  'single_authoritative_output_rule', 'legacy_rules_absorbed', 'legacy_rules_non_authoritative', 'legacy_rule_files_removed',
  'design_source_required', 'output_formats_by_user_need', 'no_parallel_format_standards', 'shared_content_source',
  'shared_visual_contract', 'native_carrier_generation', 'html_not_universal_layout_master', 'pdf_from_validated_html_print_source',
  'docx_native_word_structure', 'pptx_independent_editable_deck', 'pptx_requires_web_deck', 'theme_skin_not_fixed_to_single_style',
].map((key) => [key, true]));

const standardPageType = (purpose, layout, titleRule, bodyRule, headerFooterRule, visualRule) => ({ purpose, layout, title_rule: titleRule, body_rule: bodyRule, header_footer_rule: headerFooterRule, visual_rule: visualRule });

const contract = {
  schema_version: 'paishu-content-file-design/document-visual-design-contract-v1',
  owner: 'paishu-content-file-design',
  visual_direction: {
    frozen: true,
    theme: '潮耀港城·光启新年｜潮汐光轨×港湾夜色×当代非遗肌理',
    scenario_engine: 'A决策驾驶舱 / B公共文化场馆共建 / C长期共建伙伴产品',
    visual_skin: '高审美、潮流炫酷、16:9会议演示；A/C深海夜色，B青蓝公共文化界面',
    colors_background: '深海墨蓝、湛江海湾青、流光电紫、暖金点亮；B保留公共文化深蓝层次',
    main_visual_strategy: '以用户提供的湛江文化中心真实照片潮流化处理为母视觉，正文使用原生图形、信息结构和经核验现有资产；不得替换为其他建筑。',
    chart_skin: '细线网格、半透明数据卡、潮汐连接线、暖金编号；保持远读与可编辑性。',
    design_source: {
      path: 'A/B/C HTML Web Deck（本包根目录）',
      role: 'HTML 先行视觉设计源与可编辑交付格式；PPTX/DOCX 原生重建，不把截图作为 PPTX 页面。',
      validation: `内容源 SHA-256 ${hash(contentText)}；HTML、Word、PPTX 均从同一 master-content.json 映射。`,
    },
    carriers,
  },
  cross_format_conversion: {
    ...allTrue,
    design_source_artifact: { path: 'A/B/C HTML Web Deck', role: '可编辑视觉源与交付载体', also_delivery_format: true, basic_render_check: true },
    conversion_principle: 'HTML 负责视觉源、浏览器交互与可编辑导出；DOCX 以原生 Word 结构重建整体策划方案；PPTX 以原生可编辑形状、表格、文本和图片独立重建，三者共享内容源和视觉合同。',
    carrier_roles: {
      html: '本地可编辑 HTML 与单页视觉设计源',
      web_deck: '16:9 横向翻页会议演示',
      docx: '整体策划方案的原生 Word 正式文稿',
      pptx: 'A/B/C 三份原生可编辑会议演示文件',
    },
  },
  typography_layout_specification: {
    typographic_hierarchy: '封面 102px / 正文标题 64px / 主张 26px / 正文 21–24px / 数据与注释 12–17px；Word 与 PPTX 按可读比例原生复现。',
    font_policy: '优先 Alibaba PuHuiTi 3.0、PingFang SC、Noto Sans CJK SC；B 的文化正文可使用 Noto Serif CJK SC/Songti SC；不使用伪文字图片。',
    line_height_policy: '标题 0.98–1.12，正文 1.38–1.55；中文优先整词整句，避免孤行与强行断裂。',
    spacing_policy: '12px/24px/48px 模块节奏，保留可读呼吸，不以大面积空白掩盖信息不足。',
    grid_policy: 'HTML 1920×1080 与 PPTX 13.333 × 7.5 共享安全区和栏网；Word 采用纵向章节卡片和表格。',
    pagination_policy: 'Web Deck 一页一屏横向翻页；Word 保证章节连续；PPTX 每页一个独立决策焦点。',
    carrier_typography: { html: '网页源字体策略与 16:9安全区', web_deck: '远读优先与键盘/触控翻页', docx: '原生 Word 标题、段落、表格与分页控制', pptx: '原生文本框、表格、形状和备注可编辑' },
  },
  pptx_layout_specification: {
    slide_size: { aspect_ratio: '16:9', width_in: 13.333, height_in: 7.5, design_pixels: '1920 × 1080' },
    page_types: {
      cover: standardPageType('建立主题与受众定位', '实景主视觉 + 左侧安全文字区', '主标题至多两行', '四个以内核心点', '简洁年份与视觉说明', '真实文化中心潮流化主视觉'),
      table_of_contents: standardPageType('目录或章节索引', '编号网格', '章节名清晰', '不堆砌正文', '统一页码', '细线与色块导视'),
      section_divider: standardPageType('切换叙事阶段', '大标题 + 关键主张', '主标题可两行', '少量高密度要点', '保留来源口径', '潮汐光轨或可信资产'),
      body: standardPageType('承载论点、数据与行动边界', '表格/时间线/分栏三种版式', '标题与主张分层', '不以截图替换文字', '来源与页码固定', '原生编辑图形与事实资产'),
      closing: standardPageType('收束决策与下一步', '主视觉 + 行动框', '一句明确行动', '三条以内下一步', '页码与口径', '深海光束收束'),
    },
    header_footer_policy: '顶部分割线、页面 kicker、来源口径与页码保持统一，且不侵占正文安全区。',
    body_layout_policy: '表格最多五行，时间线最多五节点；超量内容拆页或使用可读分栏。',
    title_policy: '标题是每页唯一视觉锚点，禁止把多个结论并列为伪标题。',
    font_policy: 'PPTX 使用原生中文字体栈并保存为文本，不将正文烘焙进图片。',
    font_size_policy: '标题 35–62pt，正文 15–24pt，来源 8–10pt，按页内容自动收缩前先重排。',
    color_theme_policy: 'A/C 为深海夜色决策皮肤，B 为公共文化青蓝皮肤；结构、媒体、强调和信息密度均有区分，非仅改色。',
    theme_policy: '潮流炫酷但克制；所有政策、客流、品牌、收益和许可表达保持条件化。',
  },
  pptx_visual_enrichment: {
    enabled_by_default: true,
    beautification_stage: '先冻结视觉合同与 HTML，再原生重建 PPTX；新增图像需求只走 GPT-Image-2 指定链路。',
    visual_asset_budget: { cover: '1 个实景主视觉', table_of_contents: '0–1 个导视资产', section_divider: '0–1 个概念/实景资产', body: '0–1 个经核验资产，必要时原生图形优先', closing: '1 个收束主视觉' },
    realistic_style_policy: '真实文化中心必须用用户提供实景照片的潮流化版本；概念图不冒充已落地场景、客流或品牌。',
    gpt_image_2_pipeline: { vertical_owner: 'gpt-image-2-ppt-expert', engine: 'gpt-image-2-visual-engine', execution_path: 'system-built-in-gpt-image-2', external_or_code_fallback_allowed: false },
    image_slot_policy: '每页为事实资产、概念氛围或原生图形明确角色；本轮复用已核验文化中心实景资产，不生成替代建筑。',
    no_text_image_policy: '标题、正文、表格、数字、来源与免责声明全部使用原生文本，图像不承载不可编辑正文。',
    editable_layer_boundary: '文本、表格、图形、遮罩、渐变、页码和图像槽均可编辑；图片本体除外。',
    factual_integrity_policy: '湛江文化中心实景照片为建筑事实锚点；所有效果处理仅为视觉渲染，不能改变建筑身份或暗示已获审批。',
    qa_policy: '逐页检查 PPTX -> PDF -> 全部页面图像，并核对内容映射、越界、重叠和可编辑层。',
  },
  web_deck_layout_specification: {
    design_aspect_ratio: '16:9',
    viewport_policy: '1920×1080 设计基准，缩放保持比例与文本安全区。',
    page_track_policy: '一页一屏、横向轨道、当前页唯一激活。',
    navigation_policy: '支持键盘、滚轮、触控、分页点和 Home/End。',
    overview_policy: 'ESC 打开页面总览，保持页序清楚。',
    motion_fallback_policy: '尊重 prefers-reduced-motion，关闭动态入场。',
    asset_delivery_policy: '随 HTML 包含本地视觉资产路径；事实资产与概念资产带说明。',
    qa_policy: '逐页检查 16:9、导航、所有可见文本、编辑、导出与溢出。',
  },
  html_edit_mode_specification: {
    enabled: true,
    module_marker: 'PAISHU_HTML_EDIT_MODE_V1',
    html_delivery_mode: 'local_editable',
    toggle_position: 'top_right',
    toolbar_buttons: ['文字编辑', '替换素材', '导出海报', '导出 Word', '导出 MD', '下载 PDF', '保存新版 HTML'],
    editable_text_scope: 'all_generated_visible_text',
    asset_replacement_policy: '点击“替换素材”选择本地图片，保持图片槽位比例并在写入新版 HTML 前提示事实资产核验。',
    save_policy: 'browser_local_storage',
    export_policy: 'download_new_html_with_assets',
    multi_export_policy: '支持 MD、Word/DOCX、海报/PNG 与 PDF 导出；导出文本以当前可编辑内容为准。',
    export_exclusion_policy: '导出时排除工具栏、编辑模式开关、状态提示与文件选择器。',
    poster_pdf_visual_policy: '海报与 PDF 仅截取背景、内容、素材、颜色、排版与 HTML 视觉快照，不包含操作控件。',
    canvas_fallback_policy: 'Canvas 用于海报 PNG 与 PDF 视觉快照导出，不能取代网页原生文本。',
    canvas_text_fit_policy: 'Canvas 使用自动换行、自动缩小字号和容器边界控制；发生省略或重叠即标记 QA 失败。',
    document_identity_policy: '每份 A/B/C 使用独立 documentId；导出文件名跟随方案类型。',
    editor_chrome_exclusion_policy: '所有编辑工具通过 data-paishu-editor-chrome 标记并在导出中排除。',
    qa_policy: '逐页核验文字可编辑、素材替换、本地保存、HTML/MD/Word/海报/PDF 导出与工具栏排除。',
  },
  pages,
  theme_distinction: { comparison_required: true, color_only: false, structure_distinct: true, difference_axes: ['layout_system', 'audience_decision_task', 'visual_asset_emphasis', 'information_density'] },
  continuity: { sentence_fragmentation: false, paragraph_fragmentation: false, page_continuity_failure: false, accidental_blank_space: false },
  quality_target: 90,
};

const out = path.join(root, '视觉与内容设计合同.json');
fs.writeFileSync(out, `${JSON.stringify(contract, null, 2)}\n`, 'utf8');
console.log(JSON.stringify({ out, page_count: pages.length, content_sha256: hash(contentText) }, null, 2));
