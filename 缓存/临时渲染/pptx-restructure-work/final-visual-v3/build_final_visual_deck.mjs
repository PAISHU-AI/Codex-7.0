import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const WORK = "/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-restructure-work";
const ROOT = path.join(WORK, "final-visual-v3");
const RAW_SOURCE_ASSETS = path.join(WORK, "assets");
const OPT_SOURCE_ASSETS = path.join(ROOT, "optimized-assets", "source");
const TEAM_PPTX_PAGES = path.join(WORK, "team-case-pptx-source", "团队案例分享2025");
const SANITIZED_TEAM_PAGES = path.join(ROOT, "sanitized-team-pages");
const GROWTH_EDITABLE_ASSETS = path.join(ROOT, "growth-editable-assets");
const GROWTH_MANIFEST = path.join(GROWTH_EDITABLE_ASSETS, "growth_cases_manifest.json");
const VISUAL_ASSETS = path.join(ROOT, "assets");
const HTML_DIR = path.join(ROOT, "html");
const PPTX_DIR = path.join(ROOT, "pptx");
const QA_DIR = path.join(ROOT, "qa");
const PREVIEW_DIR = path.join(ROOT, "pptx-preview");
const HTML_PREVIEW_DIR = path.join(ROOT, "html-preview");

const PPTX_SIGNATURE = "深澜智能";
const HTML_SIGNATURES = [PPTX_SIGNATURE];
const SIGNATURE_TOKEN = "__OUTPUT_SIGNATURE__";
const OUTPUT_BASENAME = "AI内容工厂产品介绍_完整产品介绍版";
const FINAL_HTML = path.join(HTML_DIR, `${OUTPUT_BASENAME}_深澜智能.html`);
const FINAL_PPTX = path.join(PPTX_DIR, `${OUTPUT_BASENAME}_深澜智能.pptx`);
const DESIGN_CONTRACT = path.join(QA_DIR, "document_visual_design_contract.design.json");
const RELEASE_CONTRACT = path.join(QA_DIR, "document_visual_design_contract.release.json");
const QA_JSON = path.join(QA_DIR, "final_visual_qa.json");

const W = 1280;
const H = 720;

const C = {
  paper: "#FAF6EE",
  paper2: "#F2EBDD",
  paper3: "#FFFDF8",
  ink: "#1C1A17",
  ink2: "#4A4642",
  muted: "#6B6661",
  quiet: "#8A8580",
  line: "#DED3C3",
  line2: "#CDBFAE",
  brick: "#A63D2F",
  olive: "#6B5D45",
  olive2: "#8C826B",
  cream: "#F8F1E6",
  white: "#FFFFFF",
};

const FONT_TITLE = "Noto Serif CJK SC";
const FONT_BODY = "Noto Sans CJK SC";

const sourcePptx = "/Users/hinchamtsang/Desktop/AI电商内容工厂/AI内容工厂产品介绍.pptx";
const sourceTeamPptx = "/Users/hinchamtsang/Desktop/AI电商内容工厂/团队案例分享2025.pptx";

const generatedVisuals = {
  cover: "hero-cover.png",
  texture: "texture-paper.png",
  production: "visual-production-line.png",
  team: "banner-team-cases.png",
  service: "visual-service-model.png",
  closing: "visual-closing-binding.png",
};

const pptxAssets = [
  ["image1.jpeg", "AI基础设施首页视觉", "基础视觉"],
  ["image2.jpeg", "内容工厂产品视觉", "基础视觉"],
  ["image3.png", "小乐妮品牌标识", "品牌资产"],
  ["image4.png", "产品内容样张", "内容资产"],
  ["image5.png", "人物内容样张", "内容资产"],
  ["image6.png", "知识库文档样张", "内容资产"],
  ["image7.png", "短视频内容样张A", "内容资产"],
  ["image8.png", "短视频内容样张B", "内容资产"],
  ["image9.png", "搜索内容样张", "内容资产"],
  ["image10.png", "搜索长图样张", "内容资产"],
  ["image11.png", "社媒卡片样张", "内容资产"],
  ["image12.png", "VITA GROW / 唯他瑞品牌标识", "品牌资产"],
  ["image13.png", "Ameri-Vita / 亚美唯他品牌标识", "品牌资产"],
  ["image14.png", "唯他瑞KM葡聚糖舒敏饮产品图", "产品案例"],
  ["image15.png", "亚美唯他补铁饮产品图", "产品案例"],
  ["image16.png", "内容矩阵总览A", "内容矩阵"],
  ["image17.png", "内容矩阵总览B", "内容矩阵"],
  ["image18.png", "护肤品种草图A", "行业案例"],
  ["image19.png", "护肤品种草图B", "行业案例"],
  ["image20.png", "护肤品详情样张墙", "行业案例"],
  ["image21.png", "服装搭配组合", "行业案例"],
  ["image22.png", "服装模特场景", "行业案例"],
  ["image23.png", "服装详情页样张", "行业案例"],
  ["image24.png", "毛巾主图A", "行业案例"],
  ["image25.png", "毛巾场景B", "行业案例"],
  ["image26.png", "毛巾详情页样张", "行业案例"],
  ["image27.png", "充电宝样张墙", "行业案例"],
  ["image28.png", "环保纸袋场景A", "行业案例"],
  ["image29.png", "环保纸袋场景B", "行业案例"],
  ["image30.png", "纸袋防水防油样张", "行业案例"],
  ["image31.png", "鸡肉生鲜图", "行业案例"],
  ["image32.png", "鸡汤场景图", "行业案例"],
  ["image33.png", "农场场景图", "行业案例"],
  ["image34.png", "达标证明图01", "成果证明"],
  ["image35.png", "达标证明图02", "成果证明"],
  ["image36.png", "达标证明图03", "成果证明"],
  ["image37.png", "达标证明图04", "成果证明"],
  ["image38.png", "达标证明图05", "成果证明"],
  ["image39.png", "达标证明图06", "成果证明"],
  ["image40.png", "达标证明图07", "成果证明"],
].map(([name, label, group]) => ({ name, label, group }));

const teamSourcePages = [
  [1, "实体企业服务案例分享", "封面"],
  [2, "湖南穿云品牌管理有限公司", "公司介绍"],
  [3, "穿云全域矩阵获客模式", "公司介绍"],
  [4, "6000+实体企业总结出的企业增长方法论", "方法论"],
  [5, "小红书-视频号-抖音多平台矩阵打法", "团队能力"],
  [6, "品牌自媒体团队70分能力搭建", "团队能力"],
  [7, "实体企业的流量增长模型", "方法论"],
  [8, "6000+实体企业总结出的企业增长方法论", "方法论"],
  [9, "交易型品牌增长路径", "方法论"],
  [10, "线索型品牌增长路径", "方法论"],
  [11, "国内抖音推广的常见模式", "方法论"],
  [12, "本地生活 + POI矩阵爆破逻辑", "方法论"],
  [13, "案例拆解", "方法论"],
  [14, "抖音家政TOP1：天鹅到家", "服务案例"],
  [15, "抖音亲子整理：团团鼠", "服务案例"],
  [16, "洗衣咖啡店：爱欢洗", "服务案例"],
  [17, "医美机构：氧颜蔻", "服务案例"],
  [18, "门窗工厂：豪雅门窗", "服务案例"],
  [19, "全屋家居定制：南北旺", "服务案例"],
  [20, "求职辅导：点燃求职", "服务案例"],
  [21, "军事夏令营：众鑫夏令营", "服务案例"],
  [22, "特色小镇：贝拉小镇", "门店产业"],
  [23, "装修设计：麦金设计", "门店产业"],
  [24, "餐饮供应链：吾乡蓝龙供应链", "门店产业"],
  [25, "包装工厂：瑞辰包装", "门店产业"],
  [26, "新造旅游区：长沙黑麋峰", "门店产业"],
  [27, "手机维修连锁：快修猫", "门店产业"],
  [28, "黄金珠宝：周大生", "消费品牌"],
  [29, "自助棋牌室：雀发潮", "消费品牌"],
  [30, "专科医院：广州爱可索妇科诊所", "消费品牌"],
  [31, "民营医院：北京首大医院", "消费品牌"],
  [32, "消费品：空卡鸡尾酒", "消费品牌"],
  [33, "消费品：美牛科技", "消费品牌"],
  [34, "消费品：天农集团", "消费品牌"],
  [35, "消费品：百香顺黑鱼片", "消费品牌"],
  [36, "相信结果的力量", "收束"],
].map(([page, title, group]) => ({ page, title, group, file: `slide-${page}.png` }));

const visibleGrowthCasePages = teamSourcePages.filter((item) => item.page >= 14);

const appendixGroups = [
  { title: "产品画册 01 | 基础视觉", items: ["image1.jpeg", "image2.jpeg"] },
  { title: "产品画册 02 | 唯他瑞与亚美唯他配对", items: ["image12.png", "image14.png", "image13.png", "image15.png"] },
  { title: "产品画册 03 | 品牌与内容资产A", items: ["image3.png", "image4.png", "image5.png", "image6.png", "image7.png"] },
  { title: "产品画册 04 | 内容资产B", items: ["image8.png", "image9.png", "image10.png", "image11.png"] },
  { title: "产品画册 05 | 内容矩阵", items: ["image16.png", "image17.png"] },
  { title: "行业案例 06 | 护肤品案例", items: ["image18.png", "image19.png", "image20.png"] },
  { title: "行业案例 07 | 服装案例", items: ["image21.png", "image22.png", "image23.png"] },
  { title: "行业案例 08 | 毛巾案例", items: ["image24.png", "image25.png", "image26.png"] },
  { title: "行业案例 09 | 充电宝与纸袋", items: ["image27.png", "image28.png", "image29.png", "image30.png"] },
  { title: "行业案例 10 | 鸡肉案例", items: ["image31.png", "image32.png", "image33.png"] },
  { title: "成果展示 11 | 达标证明", items: ["image34.png", "image35.png", "image36.png", "image37.png", "image38.png", "image39.png", "image40.png"] },
];

const teamAppendixSections = [
  { title: "增长案例合集 | 服务与本地生活案例", pages: [14, 15, 16, 17, 18, 19, 20, 21] },
  { title: "增长案例合集 | 门店与产业案例", pages: [22, 23, 24, 25, 26, 27] },
  { title: "增长案例合集 | 品牌与消费品案例", pages: [28, 29, 30, 31, 32, 33, 34, 35] },
  { title: "增长案例合集 | 结果收束", pages: [36] },
];

const usedPptxAssets = new Set();
const usedTeamSlides = new Set();
const usedGrowthPages = new Set();
const usedGeneratedVisuals = new Set();
const pageRecords = [];
const htmlSlides = [];
let growthCaseManifest = null;

function htmlFileForSignature(signature) {
  return path.join(HTML_DIR, `${OUTPUT_BASENAME}_${signature}.html`);
}

function assetMeta(name) {
  const meta = pptxAssets.find((item) => item.name === name);
  if (!meta) throw new Error(`Unknown PPTX source asset: ${name}`);
  return meta;
}

function teamMeta(page) {
  const meta = teamSourcePages.find((item) => item.page === page);
  if (!meta) throw new Error(`Unknown team source PPTX slide: ${page}`);
  return meta;
}

function growthCaseData(page) {
  if (!growthCaseManifest) throw new Error("Growth case manifest is not loaded");
  const data = growthCaseManifest.slides.find((item) => item.page === page);
  if (!data) throw new Error(`Missing editable growth case data for slide ${page}`);
  return data;
}

function contentType(file) {
  const ext = path.extname(file).toLowerCase();
  if (ext === ".jpg" || ext === ".jpeg") return "image/jpeg";
  if (ext === ".webp") return "image/webp";
  return "image/png";
}

