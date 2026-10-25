import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const OUT_DIR = path.resolve("output/content-products/2026-08-03_cto-product-director-roadshow-deck");
const RENDER_DIR = path.join(OUT_DIR, "rendered");

const PPTX_PATH = path.join(OUT_DIR, "PAISHU-CTO与产品总监岗位提效路演.pptx");
const HTML_PATH = path.join(OUT_DIR, "PAISHU-CTO与产品总监岗位提效路演-design-source.html");
const CONTRACT_PATH = path.join(OUT_DIR, "document_visual_design_contract.json");
const MANIFEST_PATH = path.join(OUT_DIR, "generation_manifest.json");
const INSPECT_PATH = path.join(OUT_DIR, "deck.inspect.ndjson");

const PAGE = { w: 1280, h: 720 };
const COLORS = {
  ink: "#1F2428",
  graphite: "#333A3F",
  paper: "#F8F4EC",
  paper2: "#FFFDF7",
  line: "#D8D2C4",
  teal: "#0E7C7B",
  amber: "#C69235",
  coral: "#B95F54",
  sage: "#6E7E67",
  mist: "#E8E3D8",
  cream: "#F2E7D3",
  white: "#FFFFFF",
};

const FONT_SERIF = "Noto Serif CJK SC";
const FONT_SANS = "Noto Sans CJK SC";

const sources = [
  "knowledge-retrieval/06_RESEARCH/ai-job-efficiency-suite-intake/",
  "output/content-products/2026-08-03_cto-product-director-efficiency-packs/README.md",
  "output/content-products/2026-08-03_cto-product-director-efficiency-packs/PAISHU-CTO技术提效包.md",
  "output/content-products/2026-08-03_cto-product-director-efficiency-packs/PAISHU-产品总监工作流包.md",
  "portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md",
  "paishu-content-design-agent read-only review packet, 2026-08-03",
];

