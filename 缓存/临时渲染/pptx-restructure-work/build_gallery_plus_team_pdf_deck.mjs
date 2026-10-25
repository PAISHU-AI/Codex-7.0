import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const WORK = "/Users/hinchamtsang/GPT Codex PAISHU HONE /pptx-restructure-work";
const ASSETS = path.join(WORK, "assets");
const PDF_PAGES = path.join(WORK, "pdf-team-case", "pages");
const OUT = path.join(WORK, "AI内容工厂产品介绍_案例显性画册版_团队案例增强版.pptx");
const PREVIEW_DIR = path.join(WORK, "gallery-plus-team-preview");
const QA = path.join(WORK, "gallery-plus-team-qa.json");

const W = 1280;
const H = 720;
const C = {
  paper: "#F7F2E8",
  paper2: "#FFFDF8",
  ink: "#17211B",
  muted: "#667166",
  line: "#D8CCB8",
  sage: "#496B57",
  coral: "#D76A3D",
  gold: "#B88A44",
  moss: "#E7E0D1",
  white: "#FFFFFF",
};

const media = {
  image1: "image1.jpeg",
  image2: "image2.jpeg",
  image3: "image3.png",
  image4: "image4.png",
  image5: "image5.png",
  image6: "image6.png",
  image7: "image7.png",
  image8: "image8.png",
  image9: "image9.png",
  image10: "image10.png",
  image11: "image11.png",
  image12: "image12.png",
  image13: "image13.png",
  image14: "image14.png",
  image15: "image15.png",
  image16: "image16.png",
  image17: "image17.png",
  image18: "image18.png",
  image19: "image19.png",
  image20: "image20.png",
  image21: "image21.png",
  image22: "image22.png",
  image23: "image23.png",
  image24: "image24.png",
  image25: "image25.png",
  image26: "image26.png",
  image27: "image27.png",
  image28: "image28.png",
  image29: "image29.png",
  image30: "image30.png",
  image31: "image31.png",
  image32: "image32.png",
  image33: "image33.png",
  image34: "image34.png",
  image35: "image35.png",
  image36: "image36.png",
  image37: "image37.png",
  image38: "image38.png",
  image39: "image39.png",
  image40: "image40.png",
};

const teamCasePages = [
  [1, "实体企业的流量增长模型"],
  [2, "6000+实体企业总结出的企业增长方法论"],
  [3, "交易型品牌增长路径"],
  [4, "持续型品牌增长路径"],
  [5, "国内抖音推广的常见模式"],
  [6, "本地生活 + POI 矩阵爆破逻辑"],
  [7, "案例拆解"],
  [8, "抖音家政 TOP1：天鹅到家"],
  [9, "抖音亲子整理：团团鼠"],
  [10, "洗衣咖啡店：爱欢洗"],
  [11, "医美机构：氧颜蔻"],
  [12, "门窗工厂：豪福门窗"],
  [13, "全屋家具定制：南北旺"],
  [14, "求职辅导：点燃求职"],
  [15, "军事夏令营：众鑫夏令营"],
  [16, "特色小镇：贝拉小镇"],
  [17, "装修设计：麦金设计"],
  [18, "餐饮供应链：吾乡蓝龙供应链"],
  [19, "包装工厂：瑞辰包装"],
  [20, "新造旅游区：长沙黑麋峰"],
  [21, "手机维修连锁：快修猫"],
  [22, "黄金珠宝：周大生"],
  [23, "自助棋牌室：雀发潮"],
  [24, "专科医院：广州爱可泰妇科诊所"],
  [25, "民营医院：北京首大医院"],
  [26, "消费品：空卡鸡尾酒"],
  [27, "消费品：美牛科技"],
  [28, "消费品：天农集团"],
  [29, "消费品：百香顺黑鱼片"],
  [30, "相信结果的力量"],
];

const used = new Set();
const usedPdfPages = new Set();

async function bytes(name) {
  used.add(name);
  return fs.readFile(path.join(ASSETS, name));
}

async function pdfPageBytes(page) {
  const filename = `team-case-${String(page).padStart(2, "0")}.png`;
  usedPdfPages.add(filename);
  return fs.readFile(path.join(PDF_PAGES, filename));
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
  size = 22,
  color = C.ink,
  bold = false,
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
    typeface: "Noto Sans CJK SC",
  };
  return shape;
}

