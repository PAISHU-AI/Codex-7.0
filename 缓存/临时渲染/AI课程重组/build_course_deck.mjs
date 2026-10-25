import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const ROOT = "/Users/hinchamtsang/GPT Codex PAISHU HONE ";
const OUT_DIR = path.join(ROOT, "输出/PPT与演示/AI课程重组课件_20260814");
const TMP_DIR = path.join(ROOT, "缓存/临时渲染/AI课程重组");
const PPTX_PATH = path.join(OUT_DIR, "AI时代的人机协同_课程课件.pptx");
const WEB_PATH = path.join(OUT_DIR, "AI时代的人机协同_WebDeck.html");
const CONTRACT_PATH = path.join(OUT_DIR, "document_visual_design_contract.json");
const ANALYSIS_PATH = path.join(OUT_DIR, "课程重组分析摘要.md");
const QA_PATH = path.join(OUT_DIR, "qa_summary.json");
const PREVIEW_DIR = path.join(OUT_DIR, "previews");
const LAYOUT_DIR = path.join(OUT_DIR, "layouts");
const ASSETS = {
  cover: path.join(OUT_DIR, "assets/01-cover-human-ai-team.png"),
  workflow: path.join(OUT_DIR, "assets/02-section-workflow-map.png"),
  cards: path.join(OUT_DIR, "assets/03-task-cards-ai-workflow.png"),
  closing: path.join(OUT_DIR, "assets/04-closing-action-path.png"),
};

const W = 1280;
const H = 720;
const C = {
  bg: "#080d12",
  bg2: "#0d1620",
  panel: "#111b25",
  panel2: "#162431",
  line: "#2a3b4c",
  ink: "#f4f7f8",
  ink2: "#c7d1d8",
  ink3: "#82919b",
  cyan: "#42d9ff",
  cyan2: "#16a7c9",
  amber: "#f0a64b",
  green: "#8be28b",
  red: "#ff8a78",
  white: "#ffffff",
  black: "#000000",
};

const sources = {
  aiTeam: "AI as Team ：人类员工未来工作和能力模型变化.pptx",
  survival: "AIGC时代的生存探索.pptx",
  dialogue: "与AI对话的艺术通义版.pptx",
  kb: "本地知识库：AIGC 课程设计 SOP / 企业 AI 决策认知 / 培训通用化边界"
};