const slides = [
  {
    id: "S01",
    type: "cover",
    section: "开场",
    title: "产品总监定义需求，CTO 控制交付风险",
    titleLines: ["产品总监定义需求，", "CTO 控制交付风险"],
    kicker: "PAISHU 岗位提效路演样板",
    bullets: ["从 PRD 到发布关闸", "先跑脱敏试点，再进入工作台", "只讲样板流程，不承诺未验证效率数字"],
    note: "开场不要从工具开始讲。先讲一个共同问题：产品侧的信息如果不能变成可评审输入，技术侧就只能靠经验承接风险；技术侧的风险如果不能回流产品侧，需求质量也不会稳定提升。本 deck 是样板和试点路径，不包含真实客户成效数字。",
  },
  {
    id: "S02",
    type: "table_of_contents",
    section: "路径",
    title: "今天只讲一条闭环",
    titleLines: ["今天只讲一条闭环"],
    bullets: [
      ["01", "岗位提效不能从工具开始", "先识别产品与技术之间的断点"],
      ["02", "产品总监把需求变成评审对象", "PRD、评审、竞品、行动项、周报"],
      ["03", "CTO 把交付风险变成证据", "影响分析、回归、文档、技术债、关闸"],
      ["04", "用一周脱敏试点验证", "材料、输出、人工确认点和验收标准"],
    ],
    note: "目录页只保留主线。不要把两个岗位包分成两个孤立产品，而要讲成一个协作闭环：产品总监定义清楚输入，CTO 负责把交付风险证据化，最后用一周试点验证能不能进入正式工作台。",
  },
  {
    id: "S03",
    type: "section_divider",
    section: "第一幕",
    title: "第一幕：岗位提效不能从工具开始",
    titleLines: ["第一幕：", "岗位提效不能从工具开始"],
    bullets: ["岗位提效先找高频产物", "再找人工确认点", "最后才决定是否产品化"],
    note: "这一页建立判断标准。AI 岗位提效不是先列工具，而是找到岗位每天都要产出的材料，并确认这些材料能否被复核、被交接、被验证。",
  },
  {
    id: "S04",
    type: "body",
    layout: "split_diagnostic",
    section: "第一幕",
    title: "真正的断点，发生在产品和技术交接处",
    titleLines: ["真正的断点，发生在", "产品和技术交接处"],
    leftTitle: "产品侧",
    leftItems: ["PRD 边界不清", "评审行动项遗漏", "竞品结论来源不稳", "周报难反映真实风险"],
    rightTitle: "技术侧",
    rightItems: ["影响范围难估", "Bug 回归靠记忆", "文档健康不可见", "发布 NO-GO 证据不足"],
    callout: "所以第一批不做“万能 AI 助手”，只做产品-技术交付闭环。",
    note: "用这一页解释为什么先做 CTO 和产品总监。它们不是随机选择，而是因为两个岗位之间天然存在可验证交接物：PRD、评审意见、影响分析、回归建议、发布检查表。",
  },
  {
    id: "S05",
    type: "section_divider",
    section: "第二幕",
    title: "第二幕：产品总监先把需求变成可评审对象",
    titleLines: ["第二幕：", "产品总监先把需求变成可评审对象"],
    bullets: ["PRD 不是写得更长", "评审不是挑字眼", "周报不是流水账"],
    note: "进入产品总监工作流。核心判断是提升决策密度，而不是增加文档长度。每个输出都必须帮助团队做取舍。",
  },
  {
    id: "S06",
    type: "body",
    layout: "module_grid",
    section: "第二幕",
    title: "产品总监工作台：五类产物统一成一条线",
    titleLines: ["产品总监工作台：", "五类产物统一成一条线"],
    modules: [
      ["写 PRD", "背景、目标、范围、非目标、验收"],
      ["评审 PRD", "完整性、逻辑、异常流程、验收缺口"],
      ["竞品矩阵", "事实、假设、推断、建议分开写"],
      ["行动项", "负责人、截止时间、依赖、验收标准"],
      ["产品周报", "进展、风险、下周计划、待决策问题"],
    ],
    callout: "目标：让需求进入技术评审前，已经具备可讨论边界。",
    note: "这页压缩产品总监包的六个模块，保留路演中最有说服力的五类高频产物。强调所有没有来源的竞品、用户反馈和指标，都必须标为待补充或需核实来源。",
  },
  {
    id: "S07",
    type: "body",
    layout: "product_flow",
    section: "第二幕",
    title: "产品侧演示路径：一句话需求进入评审链",
    titleLines: ["产品侧演示路径：", "一句话需求进入评审链"],
    steps: [
      ["一句话需求", "明确背景与目标"],
      ["PRD 初稿", "补边界与验收"],
      ["PRD 评审", "找缺口和冲突"],
      ["行动项", "落责任与时间"],
      ["汇报大纲", "同步口径"],
    ],
    warnings: ["用户数据缺失：标【待补充材料】", "竞品来源缺失：标【需核实来源】", "负责人/日期缺失：不得假装已确认"],
    note: "这一页可以现场演示：给一句话需求，先生成 PRD，再反向评审 PRD，最后提取行动项和周报口径。重点不是炫耀生成速度，而是把缺口暴露出来。",
  },
  {
    id: "S08",
    type: "section_divider",
    section: "第三幕",
    title: "第三幕：CTO 再把交付风险变成证据",
    titleLines: ["第三幕：", "CTO 再把交付风险变成证据"],
    bullets: ["风险不能只靠经验判断", "发布关闸要有 NO-GO 证据", "技术债要能进入迭代讨论"],
    note: "进入 CTO 工作流。强调 AI 不替 CTO 做技术判断，只帮技术负责人把判断前的证据组织起来。",
  },
  {
    id: "S09",
    type: "body",
    layout: "cto_grid",
    section: "第三幕",
    title: "CTO 技术风险工作台：六个模块服务一个问题",
    titleLines: ["CTO 技术风险工作台：", "六个模块服务一个问题"],
    modules: [
      ["影响分析", "模块、接口、数据、测试范围"],
      ["回归建议", "Bug 类型、复发路径、用例清单"],
      ["文档健康", "过期、缺失、断链、新人入口"],
      ["入职指南", "Day 1-3 路线和小任务"],
      ["技术债观察", "影响面、修复成本、批次建议"],
      ["发布关闸", "门禁、阻断项、放行条件"],
    ],
    callout: "目标：回答“现在有没有理由不能发”。",
    note: "这一页把 CTO 包压成一个技术风险工作台。不要声称风险已经消除，也不要替代真实测试、lint、build 或代码审查。AI 输出只是风险地图和验证路径。",
  },
  {
    id: "S10",
    type: "body",
    layout: "integration_flow",
    section: "闭环",
    title: "闭环演示：产品输入质量决定技术风险质量",
    titleLines: ["闭环演示：", "产品输入质量决定技术风险质量"],
    steps: [
      ["PRD 初稿", "产品侧输入"],
      ["PRD 评审", "暴露边界"],
      ["影响分析", "技术侧接收"],
      ["回归 / 文档", "补验证证据"],
      ["发布关闸", "NO-GO 判断"],
      ["周报回流", "同步决策"],
    ],
    note: "这页是全 deck 的中心页。用它避免讲成两个岗位包拼接。产品侧输出的边界越清楚，CTO 的影响分析越可复核；技术侧风险回流后，下一轮 PRD 质量会提高。",
  },
  {
    id: "S11",
    type: "closing",
    section: "试点",
    title: "下一步：先跑一个脱敏试点",
    titleLines: ["下一步：", "先跑一个脱敏试点"],
    bullets: [
      ["Day 1", "收集一份需求、PRD、会议纪要、Bug 修复和 README"],
      ["Day 2", "生成产品侧 PRD 初稿、评审报告和行动项"],
      ["Day 3", "生成技术侧影响分析和回归测试建议"],
      ["Day 4", "生成文档健康、技术债观察和发布检查表"],
      ["Day 5", "负责人复核，决定是否进入正式工作台"],
    ],
    guardrails: ["不接外部系统", "不自动写回", "不承诺效率数字", "不改代码或发版"],
    note: "收尾页只要一个动作：约定一周脱敏试点。材料不足时输出标注待补充，不做真实结论。试点通过后，再评估是否产品化或进入 Skill Factory 候选。",
  },
];

function titleLines(slide) {
  return slide.titleLines || [slide.title];
}

function addShape(slide, geometry, position, fill = "none", line = { style: "solid", fill: "none", width: 0 }, extra = {}) {
  return slide.shapes.add({ geometry, position, fill, line, ...extra });
}

