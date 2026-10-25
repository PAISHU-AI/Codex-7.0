import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const WORK = "/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-restructure-work";
const ASSETS = path.join(WORK, "assets");
const OUT = path.join(WORK, "AI内容工厂产品介绍_重构版.pptx");
const PREVIEW_DIR = path.join(WORK, "preview");

const W = 1280;
const H = 720;
const C = {
  bg: "#07111D",
  bg2: "#0B1626",
  panel: "#101E32",
  panel2: "#13243A",
  cyan: "#43D9FF",
  blue: "#2E6BFF",
  orange: "#FF7A1A",
  text: "#E8EEF7",
  muted: "#7A8BA8",
  line: "#22456A",
  white: "#FFFFFF",
};

const media = {
  globe: "image1.jpeg",
  ocean: "image2.jpeg",
  logoRenee: "image3.png",
  brandWall: "image4.png",
  faceGrid: "image5.png",
  doc: "image6.png",
  videoGridA: "image7.png",
  videoGridB: "image8.png",
  searchGrid: "image9.png",
  searchLong: "image10.png",
  socialCard: "image11.png",
  vitaLogo: "image12.png",
  ameriLogo: "image13.png",
  vitaPack: "image14.png",
  ameriPack: "image15.png",
  matrixA: "image16.png",
  matrixB: "image17.png",
  skincare1: "image18.png",
  skincare2: "image19.png",
  skincareGrid: "image20.png",
  fashionSet: "image21.png",
  fashionModel: "image22.png",
  fashionGrid: "image23.png",
  towelMain: "image24.png",
  towelScene: "image25.png",
  towelGrid: "image26.png",
  chargerGrid: "image27.png",
  bagCity: "image28.png",
  bagBread: "image29.png",
  bagWaterproof: "image30.png",
  chickenFresh: "image31.png",
  chickenSoup: "image32.png",
  chickenFarm: "image33.png",
  proof1: "image34.png",
  proof2: "image35.png",
  proof3: "image36.png",
  proof4: "image37.png",
  proof5: "image38.png",
  proof6: "image39.png",
  proof7: "image40.png",
};

async function bytes(name) {
  return fs.readFile(path.join(ASSETS, name));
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
  size = 24,
  color = C.text,
  bold = false,
  align = "left",
  name,
  fill = "none",
  line = "none",
} = {}) {
  const shape = addShape(slide, "textbox", position, fill, line, name ? { name } : {});
  shape.text = text;
  shape.text.style = {
    fontSize: size,
    bold,
    color,
    alignment: align,
    typeface: "Noto Sans CJK SC",
  };
  return shape;
}

function addFooter(slide, no, section = "AI CONTENT FACTORY") {
  addText(slide, section, { left: 54, top: 680, width: 360, height: 20 }, { size: 10, color: C.muted, bold: true });
  addText(slide, String(no).padStart(2, "0"), { left: 1186, top: 676, width: 42, height: 24 }, { size: 13, color: C.muted, bold: true, align: "right" });
  addShape(slide, "rect", { left: 54, top: 666, width: 1172, height: 1 }, C.line);
}

function addTopLabel(slide, text) {
  addText(slide, text, { left: 54, top: 36, width: 520, height: 24 }, { size: 12, color: C.cyan, bold: true });
}

function addTitle(slide, title, subtitle) {
  addText(slide, title, { left: 54, top: 70, width: 760, height: 54 }, { size: 34, color: C.text, bold: true });
  if (subtitle) addText(slide, subtitle, { left: 56, top: 126, width: 760, height: 32 }, { size: 17, color: C.muted });
}

function addMetric(slide, value, label, x, y, w = 230) {
  addText(slide, value, { left: x, top: y, width: w, height: 58 }, { size: value.length > 6 ? 34 : 42, color: C.cyan, bold: true, align: "center" });
  addText(slide, label, { left: x, top: y + 58, width: w, height: 26 }, { size: 14, color: C.muted, align: "center" });
}