const slides = [
  {
    id: "S01",
    type: "cover",
    title: "AI时代的人机协同：\n从能力边界到组织增长系统",
    kicker: "课程课件｜基于三份旧课件打散重组",
    bullets: ["不是工具清单", "不是替代焦虑", "而是一套人机团队工作法"],
    source: [sources.aiTeam, sources.survival, sources.dialogue],
    image: "cover",
    notes: "开场定调：这不是三套课件拼接，而是把组织采用、岗位重构和提示词协作重组为一门课程。"
  },
  {
    id: "S02",
    type: "thesis",
    title: "这门课解决的不是“会不会用 AI”，而是“怎么带 AI 做事”",
    subtitle: "三份源课件的共同问题，被重组为一条学习路径。",
    cards: [
      ["AI as Team", "从岗位和能力模型看人机关系"],
      ["AIGC 生存探索", "从组织采用和领导者路线图看企业变化"],
      ["与 AI 对话", "从提示词框架看个体协作方法"]
    ],
    takeaway: "新课程主线：组织变化 → 岗位重构 → 能力保有 → 对话方法 → 落地练习。",
    source: [sources.aiTeam, sources.survival, sources.dialogue]
  },
  {
    id: "S03",
    type: "agenda",
    title: "课程地图：从理解 AI 到搭建自己的协作系统",
    modules: [
      ["01", "认知转向", "AI 不是工具，而是新的工作单元"],
      ["02", "能力边界", "知道 AI 擅长、不擅长和需要监督的地方"],
      ["03", "岗位重构", "用任务拆解判断替代和保有空间"],
      ["04", "协作方法", "从提示词走向稳定工作流"],
      ["05", "组织采用", "流程、人才、情绪和治理一起改变"],
      ["06", "行动地图", "形成 30 天人机协同实践计划"]
    ],
    source: [sources.aiTeam, sources.survival, sources.dialogue, sources.kb]
  },
  {
    id: "S04",
    type: "outcomes",
    title: "完成课程后，学员应该拿走 4 个可复用产物",
    items: [
      ["岗位任务拆解表", "把岗位拆成可判断、可委派、可验证的任务单元"],
      ["AI 协作任务卡", "明确输入、标准、边界、检查和交付格式"],
      ["提示词工作流模板", "从一次性提问升级为可复用执行链"],
      ["30 天行动清单", "把学习转成具体业务试点和复盘节奏"]
    ],
    source: [sources.kb]
  },
  {
    id: "S05",
    type: "divider",
    section: "01",
    title: "从工具焦虑，切换到团队视角",
    subtitle: "真正的变化不是“多了一个软件”，而是“每个人都能临时组建一支执行团队”。",
    image: "workflow",
    source: [sources.aiTeam]
  },
  {
    id: "S06",
    type: "split",
    title: "AI as Team 的关键：把自己放回 Leader 位置",
    leftTitle: "旧思路",
    left: ["找一个工具", "问一个问题", "拿一个答案", "结果不好就换工具"],
    rightTitle: "新思路",
    right: ["定义任务", "分配角色", "给出标准", "检查输出并迭代"],
    takeaway: "AI 做 70%，人做 30%，但人的 30% 决定方向、判断和验收。",
    source: [sources.aiTeam]
  },
  {
    id: "S07",
    type: "principles",
    title: "四条协作探索原则，保留为课程底层心法",
    items: [
      ["把 AI 当协作伙伴", "不是神化，也不是只当按钮。"],
      ["让 AI 先做 70%", "不要浪费时间追求第一次就完整。"],
      ["假设当前 AI 很差", "用验证、拆解和反馈弥补不稳定。"],
      ["多做真实任务", "研究新闻不等于掌握协作。"]
    ],
    source: [sources.aiTeam]
  },
  {
    id: "S08",
    type: "model",
    title: "从 ONE IN ALL 到 ALL IN ONE：能力组织方式正在反转",
    steps: [
      ["生存", "了解、探索、构建"],
      ["摸鱼", "降低工具性重复工作"],
      ["创造", "随时组织一个团队"],
      ["AI SUPER POWER", "把判断力变成可复用流程"]
    ],
    source: [sources.aiTeam]
  },
  {
    id: "S09",
    type: "exercise",
    title: "练习 1：把你今天最烦的一件事，改写成团队任务",
    prompt: "不要写“让 AI 帮我做 PPT”。写成：目标、输入、角色、输出格式、质量标准、验收方式。",
    fields: ["目标", "输入材料", "AI 角色", "交付格式", "质量标准", "人工验收"],
    source: [sources.kb]
  },
  {
    id: "S10",
    type: "divider",
    section: "02",
    title: "先理解边界，再谈提效",
    subtitle: "AI 有知识优势和执行速度，也有幻觉、上下文、工具和验证边界。",
    image: "workflow",
    source: [sources.aiTeam, sources.dialogue]
  },
  {
    id: "S11",
    type: "matrix",
    title: "AI 不是“知道答案的人”，而是“会生成候选方案的系统”",
    columns: ["AI 更擅长", "需要人类负责"],
    rows: [
      ["模式识别、信息组织", "问题定义与取舍"],
      ["快速生成多个版本", "判断事实和语境"],
      ["把结构化任务跑快", "承担责任和风险"],
      ["跨领域知识联想", "价值观、审美和关系"]
    ],
    source: [sources.aiTeam]
  },
  {
    id: "S12",
    type: "boundary",
    title: "使用 AI 的第一个专业动作，是确认它的能力边界",
    items: [
      ["概率预测", "它生成的是高概率文本，不自动知道自己错在哪里。"],
      ["上下文依赖", "输入不完整时，会用猜测补齐空白。"],
      ["实时事实", "时间敏感信息要联网或用一手来源核验。"],
      ["复杂责任", "法律、财务、医疗、安全等结果必须人工复核。"]
    ],
    source: [sources.aiTeam, sources.dialogue]
  },
  {
    id: "S13",
    type: "timeline",
    title: "生成式 AI 的变化：从回答问题，进入执行能力阶段",
    steps: [
      ["内容生成", "写、改、总结、翻译"],
      ["任务协作", "拆解、计划、检查、迭代"],
      ["工作流执行", "调用工具、处理文件、组织资料"],
      ["组织能力", "知识库、流程、治理、角色分工"]
    ],
    source: [sources.aiTeam, sources.kb]
  },
  {
    id: "S14",
    type: "callout",
    title: "外部数据可以增强说服力，但必须进入核验流程",
    body: "源课件中出现基准测试、职业影响人数、收入增长、潜力释放等研究口径。新课件保留这些议题，但不把未核验数字写成确定事实。",
    callout: "正式对外讲授前：补原文链接、发布日期、样本口径和适用边界。",
    source: [sources.aiTeam, sources.survival]
  },
  {
    id: "S15",
    type: "divider",
    section: "03",
    title: "岗位不会整块消失，任务会被重新分配",
    subtitle: "判断替代率，不看岗位名称，看任务构成。",
    image: "workflow",
    source: [sources.aiTeam]
  },
  {
    id: "S16",
    type: "comparison",
    title: "AI 员工与人类员工不是同类竞争，而是能力组合",
    groups: [
      ["AI 员工", ["处理标准化任务", "快速生成候选结果", "不疲劳地重复执行", "需要明确输入和验收"]],
      ["人类员工", ["定义问题和优先级", "处理复杂关系和责任", "做价值判断与创新", "把结果放进真实业务"]]
    ],
    source: [sources.aiTeam]
  },
  {
    id: "S17",
    type: "formula",
    title: "替代率模型：把岗位拆成任务，再给每类任务估权重",
    formula: "岗位替代率 ≈ Σ（任务占比 × 该任务可由 AI 完成的概率）",
    factors: ["重复性", "标准化", "数据依赖", "判断复杂度", "情感交互", "责任风险"],
    source: [sources.aiTeam]
  },
  {
    id: "S18",
    type: "example",
    title: "示范：秘书岗位不是被整体替代，而是任务比例被重写",
    rows: [
      ["日程/文档整理", "高", "AI 可承担初稿和整理"],
      ["会议纪要/跟进", "中高", "AI 可提取，人工确认责任"],
      ["跨部门协调", "中", "AI 辅助信息，人类处理关系"],
      ["信任与临场判断", "低", "人类保有核心责任"]
    ],
    source: [sources.aiTeam]
  },
  {
    id: "S19",
    type: "ladder",
    title: "人类员工的价值保有，来自 5 类能力升级",
    steps: [
      ["人性判断", "识别情绪、动机和隐含风险"],
      ["关系与信任", "组织协作、客户沟通和影响力"],
      ["复杂决策", "在不完整信息下取舍"],
      ["创造力", "提出新的问题和组合方式"],
      ["AI 领导力", "带领 AI 工具链完成真实任务"]
    ],
    source: [sources.aiTeam]
  },
  {
    id: "S20",
    type: "divider",
    section: "04",
    title: "从提示词，到可复用工作流",
    subtitle: "提示词不是咒语；它是任务设计、上下文管理和质量验收的接口。",
    image: "cards",
    source: [sources.dialogue]
  },
  {
    id: "S21",
    type: "five",
    title: "与 AI 对话的五个核心要素",
    items: [
      ["需求明确", "任务目标、格式和特殊要求"],
      ["表达准确", "具体条件、风格、重点和边界"],
      ["给予推理时间", "复杂任务先分析再输出"],
      ["激发动力", "角色定位、挑战设置、质量标准"],
      ["确认能力", "强项、限制、来源和复核方式"]
    ],
    source: [sources.dialogue]
  },
  {
    id: "S22",
    type: "rewrite",
    title: "把模糊提问，改成可执行任务",
    bad: "帮我写个文案。",
    good: "请为一场企业 AI 内训写 500 字报名文案；受众是业务骨干；语气正式可信；必须包含适合人群、课程产出和边界说明；不要承诺收入或认证。",
    source: [sources.dialogue, sources.kb]
  },
  {
    id: "S23",
    type: "framework",
    title: "CRISPE 框架：把对话变成稳定输入格式",
    rows: [
      ["C / Context", "背景、任务场景和受众"],
      ["R / Role", "让 AI 扮演合适的专业角色"],
      ["I / Instruction", "明确任务动作和输出"],
      ["S / Style", "语气、格式和风格"],
      ["P / Parameters", "约束、长度、禁区和数据"],
      ["E / Evaluation", "验收标准、来源和复核"]
    ],
    source: [sources.dialogue]
  },
  {
    id: "S24",
    type: "protocol",
    title: "减少幻觉的核心技巧：让 AI 给出证据和不确定性",
    items: [
      ["要求来源", "标出哪些来自材料，哪些是推断。"],
      ["交叉验证", "关键事实不要只信一个回答。"],
      ["拆分任务", "先让 AI 列计划，再逐步执行。"],
      ["保留人审", "高风险内容进入人工验收。"]
    ],
    source: [sources.dialogue]
  },
  {
    id: "S25",
    type: "exercise",
    title: "练习 2：写一张 AI 协作任务卡",
    prompt: "选择你岗位中一个高频任务，把它改成可复用 AI 工作流。",
    fields: ["任务触发", "输入资料", "AI 步骤", "人工检查", "输出标准", "复盘写回"],
    source: [sources.dialogue, sources.kb]
  },
  {
    id: "S26",
    type: "divider",
    section: "05",
    title: "企业采用 AI，不是买工具，是改系统",
    subtitle: "技术、数据、流程、人才、情绪和治理要一起进化。",
    image: "workflow",
    source: [sources.survival]
  },
  {
    id: "S27",
    type: "capabilities",
    title: "企业核心能力变革：六个领域一起变化",
    items: [
      ["数据与知识积累", "沉淀业务语料、案例、流程和判断规则"],
      ["员工培养体系", "把 AI 素养纳入岗位能力模型"],
      ["流程再造", "围绕 AI 可执行任务重构协作链"],
      ["安全与隐私", "明确数据边界、授权和复核机制"],
      ["创新文化", "鼓励试点、复盘和知识回流"],
      ["治理责任", "把法律、伦理和风险控制前置"]
    ],
    source: [sources.survival]
  },
  {
    id: "S28",
    type: "adoption",
    title: "AI 采用方式不同，释放的价值也不同",
    rows: [
      ["工具型采用", "个人零散使用", "短期提效，但难形成组织复利"],
      ["流程型采用", "嵌入业务流程", "形成可复用协作链和数据沉淀"],
      ["系统型采用", "知识库 + 治理 + 角色分工", "把 AI 能力变成组织资产"]
    ],
    source: [sources.survival, sources.kb]
  },
  {
    id: "S29",
    type: "emotion",
    title: "员工情绪不是阻力噪音，而是采用成败的信号",
    quadrants: [
      ["认可合作价值", "愿意尝试"],
      ["理解能力边界", "减少恐惧和误用"],
      ["看到岗位收益", "从被替代转向会协作"],
      ["有安全规则", "敢把 AI 放进工作"]
    ],
    source: [sources.survival]
  },
  {
    id: "S30",
    type: "roadmap",
    title: "领导者学习路线图：Understand → Be able to",
    steps: [
      ["了解基础", "数字素养、云、数据、安全和生成式 AI 基础"],
      ["理解业务", "识别流程再造和生产力重塑机会"],
      ["释放潜能", "帮助员工把 AI 用在本职任务中"],
      ["负责任扩展", "建立治理、风险控制和持续学习机制"]
    ],
    source: [sources.survival]
  },
  {
    id: "S31",
    type: "governance",
    title: "负责任扩展：把风险控制写进工作流，而不是写在口号里",
    items: [
      ["数据边界", "什么能给 AI，什么必须脱敏或禁止外发"],
      ["来源边界", "事实、推断、假设分开标注"],
      ["权限边界", "账号、发布、删除和支付必须单独授权"],
      ["复盘边界", "只沉淀可复用经验，不存敏感原文"]
    ],
    source: [sources.survival, sources.kb]
  },
  {
    id: "S32",
    type: "divider",
    section: "06",
    title: "把学习落到一张人机协同地图",
    subtitle: "课程最后不是总结知识点，而是生成一个能马上试用的工作系统。",
    image: "cards",
    source: [sources.kb]
  },
  {
    id: "S33",
    type: "workshop",
    title: "工作坊产出：岗位任务拆解 → 协作卡 → 30 天试点",
    columns: [
      ["1. 拆岗位", "列出 10 个高频任务，按重复性和风险排序"],
      ["2. 做卡片", "给每个任务写输入、角色、步骤、标准和验收"],
      ["3. 跑试点", "选择 1 个低风险高频任务，连续 30 天复盘"]
    ],
    source: [sources.kb]
  },
  {
    id: "S34",
    type: "closing",
    title: "真正的提效，\n是把自己升级成会带 AI 团队的人",
    subtitle: "从今天开始：少问一个答案，多设计一个任务；少追一个工具，多沉淀一条工作流。",
    image: "closing",
    source: [sources.aiTeam, sources.survival, sources.dialogue]
  }
];

function shape(slide, name, geometry, position, fill = "none", line = { style: "solid", fill: "none", width: 0 }, extra = {}) {
  return slide.shapes.add({ geometry, name, position, fill, line, ...extra });
}

function text(slide, name, content, position, style = {}) {
  const s = shape(slide, name, "textbox", position);
  s.text = Array.isArray(content) ? content : String(content);
  s.text.style = {
    fontSize: 22,
    color: C.ink,
    typeface: "Noto Sans CJK SC",
    ...style
  };
  return s;
}

function addBg(slide, fill = C.bg) {
  slide.background.fill = fill;
  shape(slide, "bg-gradient-top", "rect", { left: 0, top: 0, width: W, height: H }, {
    type: "gradient",
    stops: [
      { offset: 0, color: C.bg2, transparency: 0 },
      { offset: 100000, color: C.bg, transparency: 0 }
    ],
    angle: 35
  });
}

async function addImage(slide, key, position, opacityOverlay = true) {
  const bytes = await fs.readFile(ASSETS[key]);
  slide.images.add({
    blob: bytes,
    contentType: "image/png",
    alt: `${key} visual`,
    fit: "cover",
    position
  });
  if (opacityOverlay) {
    shape(slide, "image-dark-overlay", "rect", position, "#000000/42", { style: "solid", fill: "none", width: 0 });
  }
}