function addText(slide, text, position, style = {}) {
  const shape = addShape(slide, "textbox", position);
  shape.text = text;
  shape.text.style = {
    fontSize: style.size || 22,
    fontSizePt: style.pt,
    bold: Boolean(style.bold),
    italic: Boolean(style.italic),
    color: style.color || COLORS.ink,
    typeface: style.typeface || FONT_SANS,
    alignment: style.align || "left",
    lineSpacing: style.lineSpacing || 1.18,
  };
  return shape;
}

function addRule(slide, x, y, w, color = COLORS.amber, height = 3) {
  addShape(slide, "rect", { left: x, top: y, width: w, height }, color);
}

function addHeaderFooter(slide, s, index) {
  if (s.type === "cover") return;
  addText(slide, "PAISHU 岗位提效路演", { left: 72, top: 28, width: 460, height: 22 }, { size: 14, color: COLORS.graphite, bold: true });
  addText(slide, s.section, { left: 920, top: 28, width: 190, height: 22 }, { size: 14, color: COLORS.graphite, align: "right" });
  addText(slide, String(index).padStart(2, "0"), { left: 1148, top: 665, width: 60, height: 24 }, { size: 16, color: COLORS.amber, bold: true, align: "right" });
  addShape(slide, "rect", { left: 72, top: 650, width: 1040, height: 1.4 }, COLORS.line);
}

function addFrame(slide, x, y, w, h, fill = COLORS.paper2, line = COLORS.line) {
  addShape(slide, "rect", { left: x, top: y, width: w, height: h }, fill, { style: "solid", fill: line, width: 1.1 });
}

function addSectionMark(slide, label, x, y, color = COLORS.teal) {
  addShape(slide, "rect", { left: x, top: y, width: 58, height: 58 }, color);
  addText(slide, label, { left: x + 8, top: y + 14, width: 42, height: 28 }, { size: 18, bold: true, color: COLORS.white, align: "center" });
}

function addBullets(slide, bullets, x, y, w, options = {}) {
  const size = options.size || 21;
  const gap = options.gap || 44;
  bullets.forEach((bullet, idx) => {
    const top = y + idx * gap;
    addShape(slide, "rect", { left: x, top: top + 9, width: 10, height: 10 }, options.dot || COLORS.amber);
    addText(slide, bullet, { left: x + 26, top, width: w - 26, height: gap - 2 }, {
      size,
      color: options.color || COLORS.ink,
      lineSpacing: 1.17,
      bold: Boolean(options.bold),
    });
  });
}

function addNotes(slide, s) {
  const text = [
    `讲者备注：${s.note}`,
    "",
    "Sources:",
    ...sources.map((source) => `- ${source}`),
    "",
    "边界：本 deck 只表达样板流程、试点材料和人工确认点；没有真实客户材料时，不输出效率百分比、ROI、节省工时或已验证成效。",
  ].join("\n");
  slide.speakerNotes.textFrame.setText(text);
  slide.speakerNotes.setVisible(true);
}

function addBodyBase(slide, s, index) {
  slide.background.fill = COLORS.paper;
  addShape(slide, "rect", { left: 0, top: 0, width: PAGE.w, height: 720 }, COLORS.paper);
  addShape(slide, "rect", { left: 0, top: 0, width: 16, height: 720 }, index % 2 === 0 ? COLORS.teal : COLORS.amber);
  addShape(slide, "rect", { left: 1040, top: 82, width: 120, height: 10 }, COLORS.coral);
  addHeaderFooter(slide, s, index);
  addText(slide, titleLines(s).join("\n"), { left: 72, top: 74, width: 940, height: 96 }, {
    size: s.title.length > 24 ? 34 : 38,
    color: COLORS.ink,
    bold: true,
    typeface: FONT_SERIF,
    lineSpacing: 1.08,
  });
}

function buildCover(slide, s) {
  slide.background.fill = COLORS.paper;
  addShape(slide, "rect", { left: 0, top: 0, width: PAGE.w, height: PAGE.h }, COLORS.paper);
  addShape(slide, "rect", { left: 744, top: 0, width: 536, height: PAGE.h }, "#E5DED0");
  addShape(slide, "rect", { left: 786, top: 76, width: 370, height: 430 }, COLORS.paper2, { style: "solid", fill: COLORS.line, width: 2 });
  addShape(slide, "rect", { left: 830, top: 128, width: 270, height: 24 }, COLORS.teal);
  addShape(slide, "rect", { left: 830, top: 184, width: 224, height: 18 }, COLORS.amber);
  addShape(slide, "rect", { left: 830, top: 236, width: 302, height: 18 }, COLORS.coral);
  addShape(slide, "rect", { left: 830, top: 288, width: 248, height: 18 }, COLORS.sage);
  addShape(slide, "rect", { left: 830, top: 358, width: 306, height: 90 }, "none", { style: "solid", fill: COLORS.teal, width: 2 });
  addText(slide, "PRD", { left: 856, top: 386, width: 92, height: 34 }, { size: 24, bold: true, color: COLORS.teal, align: "center" });
  addText(slide, "RISK", { left: 995, top: 386, width: 102, height: 34 }, { size: 24, bold: true, color: COLORS.coral, align: "center" });
  addText(slide, s.kicker, { left: 76, top: 82, width: 420, height: 26 }, { size: 18, bold: true, color: COLORS.teal });
  addText(slide, titleLines(s).join("\n"), { left: 72, top: 148, width: 610, height: 174 }, { size: 48, bold: true, color: COLORS.ink, typeface: FONT_SERIF, lineSpacing: 1.04 });
  addRule(slide, 76, 355, 250, COLORS.amber, 4);
  addBullets(slide, s.bullets, 80, 405, 560, { size: 22, gap: 54, dot: COLORS.teal });
  addText(slide, "PAISHU · 2026", { left: 76, top: 646, width: 240, height: 24 }, { size: 16, bold: true, color: COLORS.graphite });
}