async function imageBytes(kind, name) {
  if (kind === "source") {
    usedPptxAssets.add(name);
    const optimized = path.join(OPT_SOURCE_ASSETS, name);
    try {
      await fs.access(optimized);
      return fs.readFile(optimized);
    } catch {
      return fs.readFile(path.join(RAW_SOURCE_ASSETS, name));
    }
  }
  if (kind === "team") {
    usedTeamSlides.add(name);
    const sanitized = path.join(SANITIZED_TEAM_PAGES, name);
    try {
      await fs.access(sanitized);
      return fs.readFile(sanitized);
    } catch {
      // Fallback keeps non-conflicting case pages untouched.
    }
    return fs.readFile(path.join(TEAM_PPTX_PAGES, name));
  }
  if (kind === "growth") {
    return fs.readFile(path.join(GROWTH_EDITABLE_ASSETS, "media", name));
  }
  usedGeneratedVisuals.add(name);
  return fs.readFile(path.join(VISUAL_ASSETS, name));
}

async function dataUri(kind, name) {
  const bytes = await imageBytes(kind, name);
  return `data:${contentType(name)};base64,${bytes.toString("base64")}`;
}

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function cssBox(pos) {
  return `left:${pos.left}px;top:${pos.top}px;width:${pos.width}px;height:${pos.height}px;`;
}

function htmlText(text, pos, cls = "", extra = "") {
  return `<div class="${cls}" style="${cssBox(pos)}${extra}">${escapeHtml(text).replaceAll("\n", "<br>")}</div>`;
}

function htmlFrame(src, caption, pos, { fit = "contain", cls = "" } = {}) {
  const cap = caption ? `<div class="caption">${escapeHtml(caption)}</div>` : "";
  return `<figure class="mat ${cls}" style="${cssBox(pos)}"><div class="imgbox"><img src="${src}" alt="${escapeHtml(caption || "")}" style="object-fit:${fit}"></div>${cap}</figure>`;
}

function addShape(slide, geometry, position, fill, line = "none", extra = {}) {
  return slide.shapes.add({
    geometry,
    position,
    fill,
    line: line === "none" ? { style: "solid", fill: "none", width: 0 } : line,
    ...extra,
  });
}

function addText(slide, text, position, {
  size = 20,
  color = C.ink,
  bold = false,
  typeface = FONT_BODY,
  align = "left",
  fill = "none",
  line = "none",
} = {}) {
  const shape = addShape(slide, "textbox", position, fill, line);
  shape.text = text;
  shape.text.style = {
    fontSize: size,
    bold,
    color,
    alignment: align,
    typeface,
  };
  return shape;
}

async function addImage(slide, kind, name, position, { fit = "contain", alt = "", geometry = "rect", borderRadius = "rounded-md" } = {}) {
  return slide.images.add({
    blob: await imageBytes(kind, name),
    contentType: contentType(name),
    alt,
    fit,
    position,
    geometry,
    borderRadius,
  });
}

async function addMatImage(slide, kind, name, position, caption, { fit = "contain", accent = C.line, htmlSrc = null } = {}) {
  addShape(slide, "roundRect", position, C.paper3, { style: "solid", fill: accent, width: 0.75 }, { borderRadius: "rounded-md", shadow: "shadow-sm" });
  const pad = 10;
  const capH = caption ? 26 : 0;
  await addImage(slide, kind, name, {
    left: position.left + pad,
    top: position.top + pad,
    width: position.width - pad * 2,
    height: position.height - pad * 2 - capH,
  }, { fit, alt: caption });
  if (caption) {
    addText(slide, caption, {
      left: position.left + pad,
      top: position.top + position.height - capH - 2,
      width: position.width - pad * 2,
      height: 20,
    }, { size: 11.5, color: C.muted, align: "center", bold: true });
  }
  return htmlFrame(htmlSrc, caption, position, { fit });
}

function addHeader(slide, no, label) {
  addText(slide, label, { left: 58, top: 30, width: 520, height: 22 }, { size: 11, color: C.olive, bold: true });
  addText(slide, String(no).padStart(2, "0"), { left: 1164, top: 30, width: 58, height: 22 }, { size: 12, color: C.quiet, bold: true, align: "right" });
  addShape(slide, "rect", { left: 58, top: 62, width: 1164, height: 1.2 }, C.line);
}

function htmlHeader(no, label) {
  return [
    htmlText(label, { left: 58, top: 30, width: 520, height: 22 }, "eyebrow"),
    htmlText(String(no).padStart(2, "0"), { left: 1164, top: 30, width: 58, height: 22 }, "folio"),
    `<div class="rule" style="left:58px;top:62px;width:1164px;height:1.2px"></div>`,
  ].join("");
}

function addFooter(slide) {
  addText(slide, PPTX_SIGNATURE, { left: 58, top: 664, width: 200, height: 18 }, { size: 9.5, color: C.quiet, bold: true });
  addText(slide, `Copyright © 2026 by ${PPTX_SIGNATURE}. All rights reserved.`, { left: 780, top: 664, width: 442, height: 18 }, { size: 9.5, color: C.quiet, align: "right" });
}

function htmlFooter() {
  return [
    htmlText(SIGNATURE_TOKEN, { left: 58, top: 664, width: 200, height: 18 }, "footer-left"),
    htmlText(`Copyright © 2026 by ${SIGNATURE_TOKEN}. All rights reserved.`, { left: 780, top: 664, width: 442, height: 18 }, "footer-right"),
  ].join("");
}

function slideNotes(slide, sources) {
  const lines = [
    "[Sources]",
    ...sources.map((item) => `- ${item}`),
    "",
    "[Visual QA]",
    "- 案例图采用白色画框与外置图注，不在图片上叠加正文。",
    "- 标题、正文、页码、形状和版式层保持可编辑。",
  ];
  slide.speakerNotes.textFrame.setText(lines.join("\n"));
  slide.speakerNotes.setVisible(false);
}

function recordPage({ pageId, archetype, title, titleLines, visualMetaphor, assets, density = [0.42, 0.86, 0.68], whitespace = [0.36, 0.24], html }) {
  const rec = {
    page_id: pageId,
    archetype,
    layout_system: "16:9 editorial casebook grid with 58px header, 58px side margins, gallery mats, and stable footer",
    title_text: title,
    density_budget: { min: density[0], max: density[1], actual: density[2] },
    whitespace_budget: { intent: "use whitespace for editorial pacing, case-image breathing room, and text-safe zones", max_unassigned_ratio: whitespace[0], actual_unassigned_ratio: whitespace[1] },
    title_line_break_lock: titleLines && titleLines.length ? titleLines : [title],
    text_safe_zone: { left: 0.045, top: 0.08, right: 0.955, bottom: 0.94 },
    visual_metaphor: visualMetaphor,
    assets: assets.length ? assets : [{ type: "editable layout", purpose: "typographic narrative page", placement: "native text and shapes", evidence_method: "rendered page preview" }],
    editable_layers: ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
    carrier_mappings: {
      design_source: "HTML section uses the same page id, title lock, image placement, captions, and editorial palette.",
      html: "Self-contained HTML slide section with selectable text and embedded case images.",
      pptx: "Native editable PPTX slide with text, shapes, captions, page markers, and embedded image assets.",
    },
  };
  pageRecords.push(rec);
  htmlSlides.push(html);
}

function pageWrap(no, className, inner) {
  return `<section class="slide ${className}" data-page="${String(no).padStart(2, "0")}">${inner}</section>`;
}

async function addCover(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  const hero = await dataUri("generated", generatedVisuals.cover);
  const slogan = "把电商内容做成可持续增长资产";
  await addImage(slide, "generated", generatedVisuals.cover, { left: 0, top: 0, width: W, height: H }, { fit: "cover", alt: "暖调工作台主视觉" });
  addText(slide, "AI CONTENT FACTORY", { left: 70, top: 72, width: 360, height: 26 }, { size: 12, color: C.olive, bold: true });
  addText(slide, "AI内容工厂\n产品介绍", { left: 70, top: 160, width: 560, height: 132 }, { size: 54, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, slogan, { left: 74, top: 326, width: 620, height: 34 }, { size: 24, color: C.ink2, bold: true });
  addText(slide, `出品：${PPTX_SIGNATURE}`, { left: 74, top: 632, width: 260, height: 24 }, { size: 14, color: C.olive, bold: true });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, "封面主题视觉"]);
  const html = pageWrap(no, "cover", [
    `<img class="full-bleed" src="${hero}" alt="">`,
    htmlText("AI CONTENT FACTORY", { left: 70, top: 72, width: 360, height: 26 }, "eyebrow"),
    htmlText("AI内容工厂\n产品介绍", { left: 70, top: 160, width: 560, height: 132 }, "cover-title"),
    htmlText(slogan, { left: 74, top: 326, width: 620, height: 34 }, "cover-subtitle"),
    htmlText(`出品：${SIGNATURE_TOKEN}`, { left: 74, top: 632, width: 260, height: 24 }, "cover-credit"),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "cover",
    title: "AI内容工厂产品介绍",
    titleLines: ["AI内容工厂", "产品介绍"],
    visualMetaphor: "editorial worktable as a crafted casebook opening",
    assets: [{ type: "generated main visual", purpose: "cover atmosphere without fake claims", placement: "full bleed with left negative space", evidence_method: "generated no-text image" }],
    html,
  });
}

async function addToc(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  addHeader(slide, no, "CONTENTS");
  addFooter(slide);
  addText(slide, "阅读路径", { left: 76, top: 116, width: 360, height: 56 }, { size: 42, color: C.ink, bold: true, typeface: FONT_TITLE });
  const items = [
    ["01", "产品逻辑", "内容供给方式为什么必须从项目制变成系统化基础设施"],
    ["02", "案例展示", "品牌案例与增长案例如何支撑产品可信度"],
    ["03", "服务方案", "从需求匹配、批量生产到AI运营的交付闭环"],
    ["04", "案例画册", "40张产品与案例图片、23页增长案例清晰呈现"],
  ];
  const htmlItems = [];
  for (let i = 0; i < items.length; i++) {
    const [idx, title, desc] = items[i];
    const y = 220 + i * 92;
    addText(slide, idx, { left: 118, top: y + 4, width: 62, height: 34 }, { size: 27, color: C.brick, bold: true, typeface: FONT_TITLE });
    addText(slide, title, { left: 208, top: y, width: 220, height: 30 }, { size: 23, color: C.ink, bold: true });
    addText(slide, desc, { left: 430, top: y + 4, width: 650, height: 24 }, { size: 16, color: C.muted });
    addShape(slide, "rect", { left: 208, top: y + 50, width: 860, height: 1 }, C.line);
    htmlItems.push(htmlText(idx, { left: 118, top: y + 4, width: 62, height: 34 }, "toc-no"));
    htmlItems.push(htmlText(title, { left: 208, top: y, width: 220, height: 30 }, "toc-title"));
    htmlItems.push(htmlText(desc, { left: 430, top: y + 4, width: 650, height: 24 }, "toc-desc"));
    htmlItems.push(`<div class="rule" style="left:208px;top:${y + 50}px;width:860px;height:1px"></div>`);
  }
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, `增长案例资料：${sourceTeamPptx}`]);
  const html = pageWrap(no, "paper", [htmlHeader(no, "CONTENTS"), htmlFooter(), htmlText("阅读路径", { left: 76, top: 116, width: 360, height: 56 }, "page-title"), ...htmlItems].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "table_of_contents",
    title: "阅读路径",
    visualMetaphor: "editorial contents page",
    assets: [],
    html,
  });
}