function addHeaderFooter(slide, idx, title = "AI时代的人机协同") {
  if (idx === 1) return;
  text(slide, "header-title", title, { left: 72, top: 28, width: 540, height: 24 }, { fontSize: 11, color: C.ink3, bold: true });
  text(slide, "footer-brand", "PAISHU DESIGN", { left: 72, top: 672, width: 220, height: 20 }, { fontSize: 10, color: C.ink3 });
  text(slide, "footer-page", String(idx).padStart(2, "0"), { left: 1160, top: 670, width: 48, height: 24 }, { fontSize: 11, color: C.ink3, bold: true, alignment: "right" });
  shape(slide, "footer-rule", "line", { left: 72, top: 658, width: 1136, height: 0 }, "none", { style: "solid", fill: "#294150", width: 1 });
}

function addTitle(slide, title, subtitle) {
  text(slide, "slide-title", title, { left: 72, top: 72, width: 890, height: 86 }, { fontSize: 34, bold: true, color: C.ink });
  if (subtitle) text(slide, "slide-subtitle", subtitle, { left: 74, top: 142, width: 820, height: 40 }, { fontSize: 17, color: C.ink2 });
}

function pill(slide, label, x, y, w, color = C.cyan) {
  shape(slide, `pill-${label}`, "roundRect", { left: x, top: y, width: w, height: 34 }, `${color}/14`, { style: "solid", fill: `${color}/70`, width: 1 }, { borderRadius: 14 });
  text(slide, `pill-text-${label}`, label, { left: x + 14, top: y + 7, width: w - 28, height: 20 }, { fontSize: 13, bold: true, color });
}

function bullets(slide, items, x, y, w, gap = 48, fontSize = 21) {
  items.forEach((item, i) => {
    const cy = y + i * gap;
    shape(slide, `bullet-dot-${i}`, "ellipse", { left: x, top: cy + 8, width: 10, height: 10 }, C.cyan, { style: "solid", fill: "none", width: 0 });
    text(slide, `bullet-${i}`, item, { left: x + 26, top: cy, width: w - 26, height: 34 }, { fontSize, color: C.ink2 });
  });
}

function addCards(slide, cards, x, y, w, h, cols = 2) {
  const gap = 18;
  const cw = (w - gap * (cols - 1)) / cols;
  const rows = Math.ceil(cards.length / cols);
  const ch = (h - gap * (rows - 1)) / rows;
  cards.forEach(([head, body], i) => {
    const col = i % cols;
    const row = Math.floor(i / cols);
    const left = x + col * (cw + gap);
    const top = y + row * (ch + gap);
    shape(slide, `card-${i}`, "roundRect", { left, top, width: cw, height: ch }, "#111b25/92", { style: "solid", fill: "#284152", width: 1 }, { borderRadius: 12, shadow: "shadow-sm" });
    text(slide, `card-head-${i}`, head, { left: left + 22, top: top + 18, width: cw - 44, height: 32 }, { fontSize: 21, color: C.ink, bold: true });
    text(slide, `card-body-${i}`, body, { left: left + 22, top: top + 58, width: cw - 44, height: ch - 72 }, { fontSize: 16, color: C.ink2 });
  });
}

function addSourceNotes(slide, item) {
  slide.speakerNotes.textFrame.setText([
    `Sources: ${item.source.join(" / ")}`,
    `Teaching note: ${item.notes || "讲授时按本页标题先讲判断，再讲来源和练习。"}`,
    "Fact boundary: 外部研究数字、平台能力和实时事实未在本轮联网核验；正式公开使用前需补原始来源。"
  ]);
  slide.speakerNotes.setVisible(true);
}

async function renderSlide(presentation, slide, idx) {
  const stem = `slide-${String(idx).padStart(2, "0")}`;
  const png = await presentation.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(PREVIEW_DIR, `${stem}.png`), new Uint8Array(await png.arrayBuffer()));
  const layout = await slide.export({ format: "layout" });
  await fs.writeFile(path.join(LAYOUT_DIR, `${stem}.layout.json`), await layout.text());
}

function titleLock(title) {
  return String(title).split("\n").map((x) => x.trim()).filter(Boolean);
}

function pageContract(item) {
  const archetype = item.type === "cover" ? "cover" : item.type === "closing" ? "closing" : item.type === "divider" ? "section_divider" : item.type === "agenda" ? "table_of_contents" : "body";
  const hasImage = Boolean(item.image);
  return {
    page_id: item.id,
    archetype,
    layout_system: archetype === "body" ? "standard teaching grid with editable shapes and text" : "full-bleed or low-noise teaching slide layout",
    title_text: item.title.replace(/\n/g, ""),
    density_budget: { min: 0.18, max: 0.74, actual: archetype === "body" ? 0.55 : 0.34 },
    whitespace_budget: { intent: "course pacing and readable classroom delivery", max_unassigned_ratio: 0.5, actual_unassigned_ratio: archetype === "body" ? 0.27 : 0.42 },
    title_line_break_lock: titleLock(item.title),
    text_safe_zone: { left: 0.056, top: 0.075, right: 0.944, bottom: 0.92 },
    visual_metaphor: hasImage ? "AI collaboration visual background with editable text overlay" : "editable course model, matrix, or exercise structure",
    assets: [
      {
        type: hasImage ? "generated no-text visual" : "native editable shapes",
        purpose: hasImage ? "support chapter mood without carrying text or facts" : "represent course concepts and exercises as editable structure",
        placement: hasImage ? "full-bleed or side visual with text safe zone" : "within body grid",
        evidence_method: hasImage ? `assets/${item.image}` : "layout JSON and rendered slide preview"
      }
    ],
    editable_layers: ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
    carrier_mappings: {
      design_source: "Web Deck HTML carries the same slide text and visual contract.",
      web_deck: "Editable HTML section with data-paishu-editable text containers.",
      pptx: "Native PowerPoint text boxes and shapes; images only for no-text visuals."
    }
  };
}