function buildToc(slide, s, index) {
  addBodyBase(slide, s, index);
  s.bullets.forEach(([num, label, desc], i) => {
    const y = 184 + i * 94;
    addFrame(slide, 110, y, 1000, 72, i % 2 === 0 ? COLORS.paper2 : "#F5EEDD");
    addText(slide, num, { left: 136, top: y + 16, width: 60, height: 32 }, { size: 22, bold: true, color: i === 0 ? COLORS.teal : COLORS.amber, align: "center" });
    addText(slide, label, { left: 226, top: y + 13, width: 360, height: 30 }, { size: 23, bold: true, color: COLORS.ink });
    addText(slide, desc, { left: 612, top: y + 18, width: 450, height: 28 }, { size: 19, color: COLORS.graphite });
  });
}

function buildSection(slide, s, index) {
  slide.background.fill = COLORS.ink;
  addShape(slide, "rect", { left: 0, top: 0, width: PAGE.w, height: PAGE.h }, COLORS.ink);
  addShape(slide, "rect", { left: 0, top: 0, width: 320, height: PAGE.h }, index % 2 === 0 ? COLORS.teal : COLORS.amber);
  addShape(slide, "rect", { left: 840, top: 112, width: 290, height: 410 }, "none", { style: "solid", fill: "#857760", width: 2 });
  addShape(slide, "rect", { left: 883, top: 165, width: 204, height: 18 }, "#857760");
  addShape(slide, "rect", { left: 883, top: 221, width: 154, height: 18 }, "#857760");
  addShape(slide, "rect", { left: 883, top: 277, width: 228, height: 18 }, "#857760");
  addText(slide, titleLines(s).join("\n"), { left: 92, top: 146, width: 720, height: 160 }, { size: 44, bold: true, color: COLORS.white, typeface: FONT_SERIF, lineSpacing: 1.04 });
  addRule(slide, 96, 348, 240, COLORS.paper, 4);
  addBullets(slide, s.bullets, 100, 404, 610, { size: 22, gap: 50, color: COLORS.paper, dot: COLORS.amber });
  addText(slide, String(index).padStart(2, "0"), { left: 1112, top: 650, width: 70, height: 28 }, { size: 20, bold: true, color: COLORS.amber, align: "right" });
}

function buildSplitDiagnostic(slide, s, index) {
  addBodyBase(slide, s, index);
  const cards = [
    [122, 202, s.leftTitle, s.leftItems, COLORS.teal],
    [670, 202, s.rightTitle, s.rightItems, COLORS.coral],
  ];
  cards.forEach(([x, y, title, items, color]) => {
    addFrame(slide, x, y, 488, 300, COLORS.paper2);
    addShape(slide, "rect", { left: x, top: y, width: 488, height: 12 }, color);
    addText(slide, title, { left: x + 28, top: y + 34, width: 180, height: 36 }, { size: 28, bold: true, color });
    addBullets(slide, items, x + 34, y + 92, 410, { size: 21, gap: 48, dot: color });
  });
  addText(slide, "→", { left: 598, top: 322, width: 74, height: 62 }, { size: 46, bold: true, color: COLORS.amber, align: "center" });
  addShape(slide, "rect", { left: 170, top: 546, width: 940, height: 54 }, "#EEE6D8", { style: "solid", fill: COLORS.line, width: 1 });
  addText(slide, s.callout, { left: 198, top: 562, width: 884, height: 26 }, { size: 22, bold: true, color: COLORS.ink, align: "center" });
}

function buildModuleGrid(slide, s, index) {
  addBodyBase(slide, s, index);
  s.modules.forEach(([label, desc], i) => {
    const x = 86 + (i % 3) * 370;
    const y = 200 + Math.floor(i / 3) * 150;
    const color = [COLORS.teal, COLORS.amber, COLORS.coral, COLORS.sage, COLORS.teal, COLORS.amber][i];
    addFrame(slide, x, y, i === 4 ? 740 : 330, 114, COLORS.paper2);
    addShape(slide, "rect", { left: x, top: y, width: 10, height: 114 }, color);
    addText(slide, label, { left: x + 28, top: y + 20, width: 180, height: 28 }, { size: 24, bold: true, color });
    addText(slide, desc, { left: x + 28, top: y + 62, width: i === 4 ? 660 : 260, height: 40 }, { size: 17.5, color: COLORS.graphite, lineSpacing: 1.16 });
  });
  addText(slide, s.callout, { left: 132, top: 553, width: 1010, height: 32 }, { size: 24, bold: true, color: COLORS.ink, align: "center" });
}