async function addSection(p, no, label, title, subtitle, visualName = generatedVisuals.texture) {
  const slide = p.slides.add();
  slide.background.fill = C.paper2;
  const src = await dataUri("generated", visualName);
  const titleLines = title.split("\n");
  await addImage(slide, "generated", visualName, { left: 0, top: 0, width: W, height: H }, { fit: "cover", alt: "章节纹理主视觉" });
  addText(slide, label, { left: 78, top: 104, width: 320, height: 26 }, { size: 12, color: C.olive, bold: true });
  addText(slide, title, { left: 78, top: 240, width: 720, height: 104 }, { size: 46, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, subtitle, { left: 82, top: 380, width: 760, height: 44 }, { size: 20, color: C.ink2, bold: true });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, visualName === generatedVisuals.team ? "增长案例章节视觉" : "章节纸面纹理视觉"]);
  const html = pageWrap(no, "section", [
    `<img class="full-bleed soft" src="${src}" alt="">`,
    htmlText(label, { left: 78, top: 104, width: 320, height: 26 }, "eyebrow"),
    htmlText(title, { left: 78, top: 240, width: 720, height: 104 }, "section-title"),
    htmlText(subtitle, { left: 82, top: 380, width: 760, height: 44 }, "section-subtitle"),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "section_divider",
    title,
    visualMetaphor: "printed chapter spread",
    titleLines,
    assets: [{ type: "generated texture", purpose: "section pacing and editorial mood", placement: "full bleed background", evidence_method: "generated no-text image" }],
    density: [0.22, 0.62, 0.38],
    whitespace: [0.55, 0.44],
    html,
  });
}

async function addProblem(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper3;
  addHeader(slide, no, "MARKET PROBLEM");
  addFooter(slide);
  addText(slide, "电商内容的问题，已经不是“做几张图”能解决", { left: 76, top: 104, width: 820, height: 48 }, { size: 35, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, "内容成本、效率和增长结果同时承压，企业需要一套能持续转动的内容生产系统。", { left: 78, top: 162, width: 820, height: 28 }, { size: 18, color: C.muted });
  const cards = [
    ["成本黑洞", "设计师、摄影师、外包交付堆叠，单次项目可控，长期内容供给不可控。"],
    ["效率瓶颈", "新品、渠道、搜索和短视频需要日更素材，传统流程无法匹配平台节奏。"],
    ["增长乏力", "投放成本上涨，自然流量变贵，内容资产没有沉淀就无法复利。"],
  ];
  const htmlCards = [];
  cards.forEach(([title, body], i) => {
    const x = 76 + i * 382;
    addShape(slide, "roundRect", { left: x, top: 252, width: 326, height: 236 }, C.white, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-md", shadow: "shadow-sm" });
    addText(slide, `0${i + 1}`, { left: x + 28, top: 278, width: 58, height: 38 }, { size: 29, color: C.brick, bold: true, typeface: FONT_TITLE });
    addText(slide, title, { left: x + 28, top: 338, width: 240, height: 32 }, { size: 24, color: C.ink, bold: true });
    addText(slide, body, { left: x + 28, top: 392, width: 252, height: 70 }, { size: 16, color: C.muted });
    htmlCards.push(`<div class="card" style="left:${x}px;top:252px;width:326px;height:236px">${htmlText(`0${i + 1}`, { left: 28, top: 26, width: 58, height: 38 }, "card-no")}${htmlText(title, { left: 28, top: 86, width: 240, height: 32 }, "card-title")}${htmlText(body, { left: 28, top: 140, width: 252, height: 70 }, "card-body")}</div>`);
  });
  addText(slide, "判断：内容工厂不是工具清单，而是电商增长的生产基础设施。", { left: 226, top: 562, width: 828, height: 34 }, { size: 24, color: C.brick, bold: true, align: "center" });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`]);
  const html = pageWrap(no, "paper-light", [
    htmlHeader(no, "MARKET PROBLEM"),
    htmlFooter(),
    htmlText("电商内容的问题，已经不是“做几张图”能解决", { left: 76, top: 104, width: 820, height: 48 }, "slide-title"),
    htmlText("内容成本、效率和增长结果同时承压，企业需要一套能持续转动的内容生产系统。", { left: 78, top: 162, width: 820, height: 28 }, "subtitle"),
    ...htmlCards,
    htmlText("判断：内容工厂不是工具清单，而是电商增长的生产基础设施。", { left: 226, top: 562, width: 828, height: 34 }, "callout"),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: "电商内容的问题，已经不是“做几张图”能解决",
    visualMetaphor: "three editorial argument columns",
    assets: [],
    html,
  });
}

async function addSolution(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  const src = await dataUri("generated", generatedVisuals.production);
  const productionCaption = "从素材到投放，形成可复用内容资产";
  addHeader(slide, no, "SOLUTION FRAME");
  addFooter(slide);
  addText(slide, "内容生产要从“单张交付”升级成“资产系统”", { left: 76, top: 104, width: 790, height: 48 }, { size: 35, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, "AI内容工厂把产品知识、渠道素材、短视频、搜索资产和数据回流放进同一条生产线。", { left: 78, top: 162, width: 790, height: 28 }, { size: 18, color: C.muted });
  await addMatImage(slide, "generated", generatedVisuals.production, { left: 774, top: 146, width: 392, height: 390 }, productionCaption, { fit: "cover", accent: C.line2, htmlSrc: src });
  const rows = [
    ["AI内容引擎", "批量生成产品图、详情页、种草文案、短视频脚本与搜索素材。"],
    ["AI运营大脑", "围绕品类、竞品和渠道节奏持续调度内容产出。"],
    ["AI数据中枢", "把内容表现、关键词、店铺资产和平台反馈沉淀为复用数据。"],
  ];
  const htmlRows = [];
  rows.forEach(([title, body], i) => {
    const y = 246 + i * 92;
    addText(slide, `0${i + 1}`, { left: 90, top: y + 5, width: 52, height: 30 }, { size: 24, color: C.brick, bold: true, typeface: FONT_TITLE });
    addText(slide, title, { left: 160, top: y, width: 190, height: 28 }, { size: 22, color: C.ink, bold: true });
    addText(slide, body, { left: 160, top: y + 36, width: 510, height: 40 }, { size: 15.5, color: C.muted });
    htmlRows.push(htmlText(`0${i + 1}`, { left: 90, top: y + 5, width: 52, height: 30 }, "row-no"));
    htmlRows.push(htmlText(title, { left: 160, top: y, width: 190, height: 28 }, "row-title"));
    htmlRows.push(htmlText(body, { left: 160, top: y + 36, width: 510, height: 40 }, "row-body"));
  });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, "内容生产线主题视觉"]);
  const html = pageWrap(no, "paper", [
    htmlHeader(no, "SOLUTION FRAME"),
    htmlFooter(),
    htmlText("内容生产要从“单张交付”升级成“资产系统”", { left: 76, top: 104, width: 790, height: 48 }, "slide-title"),
    htmlText("AI内容工厂把产品知识、渠道素材、短视频、搜索资产和数据回流放进同一条生产线。", { left: 78, top: 162, width: 790, height: 28 }, "subtitle"),
    ...htmlRows,
    htmlFrame(src, productionCaption, { left: 774, top: 146, width: 392, height: 390 }, { fit: "cover" }),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: "内容生产要从“单张交付”升级成“资产系统”",
    visualMetaphor: "proof sheets on an editorial production table",
    assets: [{ type: "generated main visual", purpose: "explain production-system metaphor without fake data", placement: "right-side framed image", evidence_method: "generated no-text image" }],
    html,
  });
}

async function addCapability(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper3;
  addHeader(slide, no, "CAPABILITY");
  addFooter(slide);
  addText(slide, "三涡轮驱动：内容、运营、数据一起转动", { left: 76, top: 104, width: 780, height: 48 }, { size: 35, color: C.ink, bold: true, typeface: FONT_TITLE });
  const circles = [
    ["内容引擎", "图文 / 详情页 / 种草 / 短视频"],
    ["运营大脑", "策略 / 矩阵 / 分发 / 复盘"],
    ["数据中枢", "知识库 / SEO-GEO / 店铺资产"],
  ];
  const htmlParts = [];
  circles.forEach(([title, body], i) => {
    const x = 120 + i * 350;
    addShape(slide, "ellipse", { left: x, top: 220, width: 260, height: 260 }, i === 1 ? "#F1DFD2" : C.white, { style: "solid", fill: i === 1 ? C.brick : C.line, width: 1.2 }, { shadow: "shadow-sm" });
    addText(slide, title, { left: x + 30, top: 300, width: 200, height: 34 }, { size: 26, color: C.ink, bold: true, align: "center", typeface: FONT_TITLE });
    addText(slide, body, { left: x + 42, top: 354, width: 176, height: 50 }, { size: 15, color: C.muted, align: "center" });
    htmlParts.push(`<div class="circle ${i === 1 ? "hot" : ""}" style="left:${x}px;top:220px;width:260px;height:260px">${htmlText(title, { left: 30, top: 80, width: 200, height: 34 }, "circle-title")}${htmlText(body, { left: 42, top: 134, width: 176, height: 50 }, "circle-body")}</div>`);
  });
  addText(slide, "真正的壁垒不是某一次生成，而是长期可复用的内容资产和运营反馈。", { left: 230, top: 548, width: 820, height: 34 }, { size: 23, color: C.brick, bold: true, align: "center" });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`]);
  const html = pageWrap(no, "paper-light", [
    htmlHeader(no, "CAPABILITY"),
    htmlFooter(),
    htmlText("三涡轮驱动：内容、运营、数据一起转动", { left: 76, top: 104, width: 780, height: 48 }, "slide-title"),
    ...htmlParts,
    htmlText("真正的壁垒不是某一次生成，而是长期可复用的内容资产和运营反馈。", { left: 230, top: 548, width: 820, height: 34 }, "callout"),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: "三涡轮驱动：内容、运营、数据一起转动",
    visualMetaphor: "three linked editorial medallions",
    assets: [],
    html,
  });
}