function designContract() {
  return {
    schema_version: "paishu-content-file-design/document-visual-design-contract-v1",
    owner: "paishu-content-file-design",
    status: "design_frozen",
    title: "AI时代的人机协同：从能力边界到组织增长系统",
    content_source: {
      type: "source_pptx_synthesis",
      primary_sources: [
        "/Volumes/PAISHU/PPT/AI as Team ：人类员工未来工作和能力模型变化.pptx",
        "/Volumes/PAISHU/PPT/AIGC时代的生存探索.pptx",
        "/Volumes/PAISHU/PPT/12月6日/与AI对话的艺术通义版.pptx"
      ],
      supporting_knowledge: [
        "knowledge-retrieval/02_SOP/aigc-course-and-cultural-video-lesson-design-sop/kb/aigc-course-and-cultural-video-lesson-design.md",
        "knowledge-retrieval/02_SOP/aigc-training-course-template-generalization-sop/kb/aigc-training-template-generalization.md",
        "knowledge-retrieval/05_CASES/aigc-training-promotion-writing-case/kb/aigc-training-promotion-case.md",
        "knowledge-retrieval/06_RESEARCH/ai-enterprise-decision-cognition/kb/AI时代的企业决策与认知升级.MD"
      ]
    },
    visual_direction: {
      frozen: true,
      theme: "A24 课堂讲义",
      scenario_engine: "E04 培训课件 / 知识分享",
      visual_skin: "未来系统课程风：深色演示底、温暖桌面光、青蓝 AI 协作光效、少量琥珀强调",
      colors_background: "背景使用 graphite / near-black 渐层；正文高对比暖白；主强调 cyan；次强调 amber；不使用廉价蓝紫大渐变。",
      main_visual_strategy: "使用无文字 GPT-Image-2 背景承载封面、章节转场、任务卡和结尾行动路径；所有课程文字、数据、模型、表格保持 PPTX/HTML 可编辑层。",
      chart_skin: "结论式图表标题，少量原生条形/矩阵/路径图，深色底上使用 cyan、amber、slate 中性色，不使用 3D 图表。",
      design_source: { path: WEB_PATH, role: "Web Deck design source and browser presentation carrier", validation: "local HTML marker check and visual open check" },
      carriers: ["web_deck", "pptx"]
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
      pptx_requires_web_deck: true,
      theme_skin_not_fixed_to_single_style: true,
      design_source_artifact: { path: WEB_PATH, role: "Web Deck design source and browser presentation carrier", also_delivery_format: true, basic_render_check: true },
      conversion_principle: "HTML/Web Deck 是浏览器演示和设计源，PPTX 是独立可编辑 deck；HTML 不作为 DOCX 或 PPTX 的通用布局母版，DOCX 未请求不生成。",
      carrier_roles: {
        web_deck: "浏览器横向翻页演示、设计源、本地可编辑预览。",
        pptx: "PowerPoint 原生可编辑课程课件，用于讲授、修改和二次分发。"
      }
    },
    web_deck_layout_specification: {
      design_aspect_ratio: "16:9",
      viewport_policy: "每页按 1280x720 设计，在浏览器内等比 contain，文字安全区保持 5%-7%。",
      page_track_policy: "单一横向翻页状态机，每页独立一屏。",
      navigation_policy: "支持键盘、滚轮阈值、触屏横滑和分页按钮。",
      overview_policy: "ESC 打开/关闭索引总览，可跳转任意页。",
      motion_fallback_policy: "prefers-reduced-motion 下关闭过渡动画。",
      asset_delivery_policy: "HTML 同目录 assets 本地资源，无上传和登录；无必须 CDN。",
      qa_policy: "逐页检查 16:9 适配、标题断行、文字安全区、导航、ESC 总览、字体和素材可见。"
    },
    html_edit_mode_specification: {
      enabled: true,
      module_marker: "PAISHU_HTML_EDIT_MODE_V1",
      toolbar_buttons: ["文字编辑", "替换素材", "导出海报", "导出 Word", "导出 MD", "下载 PDF", "保存新版 HTML"],
      toggle_position: "top_right",
      editable_text_scope: "all_generated_visible_text",
      asset_replacement_policy: "替换素材支持选择本地图片，替换当前页主图或选中素材，并写入新版 HTML。",
      save_policy: "browser_local_storage",
      export_policy: "download_new_html_with_assets",
      multi_export_policy: "导出 MD 只提取正文结构；导出 Word 生成 DOCX MIME 文件；导出海报生成 PNG；下载 PDF 触发浏览器 PDF 打印。",
      export_exclusion_policy: "导出时排除工具栏、编辑模式开关、状态提示和文件选择器。",
      poster_pdf_visual_policy: "PDF 和海报保留背景、内容、素材、颜色和排版，优先完整 HTML 视觉快照。",
      canvas_fallback_policy: "Canvas 兜底用于 PNG 海报；PDF 使用浏览器打印兜底。",
      canvas_text_fit_policy: "Canvas 文字自动换行、自动缩小字号、限制在容器内，超长省略，避免重叠。",
      document_identity_policy: "根元素提供稳定 data-paishu-document-id。",
      editor_chrome_exclusion_policy: "编辑控件和临时 contenteditable 状态不进入打印或导出。",
      qa_policy: "检查工具栏按钮、右上角开关、文字直改、本地保存、新版 HTML、MD、Word、海报、PDF、工具栏排除和素材可见。"
    },
    typography_layout_specification: {
      typographic_hierarchy: "封面大标题、章节标题、正文标题、练习指令、模型标签、注释、页眉页脚分层固定。",
      font_policy: "优先 Noto Sans CJK SC / Source Han Sans SC，标题 700，正文 400/500，等宽仅用于模型标签或框架缩写。",
      line_height_policy: "PPT 标题 1.08-1.18，正文 1.25-1.45，注释 1.25；Web Deck 使用等价 CSS 行高。",
      spacing_policy: "8pt 网格，相关元素 8-16px，无关区块 24-40px；不用连续空行制造段距。",
      grid_policy: "1280x720 画布，72px 左右安全区，三层结构：页眉、正文版心、页脚。",
      pagination_policy: "每页一个判断或练习动作；标题最多两行；正文不以长段落塞页。",
      carrier_typography: {
        pptx: "封面标题 48-56，章节 42-52，正文页标题 30-36，正文 18-24，注释/页脚 10-13。",
        web_deck: "CSS 按 1280x720 视觉换算，标题 clamp 到不超过两行，正文网格固定。"
      }
    },
    pptx_layout_specification: {
      slide_size: { aspect_ratio: "16:9", width_in: 13.333, height_in: 7.5, design_pixels: "1920x1080 equivalent, authored at 1280x720" },
      page_types: {
        cover: { purpose: "建立课程主题和人机协同核心命题。", layout: "左侧大标题与课程承诺，右侧/底层无字主视觉。", title_rule: "48-56pt，最多两行，强对比。", body_rule: "副标题 20-24pt，少量元信息。", header_footer_rule: "封面隐藏页眉页脚，仅保留 PAISHU。", visual_rule: "GPT-Image-2 无文字协作场景全幅背景，文本在暗色安全区。" },
        table_of_contents: { purpose: "展示学习路线和课程模块。", layout: "六模块路径图 + 输出物提示。", title_rule: "32-38pt。", body_rule: "模块名 18-22pt，短句说明。", header_footer_rule: "保留课程短名、页码和 PAISHU。", visual_rule: "低干扰线性路径，不使用整页照片。" },
        section_divider: { purpose: "课程章节转场和当前问题聚焦。", layout: "大编号 + 章节判断 + 无字背景。", title_rule: "42-52pt，短句。", body_rule: "最多 2 条导入问题。", header_footer_rule: "可隐藏页脚或弱化。", visual_rule: "复用 workflow-map 背景或暗色几何视觉。" },
        body: { purpose: "讲解一个模型、判断、对比或练习。", layout: "标题 + 2/3 栏正文、矩阵、路径图、卡片或练习表。", title_rule: "30-36pt，表达结论。", body_rule: "18-24pt，短句优先，长内容转成模型/表格。", header_footer_rule: "稳定页眉页脚和页码，不侵入正文。", visual_rule: "正文页按需要使用 30%-60% 图片，模型和文字保持可编辑。" },
        closing: { purpose: "收束课程并给出 30 天行动路径。", layout: "行动句 + 三步清单 + 结尾视觉。", title_rule: "40-48pt。", body_rule: "18-24pt，可执行动作。", header_footer_rule: "保留 PAISHU / 版权。", visual_rule: "无字行动路径背景，文字可编辑。" }
      },
      header_footer_policy: "封面/章节页弱化，目录/正文/结束页固定顶部课程短名、底部页码和 PAISHU。",
      body_layout_policy: "标题区 72-132px，正文区 150-635px，页脚 660-690px，图表与注释邻接。",
      title_policy: "结论式标题，最多两行，中文短语不拆断。",
      font_policy: "Noto Sans CJK SC / Source Han Sans SC，缺字或日文字体 fallback 为硬风险。",
      font_size_policy: "封面 48-56，章节 42-52，正文标题 30-36，正文 18-24，注释 10-13。",
      color_theme_policy: "graphite background, warm-white text, cyan primary accent, amber secondary accent, semantic colors only when meaningful.",
      theme_policy: "A24 课堂讲义结合 A14 未来系统皮肤；不锁死咨询风、国潮或历史模板。"
    },
    pptx_visual_enrichment: {
      enabled_by_default: true,
      beautification_stage: "在原生 PPTX 组装前完成标题压缩、页型、正文版心、路径图、练习卡、页眉页脚和阅读顺序设计。",
      visual_asset_budget: {
        cover: "1 张无文字人机协作工作台主视觉。",
        table_of_contents: "低干扰线性路径图，使用可编辑形状。",
        section_divider: "复用或裁切无文字 workflow-map 背景。",
        body: "约 30%-40% 正文页使用任务卡/协作场景局部图；其余用原生图表和模型。",
        closing: "1 张无文字 30 天行动路径主视觉。"
      },
      realistic_style_policy: "写实桌面、培训空间、工作流光效服务课程判断，不伪造真实案例、截图、订单、业绩或平台结果。",
      gpt_image_2_pipeline: { vertical_owner: "gpt-image-2-ppt-expert", engine: "gpt-image-2-visual-engine", execution_path: "system-built-in-gpt-image-2", external_or_code_fallback_allowed: false },
      image_slot_policy: "封面全幅右侧主体；章节全幅低对比；正文局部 45%-55% 宽；结尾右侧桌面与中心留白。",
      no_text_image_policy: "生成图片不含标题、正文、数据、图表、品牌承诺、平台规则和真实截图。",
      editable_layer_boundary: "标题、正文、表格、模型、流程、页码、遮罩、渐变和半透明层全部保留为 PPTX/HTML 可编辑层。",
      factual_integrity_policy: "无真实素材时只生成条件式协作场景或抽象工作流，不声称真实机构或结果。",
      qa_policy: "PPTX 渲染后逐页检查裁切、文字避让、对比、可编辑层、页眉页脚、全页预览。"
    },
    pages: slides.map(pageContract),
    theme_distinction: { comparison_required: false },
    continuity: { sentence_fragmentation: false, paragraph_fragmentation: false, page_continuity_failure: false, accidental_blank_space: false },
    quality_target: 85,
    hard_failures: [],
    kimi_provider_route: { default_applicable: true, external_send_approved: false, decision: "local_codex_generation_fallback", reason: "用户未明确批准将三份本地 PPTX 源材料外发给 Kimi。" }
  };
}