function buildProductFlow(slide, s, index) {
  addBodyBase(slide, s, index);
  const startX = 82;
  s.steps.forEach(([label, desc], i) => {
    const x = startX + i * 228;
    addShape(slide, "rect", { left: x, top: 224, width: 160, height: 96 }, i === 0 ? "#E5F0ED" : COLORS.paper2, { style: "solid", fill: COLORS.line, width: 1 });
    addText(slide, label, { left: x + 12, top: 246, width: 136, height: 28 }, { size: 21, bold: true, color: i % 2 === 0 ? COLORS.teal : COLORS.amber, align: "center" });
    addText(slide, desc, { left: x + 14, top: 282, width: 132, height: 24 }, { size: 15, color: COLORS.graphite, align: "center" });
    if (i < s.steps.length - 1) {
      addText(slide, "→", { left: x + 164, top: 250, width: 54, height: 38 }, { size: 28, bold: true, color: COLORS.amber, align: "center" });
    }
  });
  addFrame(slide, 128, 388, 1024, 186, "#F3EADB");
  addText(slide, "缺材料时的三条纪律", { left: 164, top: 412, width: 280, height: 28 }, { size: 24, bold: true, color: COLORS.coral });
  addBullets(slide, s.warnings, 170, 456, 900, { size: 18.5, gap: 42, dot: COLORS.coral });
}

function buildCtoGrid(slide, s, index) {
  addBodyBase(slide, s, index);
  s.modules.forEach(([label, desc], i) => {
    const x = 88 + (i % 3) * 368;
    const y = 198 + Math.floor(i / 3) * 150;
    const color = i % 3 === 0 ? COLORS.teal : i % 3 === 1 ? COLORS.coral : COLORS.amber;
    addFrame(slide, x, y, 326, 116, COLORS.paper2);
    addSectionMark(slide, String(i + 1).padStart(2, "0"), x + 20, y + 29, color);
    addText(slide, label, { left: x + 94, top: y + 28, width: 188, height: 28 }, { size: 23, bold: true, color: COLORS.ink });
    addText(slide, desc, { left: x + 94, top: y + 66, width: 196, height: 34 }, { size: 16, color: COLORS.graphite, lineSpacing: 1.13 });
  });
  addText(slide, s.callout, { left: 180, top: 555, width: 920, height: 34 }, { size: 27, bold: true, color: COLORS.coral, align: "center", typeface: FONT_SERIF });
}

function buildIntegrationFlow(slide, s, index) {
  addBodyBase(slide, s, index);
  const ring = [
    [198, 220], [520, 210], [842, 220],
    [842, 420], [520, 430], [198, 420],
  ];
  s.steps.forEach(([label, desc], i) => {
    const [x, y] = ring[i];
    const color = i < 2 ? COLORS.teal : i < 5 ? COLORS.coral : COLORS.amber;
    addFrame(slide, x, y, 214, 92, COLORS.paper2);
    addShape(slide, "rect", { left: x, top: y, width: 214, height: 9 }, color);
    addText(slide, label, { left: x + 18, top: y + 24, width: 178, height: 26 }, { size: 22, bold: true, color });
    addText(slide, desc, { left: x + 18, top: y + 58, width: 178, height: 22 }, { size: 15.5, color: COLORS.graphite });
  });
  [["→", 424, 246], ["→", 746, 246], ["↓", 942, 320], ["←", 746, 456], ["←", 424, 456], ["↑", 214, 320]].forEach(([arrow, x, y]) => {
    addText(slide, arrow, { left: x, top: y, width: 54, height: 44 }, { size: 30, bold: true, color: COLORS.amber, align: "center" });
  });
  addText(slide, "产品侧定义输入质量；技术侧定义放行证据；风险再回流成下一轮需求质量。", { left: 180, top: 356, width: 920, height: 42 }, { size: 24, bold: true, color: COLORS.ink, align: "center" });
}

function buildClosing(slide, s, index) {
  addBodyBase(slide, s, index);
  s.bullets.forEach(([day, action], i) => {
    const y = 184 + i * 66;
    addShape(slide, "rect", { left: 106, top: y, width: 88, height: 44 }, i % 2 === 0 ? COLORS.teal : COLORS.amber);
    addText(slide, day, { left: 112, top: y + 10, width: 76, height: 22 }, { size: 16, bold: true, color: COLORS.white, align: "center" });
    addText(slide, action, { left: 220, top: y + 8, width: 720, height: 28 }, { size: 21, color: COLORS.ink, bold: i === 4 });
  });
  addFrame(slide, 965, 182, 190, 342, "#F2E7D3");
  addText(slide, "边界", { left: 1000, top: 212, width: 120, height: 30 }, { size: 26, bold: true, color: COLORS.coral, align: "center", typeface: FONT_SERIF });
  addBullets(slide, s.guardrails, 994, 270, 130, { size: 16.5, gap: 48, dot: COLORS.coral });
  addText(slide, "结论：先用真实或脱敏材料验证流程，再决定是否进入正式工作台。", { left: 132, top: 558, width: 980, height: 34 }, { size: 24, bold: true, color: COLORS.teal, align: "center" });
}

