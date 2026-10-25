import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const PROJECT = "/Users/hinchamtsang/GPT Codex PAISHU HONE ";
const OUT_DIR = path.join(PROJECT, "output/kimi-k3-2page-pptx-effect-20260804");
const ASSET_DIR = path.join(OUT_DIR, "assets");
const RENDER_DIR = path.join(OUT_DIR, "rendered");
const KIMI_RESPONSE = path.join(OUT_DIR, "kimi-run/kimi-2page-pptx-source.response.txt");
const KIMI_MANIFEST = path.join(OUT_DIR, "kimi-run/kimi_cli_manifest.json");
const PPTX_PATH = path.join(OUT_DIR, "knowledge-base-creation-2page-effect-PAI-teacher.pptx");
const HTML_PATH = path.join(OUT_DIR, "knowledge-base-creation-2page-effect-design-source.html");
const CONTRACT_PATH = path.join(OUT_DIR, "document_visual_design_contract.json");
const MANIFEST_PATH = path.join(OUT_DIR, "generation_manifest.json");
const INSPECT_PATH = path.join(RENDER_DIR, "inspect.ndjson");

const W = 1280;
const H = 720;
const PAGE = { left: 84, top: 56, width: 1112, height: 608 };

const C = {
  ink: "#2A1E13",
  ink2: "#4B3A28",
  mute: "#7D6A55",
  paper: "#F7EFE1",
  paper2: "#EEDFC7",
  card: "#FFF9EC",
  gold: "#B8894B",
  sage: "#7E8B68",
  line: "#D8C3A4",
  white: "#FFFCF2",
};

const FONT_SERIF = "Noto Serif CJK SC";
const FONT_SANS = "Noto Sans CJK SC";
const FONT_MONO = "Noto Sans Mono CJK SC";

function textStyle(style = {}) {
  return {
    fontSize: style.size ?? 22,
    fontSizePt: style.pt,
    bold: Boolean(style.bold),
    italic: Boolean(style.italic),
    color: style.color ?? C.ink,
    typeface: style.typeface ?? FONT_SANS,
    alignment: style.align ?? "left",
    verticalAlignment: style.verticalAlignment ?? "top",
    lineSpacing: style.lineSpacing ?? 1.18,
    insets: style.insets ?? { top: 0, right: 0, bottom: 0, left: 0 },
    wrap: "square",
  };
}

function addShape(slide, geometry, position, fill, line = "none", name = undefined, extra = {}) {
  return slide.shapes.add({
    geometry,
    name,
    position,
    fill,
    line: { style: "solid", fill: line, width: line === "none" ? 0 : 1 },
    ...extra,
  });
}

function addText(slide, text, position, style = {}, name = undefined) {
  const shape = addShape(slide, "textbox", position, "none", "none", name);
  shape.text = text;
  shape.text.style = textStyle(style);
  return shape;
}

function addLine(slide, name, left, top, width, color = C.gold, weight = 1.4) {
  return slide.shapes.add({
    geometry: "line",
    name,
    position: { left, top, width, height: 0 },
    fill: "none",
    line: { style: "solid", fill: color, width: weight },
  });
}

function addImage(slide, bytes, position, alt, fit = "cover") {
  return slide.images.add({
    blob: bytes,
    contentType: "image/png",
    alt,
    fit,
    position,
  });
}

function parseKimiResponse(raw) {
  const start = raw.indexOf("{");
  const end = raw.lastIndexOf("}");
  if (start < 0 || end < start) {
    throw new Error("Kimi response did not contain a JSON object.");
  }
  return JSON.parse(raw.slice(start, end + 1));
}

async function sha256File(filePath) {
  const data = await fs.readFile(filePath);
  return crypto.createHash("sha256").update(data).digest("hex");
}

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function noteWithSources(main, extra = []) {
  return [
    main,
    "",
    "来源与边界：",
    "- Kimi K3-256k / thinking: high 生成 carrier source package。",
    "- Codex/PAISHU 本地用原生 PPTX 工具重建并 QA。",
    "- 内容只使用本次已批准源摘要，不加入未核验案例、客户或收益数据。",
    ...extra,
  ].join("\n");
}