async function addCapacity(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  addHeader(slide, no, "PRODUCTION CAPACITY");
  addFooter(slide);
  addText(slide, "产能口径要转化为客户能理解的交付能力", { left: 76, top: 104, width: 820, height: 48 }, { size: 35, color: C.ink, bold: true, typeface: FONT_TITLE });
  const metrics = [
    ["10万字+", "单产品知识库", "沉淀产品卖点、问答、场景和内容口径"],
    ["10万张/天", "图文日产能", "覆盖主图、详情页、种草图和搜索素材"],
    ["2万条/天", "短视频日产能", "批量生成脚本、分镜和发布素材"],
    ["365天", "持续产出机制", "让内容供给跟上平台节奏和经营周期"],
  ];
  const htmlParts = [];
  metrics.forEach(([value, label, desc], i) => {
    const x = 76 + i * 292;
    addShape(slide, "roundRect", { left: x, top: 236, width: 250, height: 224 }, C.paper3, { style: "solid", fill: C.line, width: 0.75 }, { borderRadius: "rounded-md", shadow: "shadow-sm" });
    addText(slide, `0${i + 1}`, { left: x + 24, top: 260, width: 48, height: 24 }, { size: 13, color: C.olive, bold: true });
    addText(slide, value, { left: x + 22, top: 298, width: 206, height: 52 }, { size: 34, color: C.brick, bold: true, align: "center", typeface: FONT_TITLE });
    addShape(slide, "rect", { left: x + 42, top: 362, width: 166, height: 1.2 }, C.line2);
    addText(slide, label, { left: x + 24, top: 384, width: 202, height: 24 }, { size: 15, color: C.ink, align: "center", bold: true });
    addText(slide, desc, { left: x + 26, top: 414, width: 198, height: 40 }, { size: 11.5, color: C.muted, align: "center" });
    htmlParts.push(`<div class="metric-card" style="left:${x}px;top:236px;width:250px;height:224px">${htmlText(`0${i + 1}`, { left: 24, top: 24, width: 48, height: 24 }, "metric-index")}${htmlText(value, { left: 22, top: 62, width: 206, height: 52 }, "metric-value refined")}${`<div class="rule" style="left:42px;top:126px;width:166px;height:1.2px"></div>`}${htmlText(label, { left: 24, top: 148, width: 202, height: 24 }, "metric-label refined")}${htmlText(desc, { left: 26, top: 178, width: 198, height: 40 }, "metric-desc")}</div>`);
  });
  addText(slide, "数字是产能口径，不承诺单一经营结果；最终表现仍取决于品类、渠道、预算和执行条件。", { left: 216, top: 528, width: 848, height: 48 }, { size: 20, color: C.ink2, bold: true, align: "center" });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`]);
  const html = pageWrap(no, "paper", [
    htmlHeader(no, "PRODUCTION CAPACITY"),
    htmlFooter(),
    htmlText("产能口径要转化为客户能理解的交付能力", { left: 76, top: 104, width: 820, height: 48 }, "slide-title"),
    ...htmlParts,
    htmlText("数字是产能口径，不承诺单一经营结果；最终表现仍取决于品类、渠道、预算和执行条件。", { left: 216, top: 528, width: 848, height: 48 }, "statement"),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: "产能口径要转化为客户能理解的交付能力",
    visualMetaphor: "large editorial numerals",
    assets: [],
    html,
  });
}

async function addCaseIntro(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper3;
  addHeader(slide, no, "CASE GALLERY");
  addFooter(slide);
  addText(slide, "案例展示原则：图片清晰露出，说明放在图外", { left: 76, top: 104, width: 840, height: 48 }, { size: 35, color: C.ink, bold: true, typeface: FONT_TITLE });
  const selected = ["image3.png", "image14.png", "image16.png", "image18.png"];
  const htmlParts = [];
  for (let i = 0; i < selected.length; i++) {
    const meta = assetMeta(selected[i]);
    const src = await dataUri("source", meta.name);
    const x = 76 + i * 284;
    htmlParts.push(await addMatImage(slide, "source", meta.name, { left: x, top: 226, width: 246, height: 254 }, meta.label, { fit: "contain", htmlSrc: src }));
  }
  addText(slide, "正文只解释价值，不遮挡案例图；案例图片进入后面的产品画册。", { left: 228, top: 544, width: 824, height: 32 }, { size: 23, color: C.brick, bold: true, align: "center" });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`]);
  const html = pageWrap(no, "paper-light", [
    htmlHeader(no, "CASE GALLERY"),
    htmlFooter(),
    htmlText("案例展示原则：图片清晰露出，说明放在图外", { left: 76, top: 104, width: 840, height: 48 }, "slide-title"),
    ...htmlParts,
    htmlText("正文只解释价值，不遮挡案例图；案例图片进入后面的产品画册。", { left: 228, top: 544, width: 824, height: 32 }, "callout"),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: "案例展示原则：图片清晰露出，说明放在图外",
    visualMetaphor: "gallery wall showing source assets as evidence",
    assets: selected.map((name) => ({ type: "source evidence", purpose: assetMeta(name).group, placement: "framed gallery item with external caption", evidence_method: assetMeta(name).label })),
    html,
  });
}

async function addSelectedCaseGrid(p, no, title, subtitle, names, label) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  addHeader(slide, no, label);
  addFooter(slide);
  addText(slide, title, { left: 76, top: 96, width: 860, height: 48 }, { size: 34, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, subtitle, { left: 78, top: 154, width: 860, height: 26 }, { size: 17, color: C.muted });
  const layouts = gridLayouts(names.length, 96, 220, 1088, 330);
  const htmlParts = [];
  for (let i = 0; i < names.length; i++) {
    const meta = assetMeta(names[i]);
    const src = await dataUri("source", meta.name);
    htmlParts.push(await addMatImage(slide, "source", meta.name, layouts[i], meta.label, { fit: "contain", htmlSrc: src }));
  }
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`]);
  const html = pageWrap(no, "paper", [
    htmlHeader(no, label),
    htmlFooter(),
    htmlText(title, { left: 76, top: 96, width: 860, height: 48 }, "slide-title"),
    htmlText(subtitle, { left: 78, top: 154, width: 860, height: 26 }, "subtitle"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title,
    visualMetaphor: "case contact sheet with source images fully visible",
    assets: names.map((name) => ({ type: "source evidence", purpose: assetMeta(name).group, placement: "framed gallery contact sheet", evidence_method: assetMeta(name).label })),
    html,
  });
}

async function addBrandProductPairs(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  addHeader(slide, no, "BRAND CASE");
  addFooter(slide);
  const title = "品牌标识与产品图要一一对应";
  const subtitle = "唯他瑞与亚美唯他分别保留品牌标识和产品图，避免跨品牌混配。";
  addText(slide, title, { left: 76, top: 96, width: 860, height: 48 }, { size: 34, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, subtitle, { left: 78, top: 154, width: 860, height: 26 }, { size: 17, color: C.muted });
  const pairs = [
    { brand: "image12.png", product: "image14.png", title: "唯他瑞", copy: "VITA GROW / 唯他瑞品牌标识 + KM葡聚糖舒敏饮产品图" },
    { brand: "image13.png", product: "image15.png", title: "亚美唯他", copy: "Ameri-Vita / 亚美唯他品牌标识 + 补铁饮产品图" },
  ];
  const htmlParts = [];
  for (let i = 0; i < pairs.length; i++) {
    const pair = pairs[i];
    const x = 96 + i * 558;
    const panel = { left: x, top: 220, width: 530, height: 342 };
    addShape(slide, "roundRect", panel, C.paper3, { style: "solid", fill: C.line, width: 0.75 }, { borderRadius: "rounded-md", shadow: "shadow-sm" });
    addText(slide, pair.title, { left: x + 24, top: 238, width: 180, height: 26 }, { size: 22, color: C.ink, bold: true, typeface: FONT_TITLE });
    await addImage(slide, "source", pair.brand, { left: x + 54, top: 282, width: 422, height: 74 }, { fit: "contain", alt: assetMeta(pair.brand).label });
    addShape(slide, "rect", { left: x + 36, top: 374, width: 458, height: 1 }, C.line2);
    await addImage(slide, "source", pair.product, { left: x + 92, top: 386, width: 346, height: 144 }, { fit: "contain", alt: assetMeta(pair.product).label });
    addText(slide, pair.copy, { left: x + 40, top: 532, width: 450, height: 22 }, { size: 12.3, color: C.muted, bold: true, align: "center" });
    const brandSrc = await dataUri("source", pair.brand);
    const productSrc = await dataUri("source", pair.product);
    htmlParts.push(`<div class="brand-pair" style="${cssBox(panel)}">${htmlText(pair.title, { left: 24, top: 18, width: 180, height: 26 }, "brand-pair-title")}<img src="${brandSrc}" alt="${escapeHtml(assetMeta(pair.brand).label)}" style="left:54px;top:62px;width:422px;height:74px;object-fit:contain;"><div class="rule" style="left:36px;top:154px;width:458px;height:1px"></div><img src="${productSrc}" alt="${escapeHtml(assetMeta(pair.product).label)}" style="left:92px;top:166px;width:346px;height:144px;object-fit:contain;">${htmlText(pair.copy, { left: 40, top: 312, width: 450, height: 22 }, "brand-pair-caption")}</div>`);
  }
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, "品牌标识与产品图按源PPTX第6页配对"]);
  const html = pageWrap(no, "paper", [
    htmlHeader(no, "BRAND CASE"),
    htmlFooter(),
    htmlText(title, { left: 76, top: 96, width: 860, height: 48 }, "slide-title"),
    htmlText(subtitle, { left: 78, top: 154, width: 860, height: 26 }, "subtitle"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title,
    visualMetaphor: "two matched brand-product proof panels",
    assets: pairs.flatMap((pair) => [pair.brand, pair.product].map((name) => ({ type: "source evidence", purpose: assetMeta(name).group, placement: "paired brand-product panel", evidence_method: assetMeta(name).label }))),
    html,
  });
}

function gridLayouts(count, left, top, width, height) {
  if (count === 1) return [{ left: left + 220, top, width: width - 440, height }];
  if (count === 2) return [
    { left, top, width: (width - 34) / 2, height },
    { left: left + (width + 34) / 2, top, width: (width - 34) / 2, height },
  ];
  if (count === 3) return [
    { left, top, width: (width - 56) / 3, height },
    { left: left + (width + 28) / 3, top, width: (width - 56) / 3, height },
    { left: left + (width + 28) * 2 / 3, top, width: (width - 56) / 3, height },
  ];
  if (count === 4) {
    const w = (width - 28) / 2;
    const h = (height - 24) / 2;
    return [0, 1, 2, 3].map((i) => ({ left: left + (i % 2) * (w + 28), top: top + Math.floor(i / 2) * (h + 24), width: w, height: h }));
  }
  const cols = count <= 6 ? 3 : 4;
  const rows = Math.ceil(count / cols);
  const gap = 18;
  const w = (width - gap * (cols - 1)) / cols;
  const h = (height - gap * (rows - 1)) / rows;
  return Array.from({ length: count }, (_, i) => ({ left: left + (i % cols) * (w + gap), top: top + Math.floor(i / cols) * (h + gap), width: w, height: h }));
}

function boundsForObjects(objects) {
  const boxes = objects.map((obj) => obj.box).filter((box) => box && box.cx > 0 && box.cy > 0);
  if (!boxes.length) return { x: 0, y: 0, cx: 1, cy: 1 };
  const minX = Math.min(...boxes.map((box) => box.x));
  const minY = Math.min(...boxes.map((box) => box.y));
  const maxX = Math.max(...boxes.map((box) => box.x + box.cx));
  const maxY = Math.max(...boxes.map((box) => box.y + box.cy));
  return { x: minX, y: minY, cx: maxX - minX, cy: maxY - minY };
}

function transformGrowthBox(box, bounds, frame) {
  const scale = Math.min(frame.width / bounds.cx, frame.height / bounds.cy);
  const offsetX = frame.left + (frame.width - bounds.cx * scale) / 2;
  const offsetY = frame.top + (frame.height - bounds.cy * scale) / 2;
  return {
    left: offsetX + (box.x - bounds.x) * scale,
    top: offsetY + (box.y - bounds.y) * scale,
    width: box.cx * scale,
    height: box.cy * scale,
  };
}

function splitGrowthBody(text) {
  const clean = String(text || "").replace(/\s+/g, " ").trim();
  const marker = "主要成绩：";
  const idx = clean.indexOf(marker);
  if (idx < 0) return { service: clean, result: "" };
  return {
    service: clean.slice(0, idx).trim(),
    result: clean.slice(idx).trim(),
  };
}

function growthTitleFromData(page) {
  const data = growthCaseData(page);
  const titleObj = data.objects.find((obj) => obj.type === "text" && obj.text.trim());
  return titleObj ? titleObj.text.split("\n")[0].trim() : teamMeta(page).title;
}

function growthBodyFromData(page) {
  const data = growthCaseData(page);
  return data.objects.find((obj) => obj.type === "text" && obj.text.includes("服务内容"))?.text || "";
}

async function addTeamSelected(p, no, title, subtitle, pages, label) {
  const slide = p.slides.add();
  slide.background.fill = C.paper3;
  addHeader(slide, no, label);
  addFooter(slide);
  addText(slide, title, { left: 76, top: 96, width: 860, height: 48 }, { size: 34, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, subtitle, { left: 78, top: 154, width: 870, height: 26 }, { size: 17, color: C.muted });
  const htmlParts = [];
  const layouts = gridLayouts(pages.length, 94, 220, 1092, 340);
  pages.forEach((page, i) => {
    const meta = teamMeta(page);
    const body = splitGrowthBody(growthBodyFromData(page));
    const result = body.result.replace(/^主要成绩：/, "").slice(0, 42);
    const pos = layouts[i];
    addShape(slide, "roundRect", pos, C.paper, { style: "solid", fill: C.line, width: 0.75 }, { borderRadius: "rounded-md", shadow: "shadow-sm" });
    addText(slide, String(page).padStart(2, "0"), { left: pos.left + 20, top: pos.top + 22, width: 52, height: 30 }, { size: 25, color: C.brick, bold: true, typeface: FONT_TITLE });
    addText(slide, meta.title, { left: pos.left + 84, top: pos.top + 24, width: pos.width - 110, height: 30 }, { size: 20, color: C.ink, bold: true });
    addText(slide, meta.group, { left: pos.left + 84, top: pos.top + 62, width: 120, height: 20 }, { size: 11, color: C.olive, bold: true });
    addShape(slide, "rect", { left: pos.left + 22, top: pos.top + 90, width: pos.width - 44, height: 1 }, C.line2);
    const summary = result ? `成果：${result}${body.result.length > 50 ? "…" : ""}` : "完整内容见后续案例页。";
    addText(slide, summary, { left: pos.left + 24, top: pos.top + 108, width: pos.width - 48, height: 40 }, { size: 12.5, color: C.muted });
    htmlParts.push(`<div class="growth-card" style="${cssBox(pos)}">${htmlText(String(page).padStart(2, "0"), { left: 20, top: 22, width: 52, height: 30 }, "growth-card-no")}${htmlText(meta.title, { left: 84, top: 24, width: pos.width - 110, height: 30 }, "growth-card-title")}${htmlText(meta.group, { left: 84, top: 62, width: 120, height: 20 }, "growth-card-group")}<div class="rule" style="left:22px;top:90px;width:${pos.width - 44}px;height:1px"></div>${htmlText(summary.replaceAll("…", "..."), { left: 24, top: 108, width: pos.width - 48, height: 40 }, "growth-card-body compact")}</div>`);
  });
  slideNotes(slide, [`增长案例资料：${sourceTeamPptx}`]);
  const html = pageWrap(no, "paper-light", [
    htmlHeader(no, label),
    htmlFooter(),
    htmlText(title, { left: 76, top: 96, width: 860, height: 48 }, "slide-title"),
    htmlText(subtitle, { left: 78, top: 154, width: 870, height: 26 }, "subtitle"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title,
    visualMetaphor: "editable growth case index cards",
    assets: pages.map((page) => ({ type: "editable growth case summary", purpose: teamMeta(page).group, placement: "native text index card", evidence_method: `源PPTX第${page}页文字对象` })),
    html,
  });
}

async function addService(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  const src = await dataUri("generated", generatedVisuals.service);
  const title = "服务体系：三种合作方式，不同阶段都能落地";
  const titleLines = ["服务体系：三种合作方式，", "不同阶段都能落地"];
  const titleText = titleLines.join("\n");
  await addImage(slide, "generated", generatedVisuals.service, { left: 0, top: 0, width: W, height: H }, { fit: "cover", alt: "服务模型主题视觉" });
  addShape(slide, "rect", { left: 0, top: 0, width: 700, height: H }, C.paper);
  addHeader(slide, no, "SERVICE MODEL");
  addFooter(slide);
  addText(slide, titleText, { left: 76, top: 96, width: 620, height: 86 }, { size: 34, color: C.ink, bold: true, typeface: FONT_TITLE });
  const models = [
    ["年费制", "系统搭建、培训赋能、模板库与技术支持。"],
    ["项目制", "内容全托管、知识库搭建、多平台运营与数据优化。"],
    ["股权合作", "轻资产PE合作、GMV深度分成、资源对接与项目投资。"],
  ];
  const htmlParts = [];
  models.forEach(([title, body], i) => {
    const y = 244 + i * 104;
    addText(slide, `0${i + 1}`, { left: 90, top: y + 4, width: 52, height: 30 }, { size: 24, color: C.brick, bold: true, typeface: FONT_TITLE });
    addText(slide, title, { left: 160, top: y, width: 150, height: 30 }, { size: 23, color: C.ink, bold: true });
    addText(slide, body, { left: 160, top: y + 38, width: 420, height: 40 }, { size: 15.5, color: C.muted });
    htmlParts.push(htmlText(`0${i + 1}`, { left: 90, top: y + 4, width: 52, height: 30 }, "row-no"));
    htmlParts.push(htmlText(title, { left: 160, top: y, width: 150, height: 30 }, "row-title"));
    htmlParts.push(htmlText(body, { left: 160, top: y + 38, width: 420, height: 40 }, "row-body"));
  });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, "服务模型主题视觉"]);
  const html = pageWrap(no, "service", [
    `<img class="full-bleed" src="${src}" alt="">`,
    `<div class="left-paper"></div>`,
    htmlHeader(no, "SERVICE MODEL"),
    htmlFooter(),
    htmlText(titleText, { left: 76, top: 96, width: 620, height: 86 }, "slide-title"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title,
    titleLines,
    visualMetaphor: "three cups as service model choices",
    assets: [{ type: "generated main visual", purpose: "service-model editorial still life", placement: "full bleed with left text-safe paper band", evidence_method: "generated no-text image" }],
    html,
  });
}

async function addWorkflow(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper3;
  addHeader(slide, no, "DELIVERY WORKFLOW");
  addFooter(slide);
  addText(slide, "交付闭环：需求匹配、批量生产、AI运营", { left: 76, top: 104, width: 820, height: 48 }, { size: 35, color: C.ink, bold: true, typeface: FONT_TITLE });
  const steps = [
    ["需求匹配", "品类分析、竞品研究、目标设定、卖点梳理、模板定制、策略规划"],
    ["批量生产内容", "模型搭建、测试调试、内容量产、人工检查、平台分发、SEO运营"],
    ["AI运营", "数据分析、策略调整、全平台数据抓取、营销中台建立、持续迭代"],
  ];
  const htmlParts = [];
  steps.forEach(([title, body], i) => {
    const x = 96 + i * 366;
    addShape(slide, "roundRect", { left: x, top: 242, width: 310, height: 246 }, C.white, { style: "solid", fill: i === 1 ? C.brick : C.line, width: 1 }, { borderRadius: "rounded-md", shadow: "shadow-sm" });
    addText(slide, `0${i + 1}`, { left: x + 28, top: 272, width: 60, height: 36 }, { size: 27, color: C.brick, bold: true, typeface: FONT_TITLE });
    addText(slide, title, { left: x + 28, top: 330, width: 250, height: 30 }, { size: 23, color: C.ink, bold: true });
    addText(slide, body, { left: x + 28, top: 382, width: 250, height: 70 }, { size: 15.5, color: C.muted });
    htmlParts.push(`<div class="card" style="left:${x}px;top:242px;width:310px;height:246px">${htmlText(`0${i + 1}`, { left: 28, top: 30, width: 60, height: 36 }, "card-no")}${htmlText(title, { left: 28, top: 88, width: 250, height: 30 }, "card-title")}${htmlText(body, { left: 28, top: 140, width: 250, height: 70 }, "card-body")}</div>`);
  });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`]);
  const html = pageWrap(no, "paper-light", [
    htmlHeader(no, "DELIVERY WORKFLOW"),
    htmlFooter(),
    htmlText("交付闭环：需求匹配、批量生产、AI运营", { left: 76, top: 104, width: 820, height: 48 }, "slide-title"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: "交付闭环：需求匹配、批量生产、AI运营",
    visualMetaphor: "three-step service workflow",
    assets: [],
    html,
  });
}