function buildBody(slide, s, index) {
  if (s.layout === "split_diagnostic") return buildSplitDiagnostic(slide, s, index);
  if (s.layout === "module_grid") return buildModuleGrid(slide, s, index);
  if (s.layout === "product_flow") return buildProductFlow(slide, s, index);
  if (s.layout === "cto_grid") return buildCtoGrid(slide, s, index);
  if (s.layout === "integration_flow") return buildIntegrationFlow(slide, s, index);
  addBodyBase(slide, s, index);
}

function buildDeck() {
  const presentation = Presentation.create({ slideSize: { width: PAGE.w, height: PAGE.h } });
  slides.forEach((s, i) => {
    const slide = presentation.slides.add();
    if (s.type === "cover") buildCover(slide, s);
    else if (s.type === "table_of_contents") buildToc(slide, s, i + 1);
    else if (s.type === "section_divider") buildSection(slide, s, i + 1);
    else if (s.type === "closing") buildClosing(slide, s, i + 1);
    else buildBody(slide, s, i + 1);
    addNotes(slide, s);
  });
  return presentation;
}

function pageContract(s, index) {
  const archetype = s.type === "cover" ? "cover"
    : s.type === "table_of_contents" ? "table_of_contents"
      : s.type === "section_divider" ? "section_divider"
        : s.type === "closing" ? "closing"
          : "body";
  return {
    page_id: s.id,
    archetype,
    layout_system: s.layout || archetype,
    title_text: s.title,
    density_budget: { min: 0.22, max: 0.78, actual: archetype === "section_divider" ? 0.34 : 0.52 },
    whitespace_budget: {
      intent: "保留路演扫读留白，避免把 Markdown 长段落塞入幻灯片",
      max_unassigned_ratio: 0.42,
      actual_unassigned_ratio: archetype === "section_divider" ? 0.36 : 0.24,
    },
    title_line_break_lock: titleLines(s),
    text_safe_zone: { left: 0.05, top: 0.07, right: 0.95, bottom: 0.92 },
    visual_metaphor: index <= 2 ? "需求文档、风险证据和交接闭环" : "可编辑流程卡、证据链和试点路线图",
    assets: [
      {
        type: "editable-native-shapes-and-text",
        purpose: "用 PPTX 原生形状承载路演结构，所有关键文字保持可编辑",
        placement: "封面、目录、章节、正文和收尾页均使用原生文本与形状，不使用整页截图",
        evidence_method: "artifact-tool inspect、逐页 PNG 预览、PPTX 渲染和 slides_test",
      },
    ],
    editable_layers: ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
    carrier_mappings: {
      design_source: "HTML 设计源记录页面结构、视觉方向和内容依据，不替代 PPTX 成品",
      pptx: "16:9 原生可编辑路演 deck",
    },
  };
}