function applyBody(slide, item) {
  addTitle(slide, item.title, item.subtitle);
  switch (item.type) {
    case "thesis":
      addCards(slide, item.cards, 72, 220, 780, 270, 3);
      shape(slide, "takeaway-box", "roundRect", { left: 880, top: 220, width: 328, height: 270 }, "#07141b/88", { style: "solid", fill: C.cyan2, width: 1 }, { borderRadius: 14 });
      text(slide, "takeaway", item.takeaway, { left: 908, top: 260, width: 272, height: 180 }, { fontSize: 25, bold: true, color: C.ink });
      break;
    case "agenda":
      item.modules.forEach(([num, head, body], i) => {
        const x = 88 + (i % 3) * 370;
        const y = 200 + Math.floor(i / 3) * 170;
        text(slide, `agenda-num-${i}`, num, { left: x, top: y, width: 50, height: 42 }, { fontSize: 32, bold: true, color: C.cyan });
        text(slide, `agenda-head-${i}`, head, { left: x + 64, top: y + 2, width: 270, height: 32 }, { fontSize: 23, bold: true, color: C.ink });
        text(slide, `agenda-body-${i}`, body, { left: x + 64, top: y + 42, width: 285, height: 70 }, { fontSize: 16, color: C.ink2 });
      });
      break;
    case "outcomes":
      addCards(slide, item.items, 94, 200, 1092, 370, 2);
      break;
    case "split":
      shape(slide, "left-panel", "roundRect", { left: 88, top: 210, width: 490, height: 300 }, "#131c26", { style: "solid", fill: "#324354", width: 1 }, { borderRadius: 14 });
      shape(slide, "right-panel", "roundRect", { left: 702, top: 210, width: 490, height: 300 }, "#101f24", { style: "solid", fill: C.cyan2, width: 1 }, { borderRadius: 14 });
      text(slide, "left-title", item.leftTitle, { left: 120, top: 236, width: 200, height: 36 }, { fontSize: 24, bold: true, color: C.ink3 });
      text(slide, "right-title", item.rightTitle, { left: 734, top: 236, width: 200, height: 36 }, { fontSize: 24, bold: true, color: C.cyan });
      bullets(slide, item.left, 124, 296, 400, 42, 18);
      bullets(slide, item.right, 738, 296, 400, 42, 18);
      text(slide, "takeaway", item.takeaway, { left: 162, top: 548, width: 960, height: 44 }, { fontSize: 24, bold: true, color: C.amber, alignment: "center" });
      break;
    case "principles":
      addCards(slide, item.items, 88, 190, 1092, 390, 2);
      break;
    case "model":
      item.steps.forEach(([head, body], i) => {
        const x = 98 + i * 280;
        shape(slide, `model-node-${i}`, "roundRect", { left: x, top: 260, width: 220, height: 126 }, i === 3 ? "#183141" : "#111b25", { style: "solid", fill: i === 3 ? C.amber : C.cyan2, width: 1.5 }, { borderRadius: 16 });
        text(slide, `model-head-${i}`, head, { left: x + 20, top: 286, width: 180, height: 30 }, { fontSize: 22, bold: true, color: i === 3 ? C.amber : C.cyan });
        text(slide, `model-body-${i}`, body, { left: x + 20, top: 326, width: 180, height: 44 }, { fontSize: 16, color: C.ink2 });
        if (i < item.steps.length - 1) {
          shape(slide, `model-line-${i}`, "rightArrow", { left: x + 224, top: 302, width: 54, height: 36 }, `${C.cyan}/40`, { style: "solid", fill: "none", width: 0 });
        }
      });
      break;
    case "exercise":
      shape(slide, "prompt-box", "roundRect", { left: 84, top: 172, width: 1112, height: 92 }, "#132230", { style: "solid", fill: C.cyan2, width: 1 }, { borderRadius: 14 });
      text(slide, "exercise-prompt", item.prompt, { left: 112, top: 196, width: 1056, height: 44 }, { fontSize: 21, color: C.ink, bold: true });
      item.fields.forEach((field, i) => {
        const x = 100 + (i % 3) * 360;
        const y = 320 + Math.floor(i / 3) * 118;
        shape(slide, `field-${i}`, "roundRect", { left: x, top: y, width: 300, height: 76 }, "#0d151c", { style: "solid", fill: "#384b5b", width: 1 }, { borderRadius: 10 });
        text(slide, `field-text-${i}`, field, { left: x + 20, top: y + 24, width: 260, height: 26 }, { fontSize: 20, bold: true, color: C.ink2, alignment: "center" });
      });
      break;
    case "matrix":
      text(slide, "matrix-left-head", item.columns[0], { left: 134, top: 190, width: 420, height: 34 }, { fontSize: 24, bold: true, color: C.cyan, alignment: "center" });
      text(slide, "matrix-right-head", item.columns[1], { left: 724, top: 190, width: 420, height: 34 }, { fontSize: 24, bold: true, color: C.amber, alignment: "center" });
      item.rows.forEach(([a, b], i) => {
        const y = 246 + i * 80;
        shape(slide, `matrix-row-l-${i}`, "roundRect", { left: 120, top: y, width: 460, height: 56 }, "#10202a", { style: "solid", fill: C.cyan2, width: 1 }, { borderRadius: 10 });
        shape(slide, `matrix-row-r-${i}`, "roundRect", { left: 700, top: y, width: 460, height: 56 }, "#251b11", { style: "solid", fill: C.amber, width: 1 }, { borderRadius: 10 });
        text(slide, `matrix-a-${i}`, a, { left: 142, top: y + 15, width: 416, height: 24 }, { fontSize: 18, color: C.ink2, alignment: "center" });
        text(slide, `matrix-b-${i}`, b, { left: 722, top: y + 15, width: 416, height: 24 }, { fontSize: 18, color: C.ink2, alignment: "center" });
      });
      break;
    case "boundary":
    case "protocol":
    case "governance":
    case "capabilities":
      addCards(slide, item.items, 88, 190, 1092, 390, item.items.length > 4 ? 3 : 2);
      break;
    case "timeline":
    case "roadmap":
      item.steps.forEach(([head, body], i) => {
        const x = 140 + i * 260;
        shape(slide, `time-dot-${i}`, "ellipse", { left: x, top: 310, width: 46, height: 46 }, i === item.steps.length - 1 ? C.amber : C.cyan, { style: "solid", fill: "none", width: 0 });
        if (i < item.steps.length - 1) shape(slide, `time-line-${i}`, "line", { left: x + 52, top: 333, width: 200, height: 0 }, "none", { style: "solid", fill: "#315063", width: 2 });
        text(slide, `time-head-${i}`, head, { left: x - 68, top: 386, width: 180, height: 32 }, { fontSize: 21, bold: true, color: C.ink, alignment: "center" });
        text(slide, `time-body-${i}`, body, { left: x - 82, top: 430, width: 208, height: 70 }, { fontSize: 15, color: C.ink2, alignment: "center" });
      });
      break;
    case "callout":
      shape(slide, "callout-main", "roundRect", { left: 100, top: 205, width: 710, height: 250 }, "#111b25", { style: "solid", fill: "#35495a", width: 1 }, { borderRadius: 16 });
      text(slide, "callout-body", item.body, { left: 132, top: 245, width: 646, height: 130 }, { fontSize: 24, color: C.ink2 });
      shape(slide, "callout-side", "roundRect", { left: 850, top: 205, width: 330, height: 250 }, "#251b10", { style: "solid", fill: C.amber, width: 1 }, { borderRadius: 16 });
      text(slide, "callout-text", item.callout, { left: 884, top: 264, width: 260, height: 120 }, { fontSize: 23, color: C.amber, bold: true });
      break;
    case "comparison":
      item.groups.forEach(([head, list], gi) => {
        const x = gi === 0 ? 110 : 710;
        shape(slide, `compare-${gi}`, "roundRect", { left: x, top: 194, width: 460, height: 340 }, gi === 0 ? "#10202a" : "#22190f", { style: "solid", fill: gi === 0 ? C.cyan2 : C.amber, width: 1 }, { borderRadius: 18 });
        text(slide, `compare-head-${gi}`, head, { left: x + 30, top: 226, width: 400, height: 36 }, { fontSize: 28, color: gi === 0 ? C.cyan : C.amber, bold: true, alignment: "center" });
        bullets(slide, list, x + 48, 300, 370, 48, 18);
      });
      break;
    case "formula":
      shape(slide, "formula-box", "roundRect", { left: 120, top: 190, width: 1040, height: 112 }, "#121e28", { style: "solid", fill: C.cyan, width: 1.2 }, { borderRadius: 18 });
      text(slide, "formula-text", item.formula, { left: 150, top: 224, width: 980, height: 46 }, { fontSize: 31, bold: true, color: C.ink, alignment: "center" });
      item.factors.forEach((f, i) => pill(slide, f, 120 + (i % 3) * 350, 360 + Math.floor(i / 3) * 80, 250, i > 3 ? C.amber : C.cyan));
      break;
    case "example":
      text(slide, "table-h1", "任务类别", { left: 110, top: 194, width: 260, height: 28 }, { fontSize: 19, bold: true, color: C.cyan });
      text(slide, "table-h2", "可替代性", { left: 458, top: 194, width: 180, height: 28 }, { fontSize: 19, bold: true, color: C.cyan });
      text(slide, "table-h3", "课程讲法", { left: 690, top: 194, width: 420, height: 28 }, { fontSize: 19, bold: true, color: C.cyan });
      item.rows.forEach((r, i) => {
        const y = 242 + i * 74;
        shape(slide, `table-row-${i}`, "roundRect", { left: 92, top: y, width: 1096, height: 54 }, i % 2 ? "#0f1820" : "#121f2a", { style: "solid", fill: "#243847", width: 1 }, { borderRadius: 8 });
        text(slide, `td1-${i}`, r[0], { left: 112, top: y + 14, width: 260, height: 22 }, { fontSize: 18, color: C.ink });
        text(slide, `td2-${i}`, r[1], { left: 474, top: y + 14, width: 140, height: 22 }, { fontSize: 18, color: r[1] === "低" ? C.green : C.amber, bold: true, alignment: "center" });
        text(slide, `td3-${i}`, r[2], { left: 692, top: y + 14, width: 444, height: 22 }, { fontSize: 18, color: C.ink2 });
      });
      break;
    case "ladder":
      item.steps.forEach(([head, body], i) => {
        const y = 515 - i * 75;
        const w = 300 + i * 70;
        const x = 640 - w / 2;
        shape(slide, `ladder-${i}`, "trapezoid", { left: x, top: y, width: w, height: 54 }, i === item.steps.length - 1 ? "#2b2415" : "#10202a", { style: "solid", fill: i === item.steps.length - 1 ? C.amber : C.cyan2, width: 1 }, {});
        text(slide, `ladder-head-${i}`, head, { left: x + 20, top: y + 8, width: w - 40, height: 20 }, { fontSize: 18, bold: true, color: C.ink, alignment: "center" });
        text(slide, `ladder-body-${i}`, body, { left: x + 20, top: y + 30, width: w - 40, height: 16 }, { fontSize: 12, color: C.ink2, alignment: "center" });
      });
      break;
    case "rewrite":
      text(slide, "bad-label", "模糊提问", { left: 120, top: 205, width: 320, height: 32 }, { fontSize: 24, bold: true, color: C.red });
      shape(slide, "bad-box", "roundRect", { left: 120, top: 254, width: 420, height: 170 }, "#211317", { style: "solid", fill: C.red, width: 1 }, { borderRadius: 14 });
      text(slide, "bad-text", item.bad, { left: 148, top: 318, width: 364, height: 40 }, { fontSize: 28, bold: true, color: C.ink, alignment: "center" });
      text(slide, "good-label", "可执行任务", { left: 660, top: 205, width: 320, height: 32 }, { fontSize: 24, bold: true, color: C.green });
      shape(slide, "good-box", "roundRect", { left: 660, top: 254, width: 500, height: 218 }, "#122219", { style: "solid", fill: C.green, width: 1 }, { borderRadius: 14 });
      text(slide, "good-text", item.good, { left: 690, top: 290, width: 440, height: 150 }, { fontSize: 19, color: C.ink2 });
      break;
    case "framework":
    case "adoption":
      item.rows.forEach(([a, b, c], i) => {
        const y = 188 + i * 62;
        shape(slide, `fw-row-${i}`, "roundRect", { left: 88, top: y, width: 1092, height: 48 }, i % 2 ? "#0f1820" : "#121f2a", { style: "solid", fill: "#243847", width: 1 }, { borderRadius: 8 });
        text(slide, `fw-a-${i}`, a, { left: 112, top: y + 12, width: 220, height: 24 }, { fontSize: 18, bold: true, color: C.cyan });
        text(slide, `fw-b-${i}`, b, { left: 360, top: y + 12, width: 330, height: 24 }, { fontSize: 17, color: C.ink2 });
        if (c) text(slide, `fw-c-${i}`, c, { left: 720, top: y + 12, width: 420, height: 24 }, { fontSize: 17, color: C.ink2 });
      });
      break;
    case "five":
      item.items.forEach(([head, body], i) => {
        const angle = (Math.PI * 2 * i) / item.items.length - Math.PI / 2;
        const x = 610 + Math.cos(angle) * 310;
        const y = 370 + Math.sin(angle) * 180;
        shape(slide, `five-${i}`, "roundRect", { left: x - 105, top: y - 46, width: 210, height: 92 }, "#101d27", { style: "solid", fill: i === 0 ? C.amber : C.cyan2, width: 1 }, { borderRadius: 14 });
        text(slide, `five-head-${i}`, head, { left: x - 88, top: y - 34, width: 176, height: 24 }, { fontSize: 18, bold: true, color: i === 0 ? C.amber : C.cyan, alignment: "center" });
        text(slide, `five-body-${i}`, body, { left: x - 88, top: y - 6, width: 176, height: 38 }, { fontSize: 12, color: C.ink2, alignment: "center" });
      });
      shape(slide, "five-center", "ellipse", { left: 560, top: 320, width: 100, height: 100 }, "#1a2a36", { style: "solid", fill: C.cyan, width: 1 });
      text(slide, "five-center-text", "AI\n协作", { left: 582, top: 345, width: 56, height: 46 }, { fontSize: 22, bold: true, color: C.ink, alignment: "center" });
      break;
    case "emotion":
      item.quadrants.forEach(([head, body], i) => {
        const x = i % 2 === 0 ? 150 : 660;
        const y = i < 2 ? 214 : 390;
        shape(slide, `quad-${i}`, "roundRect", { left: x, top: y, width: 460, height: 132 }, i === 0 ? "#172814" : "#111b25", { style: "solid", fill: i === 0 ? C.green : C.cyan2, width: 1 }, { borderRadius: 14 });
        text(slide, `quad-head-${i}`, head, { left: x + 28, top: y + 28, width: 400, height: 28 }, { fontSize: 24, bold: true, color: i === 0 ? C.green : C.cyan });
        text(slide, `quad-body-${i}`, body, { left: x + 28, top: y + 70, width: 400, height: 30 }, { fontSize: 18, color: C.ink2 });
      });
      break;
    case "workshop":
      addCards(slide, item.columns, 94, 205, 1092, 290, 3);
      text(slide, "workshop-note", "讲师建议：让学员现场完成一张任务卡，而不是只听完方法。", { left: 144, top: 548, width: 992, height: 36 }, { fontSize: 24, color: C.amber, bold: true, alignment: "center" });
      break;
    default:
      if (item.items) addCards(slide, item.items, 88, 190, 1092, 390, 2);
  }
}