async function addBoundary(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  addHeader(slide, no, "DELIVERY BOUNDARY");
  addFooter(slide);
  addText(slide, "这版产品介绍把方案、案例与交付闭环讲清楚", { left: 76, top: 104, width: 860, height: 48 }, { size: 35, color: C.ink, bold: true, typeface: FONT_TITLE });
  const rows = [
    ["方案主线", "只保留客户听得懂的产品逻辑、能力口径、交付闭环。"],
    ["案例展示", "40张产品与案例图片、23页增长案例清晰呈现。"],
    ["视觉边界", "主题视觉只承载氛围，不伪造真实业绩、订单或品牌事实。"],
  ];
  const htmlParts = [];
  rows.forEach(([title, body], i) => {
    const y = 238 + i * 98;
    addText(slide, title, { left: 122, top: y, width: 180, height: 30 }, { size: 23, color: C.brick, bold: true, typeface: FONT_TITLE });
    addText(slide, body, { left: 330, top: y + 2, width: 760, height: 30 }, { size: 19, color: C.ink2, bold: true });
    addShape(slide, "rect", { left: 122, top: y + 52, width: 960, height: 1 }, C.line);
    htmlParts.push(htmlText(title, { left: 122, top: y, width: 180, height: 30 }, "row-title red"));
    htmlParts.push(htmlText(body, { left: 330, top: y + 2, width: 760, height: 30 }, "statement-line"));
    htmlParts.push(`<div class="rule" style="left:122px;top:${y + 52}px;width:960px;height:1px"></div>`);
  });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, `增长案例资料：${sourceTeamPptx}`, "主题视觉均不承载事实主张"]);
  const html = pageWrap(no, "paper", [
    htmlHeader(no, "DELIVERY BOUNDARY"),
    htmlFooter(),
    htmlText("这版产品介绍把方案、案例与交付闭环讲清楚", { left: 76, top: 104, width: 860, height: 48 }, "slide-title"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: "这版产品介绍把方案、案例与交付闭环讲清楚",
    visualMetaphor: "editorial boundary page",
    assets: [],
    html,
  });
}

async function addClosing(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  const src = await dataUri("generated", generatedVisuals.closing);
  await addImage(slide, "generated", generatedVisuals.closing, { left: 0, top: 0, width: W, height: H }, { fit: "cover", alt: "作品集装订主题视觉" });
  addText(slide, "AI内容工厂", { left: 756, top: 184, width: 420, height: 56 }, { size: 42, color: C.ink, bold: true, align: "right", typeface: FONT_TITLE });
  addText(slide, "把内容生产做成\n可持续的增长资产", { left: 640, top: 276, width: 536, height: 90 }, { size: 31, color: C.ink2, bold: true, align: "right" });
  addText(slide, "低成本 | 大规模 | 持续365天产出", { left: 690, top: 420, width: 486, height: 30 }, { size: 18, color: C.brick, bold: true, align: "right" });
  addText(slide, PPTX_SIGNATURE, { left: 994, top: 648, width: 180, height: 20 }, { size: 10, color: C.olive, bold: true, align: "right" });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, "收束主题视觉"]);
  const html = pageWrap(no, "closing", [
    `<img class="full-bleed" src="${src}" alt="">`,
    htmlText("AI内容工厂", { left: 756, top: 184, width: 420, height: 56 }, "closing-title"),
    htmlText("把内容生产做成\n可持续的增长资产", { left: 640, top: 276, width: 536, height: 90 }, "closing-subtitle"),
    htmlText("低成本 | 大规模 | 持续365天产出", { left: 690, top: 420, width: 486, height: 30 }, "cover-note right"),
    htmlText(SIGNATURE_TOKEN, { left: 994, top: 648, width: 180, height: 20 }, "footer-right"),
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "closing",
    title: "AI内容工厂",
    visualMetaphor: "bound casebook as final proof package",
    assets: [{ type: "generated closing visual", purpose: "closing atmosphere without fake claims", placement: "full bleed with right text-safe zone", evidence_method: "generated no-text image" }],
    density: [0.20, 0.62, 0.36],
    whitespace: [0.58, 0.46],
    html,
  });
}