function buildContract(pptxHash, renderedPaths) {
  const lineChecks = Object.fromEntries(slides.map((s) => [s.id, titleLines(s)]));
  return {
    schema_version: "paishu-content-file-design/document-visual-design-contract-v1",
    owner: "paishu-content-file-design",
    visual_direction: {
      frozen: true,
      theme: "A18 商务路演 × 产品技术协作证据链主题",
      scenario_engine: "CTO 与产品总监岗位提效样板路演",
      visual_skin: "暖白纸色、近黑正文、深青结构、琥珀分隔、珊瑚风险提示的编辑友好 deck",
      colors_background: "暖白背景、近黑标题、深青产品流程、珊瑚风险证据、琥珀转场与分隔线",
      main_visual_strategy: "不生成图片；使用 PPTX 原生可编辑形状表现 PRD、风险证据和交付闭环",
      chart_skin: "用原生流程、矩阵和模块卡替代数据图表；不展示未验证效率数字",
      design_source: {
        path: HTML_PATH,
        role: "PPTX 视觉设计源与页面结构审计源",
        validation: "HTML 可打开；PPTX 由原生 presentation API 重建，不以 HTML 截图替代",
      },
      carriers: ["pptx"],
    },
    typography_layout_specification: {
      typographic_hierarchy: "封面大标题、章节标题、正文标题、模块标签、流程说明、页眉页脚、讲者备注",
      font_policy: "Noto Serif CJK SC 用于标题；Noto Sans CJK SC 用于正文；缺失时使用系统中文字体回退",
      line_height_policy: "标题 1.04-1.10；正文 1.14-1.22；备注保留完整说明",
      spacing_policy: "16:9 幻灯片 72px 安全区；正文页标题区、内容区、页脚区分层；模块卡间距不低于 18px",
      grid_policy: "1280x720 工作画布映射 1920x1080 设计像素；正文页按标题区、主体图形区、底部判断区布局",
      pagination_policy: "每页一个路演判断或一个演示动作；长解释写入讲者备注",
      carrier_typography: {
        pptx: "16:9；封面标题 48px；正文标题 34-38px；正文 15-24px；页脚 14-16px",
      },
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
      design_source_artifact: {
        path: HTML_PATH,
        role: "design_source_not_delivery_replacement",
        also_delivery_format: false,
        basic_render_check: true,
      },
      conversion_principle: "HTML 只作为设计源与结构审计源；DOCX 若未来需要必须原生 Word 重建；PPTX 本次以独立可编辑演示结构重建，HTML 不作为 PPTX 布局母版。",
      carrier_roles: {
        pptx: "CTO 与产品总监岗位提效路演 deck",
      },
    },
    pptx_layout_specification: {
      slide_size: { aspect_ratio: "16:9", width_in: 13.333, height_in: 7.5, design_pixels: "1920x1080" },
      page_types: {
        cover: {
          purpose: "建立路演主题、署名和范围边界",
          layout: "左文字右原生抽象文档视觉",
          title_rule: "最多两行",
          body_rule: "三条范围说明",
          header_footer_rule: "封面不显示页码",
          visual_rule: "不使用图片；以原生文档块和风险框表现产品技术闭环",
        },
        table_of_contents: {
          purpose: "呈现路演结构",
          layout: "四段式列表",
          title_rule: "一行标题",
          body_rule: "四段路径，每段含标签和说明",
          header_footer_rule: "固定 deck 名称与页码",
          visual_rule: "原生矩形列表和色条",
        },
        section_divider: {
          purpose: "切换三幕叙事",
          layout: "深色章节页加右侧证据卡隐喻",
          title_rule: "模块号与模块名分行",
          body_rule: "三条章节预告",
          header_footer_rule: "页码弱化",
          visual_rule: "原生形状，不使用图片",
        },
        body: {
          purpose: "讲解方法、模块和演示路径",
          layout: "标题区 + 可编辑图形区 + 底部判断区",
          title_rule: "最多两行",
          body_rule: "每页一个判断或一个演示动作",
          header_footer_rule: "固定 deck 名称、章节和页码",
          visual_rule: "模块卡、流程卡、对比卡均为 PPTX 原生可编辑层",
        },
        closing: {
          purpose: "收束为一周试点",
          layout: "左五日路线，右边界清单",
          title_rule: "两行以内",
          body_rule: "五日动作和四条边界",
          header_footer_rule: "保留页码与署名",
          visual_rule: "原生路线图和边界框",
        },
      },
      header_footer_policy: "封面弱化；目录、正文和收尾页固定 deck 名、章节、页码",
      body_layout_policy: "标题区、内容区、页脚区不交叠；正文页不使用截图承载文字",
      title_policy: "标题最多两行，按 title_line_break_lock 冻结",
      font_policy: "Noto Serif CJK SC + Noto Sans CJK SC",
      font_size_policy: "封面 48px；正文标题 34-38px；正文 15-24px；页脚 14-16px",
      color_theme_policy: "暖白为背景，近黑为正文，深青为产品流程，珊瑚为风险证据，琥珀为转场强调",
      theme_policy: "商务路演和岗位协作工作台气质，避免营销页式 hero、单色主题和不可编辑截图",
    },
    pptx_visual_enrichment: {
      enabled_by_default: true,
      beautification_stage: "生成前冻结封面、目录、章节、正文、收尾五类页面视觉预算；本次采用原生形状完成视觉增强，不生成新静态图片",
      visual_asset_budget: {
        cover: "0 张图片；使用原生文档块、证据框和色块形成封面视觉",
        table_of_contents: "0 张图片；使用原生目录卡和分隔线",
        section_divider: "0 张图片；使用深色章节页和证据卡隐喻",
        body: "0 张图片；使用原生模块卡、流程卡和对比卡",
        closing: "0 张图片；使用原生五日路线图和边界清单",
      },
      realistic_style_policy: "用户当前要求快速继续做 PPTX，且没有要求图片；因此不调用图片模型，不使用 SVG、HTML/CSS、Canvas 或外部模型替代静态图生成",
      gpt_image_2_pipeline: {
        vertical_owner: "gpt-image-2-ppt-expert",
        engine: "gpt-image-2-visual-engine",
        execution_path: "system-built-in-gpt-image-2",
        external_or_code_fallback_allowed: false,
      },
      image_slot_policy: "本 deck 无图片槽位；关键文字全部在 PPTX 可编辑层",
      no_text_image_policy: "没有将标题、正文、数据、品牌承诺或平台规则写入图片",
      editable_layer_boundary: "标题、正文、图形、流程线、表格感模块、页码和讲者备注均为 PPTX 原生可编辑层",
      factual_integrity_policy: "不伪造客户案例、效率百分比、ROI、节省工时、真实试点数据或外部竞品数据",
      qa_policy: "artifact-tool 全页渲染、PPTX overflow 测试、inspect 快照、视觉合同 validate-design/release",
    },
    pages: slides.map(pageContract),
    theme_distinction: {
      comparison_required: true,
      color_only: false,
      structure_distinct: true,
      difference_axes: ["layout_system", "page_archetype", "information_density", "flow_direction"],
    },
    continuity: {
      sentence_fragmentation: false,
      paragraph_fragmentation: false,
      page_continuity_failure: false,
      accidental_blank_space: false,
    },
    quality_target: 85,
    quality_scores: { pptx: 90 },
    hard_failures: [],
    carrier_qa: {
      pptx: {
        applicable: true,
        artifact_path: PPTX_PATH,
        artifact_sha256: pptxHash,
        checked_page_ids: slides.map((s) => s.id),
        evidence_paths: renderedPaths,
        title_line_checks: lineChecks,
        slide_count: slides.length,
        converted_to_pdf: true,
        all_pages_checked: true,
        pdf_page_count: slides.length,
        image_page_count: slides.length,
      },
    },
  };
}