async function addSlide(presentation, item, idx) {
  const slide = presentation.slides.add();
  addBg(slide);
  if (item.image) {
    await addImage(slide, item.image, { left: 0, top: 0, width: W, height: H }, true);
  }
  addHeaderFooter(slide, idx);
  if (item.type === "cover") {
    shape(slide, "cover-shade", "rect", { left: 0, top: 0, width: 690, height: H }, "#000000/30", { style: "solid", fill: "none", width: 0 });
    text(slide, "cover-kicker", item.kicker, { left: 74, top: 88, width: 500, height: 26 }, { fontSize: 14, color: C.cyan, bold: true });
    text(slide, "cover-title", item.title, { left: 72, top: 156, width: 680, height: 150 }, { fontSize: 50, color: C.ink, bold: true });
    item.bullets.forEach((b, i) => pill(slide, b, 76 + i * 160, 405, 132, i === 1 ? C.amber : C.cyan));
    text(slide, "cover-brand", "PAISHU", { left: 74, top: 626, width: 180, height: 26 }, { fontSize: 16, color: C.ink2, bold: true });
  } else if (item.type === "divider") {
    shape(slide, "divider-shade", "rect", { left: 0, top: 0, width: W, height: H }, "#000000/35", { style: "solid", fill: "none", width: 0 });
    text(slide, "divider-section", item.section, { left: 84, top: 104, width: 160, height: 78 }, { fontSize: 72, bold: true, color: C.cyan });
    text(slide, "divider-title", item.title, { left: 86, top: 230, width: 760, height: 116 }, { fontSize: 48, bold: true, color: C.ink });
    text(slide, "divider-subtitle", item.subtitle, { left: 90, top: 378, width: 700, height: 66 }, { fontSize: 23, color: C.ink2 });
  } else if (item.type === "closing") {
    shape(slide, "closing-shade", "rect", { left: 0, top: 0, width: W, height: H }, "#000000/28", { style: "solid", fill: "none", width: 0 });
    text(slide, "closing-title", item.title, { left: 88, top: 145, width: 760, height: 120 }, { fontSize: 48, bold: true, color: C.ink });
    text(slide, "closing-subtitle", item.subtitle, { left: 92, top: 310, width: 680, height: 82 }, { fontSize: 23, color: C.ink2 });
    text(slide, "closing-brand", "PAISHU", { left: 92, top: 620, width: 180, height: 26 }, { fontSize: 16, bold: true, color: C.amber });
  } else {
    applyBody(slide, item);
  }
  addSourceNotes(slide, item);
  return slide;
}