function addHeader(slide, no, label) {
  addText(slide, label, { left: 58, top: 30, width: 420, height: 22 }, { size: 11, color: C.sage, bold: true });
  addText(slide, String(no).padStart(2, "0"), { left: 1172, top: 30, width: 50, height: 22 }, { size: 12, color: C.muted, bold: true, align: "right" });
  addShape(slide, "rect", { left: 58, top: 64, width: 1164, height: 1.2 }, C.line);
}

function addTitle(slide, title, subtitle) {
  addText(slide, title, { left: 58, top: 88, width: 770, height: 48 }, { size: 33, color: C.ink, bold: true });
  if (subtitle) addText(slide, subtitle, { left: 60, top: 140, width: 820, height: 30 }, { size: 17, color: C.muted });
}

async function addImagePanel(slide, name, position, caption, { border = C.line, fit = "contain" } = {}) {
  addShape(slide, "roundRect", position, C.white, { style: "solid", fill: border, width: 1 }, { borderRadius: "rounded-lg", shadow: "shadow-sm" });
  const pad = 10;
  const captionH = caption ? 26 : 0;
  const img = await slide.images.add({
    blob: await bytes(name),
    contentType: name.endsWith(".jpeg") || name.endsWith(".jpg") ? "image/jpeg" : "image/png",
    alt: caption || name,
    fit,
    position: {
      left: position.left + pad,
      top: position.top + pad,
      width: position.width - pad * 2,
      height: position.height - pad * 2 - captionH,
    },
    geometry: "roundRect",
    borderRadius: "rounded-md",
  });
  if (caption) {
    addText(slide, caption, {
      left: position.left + pad,
      top: position.top + position.height - captionH - 2,
      width: position.width - pad * 2,
      height: 22,
    }, { size: 12, color: C.muted, align: "center", bold: true });
  }
  return img;
}

function addMetric(slide, value, label, x, y, w = 220) {
  addText(slide, value, { left: x, top: y, width: w, height: 54 }, { size: 40, color: C.coral, bold: true, align: "center" });
  addText(slide, label, { left: x, top: y + 55, width: w, height: 24 }, { size: 14, color: C.muted, align: "center" });
}

async function cover(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper;
  addShape(s, "rect", { left: 0, top: 0, width: W, height: H }, C.paper);
  await addImagePanel(s, media.image2, { left: 700, top: 80, width: 470, height: 520 }, "视觉底图：原PPTX素材 image2", { border: C.gold });
  addText(s, "AI CONTENT FACTORY", { left: 72, top: 88, width: 360, height: 24 }, { size: 12, color: C.sage, bold: true });
  addText(s, "内容工厂\n超级智能体", { left: 72, top: 186, width: 560, height: 132 }, { size: 50, color: C.ink, bold: true });
  addText(s, "AI原生电商基础设施", { left: 74, top: 340, width: 520, height: 34 }, { size: 24, color: C.sage, bold: true });
  addText(s, "换成品牌案例画册主题：案例图片显性、完整、可检查", { left: 76, top: 444, width: 520, height: 34 }, { size: 19, color: C.coral, bold: true });
  addHeader(s, no, "BRAND CASEBOOK THEME");
}