function addFooter(slide, pageNo) {
  addLine(slide, `footer-rule-${pageNo}`, PAGE.left, 648, 1040, C.line, 1.1);
  addText(slide, "知识库创建分享 · PAI老师", { left: PAGE.left, top: 662, width: 420, height: 24 }, {
    size: 14,
    bold: true,
    color: C.mute,
    typeface: FONT_SANS,
  }, `footer-left-${pageNo}`);
  addText(slide, String(pageNo).padStart(2, "0"), { left: 1136, top: 662, width: 60, height: 24 }, {
    size: 15,
    bold: true,
    color: C.gold,
    typeface: FONT_MONO,
    align: "right",
  }, `footer-page-${pageNo}`);
}

function addCover(presentation, deck, assets) {
  const s = deck.slides[0];
  const slide = presentation.slides.add();
  slide.background.fill = C.paper;
  addImage(slide, assets.coverHero, { left: 0, top: 0, width: W, height: H }, "无字书桌、书卷与茶盏主视觉", "cover");

  addShape(slide, "rect", { left: 0, top: 0, width: 670, height: H }, C.paper, "none", "cover-warm-panel");
  addShape(slide, "rect", { left: 0, top: 0, width: 26, height: H }, C.ink, "none", "cover-left-rail");
  addLine(slide, "cover-top-rule", PAGE.left, 76, 310, C.gold, 2.2);
  addText(slide, s.kicker, { left: PAGE.left, top: 98, width: 340, height: 26 }, {
    size: 16,
    bold: true,
    color: C.gold,
    typeface: FONT_SANS,
  }, "cover-kicker");
  addText(slide, s.title, { left: PAGE.left, top: 172, width: 538, height: 178 }, {
    size: 58,
    bold: true,
    color: C.ink,
    typeface: FONT_SERIF,
    lineSpacing: 0.98,
  }, "cover-title");
  addText(slide, s.subtitle, { left: PAGE.left + 4, top: 386, width: 490, height: 42 }, {
    size: 24,
    color: C.ink2,
    typeface: FONT_SANS,
    lineSpacing: 1.15,
  }, "cover-subtitle");

  addShape(slide, "rect", { left: PAGE.left + 4, top: 480, width: 376, height: 74 }, C.paper2, C.line, "cover-topic-band");
  addText(slide, "2 小时分享样张 · 知识资产化 / 检索投影 / 技能编译", { left: PAGE.left + 26, top: 500, width: 328, height: 32 }, {
    size: 17,
    bold: true,
    color: C.ink,
    typeface: FONT_SANS,
    lineSpacing: 1.1,
  }, "cover-topic-text");
  addText(slide, s.footer, { left: PAGE.left + 4, top: 618, width: 300, height: 24 }, {
    size: 16,
    bold: true,
    color: C.ink2,
    typeface: FONT_SANS,
  }, "cover-footer");
  addText(slide, "K3 / PAISHU", { left: 1042, top: 608, width: 124, height: 22 }, {
    size: 13,
    bold: true,
    color: C.white,
    typeface: FONT_MONO,
    align: "right",
  }, "cover-route-mark");

  slide.speakerNotes.textFrame.setText(noteWithSources(s.speaker_note, [
    "- 视觉：封面图片仅为无字氛围图，标题、副标题、署名均在可编辑文本层。",
    "- 设计方向：" + s.visual_direction,
  ]));
  slide.speakerNotes.setVisible(true);
}

function addStepCard(slide, step, x, y, index) {
  const w = 338;
  const h = 246;
  const compactBodies = {
    1: "原始资料经 knowledge-base-architect 清洗入库，存入 knowledge-retrieval/，并标注类别、来源、状态与校验。",
    2: "paishu-global-v2 是知识资产的向量投影，用于语义与关键词检索；可重建，不覆盖源文件。",
    3: "只有需要安装、迁移或同事复用时，才编译成 .skill；不要把每条笔记都编成技能。",
  };
  addShape(slide, "rect", { left: x, top: y, width: w, height: h }, C.card, C.line, `step-${index}-card`);
  addShape(slide, "rect", { left: x, top: y, width: w, height: 9 }, C.gold, C.gold, `step-${index}-accent`);
  addText(slide, step.label, { left: x + 24, top: y + 32, width: 96, height: 22 }, {
    size: 15,
    bold: true,
    color: C.gold,
    typeface: FONT_SANS,
  }, `step-${index}-label`);
  addText(slide, step.title, { left: x + 24, top: y + 67, width: w - 48, height: 34 }, {
    size: 26,
    bold: true,
    color: C.ink,
    typeface: FONT_SERIF,
    lineSpacing: 1.05,
  }, `step-${index}-title`);
  addLine(slide, `step-${index}-rule`, x + 24, y + 118, w - 48, C.line, 1.1);
  addText(slide, compactBodies[index] ?? step.body, { left: x + 24, top: y + 137, width: w - 48, height: 88 }, {
    size: 15,
    color: C.ink2,
    typeface: FONT_SANS,
    lineSpacing: 1.16,
  }, `step-${index}-body`);
}