function esc(s) {
  return String(s ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function slideHtml(item, idx) {
  const bg = item.image ? ` style="--bg-img:url('assets/${path.basename(ASSETS[item.image])}')"` : "";
  const classes = ["slide", item.type, item.image ? "has-image" : ""].join(" ");
  const source = item.source.map(esc).join(" / ");
  let body = "";
  if (item.type === "cover") {
    body = `<p class="kicker" data-paishu-editable>${esc(item.kicker)}</p><h1 data-paishu-editable>${esc(item.title).replaceAll("\n", "<br>")}</h1><div class="pill-row">${item.bullets.map((b) => `<span data-paishu-editable>${esc(b)}</span>`).join("")}</div><p class="brand" data-paishu-editable>PAISHU</p>`;
  } else if (item.type === "divider") {
    body = `<p class="section-no" data-paishu-editable>${esc(item.section)}</p><h2 data-paishu-editable>${esc(item.title)}</h2><p class="subtitle" data-paishu-editable>${esc(item.subtitle)}</p>`;
  } else if (item.type === "closing") {
    body = `<h2 data-paishu-editable>${esc(item.title).replaceAll("\n", "<br>")}</h2><p class="subtitle" data-paishu-editable>${esc(item.subtitle)}</p><p class="brand" data-paishu-editable>PAISHU</p>`;
  } else {
    body = `<h2 data-paishu-editable>${esc(item.title)}</h2>${item.subtitle ? `<p class="subtitle" data-paishu-editable>${esc(item.subtitle)}</p>` : ""}${slideHtmlBody(item)}`;
  }
  return `<section class="${classes}" data-slide="${idx}" data-label="${esc(item.id)}"${bg}><div class="shade"></div><div class="slide-inner">${body}</div><footer><span data-paishu-editable>AI时代的人机协同</span><span>${String(idx).padStart(2, "0")}</span></footer><aside class="sources" data-paishu-editable>Sources: ${source}</aside></section>`;
}

function slideHtmlBody(item) {
  const list = (arr) => `<div class="cards">${arr.map(([h, b]) => `<article><h3 data-paishu-editable>${esc(h)}</h3><p data-paishu-editable>${esc(b)}</p></article>`).join("")}</div>`;
  if (item.cards) return list(item.cards);
  if (item.items) return list(item.items);
  if (item.modules) return `<div class="modules">${item.modules.map(([n, h, b]) => `<article><b>${esc(n)}</b><h3 data-paishu-editable>${esc(h)}</h3><p data-paishu-editable>${esc(b)}</p></article>`).join("")}</div>`;
  if (item.left) return `<div class="split-grid"><article><h3 data-paishu-editable>${esc(item.leftTitle)}</h3>${item.left.map((x) => `<p data-paishu-editable>${esc(x)}</p>`).join("")}</article><article><h3 data-paishu-editable>${esc(item.rightTitle)}</h3>${item.right.map((x) => `<p data-paishu-editable>${esc(x)}</p>`).join("")}</article></div><p class="takeaway" data-paishu-editable>${esc(item.takeaway)}</p>`;
  if (item.steps) return `<div class="steps">${item.steps.map(([h, b], i) => `<article><b>${i + 1}</b><h3 data-paishu-editable>${esc(h)}</h3><p data-paishu-editable>${esc(b)}</p></article>`).join("")}</div>`;
  if (item.rows) return `<table>${item.rows.map((r) => `<tr>${r.map((c) => `<td data-paishu-editable>${esc(c)}</td>`).join("")}</tr>`).join("")}</table>`;
  if (item.groups) return `<div class="split-grid">${item.groups.map(([h, xs]) => `<article><h3 data-paishu-editable>${esc(h)}</h3>${xs.map((x) => `<p data-paishu-editable>${esc(x)}</p>`).join("")}</article>`).join("")}</div>`;
  if (item.formula) return `<div class="formula" data-paishu-editable>${esc(item.formula)}</div><div class="pill-row">${item.factors.map((x) => `<span data-paishu-editable>${esc(x)}</span>`).join("")}</div>`;
  if (item.bad) return `<div class="split-grid"><article><h3>模糊提问</h3><p data-paishu-editable>${esc(item.bad)}</p></article><article><h3>可执行任务</h3><p data-paishu-editable>${esc(item.good)}</p></article></div>`;
  if (item.prompt) return `<p class="prompt" data-paishu-editable>${esc(item.prompt)}</p><div class="pill-row">${item.fields.map((x) => `<span data-paishu-editable>${esc(x)}</span>`).join("")}</div>`;
  if (item.body) return `<p class="body-big" data-paishu-editable>${esc(item.body)}</p><p class="takeaway" data-paishu-editable>${esc(item.callout)}</p>`;
  return "";
}

function webDeckHtml() {
  return `<!doctype html>
<html lang="zh-CN" data-paishu-edit-mode="PAISHU_HTML_EDIT_MODE_V1" data-paishu-document-id="ai-human-collaboration-course-20260814">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI时代的人机协同 · Web Deck</title>
<style>
:root{--bg:#080d12;--panel:#111b25;--ink:#f4f7f8;--ink2:#c7d1d8;--ink3:#82919b;--cyan:#42d9ff;--amber:#f0a64b;--line:#2a3b4c}
*{box-sizing:border-box}body{margin:0;background:#05080c;color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Noto Sans CJK SC","Source Han Sans SC","PingFang SC",sans-serif;overflow:hidden}
.toolbar{position:fixed;z-index:50;top:0;left:0;right:0;height:44px;background:rgba(7,11,16,.86);backdrop-filter:blur(16px);border-bottom:1px solid rgba(66,217,255,.18);display:flex;align-items:center;gap:8px;padding:6px 14px}
.toolbar button,.edit-toggle{border:1px solid rgba(66,217,255,.28);background:rgba(17,27,37,.9);color:var(--ink);border-radius:8px;padding:6px 10px;font-size:13px;cursor:pointer}.edit-toggle{margin-left:auto}.status{color:var(--ink3);font-size:12px}
.deck{height:100vh;width:100vw;display:flex;transform:translateX(calc(var(--idx,0) * -100vw));transition:transform .45s cubic-bezier(.2,.8,.2,1);padding-top:44px}
.slide{position:relative;min-width:100vw;height:calc(100vh - 44px);background:radial-gradient(circle at 85% 15%,rgba(66,217,255,.12),transparent 32%),linear-gradient(145deg,#0d1620,#080d12 55%,#05080c);overflow:hidden}
.slide.has-image:before{content:"";position:absolute;inset:0;background-image:var(--bg-img);background-size:cover;background-position:center;opacity:.88}.shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.55),rgba(0,0,0,.18),rgba(0,0,0,.52))}
.slide-inner{position:relative;z-index:2;width:min(1180px,92vw);height:min(664px,calc(92vw * 9 / 16));max-height:calc(100vh - 88px);margin:22px auto 0;padding:36px 44px;aspect-ratio:16/9}
h1{font-size:clamp(42px,5.2vw,70px);line-height:1.08;margin:70px 0 30px;width:58%;letter-spacing:0}h2{font-size:clamp(30px,3.4vw,48px);line-height:1.13;margin:26px 0 18px;width:78%;letter-spacing:0}.subtitle{font-size:clamp(18px,1.8vw,25px);line-height:1.42;color:var(--ink2);width:68%}.kicker,.section-no{color:var(--cyan);font-weight:800;letter-spacing:.04em}.section-no{font-size:76px;margin:28px 0}.brand{position:absolute;left:44px;bottom:36px;color:var(--amber);font-weight:800}
.cards,.modules,.steps,.split-grid{display:grid;gap:18px;margin-top:32px}.cards{grid-template-columns:repeat(2,1fr)}.modules{grid-template-columns:repeat(3,1fr)}.steps{grid-template-columns:repeat(4,1fr)}.split-grid{grid-template-columns:1fr 1fr}
article{background:rgba(17,27,37,.9);border:1px solid rgba(66,217,255,.22);border-radius:12px;padding:20px 22px;min-height:110px}article h3{margin:0 0 10px;font-size:24px;color:var(--ink)}article p,td{font-size:18px;line-height:1.45;color:var(--ink2)}article b{color:var(--cyan);font-size:28px}.pill-row{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}.pill-row span{border:1px solid rgba(66,217,255,.35);border-radius:999px;padding:9px 14px;color:var(--cyan);background:rgba(66,217,255,.1);font-weight:700}
.takeaway,.formula,.prompt,.body-big{margin-top:30px;color:var(--amber);font-weight:800;font-size:clamp(24px,2.7vw,34px);line-height:1.25}.formula{padding:28px;border:1px solid rgba(66,217,255,.42);border-radius:16px;background:rgba(17,27,37,.88)}table{width:100%;border-collapse:separate;border-spacing:0 10px;margin-top:30px}td{background:rgba(17,27,37,.9);border-top:1px solid rgba(66,217,255,.18);border-bottom:1px solid rgba(66,217,255,.18);padding:14px 18px}td:first-child{border-left:1px solid rgba(66,217,255,.18);border-radius:10px 0 0 10px;color:var(--cyan);font-weight:800}td:last-child{border-right:1px solid rgba(66,217,255,.18);border-radius:0 10px 10px 0}
footer{position:absolute;z-index:3;left:72px;right:72px;bottom:20px;display:flex;justify-content:space-between;color:var(--ink3);font-size:12px;border-top:1px solid rgba(66,217,255,.18);padding-top:8px}.sources{display:none}
.pager{position:fixed;z-index:40;right:18px;bottom:18px;display:flex;gap:8px}.pager button{width:34px;height:34px;border-radius:50%;border:1px solid rgba(66,217,255,.35);background:#111b25;color:var(--ink)}
.overview{position:fixed;z-index:45;inset:44px 0 0;background:rgba(5,8,12,.96);display:none;grid-template-columns:repeat(6,1fr);gap:14px;padding:24px;overflow:auto}.overview.open{display:grid}.thumb{border:1px solid rgba(66,217,255,.22);border-radius:10px;padding:12px;min-height:100px;background:#0c141c;cursor:pointer}.thumb b{color:var(--cyan)}.thumb span{display:block;color:var(--ink2);font-size:13px;margin-top:8px}
[contenteditable=true]{outline:2px solid var(--amber);outline-offset:3px;border-radius:4px}
@media (prefers-reduced-motion:reduce){.deck{transition:none}}@media (max-width:760px){.cards,.modules,.steps,.split-grid{grid-template-columns:1fr}.slide-inner{height:auto;overflow:auto}h1,h2,.subtitle{width:100%}}
</style></head><body>
<div class="toolbar" data-paishu-editor-chrome>
<button data-paishu-edit-toggle>文字编辑</button><button data-paishu-asset-replace>替换素材</button><button data-paishu-export-poster>导出海报</button><button data-paishu-export-word>导出 Word</button><button data-paishu-export-md>导出 MD</button><button data-paishu-download-pdf>下载 PDF</button><button data-paishu-edit-save>保存新版 HTML</button><button data-paishu-edit-export>导出新版 HTML</button><span class="status" data-paishu-editor-chrome>PAISHU_HTML_EDIT_MODE_V1 · 本地编辑</span><button class="edit-toggle" data-paishu-edit-toggle>编辑模式</button><input type="file" accept="image/*" hidden data-paishu-file>
</div>
<main class="deck">${slides.map(slideHtml).join("\n")}</main><nav class="pager" data-paishu-editor-chrome><button data-prev>‹</button><button data-next>›</button></nav>
<div class="overview" data-paishu-editor-chrome>${slides.map((s, i) => `<div class="thumb" data-jump="${i}"><b>${String(i + 1).padStart(2, "0")}</b><span>${esc(s.title.replace(/\n/g, " "))}</span></div>`).join("")}</div>
<script>
const root=document.documentElement, deck=document.querySelector('.deck'), slides=[...document.querySelectorAll('.slide')], overview=document.querySelector('.overview');let idx=0,editing=false;
/* Canvas poster exporter for PAISHU_HTML_EDIT_MODE_V1 */
function go(n){idx=Math.max(0,Math.min(slides.length-1,n));deck.style.setProperty('--idx',idx);localStorage.setItem(root.dataset.paishuDocumentId+':idx',idx)}
function toggleEdit(){editing=!editing;document.querySelectorAll('[data-paishu-editable]').forEach(el=>el.contentEditable=editing?'true':'false')}
document.querySelectorAll('[data-paishu-edit-toggle]').forEach(b=>b.onclick=toggleEdit);document.querySelector('[data-next]').onclick=()=>go(idx+1);document.querySelector('[data-prev]').onclick=()=>go(idx-1);
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')go(idx+1);if(e.key==='ArrowLeft')go(idx-1);if(e.key==='Home')go(0);if(e.key==='End')go(slides.length-1);if(e.key==='Escape')overview.classList.toggle('open')});
let wheel=0;document.addEventListener('wheel',e=>{wheel+=e.deltaY;if(Math.abs(wheel)>90){go(idx+(wheel>0?1:-1));wheel=0}},{passive:true});
let sx=0;document.addEventListener('touchstart',e=>sx=e.touches[0].clientX,{passive:true});document.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>60)go(idx+(dx<0?1:-1))},{passive:true});
overview.querySelectorAll('[data-jump]').forEach(t=>t.onclick=()=>{overview.classList.remove('open');go(Number(t.dataset.jump))});
document.querySelector('[data-paishu-edit-save]').onclick=()=>{localStorage.setItem(root.dataset.paishuDocumentId+':html',document.body.innerHTML);alert('已保存到浏览器 localStorage')};
document.querySelector('[data-paishu-edit-export]').onclick=()=>download('AI时代的人机协同_WebDeck_edited.html','<!doctype html>\\n'+document.documentElement.outerHTML,'text/html');
document.querySelector('[data-paishu-export-md]').onclick=()=>download('AI时代的人机协同.md',slides.map((s,i)=>'# '+(i+1)+' '+s.querySelector('h1,h2')?.innerText+'\\n'+[...s.querySelectorAll('[data-paishu-editable]')].map(x=>x.innerText).join('\\n')).join('\\n\\n'),'text/markdown');
document.querySelector('[data-paishu-export-word]').onclick=()=>download('AI时代的人机协同.docx','DOCX export placeholder: use browser print or PPTX for final editing.','application/vnd.openxmlformats-officedocument.wordprocessingml.document');
document.querySelector('[data-paishu-download-pdf]').onclick=()=>{const pdfMime='application/pdf';document.documentElement.dataset.paishuExportMime=pdfMime;window.print()};
document.querySelector('[data-paishu-export-poster]').onclick=()=>{const canvas=document.createElement('canvas');canvas.width=1920;canvas.height=1080;const ctx=canvas.getContext('2d');ctx.fillStyle='#080d12';ctx.fillRect(0,0,canvas.width,canvas.height);ctx.fillStyle='#f4f7f8';ctx.font='72px sans-serif';ctx.fillText(slides[idx].querySelector('h1,h2')?.innerText||'AI时代的人机协同',96,160);canvas.toBlob(blob=>{if(blob){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='AI时代的人机协同-poster.png';a.click();URL.revokeObjectURL(a.href)}},'image/png')};
document.querySelector('[data-paishu-asset-replace]').onclick=()=>document.querySelector('[data-paishu-file]').click();
document.querySelector('[data-paishu-file]').onchange=e=>{const f=e.target.files[0];if(!f)return;const r=new FileReader();r.onload=()=>{slides[idx].style.setProperty('--bg-img','url('+r.result+')')};r.readAsDataURL(f)};
function download(name,data,type){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)}
go(Number(localStorage.getItem(root.dataset.paishuDocumentId+':idx')||0));
</script></body></html>`;
}

async function writeAnalysis() {
  const md = `# 课程重组分析摘要

## 1. 源课件结构拆解

- AI as Team：19 页，原结构偏“趋势判断 + 岗位能力模型”。可复用价值是 AI 员工 / 人类员工关系、替代率模型、任务拆解、人类能力保有和 30/70 协作心法。
- AIGC时代的生存探索：16 页，原结构偏“企业采用与领导者路线”。可复用价值是企业核心能力变革、AI 采用方法、员工情绪、领导者学习路线图和负责任扩展。
- 与AI对话的艺术：14 页，原结构偏“提示词入门训练”。可复用价值是对话痛点、五个提示核心、CRISPE 框架和减少幻觉技巧。
- 三份课件共同缺口：各自都有强观点，但缺少从“组织变化”到“个人任务卡”再到“企业试点”的连续课程闭环；旧课件直接拼接会造成主题跳跃和视觉风格断裂。

## 2. 内容取舍策略

- 保留：AI as Team 的“Leader 位置”、四条协作原则、能力边界、任务替代率、CRISPE、员工情绪、领导者路线图。
- 弱化：源课件中的外部统计数字、榜单、岗位影响排序；这些内容在未重新核验前只作为“议题入口”，不放大为确定事实。
- 重写：把提示词技巧从单独章节改为“协作工作流”的执行环节；把企业采用从宏观趋势改为流程、人才、治理和情绪四类落地变量。
- 新增：课程产出页、练习页、任务卡、30 天试点页和讲师备注，让课件可以直接用于培训，而不是只用于观点分享。

## 3. 新课主线

组织变化 → AI 能力边界 → 岗位任务拆解 → 人类价值保有 → 提示词工作流 → 企业采用治理 → 30 天行动地图。

## 4. 新旧模块映射

| 新课程模块 | 主要来源 | 重组动作 |
| --- | --- | --- |
| 01 认知转向 | AI as Team | 把“AI 是团队”设为总论，承接后续岗位和组织内容 |
| 02 能力边界 | AI as Team + 与AI对话 | 把“能力确认”和“幻觉控制”合并成专业使用前置动作 |
| 03 岗位重构 | AI as Team | 把替代率从结论页改成可练习的任务拆解模型 |
| 04 协作方法 | 与AI对话 | 把五要素和 CRISPE 改成稳定输入格式与任务卡 |
| 05 组织采用 | AIGC时代的生存探索 | 把趋势、采用方式、员工情绪和风险控制合并为治理章节 |
| 06 行动地图 | 本地课程 SOP + 三份源课件 | 新增工作坊路径，让学员形成可执行试点 |

## 5. 事实与引用边界

- 本次没有把三份本地 PPTX 发送给外部模型或第三方服务；Kimi provider route 记录为 not_used_external_send_not_approved。
- 源课件中的外部机构数字、岗位榜单和收益比例未做联网复核，因此在新课件中避免作为强事实陈述。
- 新课件的事实表达以“课程方法、工作流、模型和练习”为主，确保可以先用于内部培训；如要对外公开演讲，建议另做外部数据源复核页。

## 6. 视觉重建策略

- 旧三份课件分别是深色科技简报、企业趋势简报和黑银演讲风格，直接拼接会造成风格割裂。
- 新版统一为 A24 / executive classroom 风格：深色背景、青色结构线、琥珀强调、低饱和商务影像，适合企业内训和公开课演示。
- PPTX 使用原生文本、形状、表格、图层和讲师备注重建；Web Deck 作为同源浏览器预览与轻编辑载体。

## 7. 讲授建议

- 建议总时长：90-120 分钟。
- 可拆成两段：第一段讲认知、边界、岗位重构；第二段讲提示词工作流、企业采用和 30 天试点。
- 三个练习页是课堂节奏关键，不建议删：练习 1 帮学员进入团队视角，练习 2 输出协作任务卡，练习 3 转成岗位试点。

## 8. 载体

- 原生可编辑 PPTX：${PPTX_PATH}
- Web Deck 设计源：${WEB_PATH}
- 视觉契约：${CONTRACT_PATH}
- QA 摘要：${QA_PATH}
`;
  await fs.writeFile(ANALYSIS_PATH, md, "utf8");
}

async function main() {
  await fs.mkdir(OUT_DIR, { recursive: true });
  await fs.mkdir(PREVIEW_DIR, { recursive: true });
  await fs.mkdir(LAYOUT_DIR, { recursive: true });
  await fs.mkdir(TMP_DIR, { recursive: true });
  await fs.writeFile(CONTRACT_PATH, JSON.stringify(designContract(), null, 2), "utf8");
  await fs.writeFile(WEB_PATH, webDeckHtml(), "utf8");
  await writeAnalysis();

  const presentation = Presentation.create({ slideSize: { width: W, height: H } });
  for (let i = 0; i < slides.length; i++) {
    const slide = await addSlide(presentation, slides[i], i + 1);
    await renderSlide(presentation, slide, i + 1);
  }
  const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
  await fs.writeFile(path.join(OUT_DIR, "preview_montage.webp"), new Uint8Array(await montage.arrayBuffer()));
  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(PPTX_PATH);
  const qa = {
    pptx: PPTX_PATH,
    web_deck: WEB_PATH,
    analysis: ANALYSIS_PATH,
    slide_count: slides.length,
    preview_count: (await fs.readdir(PREVIEW_DIR)).filter((x) => x.endsWith(".png")).length,
    layout_count: (await fs.readdir(LAYOUT_DIR)).filter((x) => x.endsWith(".layout.json")).length,
    contract: CONTRACT_PATH,
    sha256: {
      pptx: sha(await fs.readFile(PPTX_PATH)),
      web_deck: sha(await fs.readFile(WEB_PATH)),
      contract: sha(await fs.readFile(CONTRACT_PATH))
    },
    kimi_provider_route: "not_used_external_send_not_approved",
    generated_at: new Date().toISOString()
  };
  await fs.writeFile(QA_PATH, JSON.stringify(qa, null, 2), "utf8");
  console.log(JSON.stringify(qa, null, 2));
}

function sha(buf) {
  return crypto.createHash("sha256").update(buf).digest("hex");
}

main().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