async function addImage(slide, name, position, { fit = "cover", radius = "rounded-xl", alt = "" } = {}) {
  const ext = name.toLowerCase().endsWith(".jpg") || name.toLowerCase().endsWith(".jpeg") ? "image/jpeg" : "image/png";
  return slide.images.add({
    blob: await bytes(name),
    contentType: ext,
    alt,
    fit,
    position,
    geometry: "roundRect",
    borderRadius: radius,
  });
}

function addBullet(slide, text, x, y, w, idx, color = C.text) {
  addShape(slide, "ellipse", { left: x, top: y + 8, width: 8, height: 8 }, idx % 2 ? C.cyan : C.orange);
  addText(slide, text, { left: x + 20, top: y, width: w - 20, height: 42 }, { size: 18, color });
}

async function cover(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  await addImage(slide, media.globe, { left: 610, top: 0, width: 670, height: H }, { radius: 0, alt: "AI network sphere" });
  addShape(slide, "rect", { left: 0, top: 0, width: 690, height: H }, C.bg);
  addText(slide, "AI CONTENT FACTORY", { left: 66, top: 72, width: 360, height: 30 }, { size: 13, color: C.cyan, bold: true });
  addText(slide, "内容工厂\n超级智能体", { left: 64, top: 186, width: 590, height: 150 }, { size: 54, color: C.text, bold: true });
  addText(slide, "AI原生电商基础设施", { left: 68, top: 348, width: 520, height: 42 }, { size: 26, color: C.text, bold: true });
  addText(slide, "低成本 · 大规模 · 365天持续产出", { left: 68, top: 472, width: 520, height: 36 }, { size: 21, color: C.orange, bold: true });
  addFooter(slide, no, "PRODUCT INTRODUCTION");
}

async function problem(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "MARKET PAIN");
  addTitle(slide, "电商内容的三大致命问题", "内容，正在成为电商增长的最大瓶颈");
  const cards = [
    ["01", "成本黑洞", "设计师、摄影师成本高\n外包质量不稳定\n精细化运营预算不够"],
    ["02", "效率瓶颈", "1周产出10条内容\n竞品每天发100条+\n新品上线错失流量"],
    ["03", "增长乏力", "投放成本持续上涨\n自然流量起不来\nROI越来越低"],
  ];
  cards.forEach((c, i) => {
    const x = 80 + i * 390;
    addShape(slide, "roundRect", { left: x, top: 220, width: 330, height: 300 }, C.panel, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-xl" });
    addText(slide, c[0], { left: x + 28, top: 250, width: 130, height: 70 }, { size: 54, color: C.cyan, bold: true });
    addText(slide, c[1], { left: x + 28, top: 338, width: 250, height: 36 }, { size: 25, color: C.orange, bold: true });
    addText(slide, c[2], { left: x + 28, top: 392, width: 260, height: 94 }, { size: 18, color: C.text });
  });
  addText(slide, "解决方案不是做不做，而是怎么低成本、大规模、持续365天做", { left: 185, top: 574, width: 910, height: 34 }, { size: 24, color: C.text, bold: true, align: "center" });
  addFooter(slide, no);
}

async function turbines(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "THREE-TURBINE SYSTEM");
  addTitle(slide, "三涡轮驱动的AI电商解决方案", "一个系统，同时解决成本、效率、增长");
  const items = [
    ["AI内容引擎", "产品组图 / 详情页 / 种草图文 / 短视频", C.cyan],
    ["AI运营大脑", "策略推荐 / 矩阵运营 / 流量闭环", C.orange],
    ["AI数据中枢", "SEO-GEO / 系统串联 / 数据资产", "#8BE4A4"],
  ];
  items.forEach((it, i) => {
    const y = 205 + i * 132;
    addText(slide, `0${i + 1}`, { left: 88, top: y, width: 84, height: 54 }, { size: 39, color: it[2], bold: true });
    addShape(slide, "roundRect", { left: 178, top: y - 8, width: 840, height: 92 }, C.panel, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-xl" });
    addText(slide, it[0], { left: 214, top: y + 5, width: 250, height: 34 }, { size: 25, color: it[2], bold: true });
    addText(slide, it[1], { left: 214, top: y + 46, width: 710, height: 28 }, { size: 20, color: C.text });
    addText(slide, "→", { left: 1036, top: y + 14, width: 70, height: 42 }, { size: 34, color: C.muted, bold: true, align: "center" });
  });
  addMetric(slide, "成本极限控制", "降本目标", 100, 604, 310);
  addMetric(slide, "效率提升100倍", "生产效率", 485, 604, 310);
  addMetric(slide, "365天稳定产出", "持续运营", 870, 604, 310);
  addFooter(slide, no);
}