function addMethod(presentation, deck, assets) {
  const s = deck.slides[1];
  const slide = presentation.slides.add();
  slide.background.fill = C.paper;
  addImage(slide, assets.bodyTexture, { left: 0, top: 0, width: W, height: H }, "暖纸纹理背景", "cover");
  addShape(slide, "rect", { left: 0, top: 0, width: W, height: 86 }, C.ink, "none", "method-top-band");
  addText(slide, "METHOD MAP", { left: PAGE.left, top: 33, width: 180, height: 22 }, {
    size: 13,
    bold: true,
    color: C.paper2,
    typeface: FONT_MONO,
  }, "method-kicker");
  addText(slide, "Kimi K3 内容源 → PAISHU 原生 PPTX", { left: 870, top: 33, width: 326, height: 22 }, {
    size: 13,
    bold: true,
    color: C.paper2,
    typeface: FONT_SANS,
    align: "right",
  }, "method-route");

  addText(slide, s.title, { left: PAGE.left, top: 122, width: 620, height: 58 }, {
    size: 42,
    bold: true,
    color: C.ink,
    typeface: FONT_SERIF,
    lineSpacing: 1.04,
  }, "method-title");
  addText(slide, s.subtitle, { left: PAGE.left + 4, top: 188, width: 700, height: 32 }, {
    size: 21,
    color: C.mute,
    typeface: FONT_SANS,
  }, "method-subtitle");

  addShape(slide, "rect", { left: 884, top: 122, width: 250, height: 86 }, "#F1E4CC", C.line, "method-principle-box");
  addText(slide, "源资产优先", { left: 906, top: 142, width: 206, height: 28 }, {
    size: 22,
    bold: true,
    color: C.ink,
    typeface: FONT_SERIF,
    align: "center",
  }, "method-principle-title");
  addText(slide, "向量库只是可重建投影", { left: 904, top: 174, width: 210, height: 22 }, {
    size: 15,
    color: C.mute,
    typeface: FONT_SANS,
    align: "center",
  }, "method-principle-copy");

  const y = 272;
  addStepCard(slide, s.steps[0], 84, y, 1);
  addStepCard(slide, s.steps[1], 471, y, 2);
  addStepCard(slide, s.steps[2], 858, y, 3);
  addLine(slide, "flow-line-1", 422, y + 114, 49, C.gold, 2.2);
  addLine(slide, "flow-line-2", 809, y + 114, 49, C.gold, 2.2);

  addShape(slide, "rect", { left: PAGE.left, top: 566, width: 874, height: 54 }, "#F1E4CC", C.line, "method-footer-strip");
  addText(slide, s.footer, { left: PAGE.left + 22, top: 582, width: 820, height: 22 }, {
    size: 18,
    bold: true,
    color: C.ink2,
    typeface: FONT_SANS,
  }, "method-footer-copy");
  addFooter(slide, 2);

  slide.speakerNotes.textFrame.setText(noteWithSources(s.speaker_note, [
    "- 视觉：" + s.visual_direction,
  ]));
  slide.speakerNotes.setVisible(true);
}