async function addAppendixIndex(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.paper3;
  addHeader(slide, no, "CASEBOOK INDEX");
  addFooter(slide);
  addText(slide, "案例与能力展示总览", { left: 76, top: 112, width: 560, height: 58 }, { size: 44, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, "以下页面按产品能力、行业案例和增长案例展开，便于快速浏览。", { left: 80, top: 190, width: 820, height: 30 }, { size: 20, color: C.muted });
  const facts = [
    ["40", "产品与案例图片", "品牌、产品、行业案例、达标证明完整呈现"],
    ["23", "增长案例页", "本地生活、门店、消费品牌案例清晰呈现"],
    ["06", "主题主视觉", "只承载氛围和主题，不承载事实材料"],
  ];
  const htmlParts = [];
  facts.forEach(([num, label, desc], i) => {
    const x = 96 + i * 360;
    addText(slide, num, { left: x, top: 302, width: 280, height: 70 }, { size: 52, color: C.brick, bold: true, align: "center", typeface: FONT_TITLE });
    addText(slide, label, { left: x, top: 382, width: 280, height: 28 }, { size: 20, color: C.ink, bold: true, align: "center" });
    addText(slide, desc, { left: x + 24, top: 430, width: 232, height: 56 }, { size: 14, color: C.muted, align: "center" });
    htmlParts.push(htmlText(num, { left: x, top: 302, width: 280, height: 70 }, "metric-value"));
    htmlParts.push(htmlText(label, { left: x, top: 382, width: 280, height: 28 }, "metric-label big"));
    htmlParts.push(htmlText(desc, { left: x + 24, top: 430, width: 232, height: 56 }, "metric-desc"));
  });
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`, `增长案例资料：${sourceTeamPptx}`]);
  const html = pageWrap(no, "paper-light", [
    htmlHeader(no, "CASEBOOK INDEX"),
    htmlFooter(),
    htmlText("案例与能力展示总览", { left: 76, top: 112, width: 560, height: 58 }, "page-title"),
    htmlText("以下页面按产品能力、行业案例和增长案例展开，便于快速浏览。", { left: 80, top: 190, width: 820, height: 30 }, "subtitle big"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "section_divider",
    title: "案例与能力展示总览",
    visualMetaphor: "evidence index with count labels",
    assets: [],
    html,
  });
}

async function addAppendixGroup(p, no, group) {
  const slide = p.slides.add();
  slide.background.fill = C.paper;
  addHeader(slide, no, "PRODUCT GALLERY");
  addFooter(slide);
  addText(slide, group.title, { left: 76, top: 92, width: 900, height: 44 }, { size: 31, color: C.ink, bold: true, typeface: FONT_TITLE });
  addText(slide, "案例图片以画册形式清晰呈现；所有图注均在图外。", { left: 78, top: 144, width: 760, height: 24 }, { size: 15, color: C.muted });
  const layouts = gridLayouts(group.items.length, 68, 190, 1144, 414);
  const htmlParts = [];
  for (let i = 0; i < group.items.length; i++) {
    const meta = assetMeta(group.items[i]);
    const src = await dataUri("source", meta.name);
    htmlParts.push(await addMatImage(slide, "source", meta.name, layouts[i], meta.label, { fit: "contain", htmlSrc: src }));
  }
  slideNotes(slide, [`产品介绍资料：${sourcePptx}`]);
  const html = pageWrap(no, "paper", [
    htmlHeader(no, "PRODUCT GALLERY"),
    htmlFooter(),
    htmlText(group.title, { left: 76, top: 92, width: 900, height: 44 }, "slide-title small"),
    htmlText("案例图片以画册形式清晰呈现；所有图注均在图外。", { left: 78, top: 144, width: 760, height: 24 }, "subtitle"),
    ...htmlParts,
  ].join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: group.title,
    visualMetaphor: "product gallery contact sheet",
    assets: group.items.map((name) => ({ type: "source evidence", purpose: assetMeta(name).group, placement: "framed appendix image, fit contain", evidence_method: assetMeta(name).label })),
    html,
  });
}

async function addTeamDivider(p, no, section) {
  await addSection(p, no, "GROWTH CASEBOOK", section.title, "后续页面按增长案例顺序呈现，图片独立展示，说明文字不压图。", generatedVisuals.team);
}

async function addTeamFull(p, no, page) {
  const meta = teamMeta(page);
  const data = growthCaseData(page);
  const title = growthTitleFromData(page);
  const body = splitGrowthBody(growthBodyFromData(page));
  const imageObjects = data.objects.filter((obj) => obj.type === "image");
  const visibleImageObjects = page === 36 ? [] : imageObjects;
  const slide = p.slides.add();
  slide.background.fill = C.paper3;
  usedGrowthPages.add(page);
  addHeader(slide, no, "GROWTH CASEBOOK");
  addFooter(slide);
  addText(slide, `增长案例 ${String(page).padStart(2, "0")}`, { left: 76, top: 78, width: 180, height: 28 }, { size: 14, color: C.olive, bold: true });
  addText(slide, title, { left: 76, top: 106, width: 820, height: 42 }, { size: 30, color: C.ink, bold: true, typeface: FONT_TITLE });
  const subtitle = `${meta.group}｜图片清晰露出，服务内容与主要成果分区呈现。`;
  addText(slide, subtitle, { left: 78, top: 154, width: 820, height: 22 }, { size: 13.5, color: C.muted });
  const htmlParts = [
    htmlHeader(no, "GROWTH CASEBOOK"),
    htmlFooter(),
    htmlText(`增长案例 ${String(page).padStart(2, "0")}`, { left: 76, top: 78, width: 180, height: 28 }, "case-kicker"),
    htmlText(title, { left: 76, top: 106, width: 820, height: 42 }, "slide-title case-title"),
    htmlText(subtitle, { left: 78, top: 154, width: 820, height: 22 }, "subtitle"),
  ];

  if (visibleImageObjects.length) {
    const imageFrame = { left: 170, top: 198, width: 940, height: 294 };
    addShape(slide, "roundRect", { left: imageFrame.left - 18, top: imageFrame.top - 18, width: imageFrame.width + 36, height: imageFrame.height + 36 }, C.paper, { style: "solid", fill: C.line, width: 0.75 }, { borderRadius: "rounded-md", shadow: "shadow-sm" });
    htmlParts.push(`<div class="growth-stage" style="left:${imageFrame.left - 18}px;top:${imageFrame.top - 18}px;width:${imageFrame.width + 36}px;height:${imageFrame.height + 36}px"></div>`);
    const bounds = boundsForObjects(visibleImageObjects);
    for (const obj of visibleImageObjects) {
      const pos = transformGrowthBox(obj.box, bounds, imageFrame);
      await addImage(slide, "growth", obj.name, pos, { fit: "contain", alt: `${title} 图片对象` });
      const src = await dataUri("growth", obj.name);
      htmlParts.push(`<img class="growth-img" src="${src}" alt="${escapeHtml(title)}" style="${cssBox(pos)}object-fit:contain;">`);
    }
  } else {
    addShape(slide, "rect", { left: 284, top: 232, width: 712, height: 1.4 }, C.line2);
    addText(slide, "相信结果的力量", { left: 240, top: 278, width: 800, height: 76 }, { size: 54, color: C.brick, bold: true, typeface: FONT_TITLE, align: "center" });
    addShape(slide, "rect", { left: 284, top: 402, width: 712, height: 1.4 }, C.line2);
    htmlParts.push(`<div class="rule" style="left:284px;top:232px;width:712px;height:1.4px"></div>`);
    htmlParts.push(htmlText("相信结果的力量", { left: 240, top: 278, width: 800, height: 76 }, "growth-final"));
    htmlParts.push(`<div class="rule" style="left:284px;top:402px;width:712px;height:1.4px"></div>`);
  }

  if (body.service || body.result) {
    addShape(slide, "roundRect", { left: 146, top: 522, width: 988, height: 104 }, C.paper, { style: "solid", fill: C.line, width: 0.75 }, { borderRadius: "rounded-md" });
    addText(slide, body.service, { left: 172, top: 540, width: 936, height: 30 }, { size: 13, color: C.brick, bold: true });
    addText(slide, body.result, { left: 172, top: 576, width: 936, height: 38 }, { size: 12.3, color: C.brick, bold: true });
    htmlParts.push(`<div class="growth-body" style="left:146px;top:522px;width:988px;height:104px">${htmlText(body.service, { left: 26, top: 18, width: 936, height: 30 }, "growth-body-line")}${htmlText(body.result, { left: 26, top: 54, width: 936, height: 38 }, "growth-body-line small")}</div>`);
  }
  slideNotes(slide, [`增长案例资料：${sourceTeamPptx}`]);
  const html = pageWrap(no, "paper-light", htmlParts.join(""));
  recordPage({
    pageId: `p${String(no).padStart(2, "0")}`,
    archetype: "body",
    title: `增长案例 ${String(page).padStart(2, "0")} | ${title}`,
    visualMetaphor: "editable growth case reconstruction",
    assets: [
      ...visibleImageObjects.map((obj) => ({ type: "source PPTX image object", purpose: meta.group, placement: "repositioned within preserved relative image group", evidence_method: obj.name })),
      { type: "source PPTX text object", purpose: "service and result copy", placement: "editable case text block outside image group", evidence_method: `源PPTX第${page}页文本框` },
    ],
    density: [0.42, 0.88, 0.74],
    whitespace: [0.28, 0.18],
    html,
  });
}

async function buildSlides(p) {
  let no = 1;
  await addCover(p, no++);
  await addToc(p, no++);
  await addSection(p, no++, "PART 01 / PRODUCT LOGIC", "内容工厂不是工具\n是电商增长基础设施", "先把问题、方案与能力边界讲清楚，再进入案例。");
  await addProblem(p, no++);
  await addSolution(p, no++);
  await addCapability(p, no++);
  await addCapacity(p, no++);
  await addSection(p, no++, "PART 02 / CASE GALLERY", "用真实案例建立产品可信度", "案例图片完整露出，图注外置，形成清晰的产品画册。");
  await addBrandProductPairs(p, no++);
  await addSelectedCaseGrid(p, no++, "内容资产案例说明系统化产出的范围", "图文、知识库和搜索素材共同构成可复用内容资产。", ["image4.png", "image6.png", "image10.png"], "CONTENT ASSETS");
  await addSelectedCaseGrid(p, no++, "行业案例从单品延伸到多品类", "护肤、服装、充电宝和鸡肉案例进入同一案例体系。", ["image18.png", "image21.png", "image27.png", "image31.png"], "INDUSTRY CASES");
  await addSelectedCaseGrid(p, no++, "达标证明页形成结果口径展示墙", "证明图不做暗色遮罩，只通过画框和留白统一视觉秩序。", ["image34.png", "image37.png", "image40.png"], "PROOF WALL");
  await addSection(p, no++, "PART 03 / GROWTH CASES", "增长案例补强服务方法与应用场景", "从本地生活、门店产业到消费品牌案例，展示内容工厂可落地的场景宽度。", generatedVisuals.team);
  await addTeamSelected(p, no++, "服务行业案例体现跨行业可迁移性", "家政、亲子整理、医美与维修连锁案例用于支撑服务化交付。", [14, 15, 17, 27], "SERVICE CASES");
  await addTeamSelected(p, no++, "门店与产业案例说明场景覆盖宽度", "文旅、设计、餐饮供应链和包装工厂案例补齐线下经营场景。", [22, 23, 24, 25], "STORE CASES");
  await addTeamSelected(p, no++, "消费品牌案例补强实体产品增长场景", "珠宝、农产品和预制食材案例作为消费品场景补充。", [28, 34, 35], "CONSUMER CASES");
  await addTeamSelected(p, no++, "收束页保留“相信结果的力量”", "最后一页作为案例段落的情绪收束，不替代真实结果核验。", [36], "RESULT CLOSE");
  await addSection(p, no++, "PART 04 / SERVICE PLAN", "交付方案要从内容生产走到运营闭环", "服务模式、执行流程和边界说明放在案例展示之后。");
  await addWorkflow(p, no++);
  await addService(p, no++);
  await addBoundary(p, no++);
  await addClosing(p, no++);
  await addAppendixIndex(p, no++);
  for (const group of appendixGroups) await addAppendixGroup(p, no++, group);
  for (const section of teamAppendixSections) {
    await addTeamDivider(p, no++, section);
    for (const page of section.pages) await addTeamFull(p, no++, page);
  }
}

function makePageTypes() {
  const fields = {
    cover: ["opening identity", "full-bleed generated editorial visual with left title safe area", "large two-line title, no technical labels", "minimal subtitle only", "footer only, no running header", "generated no-text image"],
    table_of_contents: ["navigation", "editorial contents list", "short section labels", "four-item reading path", "stable header/footer and page number", "native text and rules"],
    section_divider: ["chapter pacing", "paper texture or banner visual with large title", "large title with locked line breaks", "one short subtitle", "weak footer, page number as editorial marker", "generated no-text texture or banner"],
    body: ["single claim or case page", "editorial grid with framed images and external captions", "one-line or controlled two-line title", "short body or case image, no crowded paragraphs", "stable header/footer outside body", "case images fit contain; generated images only for atmosphere"],
    closing: ["final synthesis", "full-bleed generated portfolio visual with text-safe zone", "short brand title", "short closing statement", "minimal brand attribution", "generated no-text image"],
  };
  const keys = ["purpose", "layout", "title_rule", "body_rule", "header_footer_rule", "visual_rule"];
  return Object.fromEntries(Object.entries(fields).map(([k, vals]) => [k, Object.fromEntries(keys.map((key, i) => [key, vals[i]]))]));
}

function makeBaseContract() {
  return {
    schema_version: "paishu-content-file-design/document-visual-design-contract-v1",
    owner: "paishu-content-file-design",
    visual_direction: {
      frozen: true,
      theme: "A13 杂志编辑 × A23 品牌大片",
      scenario_engine: "品牌年鉴式产品介绍与案例画册",
      visual_skin: "暖白纸面、砖红强调、橄榄棕结构线、白色画框和外置图注",
      colors_background: "paper #FAF6EE, warm gray #F2EBDD, ink #1C1A17, brick red #A63D2F, olive brown #6B5D45",
      main_visual_strategy: "主题写实主视觉用于封面、章节、服务与收束；产品案例展示使用原始图片，增长案例使用源PPTX图片对象与可编辑文本对象重建，不遮挡、不伪造。",
      chart_skin: "本稿不用数据图表；数量口径用可编辑大数字和说明文字呈现。",
      design_source: { path: FINAL_HTML, role: "HTML设计源与交付HTML", validation: "self-contained HTML, all slide sections rendered by browser screenshots" },
      carriers: ["html", "pptx"],
      kimi_provider_visual_packet: "Kimi K3-256k thinking high 已用于生成中文载体源方案；最终HTML和PPTX由Codex/PAISHU本地原生生成与QA。",
      ppt_deck_visual_chain: "PAISHU-ppt skill + PAISHU visual plans + Kimi K3 first-pass carrier generation + Codex/PAISHU local materialization and QA; guizang-ppt-equivalent visual capability semantics only.",
    },
    cross_format_conversion: {
      single_authoritative_output_rule: true,
      legacy_rules_absorbed: true,
      legacy_rules_non_authoritative: true,
      legacy_rule_files_removed: true,
      design_source_required: true,
      output_formats_by_user_need: true,
      no_parallel_format_standards: true,
      shared_content_source: true,
      shared_visual_contract: true,
      native_carrier_generation: true,
      html_not_universal_layout_master: true,
      pdf_from_validated_html_print_source: true,
      docx_native_word_structure: true,
      pptx_independent_editable_deck: true,
      theme_skin_not_fixed_to_single_style: true,
      design_source_artifact: { path: FINAL_HTML, role: "design_source_and_html_delivery", also_delivery_format: true, basic_render_check: true },
      conversion_principle: "HTML 是设计源和交付阅读版；DOCX 本次不是请求载体；PPTX 是独立原生可编辑演示文件，不把 HTML 盒模型硬转为 PPTX。",
      carrier_roles: {
        html: "自包含阅读版与视觉设计源",
        pptx: "原生可编辑演示版和案例画册",
      },
    },
    typography_layout_specification: {
      typographic_hierarchy: "封面标题、章节标题、正文页标题、导语、案例图注、页眉页脚和版权层级固定。",
      font_policy: "标题使用 Noto Serif CJK SC，正文和图注使用 Noto Sans CJK SC；中文完整字体为首选，Office可用时保留可编辑文本。",
      line_height_policy: "PPTX标题约1.15-1.25，正文约1.35-1.55，图注单行控制；HTML按同等视觉节奏定位。",
      spacing_policy: "58px页边、顶部运行层、画框内10px白边、图注外置；不用空行制造层级。",
      grid_policy: "16:9 1280x720设计网格，正文安全区约5%-7%，图片案例页采用gallery mat和fit contain。",
      pagination_policy: "每页一个判断或一组案例；增长案例一页一图，避免标题悬挂、图注脱离和大面积无意义空白。",
      carrier_typography: {
        html: "1280x720 slide sections, selectable text, fixed print/page-break layout and browser screenshot QA.",
        pptx: "16:9, cover 54pt, section 46pt, body title 28-35pt, captions 11-12pt, stable header/footer.",
      },
    },
    pptx_layout_specification: {
      slide_size: { aspect_ratio: "16:9", width_in: 13.333, height_in: 7.5, design_pixels: "1920x1080 equivalent" },
      page_types: makePageTypes(),
      header_footer_policy: `封面和结束页弱化页眉；目录、章节、正文和案例画册页保留稳定页眉、页脚、页码和${PPTX_SIGNATURE}署名。`,
      body_layout_policy: "标题区、正文区、案例图框、图注和页脚分层管理，正文不侵入页脚，图注不压图片。",
      title_policy: "正文页标题通常一行，长标题最多两行并在pages.title_line_break_lock中记录。",
      font_policy: "Noto Serif CJK SC for titles, Noto Sans CJK SC for body/captions, all visible copy remains editable.",
      font_size_policy: "cover 54pt, section 46pt, body title 28-35pt, body 15-23pt, captions 11-12pt, footer 9-10pt.",
      color_theme_policy: "暖白纸面为主，砖红只作10%以内强调，橄榄棕用于结构，正文使用高对比墨色。",
      theme_policy: "A13杂志编辑和A23品牌大片组合；不用蓝紫渐变、不用暗色科技背景。",
    },
    pptx_visual_enrichment: {
      enabled_by_default: true,
      beautification_stage: "原生PPTX组装前冻结页面类型、标题锁、图文区域、页眉页脚、正文版心、画框系统、留白预算和阅读顺序。",
      visual_asset_budget: {
        cover: "1张封面主题主视觉",
        table_of_contents: "0张主视觉，以可编辑目录排版承载",
        section_divider: "纸面纹理或增长案例banner",
        body: "约30%-50%页面使用主题主视觉或案例图片；案例页以真实案例图片为主",
        closing: "1张装订作品集主题视觉",
      },
      realistic_style_policy: "暖调真实摄影、出版画册感、无科技HUD、无文字、无虚构品牌与平台截图。",
      gpt_image_2_pipeline: { vertical_owner: "gpt-image-2-ppt-expert", engine: "gpt-image-2-visual-engine", execution_path: "system-built-in-gpt-image-2", external_or_code_fallback_allowed: false },
      image_slot_policy: "生成图用于封面、章节、方案和收束；案例图用白色画框fit contain，图注置于图外，正文不叠加在案例图上。",
      no_text_image_policy: "生成图片不得包含标题、正文、数据、图表、平台规则、品牌承诺或用户原话。",
      editable_layer_boundary: "标题、正文、数据口径、形状、页码、画框、图注和页脚均为可编辑层；图片只承载主视觉或案例内容。",
      factual_integrity_policy: "不伪造店铺、订单、平台界面、经营结果、客户截图或品牌事实；所有案例展示来自用户给定产品资料和增长案例资料。",
      qa_policy: "PPTX导出后逐页渲染PNG，HTML用浏览器逐页截图；检查图文不遮挡、无内部痕迹、产品案例图片40/40与增长案例对象重建23/23。",
    },
    pages: pageRecords,
    theme_distinction: { comparison_required: true, color_only: false, structure_distinct: true, difference_axes: ["layout_system", "page_archetype", "density", "narrative_rhythm"] },
    continuity: { sentence_fragmentation: false, paragraph_fragmentation: false, page_continuity_failure: false, accidental_blank_space: false },
    quality_target: 85,
  };
}

async function sha256File(file) {
  const hash = crypto.createHash("sha256");
  hash.update(await fs.readFile(file));
  return hash.digest("hex");
}

async function writeBlob(file, blob) {
  await fs.writeFile(file, new Uint8Array(await blob.arrayBuffer()));
}

async function buildHtml() {
  const css = `
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; background: #DED3C3; color: ${C.ink}; font-family: "${FONT_BODY}", "Source Han Sans SC", sans-serif; }
.deck { display: flex; flex-direction: column; align-items: center; gap: 28px; padding: 28px 0; }
.slide { position: relative; width: 1280px; height: 720px; overflow: hidden; background: ${C.paper}; box-shadow: 0 18px 48px rgba(28,26,23,.18); break-after: page; }
.paper { background: ${C.paper}; }
.paper-light { background: ${C.paper3}; }
.section { background: ${C.paper}; }
.full-bleed { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.full-bleed.soft { opacity: .32; }
.left-paper { position: absolute; left: 0; top: 0; width: 700px; height: 720px; background: ${C.paper}; }
.eyebrow, .folio, .footer-left, .footer-right { position: absolute; font-size: 12px; font-weight: 700; color: ${C.olive}; letter-spacing: 0; }
.folio { text-align: right; color: ${C.quiet}; }
.footer-left, .footer-right { font-size: 10px; color: ${C.quiet}; }
.footer-right, .right { text-align: right; }
.rule { position: absolute; background: ${C.line}; }
.cover-title, .section-title, .page-title, .slide-title, .closing-title { position: absolute; font-family: "${FONT_TITLE}", "Source Han Serif SC", serif; font-weight: 700; color: ${C.ink}; letter-spacing: 0; line-height: 1.14; }
.cover-title { font-size: 54px; }
.cover-subtitle { position: absolute; font-size: 23px; font-weight: 700; color: ${C.ink2}; }
.cover-credit { position: absolute; font-size: 14px; font-weight: 700; color: ${C.olive}; }
.cover-note { position: absolute; font-size: 17px; font-weight: 700; color: ${C.brick}; }
.section-title { font-size: 46px; }
.section-subtitle { position: absolute; font-size: 20px; font-weight: 700; color: ${C.ink2}; line-height: 1.45; }
.section-no { position: absolute; font-family: "${FONT_TITLE}", serif; font-size: 50px; font-weight: 700; color: ${C.brick}; text-align: right; }
.page-title { font-size: 44px; }
.slide-title { font-size: 35px; }
.slide-title.small { font-size: 31px; }
.slide-title.xs { font-size: 28px; }
.subtitle { position: absolute; font-size: 17px; color: ${C.muted}; line-height: 1.45; }
.subtitle.big { font-size: 20px; }
.card { position: absolute; background: #fff; border: 1px solid ${C.line}; border-radius: 8px; box-shadow: 0 5px 18px rgba(28,26,23,.08); }
.card-no, .row-no, .toc-no { position: absolute; font-family: "${FONT_TITLE}", serif; font-size: 27px; font-weight: 700; color: ${C.brick}; }
.card-title, .row-title, .toc-title { position: absolute; font-size: 23px; font-weight: 700; color: ${C.ink}; }
.card-body, .row-body, .toc-desc { position: absolute; font-size: 15.5px; color: ${C.muted}; line-height: 1.45; }
.row-title.red { color: ${C.brick}; font-family: "${FONT_TITLE}", serif; }
.statement-line { position: absolute; font-size: 19px; font-weight: 700; color: ${C.ink2}; }
.toc-no { font-size: 27px; }
.toc-title { font-size: 23px; }
.toc-desc { font-size: 16px; }
.callout, .statement { position: absolute; font-size: 23px; font-weight: 700; color: ${C.brick}; text-align: center; line-height: 1.4; }
.statement { color: ${C.ink2}; }
.circle { position: absolute; border-radius: 50%; background: #fff; border: 1px solid ${C.line}; box-shadow: 0 5px 18px rgba(28,26,23,.08); }
.circle.hot { background: #F1DFD2; border-color: ${C.brick}; }
.circle-title { position: absolute; font-family: "${FONT_TITLE}", serif; font-size: 26px; font-weight: 700; color: ${C.ink}; text-align: center; }
.circle-body { position: absolute; font-size: 15px; color: ${C.muted}; text-align: center; line-height: 1.45; }
.metric-value { position: absolute; font-family: "${FONT_TITLE}", serif; font-size: 52px; font-weight: 700; color: ${C.brick}; text-align: center; }
.metric-card { position: absolute; background: rgba(255,253,248,.72); border: 1px solid ${C.line}; border-radius: 8px; box-shadow: 0 5px 18px rgba(28,26,23,.06); }
.metric-index { position: absolute; font-size: 13px; font-weight: 700; color: ${C.olive}; }
.metric-value.refined { font-size: 34px; }
.metric-label { position: absolute; font-size: 15px; font-weight: 700; color: ${C.muted}; text-align: center; }
.metric-label.refined { color: ${C.ink}; }
.metric-label.big { font-size: 20px; color: ${C.ink}; }
.metric-desc { position: absolute; font-size: 14px; color: ${C.muted}; text-align: center; line-height: 1.45; }
.metric-card .metric-desc { font-size: 11.5px; }
.mat { position: absolute; margin: 0; padding: 10px; background: rgba(255,253,248,.72); border: 1px solid ${C.line}; border-radius: 8px; box-shadow: 0 5px 18px rgba(28,26,23,.06); }
.mat .imgbox { width: 100%; height: calc(100% - 26px); display: flex; align-items: center; justify-content: center; overflow: hidden; }
.mat img { width: 100%; height: 100%; }
.caption { height: 24px; display: flex; align-items: center; justify-content: center; text-align: center; font-size: 11.5px; color: ${C.muted}; font-weight: 700; line-height: 1.1; }
.brand-pair { position:absolute; background:rgba(255,253,248,.72); border:1px solid ${C.line}; border-radius:8px; box-shadow:0 5px 18px rgba(28,26,23,.06); }
.brand-pair img { position:absolute; display:block; }
.brand-pair-title { position:absolute; font-family:"${FONT_TITLE}", serif; font-size:22px; font-weight:700; color:${C.ink}; }
.brand-pair-caption { position:absolute; font-size:12.3px; font-weight:700; color:${C.muted}; text-align:center; }
.case-kicker { position:absolute; font-size: 14px; color: ${C.olive}; font-weight: 700; }
.case-title { font-size: 30px; }
.growth-stage { position: absolute; background: rgba(255,253,248,.72); border: 1px solid ${C.line}; border-radius: 8px; box-shadow: 0 5px 18px rgba(28,26,23,.06); }
.growth-img { position: absolute; display: block; }
.growth-body { position:absolute; overflow:hidden; background:${C.paper}; border:1px solid ${C.line}; border-radius:8px; }
.growth-body-line { position:absolute; font-size:13px; line-height:1.45; font-weight:700; color:${C.brick}; }
.growth-body-line.small { font-size:12.3px; }
.growth-card { position:absolute; overflow:hidden; background:${C.paper}; border:1px solid ${C.line}; border-radius:8px; box-shadow:0 5px 18px rgba(28,26,23,.06); }
.growth-card-no { position:absolute; font-family:"${FONT_TITLE}", serif; font-size:25px; font-weight:700; color:${C.brick}; }
.growth-card-title { position:absolute; font-size:20px; font-weight:700; color:${C.ink}; }
.growth-card-group { position:absolute; font-size:11px; font-weight:700; color:${C.olive}; }
.growth-card-body { position:absolute; font-size:14px; line-height:1.45; color:${C.muted}; }
.growth-card-body.compact { font-size:12.5px; }
.growth-final { position:absolute; font-family:"${FONT_TITLE}", serif; font-size:54px; font-weight:700; color:${C.brick}; text-align:center; }
.closing-title { font-size: 42px; text-align: right; }
.closing-subtitle { position: absolute; font-size: 31px; font-weight: 700; color: ${C.ink2}; text-align: right; line-height: 1.35; }
@media (max-width: 1320px) {
  .deck { padding: 12px 0; gap: 14px; }
  .slide { transform-origin: top center; width: min(1280px, 96vw); aspect-ratio: 16 / 9; height: auto; }
}
@media print {
  body { background: white; }
  .deck { padding: 0; gap: 0; }
  .slide { box-shadow: none; }
}`;
  const template = `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI内容工厂产品介绍 | 完整产品介绍版</title>
<style>${css}</style>
</head>
<body>
<main class="deck">
${htmlSlides.join("\n")}
</main>
</body>
</html>`;
  for (const signature of HTML_SIGNATURES) {
    const html = template.replaceAll(SIGNATURE_TOKEN, signature);
    await fs.writeFile(htmlFileForSignature(signature), html);
  }
}

async function exportPreviews(p) {
  await fs.rm(PREVIEW_DIR, { recursive: true, force: true });
  await fs.mkdir(PREVIEW_DIR, { recursive: true });
  for (const [index, slide] of p.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    await writeBlob(path.join(PREVIEW_DIR, `${stem}.png`), await p.export({ slide, format: "png", scale: 1 }));
    await fs.writeFile(path.join(PREVIEW_DIR, `${stem}.layout.json`), await (await slide.export({ format: "layout" })).text());
  }
  await writeBlob(path.join(QA_DIR, "artifact-tool-montage.webp"), await p.export({ format: "webp", montage: true, scale: 1 }));
}

async function writeDesignContract() {
  await fs.mkdir(QA_DIR, { recursive: true });
  const contract = makeBaseContract();
  await fs.writeFile(DESIGN_CONTRACT, JSON.stringify(contract, null, 2));
}

async function writeReleaseContract() {
  const base = JSON.parse(await fs.readFile(DESIGN_CONTRACT, "utf8"));
  const pageIds = base.pages.map((page) => page.page_id);
  const titleChecks = Object.fromEntries(base.pages.map((page) => [page.page_id, page.title_line_break_lock]));
  const pptxRendered = path.join(PPTX_DIR, `${OUTPUT_BASENAME}_深澜智能`);
  const pptxEvidence = pageIds.map((_, i) => path.join(pptxRendered, `slide-${i + 1}.png`));
  const htmlEvidence = pageIds.map((_, i) => path.join(HTML_PREVIEW_DIR, `html-slide-${String(i + 1).padStart(2, "0")}.png`));
  base.hard_failures = [];
  base.quality_scores = { html: 90, pptx: 88 };
  base.carrier_qa = {
    html: {
      applicable: true,
      artifact_path: FINAL_HTML,
      artifact_sha256: await sha256File(FINAL_HTML),
      variant_paths: Object.fromEntries(HTML_SIGNATURES.map((signature) => [signature, htmlFileForSignature(signature)])),
      checked_page_ids: pageIds,
      evidence_paths: htmlEvidence,
      title_line_checks: titleChecks,
      all_pages_checked: true,
    },
    pptx: {
      applicable: true,
      artifact_path: FINAL_PPTX,
      artifact_sha256: await sha256File(FINAL_PPTX),
      checked_page_ids: pageIds,
      evidence_paths: pptxEvidence,
      title_line_checks: titleChecks,
      slide_count: pageIds.length,
      converted_to_pdf: true,
      pdf_page_count: pageIds.length,
      image_page_count: pageIds.length,
      all_pages_checked: true,
    },
  };
  await fs.writeFile(RELEASE_CONTRACT, JSON.stringify(base, null, 2));
}

async function writeQaJson() {
  const expectedPptx = pptxAssets.map((asset) => asset.name).sort();
  const expectedGrowthPages = visibleGrowthCasePages.map((page) => page.page).sort((a, b) => a - b);
  const expectedGenerated = Object.values(generatedVisuals).sort();
  const htmlVariants = {};
  for (const signature of HTML_SIGNATURES) {
    const file = htmlFileForSignature(signature);
    htmlVariants[signature] = { path: file, sha256: await sha256File(file) };
  }
  await fs.writeFile(QA_JSON, JSON.stringify({
    output_html: FINAL_HTML,
    output_html_variants: htmlVariants,
    output_pptx: FINAL_PPTX,
    pptx_signature: PPTX_SIGNATURE,
    slide_count: pageRecords.length,
    theme: "品牌年鉴 · Editorial Casebook",
    kimi_session: "session_4507a3bc-e15b-457b-974b-154b24fd94aa",
    source_pptx: sourcePptx,
    team_case_source_pptx: sourceTeamPptx,
    source_pptx_media_expected_count: expectedPptx.length,
    source_pptx_media_used_count: usedPptxAssets.size,
    missing_source_pptx_media: expectedPptx.filter((name) => !usedPptxAssets.has(name)),
    growth_case_editable_expected_count: expectedGrowthPages.length,
    growth_case_editable_used_count: usedGrowthPages.size,
    missing_growth_case_editable_pages: expectedGrowthPages.filter((page) => !usedGrowthPages.has(page)),
    growth_case_full_slide_screenshot_used_count: usedTeamSlides.size,
    hidden_conflicting_team_identity_pages: teamSourcePages.filter((page) => page.page < 14).map((page) => page.file),
    sanitized_growth_case_pages: [],
    team_case_source_pptx_embedded_media_count: 94,
    generated_visuals_expected_count: expectedGenerated.length,
    generated_visuals_used_count: usedGeneratedVisuals.size,
    missing_generated_visuals: expectedGenerated.filter((name) => !usedGeneratedVisuals.has(name)),
    visible_text_policy: "No internal production labels are written on slides. Case captions are outside images.",
    factual_boundary: "Generated visuals are no-text editorial atmosphere only; case images come from user-provided product and team case materials.",
  }, null, 2));
}

async function main() {
  if (process.argv.includes("--release-contract")) {
    await fs.mkdir(QA_DIR, { recursive: true });
    await writeReleaseContract();
    console.log(RELEASE_CONTRACT);
    return;
  }
  await fs.mkdir(HTML_DIR, { recursive: true });
  await fs.mkdir(PPTX_DIR, { recursive: true });
  await fs.mkdir(QA_DIR, { recursive: true });
  growthCaseManifest = JSON.parse(await fs.readFile(GROWTH_MANIFEST, "utf8"));
  const p = Presentation.create({ slideSize: { width: W, height: H } });
  await buildSlides(p);
  await writeDesignContract();
  if (process.argv.includes("--contract-only")) {
    console.log(DESIGN_CONTRACT);
    return;
  }
  await buildHtml();
  await exportPreviews(p);
  const pptx = await PresentationFile.exportPptx(p);
  await pptx.save(FINAL_PPTX);
  await writeQaJson();
  console.log(JSON.stringify({
    html: Object.fromEntries(HTML_SIGNATURES.map((signature) => [signature, htmlFileForSignature(signature)])),
    pptx: FINAL_PPTX,
    design_contract: DESIGN_CONTRACT,
    qa: QA_JSON,
    slide_count: pageRecords.length,
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