async function capacity(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "PRODUCTION CAPACITY");
  addTitle(slide, "AI产能，重新定义内容成本", "机器级产能，365天不间断");
  const metrics = [
    ["10万字+", "单产品知识库"],
    ["10万张/天", "图文日产能"],
    ["2万条/天", "短视频日产能"],
  ];
  metrics.forEach((m, i) => {
    const x = 90 + i * 390;
    addShape(slide, "roundRect", { left: x, top: 210, width: 320, height: 260 }, C.panel2, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-2xl" });
    addText(slide, m[0], { left: x + 22, top: 268, width: 276, height: 74 }, { size: 50, color: i === 1 ? C.orange : C.cyan, bold: true, align: "center" });
    addText(slide, m[1], { left: x + 22, top: 360, width: 276, height: 34 }, { size: 20, color: C.text, bold: true, align: "center" });
  });
  addBullet(slide, "AI内容引擎负责规模化生产，AI运营大脑负责分发与策略，AI数据中枢负责回流与迭代。", 190, 540, 900, 1);
  addFooter(slide, no);
}

async function brandMatrix(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "BRAND CASE MATRIX");
  addTitle(slide, "品牌案例矩阵：一个客户的完整内容体系", "从知识库到流量闭环，四大体系一次搭建");
  const cells = [
    ["图文素材体系", media.brandWall],
    ["短视频营销体系", media.videoGridA],
    ["超级知识库", media.doc],
    ["SEO-GEO运营", media.searchGrid],
  ];
  for (let i = 0; i < cells.length; i++) {
    const x = 76 + (i % 2) * 570;
    const y = 192 + Math.floor(i / 2) * 220;
    addShape(slide, "roundRect", { left: x, top: y, width: 520, height: 184 }, C.panel, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-xl" });
    await addImage(slide, cells[i][1], { left: x + 16, top: y + 18, width: 260, height: 148 }, { alt: cells[i][0] });
    addText(slide, cells[i][0], { left: x + 294, top: y + 42, width: 190, height: 34 }, { size: 23, color: C.text, bold: true });
    addText(slide, ["详情页、种草图文批量生产", "种草与投放素材持续供给", "产品知识体系与素材库搭建", "搜索占位与全平台数据运营"][i], { left: x + 294, top: y + 92, width: 190, height: 58 }, { size: 16, color: C.muted });
  }
  addFooter(slide, no, "CASE RESTRUCTURE");
}

async function deepDive(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "CASE DEEP DIVE");
  addTitle(slide, "案例深描：货架电商溢出40-50%流量", "站内直接成交，内容资产变成搜索资产");
  await addImage(slide, media.searchLong, { left: 70, top: 192, width: 260, height: 390 }, { alt: "SEO-GEO搜索占位" });
  await addImage(slide, media.searchGrid, { left: 950, top: 192, width: 260, height: 390 }, { alt: "站内成交相关截图" });
  const steps = ["知识体系和素材库", "矩阵UGC-KOC种草", "SEO-GEO占位", "数据驱动运营"];
  steps.forEach((s, i) => {
    const x = 394;
    const y = 210 + i * 78;
    addShape(slide, "roundRect", { left: x, top: y, width: 430, height: 48 }, C.panel, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-lg" });
    addText(slide, `${i + 1}. ${s}`, { left: x + 24, top: y + 10, width: 360, height: 24 }, { size: 18, color: i === 2 ? C.orange : C.text, bold: true });
  });
  addText(slide, "40-50%", { left: 420, top: 540, width: 350, height: 70 }, { size: 54, color: C.orange, bold: true, align: "center" });
  addText(slide, "货架电商流量溢出，站内直接成交", { left: 365, top: 610, width: 460, height: 24 }, { size: 18, color: C.text, bold: true, align: "center" });
  addFooter(slide, no, "CASE RESTRUCTURE");
}