async function problem(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper2;
  addHeader(s, no, "MARKET PROBLEM");
  addTitle(s, "电商内容的三大致命问题", "不是没有内容，而是内容生产方式已经跟不上增长节奏");
  const cards = [
    ["01", "成本黑洞", "设计师、摄影师成本高；外包质量不稳定；精细化运营预算不够。"],
    ["02", "效率瓶颈", "一周产出10条内容，竞品每天发100条+，新品上线错失流量。"],
    ["03", "增长乏力", "投放成本持续上涨，自然流量起不来，ROI越来越低。"],
  ];
  cards.forEach((c, i) => {
    const x = 78 + i * 380;
    addShape(s, "roundRect", { left: x, top: 230, width: 330, height: 240 }, C.white, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-xl", shadow: "shadow-sm" });
    addText(s, c[0], { left: x + 28, top: 262, width: 88, height: 46 }, { size: 34, color: C.coral, bold: true });
    addText(s, c[1], { left: x + 28, top: 324, width: 260, height: 30 }, { size: 22, color: C.ink, bold: true });
    addText(s, c[2], { left: x + 28, top: 374, width: 260, height: 70 }, { size: 16, color: C.muted });
  });
  addText(s, "低成本 · 大规模 · 持续365天做", { left: 360, top: 560, width: 560, height: 40 }, { size: 27, color: C.coral, bold: true, align: "center" });
}

async function solution(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper;
  addHeader(s, no, "SOLUTION FRAME");
  addTitle(s, "三涡轮驱动的AI电商解决方案", "内容生产、运营策略、数据资产一起转动");
  const rows = [
    ["AI内容引擎", "产品组图 / 详情页 / 种草图文 / 短视频"],
    ["AI运营大脑", "策略推荐 / 矩阵运营 / 流量闭环"],
    ["AI数据中枢", "SEO-GEO / 系统串联 / 数据资产"],
  ];
  rows.forEach((r, i) => {
    const y = 218 + i * 102;
    addText(s, `0${i + 1}`, { left: 92, top: y + 2, width: 70, height: 34 }, { size: 27, color: C.coral, bold: true });
    addShape(s, "roundRect", { left: 170, top: y, width: 540, height: 70 }, C.white, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-lg" });
    addText(s, r[0], { left: 196, top: y + 14, width: 190, height: 26 }, { size: 21, color: C.ink, bold: true });
    addText(s, r[1], { left: 394, top: y + 17, width: 290, height: 22 }, { size: 15, color: C.muted });
  });
  await addImagePanel(s, media.image1, { left: 790, top: 190, width: 360, height: 280 }, "原PPTX AI基础设施视觉完整保留", { border: C.sage });
  addMetric(s, "10万张/天", "图文日产能", 168, 560);
  addMetric(s, "2万条/天", "短视频日产能", 510, 560);
  addMetric(s, "365天", "持续产出", 850, 560);
}

async function capacity(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper2;
  addHeader(s, no, "PRODUCTION CAPACITY");
  addTitle(s, "AI产能，重新定义内容成本", "把内容生产从项目制手工交付，升级为资产化持续供给");
  addMetric(s, "10万字+", "单产品知识库", 120, 250, 280);
  addMetric(s, "10万张/天", "图文日产能", 500, 250, 280);
  addMetric(s, "2万条/天", "短视频日产能", 880, 250, 280);
  addText(s, "内容不是一次性海报，而是产品知识、渠道样张、投放素材、搜索资产和数据回流共同组成的生产系统。", { left: 190, top: 470, width: 900, height: 58 }, { size: 24, color: C.ink, bold: true, align: "center" });
}

async function brandAssets(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper;
  addHeader(s, no, "BRAND CASE / ASSETS");
  addTitle(s, "品牌案例显性展示：品牌、产品、内容资产完整露出", "不遮挡原案例图片，只用留白、边框和统一尺寸建立秩序");
  await addImagePanel(s, media.image3, { left: 70, top: 210, width: 190, height: 150 }, "品牌标识：小乐妮");
  await addImagePanel(s, media.image12, { left: 290, top: 210, width: 190, height: 150 }, "品牌标识：VITA GROW");
  await addImagePanel(s, media.image13, { left: 510, top: 210, width: 210, height: 150 }, "品牌标识：Ameri-Vita");
  await addImagePanel(s, media.image14, { left: 750, top: 190, width: 210, height: 260 }, "产品图：唯他瑞");
  await addImagePanel(s, media.image15, { left: 990, top: 190, width: 210, height: 260 }, "产品图：Ameri-Vita");
  addText(s, "案例图片全部完整露出；标签放在图外，不压在图上。", { left: 270, top: 545, width: 740, height: 34 }, { size: 22, color: C.sage, bold: true, align: "center" });
}

async function brandWall(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper2;
  addHeader(s, no, "BRAND CASE / EVIDENCE WALL");
  addTitle(s, "品牌案例证据墙：素材体系、短视频、知识库、SEO-GEO", "源PPTX品牌案例图全部显性纳入，不再被暗色蒙版盖住");
  const imgs = [
    [media.image4, "图文素材体系"], [media.image5, "人物/图文素材"], [media.image6, "知识库文档"],
    [media.image7, "短视频素材A"], [media.image8, "短视频素材B"], [media.image9, "搜索/内容占位"],
    [media.image10, "搜索长图"], [media.image11, "社媒卡片"], [media.image16, "内容矩阵A"], [media.image17, "内容矩阵B"],
  ];
  for (let i = 0; i < imgs.length; i++) {
    const x = 58 + (i % 5) * 236;
    const y = 198 + Math.floor(i / 5) * 218;
    await addImagePanel(s, imgs[i][0], { left: x, top: y, width: 210, height: 178 }, imgs[i][1]);
  }
}

async function industrySlide(p, no, label, subtitle, items) {
  const s = p.slides.add();
  s.background.fill = C.paper;
  addHeader(s, no, "INDUSTRY CASE");
  addTitle(s, label, subtitle);
  const count = items.length;
  const layouts = count === 1
    ? [{ left: 285, top: 190, width: 710, height: 420 }]
    : count === 3
      ? [
          { left: 70, top: 205, width: 340, height: 360 },
          { left: 470, top: 205, width: 340, height: 360 },
          { left: 870, top: 205, width: 340, height: 360 },
        ]
      : [];
  for (let i = 0; i < items.length; i++) {
    await addImagePanel(s, items[i][0], layouts[i], items[i][1]);
  }
}

async function teamCaseIntro(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper;
  addHeader(s, no, "TEAM CASE ADDENDUM");
  addText(s, "团队案例补充", { left: 72, top: 126, width: 560, height: 62 }, { size: 46, color: C.ink, bold: true });
  addText(s, "把《团队案例分享》作为独立证据册接入：方法论、POI矩阵、IP打造、门店与消费品案例全部保留。", { left: 76, top: 218, width: 760, height: 58 }, { size: 22, color: C.sage, bold: true });
  const points = [
    ["01", "方法论先行", "先解释实体企业流量增长模型，再进入案例拆解。"],
    ["02", "案例显性", "PDF 30 页逐页进入 PPTX，不遮挡、不裁断、不抽象成口号。"],
    ["03", "证据分层", "产品案例、团队案例、服务模型在同一视觉系统中承接。"],
  ];
  points.forEach((item, i) => {
    const y = 336 + i * 78;
    addText(s, item[0], { left: 82, top: y + 6, width: 58, height: 32 }, { size: 26, color: C.coral, bold: true });
    addShape(s, "roundRect", { left: 156, top: y, width: 680, height: 58 }, C.white, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-lg" });
    addText(s, item[1], { left: 182, top: y + 10, width: 160, height: 28 }, { size: 20, color: C.ink, bold: true });
    addText(s, item[2], { left: 350, top: y + 13, width: 450, height: 22 }, { size: 15, color: C.muted });
  });
  addShape(s, "roundRect", { left: 890, top: 166, width: 250, height: 390 }, "#F1E1CF", { style: "solid", fill: C.gold, width: 1 }, { borderRadius: "rounded-xl" });
  addText(s, "30", { left: 914, top: 240, width: 202, height: 90 }, { size: 72, color: C.coral, bold: true, align: "center" });
  addText(s, "页团队案例原页", { left: 914, top: 342, width: 202, height: 30 }, { size: 22, color: C.ink, bold: true, align: "center" });
  addText(s, "来源：/Users/hinchamtsang/Desktop/团队案例分享.pdf", { left: 912, top: 412, width: 206, height: 62 }, { size: 13, color: C.muted, align: "center" });
}

async function teamPdfPage(p, no, page, title) {
  const s = p.slides.add();
  s.background.fill = page % 2 ? C.paper2 : C.paper;
  addHeader(s, no, "TEAM CASE / PDF SOURCE");
  addText(s, `团队案例：${title}`, { left: 74, top: 74, width: 840, height: 40 }, { size: 30, color: C.ink, bold: true });
  addText(s, `原PDF第 ${String(page).padStart(2, "0")} 页完整保留；标签在图外，案例图不被遮挡。`, { left: 76, top: 118, width: 820, height: 24 }, { size: 15, color: C.muted });
  const frame = { left: 151, top: 150, width: 978, height: 550 };
  addShape(s, "roundRect", frame, C.white, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-lg", shadow: "shadow-sm" });
  const pad = 10;
  await s.images.add({
    blob: await pdfPageBytes(page),
    contentType: "image/png",
    alt: `团队案例分享 PDF 第 ${page} 页：${title}`,
    fit: "contain",
    position: {
      left: frame.left + pad,
      top: frame.top + pad,
      width: frame.width - pad * 2,
      height: frame.height - pad * 2,
    },
  });
  addText(s, "来源：团队案例分享.pdf", { left: 952, top: 104, width: 206, height: 22 }, { size: 12, color: C.sage, bold: true, align: "right" });
}

async function proof(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper2;
  addHeader(s, no, "PROOF WALL");
  addTitle(s, "成果证明墙：单日供应量大于20万条/天", "把原PPTX所有达标图文与短视频证明图完整铺开");
  const imgs = [
    [media.image34, "证明01"], [media.image35, "证明02"], [media.image36, "证明03"], [media.image37, "证明04"],
    [media.image38, "证明05"], [media.image39, "证明06"], [media.image40, "证明07"],
  ];
  for (let i = 0; i < imgs.length; i++) {
    const x = 54 + (i % 4) * 294;
    const y = 198 + Math.floor(i / 4) * 218;
    await addImagePanel(s, imgs[i][0], { left: x, top: y, width: 260, height: 182 }, imgs[i][1]);
  }
  addText(s, "20万条+/天", { left: 922, top: 460, width: 270, height: 54 }, { size: 40, color: C.coral, bold: true, align: "center" });
  addText(s, "达标图文和短视频单日供应量", { left: 872, top: 522, width: 360, height: 26 }, { size: 16, color: C.muted, align: "center" });
}

async function workflow(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper;
  addHeader(s, no, "DELIVERY WORKFLOW");
  addTitle(s, "我们提供什么：AI速度解决一切问题", "从需求匹配到批量生产，再到AI运营的闭环");
  const steps = [
    ["需求匹配", "品类分析、竞品研究、目标设定、卖点梳理、模板定制、策略规划"],
    ["批量生产内容", "模型搭建、测试调试、内容量产、人工检查、平台分发、SEO运营"],
    ["AI运营", "数据分析、策略调整、全平台数据抓取、营销中台建立、持续迭代"],
  ];
  steps.forEach((it, i) => {
    const x = 90 + i * 380;
    addShape(s, "roundRect", { left: x, top: 230, width: 320, height: 250 }, C.white, { style: "solid", fill: C.line, width: 1 }, { borderRadius: "rounded-xl", shadow: "shadow-sm" });
    addText(s, `0${i + 1}`, { left: x + 28, top: 258, width: 68, height: 42 }, { size: 32, color: C.coral, bold: true });
    addText(s, it[0], { left: x + 28, top: 318, width: 250, height: 30 }, { size: 23, color: C.ink, bold: true });
    addText(s, it[1], { left: x + 28, top: 372, width: 250, height: 70 }, { size: 16, color: C.muted });
  });
}

async function service(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper2;
  addHeader(s, no, "SERVICE MODEL");
  addTitle(s, "服务体系：三种模式灵活选择", "按组织阶段和增长目标选择合作方式");
  const models = [
    ["年费制", "AI内容系统搭建\n培训赋能\n模板库与技术支持"],
    ["项目制", "内容全托管服务\n知识库搭建\n多平台运营与数据优化"],
    ["股权合作", "轻资产PE合作\nGMV深度分成\n资源对接与项目投资"],
  ];
  models.forEach((it, i) => {
    const x = 108 + i * 360;
    addShape(s, "roundRect", { left: x, top: 230, width: 300, height: 280 }, i === 1 ? "#F1E1CF" : C.white, { style: "solid", fill: i === 1 ? C.coral : C.line, width: 1 }, { borderRadius: "rounded-xl", shadow: "shadow-sm" });
    addText(s, it[0], { left: x + 24, top: 278, width: 252, height: 38 }, { size: 28, color: i === 1 ? C.coral : C.ink, bold: true, align: "center" });
    addText(s, it[1], { left: x + 32, top: 354, width: 236, height: 104 }, { size: 18, color: C.ink, align: "center" });
  });
}

async function closing(p, no) {
  const s = p.slides.add();
  s.background.fill = C.paper;
  addHeader(s, no, "CLOSING");
  addText(s, "THANKS", { left: 428, top: 225, width: 424, height: 64 }, { size: 46, color: C.ink, bold: true, align: "center" });
  addText(s, "开启AI增长，让内容成本不再是负担", { left: 328, top: 326, width: 624, height: 34 }, { size: 24, color: C.sage, bold: true, align: "center" });
  addText(s, "低成本 · 大规模 · 持续365天产出", { left: 370, top: 398, width: 540, height: 32 }, { size: 20, color: C.coral, bold: true, align: "center" });
}

async function writeBlob(file, blob) {
  await fs.writeFile(file, new Uint8Array(await blob.arrayBuffer()));
}

async function main() {
  await fs.mkdir(PREVIEW_DIR, { recursive: true });
  const p = Presentation.create({ slideSize: { width: W, height: H } });
  const steps = [
    cover,
    problem,
    solution,
    capacity,
    brandAssets,
    brandWall,
    (p, no) => industrySlide(p, no, "行业案例：护肤品", "单日供应图文（种草）1000条+，原案例图完整保留", [[media.image18, "护肤品种草图A"], [media.image19, "护肤品种草图B"], [media.image20, "护肤品样张墙"]]),
    (p, no) => industrySlide(p, no, "行业案例：服装", "单日供应图文和短视频（详情页和种草）20000条+，原案例图完整保留", [[media.image21, "服装搭配组合"], [media.image22, "模特场景图"], [media.image23, "服装详情页样张"]]),
    (p, no) => industrySlide(p, no, "行业案例：毛巾", "单日供应图文（详情页和种草）2000条+，原案例图完整保留", [[media.image24, "毛巾主图"], [media.image25, "毛巾场景图"], [media.image26, "毛巾详情页样张"]]),
    (p, no) => industrySlide(p, no, "行业案例：充电宝", "单日供应图文（详情页和种草）1000条+，原案例图完整保留", [[media.image27, "充电宝样张墙"]]),
    (p, no) => industrySlide(p, no, "行业案例：外贸环保纸袋", "单日供应图文（详情页和投放）2000条+，原案例图完整保留", [[media.image28, "纸袋场景A"], [media.image29, "纸袋场景B"], [media.image30, "纸袋防水防油"]]),
    (p, no) => industrySlide(p, no, "行业案例：鸡肉", "单日供应图文和短视频（种草和投放）2000条+，原案例图完整保留", [[media.image31, "鸡肉生鲜图"], [media.image32, "鸡汤场景图"], [media.image33, "农场场景图"]]),
    proof,
    teamCaseIntro,
    ...teamCasePages.map(([page, title]) => (p, no) => teamPdfPage(p, no, page, title)),
    workflow,
    service,
    closing,
  ];
  for (let i = 0; i < steps.length; i++) await steps[i](p, i + 1);
  for (const [index, slide] of p.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    await writeBlob(path.join(PREVIEW_DIR, `${stem}.png`), await p.export({ slide, format: "png", scale: 1 }));
    await fs.writeFile(path.join(PREVIEW_DIR, `${stem}.layout.json`), await (await slide.export({ format: "layout" })).text());
  }
  await writeBlob(path.join(WORK, "gallery-theme-montage.webp"), await p.export({ format: "webp", montage: true, scale: 1 }));
  const pptx = await PresentationFile.exportPptx(p);
  await pptx.save(OUT);
  const expected = Object.values(media).sort();
  const expectedPdfPages = teamCasePages.map(([page]) => `team-case-${String(page).padStart(2, "0")}.png`);
  await fs.writeFile(QA, JSON.stringify({
    output: OUT,
    theme: "暖白品牌案例集 + 团队案例补充",
    source_media_expected_count: expected.length,
    source_media_used_count: used.size,
    missing_media: expected.filter((name) => !used.has(name)),
    used_media: Array.from(used).sort(),
    pdf_source: "/Users/hinchamtsang/Desktop/团队案例分享.pdf",
    pdf_pages_expected_count: expectedPdfPages.length,
    pdf_pages_used_count: usedPdfPages.size,
    missing_pdf_pages: expectedPdfPages.filter((name) => !usedPdfPages.has(name)),
    used_pdf_pages: Array.from(usedPdfPages).sort(),
  }, null, 2));
  console.log(OUT);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