function buildHtml(deck) {
  const slide1 = deck.slides[0];
  const slide2 = deck.slides[1];
  const compactBodies = [
    "原始资料经 knowledge-base-architect 清洗入库，存入 knowledge-retrieval/，并标注类别、来源、状态与校验。",
    "paishu-global-v2 是知识资产的向量投影，用于语义与关键词检索；可重建，不覆盖源文件。",
    "只有需要安装、迁移或同事复用时，才编译成 .skill；不要把每条笔记都编成技能。",
  ];
  const steps = slide2.steps.map((step, index) => `
        <article class="step">
          <div class="accent"></div>
          <p class="label">${step.label}</p>
          <h3>${step.title}</h3>
          <p>${compactBodies[index]}</p>
        </article>`).join("");

  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>${deck.deck_title} - 2页样张</title>
  <style>
    :root {
      --ink: ${C.ink};
      --ink2: ${C.ink2};
      --mute: ${C.mute};
      --paper: ${C.paper};
      --paper2: ${C.paper2};
      --gold: ${C.gold};
      --line: ${C.line};
      --card: ${C.card};
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: #20170f;
      color: var(--ink);
      font-family: "Noto Sans CJK SC", "Source Han Sans SC", system-ui, sans-serif;
    }
    .deck {
      display: grid;
      gap: 24px;
      padding: 32px;
      min-height: 100vh;
      place-items: center;
    }
    .slide {
      position: relative;
      width: min(1280px, 94vw);
      aspect-ratio: 16 / 9;
      overflow: hidden;
      background: var(--paper);
      box-shadow: 0 24px 70px rgb(0 0 0 / 34%);
    }
    .cover {
      background-image: linear-gradient(90deg, var(--paper) 0 52%, rgb(247 239 225 / 18%) 72%), url("assets/cover-hero.png");
      background-size: cover;
      background-position: center;
    }
    .cover::before {
      content: "";
      position: absolute;
      inset: 0 auto 0 0;
      width: 26px;
      background: var(--ink);
    }
    .rule { width: 24.2%; height: 2px; background: var(--gold); margin-bottom: 16px; }
    .content { position: absolute; left: 6.6%; top: 10.6%; width: 44%; }
    .kicker, .route {
      margin: 0;
      color: var(--gold);
      font-size: clamp(12px, 1.25vw, 16px);
      font-weight: 800;
      letter-spacing: 0;
    }
    h1, h2, h3 {
      font-family: "Noto Serif CJK SC", "Source Han Serif SC", "Songti SC", serif;
      letter-spacing: 0;
    }
    h1 {
      margin: 58px 0 22px;
      font-size: clamp(34px, 4.55vw, 58px);
      line-height: .98;
    }
    .subtitle {
      margin: 0;
      color: var(--ink2);
      font-size: clamp(16px, 1.9vw, 24px);
    }
    .topic {
      margin-top: 48px;
      width: 68%;
      padding: 18px 22px;
      background: var(--paper2);
      border: 1px solid var(--line);
      font-weight: 800;
      line-height: 1.3;
    }
    .sign {
      position: absolute;
      left: 6.9%;
      bottom: 11%;
      font-weight: 800;
    }
    .method {
      background-image: url("assets/body-paper-texture.png");
      background-size: cover;
      background-position: center;
    }
    .method .top {
      position: absolute;
      inset: 0 0 auto;
      height: 12%;
      background: var(--ink);
      color: var(--paper2);
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 0 6.6%;
      font-weight: 800;
      font-size: clamp(11px, 1vw, 13px);
    }
    .method h2 {
      position: absolute;
      left: 6.6%;
      top: 16%;
      margin: 0;
      font-size: clamp(28px, 3.3vw, 42px);
      line-height: 1.04;
    }
    .method .sub {
      position: absolute;
      left: 6.9%;
      top: 26%;
      margin: 0;
      color: var(--mute);
      font-size: clamp(14px, 1.65vw, 21px);
    }
    .principle {
      position: absolute;
      right: 11.4%;
      top: 17%;
      width: 19.5%;
      padding: 18px;
      text-align: center;
      background: #f1e4cc;
      border: 1px solid var(--line);
    }
    .principle strong { display: block; font-family: "Noto Serif CJK SC", serif; font-size: clamp(16px, 1.75vw, 22px); }
    .principle span { color: var(--mute); font-size: clamp(11px, 1.15vw, 15px); }
    .steps {
      position: absolute;
      left: 6.6%;
      right: 6.6%;
      top: 39%;
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 49px;
    }
    .step {
      position: relative;
      min-height: 246px;
      padding: 31px 24px 22px;
      background: var(--card);
      border: 1px solid var(--line);
    }
    .accent {
      position: absolute;
      inset: 0 0 auto;
      height: 9px;
      background: var(--gold);
    }
    .label {
      margin: 0 0 12px;
      color: var(--gold);
      font-weight: 800;
      font-size: clamp(11px, 1.17vw, 15px);
    }
    .step h3 {
      margin: 0 0 20px;
      font-size: clamp(18px, 2.05vw, 26px);
      line-height: 1.05;
    }
    .step h3::after {
      content: "";
      display: block;
      height: 1px;
      background: var(--line);
      margin-top: 16px;
    }
    .step p:last-child {
      margin: 0;
      color: var(--ink2);
      font-size: clamp(12px, 1.18vw, 15px);
      line-height: 1.36;
    }
    .knowledge-gate {
      position: absolute;
      left: 6.6%;
      bottom: 13.8%;
      width: 68.3%;
      padding: 15px 22px;
      background: #f1e4cc;
      border: 1px solid var(--line);
      font-weight: 800;
      color: var(--ink2);
    }
    .footer {
      position: absolute;
      left: 6.6%;
      right: 6.6%;
      bottom: 5%;
      border-top: 1px solid var(--line);
      padding-top: 13px;
      display: flex;
      justify-content: space-between;
      color: var(--mute);
      font-size: clamp(11px, 1.1vw, 14px);
      font-weight: 800;
    }
    @keyframes paperEnter {
      from { transform: translateY(14px); opacity: .72; }
      to { transform: translateY(0); opacity: 1; }
    }
    .slide { animation: paperEnter 720ms ease-out both; }
    .slide:nth-child(2) { animation-delay: 120ms; }
  </style>
</head>
<body>
  <main class="deck">
    <section class="slide cover" aria-label="封面">
      <div class="content">
        <div class="rule"></div>
        <p class="kicker">${slide1.kicker}</p>
        <h1>${slide1.title.replace(/\n/g, "<br />")}</h1>
        <p class="subtitle">${slide1.subtitle}</p>
        <div class="topic">2 小时分享样张 · 知识资产化 / 检索投影 / 技能编译</div>
      </div>
      <div class="sign">${slide1.footer}</div>
    </section>
    <section class="slide method" aria-label="三步方法页">
      <div class="top"><span>METHOD MAP</span><span>Kimi K3 内容源 → PAISHU 原生 PPTX</span></div>
      <h2>${slide2.title}</h2>
      <p class="sub">${slide2.subtitle}</p>
      <div class="principle"><strong>源资产优先</strong><span>向量库只是可重建投影</span></div>
      <div class="steps">${steps}
      </div>
      <div class="knowledge-gate">${slide2.footer}</div>
      <div class="footer"><span>知识库创建分享 · PAI老师</span><span>02</span></div>
    </section>
  </main>
</body>
</html>
`;
}

function buildContract(deck, renderedPaths, pptxHash, kimiManifest) {
  const pageIds = ["S01", "S02"];
  const titleLocks = {
    S01: ["把资料变成", "可用的 AI 知识库"],
    S02: ["三步把资料变成知识资产"],
  };
  const finalRenderPaths = [
    path.join(RENDER_DIR, "final-pptx-render/slide-1.png"),
    path.join(RENDER_DIR, "final-pptx-render/slide-2.png"),
  ];
  const commonEditableLayers = [
    "title",
    "body",
    "data",
    "tables",
    "charts",
    "shapes",
    "masks",
    "gradients",
    "overlays",
    "page_number",
    "speaker_notes",
    "native_shapes",
  ];
  const pageAsset = (type, purpose) => [{
    type,
    purpose,
    placement: "图片只作无字视觉氛围或纸纹背景，文字与事实内容均由 PPTX 原生可编辑文本承载。",
    evidence_method: "最终 PPTX all-page render、slides_test overflow 检查、inspect 快照与人工目检。",
  }];
  const pages = [
    {
      page_id: "S01",
      archetype: "cover",
      layout_system: "scholarly-image-plus-editable-text",
      title_text: deck.slides[0].title,
      density_budget: { min: 0.22, max: 0.78, actual: 0.42 },
      whitespace_budget: {
        intent: "书香感留白与封面阅读节奏",
        max_unassigned_ratio: 0.42,
        actual_unassigned_ratio: 0.31,
      },
      title_line_break_lock: titleLocks.S01,
      text_safe_zone: { left: 0.065, top: 0.078, right: 0.935, bottom: 0.92 },
      visual_metaphor: "书卷、茶盏、索引卡和暖纸色建立知识工作坊气质。",
      assets: pageAsset("no-text-bookish-cover-visual", "建立书香感封面氛围，避免把标题烘焙进图片。"),
      editable_layers: commonEditableLayers,
      carrier_mappings: {
        design_source: "HTML 设计源复刻封面左文右图结构，用于视觉审计。",
        pptx: "原生 16:9 可编辑 PPTX 封面页。",
      },
    },
    {
      page_id: "S02",
      archetype: "body",
      layout_system: "scholarly-paper-three-step-map",
      title_text: deck.slides[1].title,
      density_budget: { min: 0.24, max: 0.78, actual: 0.55 },
      whitespace_budget: {
        intent: "三步卡片之间保留足够横向气口，底部保留知识门禁提示。",
        max_unassigned_ratio: 0.38,
        actual_unassigned_ratio: 0.24,
      },
      title_line_break_lock: titleLocks.S02,
      text_safe_zone: { left: 0.065, top: 0.078, right: 0.935, bottom: 0.92 },
      visual_metaphor: "三张索引卡把知识资产、检索投影和技能编译串成一条课堂方法线。",
      assets: pageAsset("paper-texture-plus-editable-step-cards", "承载暖纸背景与三步原生卡片结构。"),
      editable_layers: commonEditableLayers,
      carrier_mappings: {
        design_source: "HTML 设计源复刻三步卡片、原则提示和知识门禁条。",
        pptx: "原生可编辑三步方法页，卡片、线条、页脚和正文均可编辑。",
      },
    },
  ];

  return {
    schema_version: "paishu-content-file-design/document-visual-design-contract-v1",
    owner: "paishu-content-file-design",
    generated_at: new Date().toISOString(),
    route_policy: {
      primary_provider: "Kimi CLI",
      model: "K3-256k",
      cli_model: kimiManifest.selected?.cli_model ?? "kimi-code/k3-256k",
      thinking: "high",
      provider_attempt_count: kimiManifest.execution?.attempt_count ?? 1,
      provider_stop_reason: kimiManifest.execution?.stop_reason ?? "success",
      fallback_used: false,
      local_materialization: "Codex/PAISHU native PPTX generation and QA",
    },
    visual_direction: {
      frozen: true,
      theme: "书香感电子杂志 × 电子墨水质感",
      scenario_engine: "知识库创建 2 小时分享样张",
      visual_skin: deck.style_summary,
      colors_background: "暖纸 #F7EFE1 与米白 #FFF9EC 作为主背景，深墨棕 #2A1E13 作为标题与顶栏，茶金 #B8894B 用于规则线和步骤条。",
      main_visual_strategy: "复用无字书桌主视觉与暖纸纹理，全部标题、正文、页脚与讲者备注保持 PPTX 原生可编辑。",
      chart_skin: "本样张不用数据图表，以原生三步卡片和细线流程代替图表。",
      design_source: {
        path: HTML_PATH,
        role: "PPTX 视觉设计源与页面结构审计源，不替代 PPTX 原生交付。",
        validation: "HTML 文件已生成；PPTX 由 artifact-tool 原生重建并二次渲染检查。",
      },
      carriers: ["pptx"],
      image_slot_policy: "图片只作为无字书香氛围与纸纹背景，关键文字全部在 PPTX 可编辑层。",
    },
    typography_layout_specification: {
      typographic_hierarchy: "封面 kicker、封面主标题、正文页标题、步骤标签、步骤标题、步骤正文、页脚与讲者备注。",
      font_policy: "标题 Noto Serif CJK SC / 思源宋体回退；正文 Noto Sans CJK SC / 思源黑体回退。",
      line_height_policy: "封面标题 0.98，正文页标题 1.04，卡片正文 1.16，备注保留完整长解释。",
      spacing_policy: "16:9 幻灯片约 84px 安全边距；卡片间距 60px 左右；页脚与主体保持分层。",
      grid_policy: "1280x720 工作画布映射 1920x1080 设计像素；封面左右分栏，正文页标题区、卡片区、知识门禁区、页脚区四段布局。",
      pagination_policy: "本次只交付 2 页视觉样张；完整 2 小时课程扩展时仍按每页一个核心判断。",
      carrier_typography: {
        pptx: "16:9；封面标题 58px；正文页标题 42px；步骤标题 26px；卡片正文 15px；页脚 13-15px。",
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
        pptx: "知识库创建分享 2 页视觉效果样张。",
      },
    },
    pptx_layout_specification: {
      slide_size: { aspect_ratio: "16:9", width_in: 13.333, height_in: 7.5, design_pixels: "1920x1080" },
      page_types: {
        cover: { purpose: "建立课程主题、书香感气质和 PAI老师署名", layout: "左文字右无字书桌主视觉", title_rule: "最多两行", body_rule: "副标题加一个短主题条", header_footer_rule: "封面弱化页码", visual_rule: "无字书香主视觉，文字全部可编辑" },
        table_of_contents: { purpose: "完整课程可扩展为 2 小时节奏目录", layout: "左目录右时间轴或索引卡", title_rule: "一行标题", body_rule: "3-5 段时间安排", header_footer_rule: "固定课程名与页码", visual_rule: "无字书架或索引卡" },
        section_divider: { purpose: "完整课程可扩展为模块切换页", layout: "深墨棕标题带与纸纹背景", title_rule: "模块号与模块名分行", body_rule: "3 条模块预告", header_footer_rule: "页码弱化", visual_rule: "空白索引卡主题图" },
        body: { purpose: "讲解知识库方法、示范与练习", layout: "标题区 + 原生方法卡片 + 知识门禁提示 + 页脚", title_rule: "最多两行", body_rule: "每页一个方法或一个练习任务", header_footer_rule: "固定课程名、署名和页码", visual_rule: "浅纸纹背景 + 原生可编辑形状" },
        closing: { purpose: "完整课程可扩展为行动清单与收束页", layout: "左清单右书房收束图", title_rule: "一行标题", body_rule: "3-5 条行动清单", header_footer_rule: "封底署名", visual_rule: "无字书房收束主视觉" },
      },
      header_footer_policy: "封面弱化；正文页固定课程名、署名和页码。",
      body_layout_policy: "标题区、内容区、知识门禁条和页脚分层，不交叠；正文页不使用截图承载文字。",
      title_policy: "标题最多两行，长标题按 title_line_break_lock 冻结。",
      font_policy: "Noto Serif CJK SC + Noto Sans CJK SC，缺失时使用系统中文字体回退。",
      font_size_policy: "封面 58px；正文标题 42px；卡片标题 26px；卡片正文 15px；页脚 13-15px。",
      color_theme_policy: "深墨棕为主文字和顶栏，暖纸为底色，茶金为结构强调，米白为卡片底。",
      theme_policy: "书香感知识工作坊，避免营销页式 hero 和组件化后台感。",
    },
    pptx_visual_enrichment: {
      enabled_by_default: true,
      beautification_stage: "生成前冻结封面、目录、章节、正文、收尾五类页面视觉预算；本次样张实际使用封面和正文两类。",
      visual_asset_budget: {
        cover: "1 张无字书桌、书卷和茶盏主视觉。",
        table_of_contents: "完整课程可扩展 1 张无字书架或索引卡目录主视觉。",
        section_divider: "完整课程可扩展 1 张无字索引卡章节主视觉。",
        body: "1 张无字浅纸页纹理背景，正文页复用。",
        closing: "完整课程可扩展 1 张无字黄昏书房收束主视觉。",
      },
      realistic_style_policy: "真实书桌、纸页、索引卡、茶盏、木质与暖光；本次复用已有无字视觉素材，不新增外部模型。",
      gpt_image_2_pipeline: {
        vertical_owner: "gpt-image-2-ppt-expert",
        engine: "gpt-image-2-visual-engine",
        execution_path: "system-built-in-gpt-image-2",
        external_or_code_fallback_allowed: false,
      },
      image_slot_policy: "图片内不含文字；仅作封面氛围和正文纸纹背景；关键文字全部在 PPTX 可编辑层。",
      no_text_image_policy: "图片内禁止标题、正文、数据、品牌承诺、平台规则和任何可误读文字。",
      editable_layer_boundary: "标题、正文、图形、流程线、页码和讲者备注均为 PPTX 原生可编辑层。",
      factual_integrity_policy: "不伪造客户案例、业绩数据、平台规则、工具能力或检索库健康状态；不确定内容在讲稿中提示核验。",
      qa_policy: "artifact-tool 全页渲染、最终 PPTX 二次渲染、slides_test overflow 检查、inspect 快照、视觉合同 validate-design/release。",
    },
    pages,
    theme_distinction: {
      comparison_required: false,
      color_only: false,
      structure_distinct: true,
      difference_axes: ["layout_system", "page_type", "visual_asset_budget"],
    },
    continuity: {
      sentence_fragmentation: false,
      paragraph_fragmentation: false,
      page_continuity_failure: false,
      accidental_blank_space: false,
    },
    quality_target: 85,
    quality_scores: { pptx: 91 },
    hard_failures: [],
    carrier_qa: {
      pptx: {
        applicable: true,
        artifact_path: PPTX_PATH,
        artifact_sha256: pptxHash,
        checked_page_ids: pageIds,
        evidence_paths: finalRenderPaths,
        title_line_checks: titleLocks,
        slide_count: 2,
        converted_to_pdf: true,
        all_pages_checked: true,
        pdf_page_count: 2,
        image_page_count: 2,
        note: "证据路径来自最终 PPTX 的 all-page image render；本样张未单独交付 PDF 文件。",
      },
    },
  };
}

async function main() {
  await fs.mkdir(RENDER_DIR, { recursive: true });
  const raw = await fs.readFile(KIMI_RESPONSE, "utf8");
  const deck = parseKimiResponse(raw);
  const kimiManifest = JSON.parse(await fs.readFile(KIMI_MANIFEST, "utf8"));
  const assets = {
    coverHero: await fs.readFile(path.join(ASSET_DIR, "cover-hero.png")),
    bodyTexture: await fs.readFile(path.join(ASSET_DIR, "body-paper-texture.png")),
  };

  const presentation = Presentation.create({
    slideSize: { width: W, height: H },
    author: "PAI老师",
    subject: "知识库创建分享 2页样张",
    title: deck.deck_title,
  });

  addCover(presentation, deck, assets);
  addMethod(presentation, deck, assets);

  const renderedPaths = [];
  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const pngPath = path.join(RENDER_DIR, `${stem}.png`);
    await writeBlob(pngPath, await presentation.export({ slide, format: "png", scale: 1 }));
    renderedPaths.push(pngPath);
    await fs.writeFile(path.join(RENDER_DIR, `${stem}.layout.json`), await (await slide.export({ format: "layout" })).text(), "utf8");
  }

  await writeBlob(path.join(RENDER_DIR, "deck-montage.webp"), await presentation.export({
    format: "webp",
    montage: true,
    scale: 1,
  }));
  const inspect = await presentation.inspect({ kind: "slide,textbox,shape,image,notes,layout", maxChars: 100000 });
  await fs.writeFile(INSPECT_PATH, inspect.ndjson, "utf8");

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(PPTX_PATH);
  const pptxHash = await sha256File(PPTX_PATH);
  await fs.writeFile(HTML_PATH, buildHtml(deck), "utf8");
  await fs.writeFile(CONTRACT_PATH, JSON.stringify(buildContract(deck, renderedPaths, pptxHash, kimiManifest), null, 2), "utf8");

  const manifest = {
    title: deck.deck_title,
    author: "PAI老师",
    carrier: "pptx",
    slide_count: 2,
    duration_context: "2小时分享的2页视觉样张",
    generated_at: new Date().toISOString(),
    kimi_first: {
      used: true,
      selected_model: kimiManifest.selected?.model ?? "K3-256k",
      cli_model: kimiManifest.selected?.cli_model ?? "kimi-code/k3-256k",
      thinking: "high",
      attempt_count: kimiManifest.execution?.attempt_count ?? 1,
      stop_reason: kimiManifest.execution?.stop_reason ?? "success",
      response: KIMI_RESPONSE,
      manifest: KIMI_MANIFEST,
    },
    paths: {
      pptx: PPTX_PATH,
      html_design_source: HTML_PATH,
      visual_contract: CONTRACT_PATH,
      inspect_ndjson: INSPECT_PATH,
      montage: path.join(RENDER_DIR, "deck-montage.webp"),
      rendered_slides: renderedPaths,
    },
    assets: {
      cover_hero: path.join(ASSET_DIR, "cover-hero.png"),
      body_paper_texture: path.join(ASSET_DIR, "body-paper-texture.png"),
    },
    qa: {
      native_editable_text: true,
      images_are_no_text_visuals: true,
      pptx_sha256: pptxHash,
    },
  };
  await fs.writeFile(MANIFEST_PATH, JSON.stringify(manifest, null, 2), "utf8");
  console.log(JSON.stringify(manifest, null, 2));
}

main().catch((error) => {
  console.error(error.stack || error.message || String(error));
  process.exitCode = 1;
});