async function industryWall(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "INDUSTRY SAMPLE WALL");
  addTitle(slide, "行业样张墙：六个行业的单日内容供给", "同一套引擎，适配不同品类");
  const items = [
    ["护肤品", "1000条+", media.skincare1],
    ["服装", "20000条+", media.fashionSet],
    ["毛巾", "2000条+", media.towelMain],
    ["充电宝", "1000条+", media.chargerGrid],
    ["环保纸袋", "2000条+", media.bagCity],
    ["鸡肉", "2000条+", media.chickenFresh],
  ];
  for (let i = 0; i < items.length; i++) {
    const x = 64 + (i % 3) * 398;
    const y = 174 + Math.floor(i / 3) * 235;
    await addImage(slide, items[i][2], { left: x, top: y, width: 350, height: 178 }, { alt: items[i][0] });
    addShape(slide, "rect", { left: x, top: y + 130, width: 350, height: 48 }, "#07111D");
    addText(slide, items[i][0], { left: x + 16, top: y + 140, width: 150, height: 24 }, { size: 18, color: C.text, bold: true });
    addText(slide, items[i][1], { left: x + 190, top: y + 138, width: 140, height: 26 }, { size: 21, color: C.orange, bold: true, align: "right" });
  }
  addFooter(slide, no, "CASE RESTRUCTURE");
}

async function proofWall(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "PROOF WALL");
  addTitle(slide, "成果证明：单日供应量大于20万条", "达标图文和短视频，工业化交付");
  addText(slide, "20万+", { left: 230, top: 205, width: 820, height: 120 }, { size: 92, color: C.orange, bold: true, align: "center" });
  addText(slide, "单日内容总供给 / 达标图文和短视频", { left: 320, top: 326, width: 640, height: 34 }, { size: 24, color: C.text, bold: true, align: "center" });
  addText(slide, "用多行业样张作为产能证明，而不是孤立的演示截图。", { left: 340, top: 374, width: 600, height: 28 }, { size: 18, color: C.muted, align: "center" });
  const strip = [media.proof1, media.proof2, media.proof3, media.proof4, media.proof5, media.proof6, media.proof7];
  for (let i = 0; i < strip.length; i++) {
    await addImage(slide, strip[i], { left: 92 + i * 158, top: 476, width: 128, height: 128 }, { alt: `proof-${i + 1}` });
  }
  addFooter(slide, no, "CASE RESTRUCTURE");
}

async function workflow(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "DELIVERY WORKFLOW");
  addTitle(slide, "我们提供什么：AI速度解决一切问题", "三步，从需求到规模化运营");
  const steps = [
    ["需求匹配", "品类分析、竞品研究、目标设定、卖点梳理、模板定制、策略规划"],
    ["批量生产内容", "模型搭建、测试调试、内容量产、人工检查、平台分发、SEO运营"],
    ["AI运营", "数据分析、策略调整、全平台数据抓取、营销中台建立、持续迭代"],
  ];
  steps.forEach((s, i) => {
    const x = 90 + i * 380;
    addShape(slide, "roundRect", { left: x, top: 220, width: 320, height: 270 }, C.panel, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-xl" });
    addText(slide, `0${i + 1}`, { left: x + 28, top: 248, width: 72, height: 48 }, { size: 36, color: i === 1 ? C.orange : C.cyan, bold: true });
    addText(slide, s[0], { left: x + 28, top: 318, width: 250, height: 34 }, { size: 24, color: C.text, bold: true });
    addText(slide, s[1], { left: x + 28, top: 370, width: 250, height: 86 }, { size: 16, color: C.muted });
  });
  addFooter(slide, no);
}