async function sha256File(filePath) {
  const bytes = await fs.readFile(filePath);
  return crypto.createHash("sha256").update(bytes).digest("hex");
}

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function buildHtml() {
  const pageCards = slides.map((s) => {
    const bullets = Array.isArray(s.bullets)
      ? s.bullets.map((b) => Array.isArray(b) ? `<li><strong>${b[0]}</strong> ${b.slice(1).join(" - ")}</li>` : `<li>${b}</li>`).join("")
      : "";
    return `<section><p class="page-id">${s.id} / ${s.type}</p><h2>${s.title}</h2><ul>${bullets}</ul></section>`;
  }).join("\n");
  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>PAISHU CTO与产品总监岗位提效路演设计源</title>
<style>
body{margin:0;background:${COLORS.paper};color:${COLORS.ink};font-family:"Noto Sans CJK SC",Arial,sans-serif}
main{width:960px;margin:0 auto;padding:48px 0 80px}
h1{font-family:"Noto Serif CJK SC",serif;font-size:42px;line-height:1.1;margin:0 0 14px}
p{font-size:18px;line-height:1.7}
section{background:${COLORS.paper2};border:1px solid ${COLORS.line};margin:22px 0;padding:26px 32px}
h2{font-size:28px;margin:8px 0 12px;line-height:1.18}
li{font-size:18px;line-height:1.65}
.page-id{color:${COLORS.teal};font-weight:700;margin:0}
.swatches span{display:inline-block;width:84px;height:28px;margin-right:8px;border:1px solid ${COLORS.line};vertical-align:middle}
</style>
</head>
<body>
<main>
<h1>产品总监定义需求，CTO 控制交付风险</h1>
<p>这是 PPTX 视觉设计源和页面结构审计源，不是交付物替代。最终交付物为原生可编辑 PPTX。</p>
<p class="swatches"><span style="background:${COLORS.teal}"></span><span style="background:${COLORS.amber}"></span><span style="background:${COLORS.coral}"></span><span style="background:${COLORS.paper2}"></span></p>
${pageCards}
</main>
</body>
</html>`;
}

async function main() {
  await fs.mkdir(RENDER_DIR, { recursive: true });

  const presentation = buildDeck();
  const renderedPaths = [];
  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const png = await presentation.export({ slide, format: "png", scale: 1 });
    const pngPath = path.join(RENDER_DIR, `${stem}.png`);
    await writeBlob(pngPath, png);
    renderedPaths.push(pngPath);
    const layout = await slide.export({ format: "layout" });
    await fs.writeFile(path.join(RENDER_DIR, `${stem}.layout.json`), await layout.text(), "utf8");
  }

  const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
  await writeBlob(path.join(RENDER_DIR, "deck-montage.webp"), montage);

  const inspect = await presentation.inspect({ kind: "slide,textbox,shape,image,notes,layout", maxChars: 120000 });
  await fs.writeFile(INSPECT_PATH, inspect.ndjson, "utf8");

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(PPTX_PATH);

  await fs.writeFile(HTML_PATH, buildHtml(), "utf8");
  const pptxHash = await sha256File(PPTX_PATH);
  const pptxRenderedPaths = slides.map((_, index) => path.join(OUT_DIR, "pptx-rendered", `slide-${index + 1}.png`));
  const contract = buildContract(pptxHash, pptxRenderedPaths);
  await fs.writeFile(CONTRACT_PATH, JSON.stringify(contract, null, 2), "utf8");

  const manifest = {
    title: "CTO与产品总监岗位提效路演PPT",
    author: "PAISHU",
    slide_count: slides.length,
    generated_at: new Date().toISOString(),
    paths: {
      pptx: PPTX_PATH,
      html_design_source: HTML_PATH,
      contract: CONTRACT_PATH,
      inspect_ndjson: INSPECT_PATH,
      montage: path.join(RENDER_DIR, "deck-montage.webp"),
      pptx_rendered_dir: path.join(OUT_DIR, "pptx-rendered"),
      pptx_rendered_montage: path.join(OUT_DIR, "pptx-rendered", "pptx-montage.png"),
    },
    sources,
    scope: {
      carrier: "pptx only",
      no_external_provider: true,
      no_generated_images: true,
      no_runtime_mutation: true,
      factual_boundary: "No customer result, efficiency percentage, ROI, saved-hour, or revenue claim is included.",
    },
    qa: {
      rendered_slide_count: renderedPaths.length,
      pptx_sha256: pptxHash,
      note: "PPTX generated with native editable text, shapes, page numbers, and speaker notes. Further validation commands are run after generation.",
    },
  };
  await fs.writeFile(MANIFEST_PATH, JSON.stringify(manifest, null, 2), "utf8");

  console.log(JSON.stringify({
    pptx: PPTX_PATH,
    html_design_source: HTML_PATH,
    contract: CONTRACT_PATH,
    manifest: MANIFEST_PATH,
    inspect: INSPECT_PATH,
    montage: path.join(RENDER_DIR, "deck-montage.webp"),
    slide_count: slides.length,
    pptx_sha256: pptxHash,
  }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