async function service(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "SERVICE OFFERING");
  addTitle(slide, "服务内容：把能力落到组织里", "系统搭建、内容托管、增长协同三类交付");
  const rows = [
    ["AI内容系统搭建", "知识库、模板库、工作流、账号矩阵、培训赋能"],
    ["内容全托管服务", "图文、短视频、详情页、种草素材、投放素材持续供给"],
    ["数据与运营协同", "SEO-GEO、平台数据、策略复盘、营销中台与迭代机制"],
  ];
  rows.forEach((r, i) => {
    const y = 210 + i * 120;
    addText(slide, `KEY0${i + 1}`, { left: 90, top: y + 8, width: 110, height: 28 }, { size: 18, color: C.cyan, bold: true });
    addShape(slide, "roundRect", { left: 220, top: y, width: 900, height: 76 }, C.panel, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-lg" });
    addText(slide, r[0], { left: 248, top: y + 14, width: 260, height: 26 }, { size: 22, color: C.text, bold: true });
    addText(slide, r[1], { left: 548, top: y + 16, width: 510, height: 24 }, { size: 18, color: C.muted });
  });
  addFooter(slide, no);
}

async function models(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  addTopLabel(slide, "COMMERCIAL MODEL");
  addTitle(slide, "服务体系：三种模式灵活选择", "按你的组织阶段，选最合适的合作方式");
  const models = [
    ["年费制", "AI内容系统搭建\n培训赋能\n模板库与技术支持"],
    ["项目制", "内容全托管服务\n知识库搭建\n多平台运营与数据优化"],
    ["股权合作", "轻资产PE合作\nGMV深度分成\n资源对接与项目投资"],
  ];
  models.forEach((m, i) => {
    const x = 90 + i * 380;
    addShape(slide, "roundRect", { left: x, top: 218, width: 320, height: 300 }, i === 1 ? "#152E45" : C.panel, { style: "solid", fill: i === 1 ? C.cyan : C.line, width: 1 }, { borderRadius: "rounded-xl" });
    addText(slide, m[0], { left: x + 32, top: 258, width: 256, height: 38 }, { size: 28, color: i === 1 ? C.orange : C.text, bold: true, align: "center" });
    addText(slide, m[1], { left: x + 42, top: 332, width: 236, height: 116 }, { size: 19, color: C.text, align: "center" });
  });
  addFooter(slide, no);
}

async function closing(p, no) {
  const slide = p.slides.add();
  slide.background.fill = C.bg;
  await addImage(slide, media.globe, { left: 0, top: 0, width: 520, height: H }, { radius: 0, alt: "AI network sphere" });
  addShape(slide, "rect", { left: 500, top: 0, width: 780, height: H }, "#03070D");
  addText(slide, "THANKS", { left: 520, top: 268, width: 420, height: 62 }, { size: 42, color: C.text, bold: true, align: "center" });
  addText(slide, "开启AI增长，让内容成本不再是负担", { left: 420, top: 350, width: 620, height: 40 }, { size: 24, color: C.text, bold: true, align: "center" });
  addText(slide, "低成本 · 大规模 · 365天持续产出", { left: 446, top: 420, width: 560, height: 34 }, { size: 21, color: C.orange, bold: true, align: "center" });
  addFooter(slide, no, "NEXT STEP: 需求匹配会");
}

async function writeBlob(file, blob) {
  await fs.writeFile(file, new Uint8Array(await blob.arrayBuffer()));
}

async function main() {
  await fs.mkdir(PREVIEW_DIR, { recursive: true });
  const p = Presentation.create({ slideSize: { width: W, height: H } });
  const builders = [cover, problem, turbines, capacity, brandMatrix, deepDive, industryWall, proofWall, workflow, service, models, closing];
  for (let i = 0; i < builders.length; i++) {
    await builders[i](p, i + 1);
  }
  for (const [index, slide] of p.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    await writeBlob(path.join(PREVIEW_DIR, `${stem}.png`), await p.export({ slide, format: "png", scale: 1 }));
    await fs.writeFile(path.join(PREVIEW_DIR, `${stem}.layout.json`), await (await slide.export({ format: "layout" })).text());
  }
  await writeBlob(path.join(WORK, "restructured-montage.webp"), await p.export({ format: "webp", montage: true, scale: 1 }));
  const pptx = await PresentationFile.exportPptx(p);
  await pptx.save(OUT);
  console.log(OUT);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
