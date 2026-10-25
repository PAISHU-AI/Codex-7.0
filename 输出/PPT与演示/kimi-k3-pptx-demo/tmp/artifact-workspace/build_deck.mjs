import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const PROJECT = "/Users/hinchamtsang/GPT Codex PAISHU HONE ";
const OUT_DIR = path.join(PROJECT, "output/kimi-k3-pptx-demo");
const RENDER_DIR = path.join(OUT_DIR, "rendered");
const FINAL_PPTX = path.join(OUT_DIR, "kimi-k3-first-call-demo.pptx");
const MANIFEST = path.join(OUT_DIR, "kimi-run/kimi_cli_manifest.json");

const C = {
  paper: "#F4EEDF",
  paper2: "#EFE4CF",
  ink: "#1F2620",
  ink2: "#465044",
  brass: "#B08D57",
  sage: "#8C987D",
  line: "#D8CDB7",
  pale: "#FAF6EA",
  red: "#8D4F43",
};

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function addText(slide, name, text, position, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    name,
    position,
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = {
    typeface: style.typeface ?? "Noto Sans CJK SC",
    fontSize: style.fontSize ?? 24,
    bold: style.bold ?? false,
    color: style.color ?? C.ink,
    lineSpacing: style.lineSpacing ?? 1.08,
    alignment: style.alignment ?? "left",
    verticalAlignment: style.verticalAlignment ?? "top",
    insets: style.insets ?? { top: 0, right: 0, bottom: 0, left: 0 },
    wrap: style.wrap ?? "square",
  };
  return shape;
}

function addRect(slide, name, position, fill, line = C.line) {
  return slide.shapes.add({
    geometry: "rect",
    name,
    position,
    fill,
    line: { style: "solid", fill: line, width: 1 },
  });
}

function addLine(slide, name, left, top, width, height, fill = C.brass, lineWidth = 1.4) {
  return slide.shapes.add({
    geometry: "line",
    name,
    position: { left, top, width, height },
    fill: "none",
    line: { style: "solid", fill, width: lineWidth },
  });
}

function addFooter(slide, pageNo) {
  addLine(slide, `footer-rule-${pageNo}`, 72, 646, 1136, 0, C.line, 1);
  addText(slide, `footer-paishu-${pageNo}`, "PAISHU", { left: 72, top: 660, width: 180, height: 18 }, {
    fontSize: 12,
    bold: true,
    color: C.ink2,
    typeface: "Noto Sans Mono CJK SC",
  });
  addText(slide, `footer-page-${pageNo}`, String(pageNo).padStart(2, "0"), { left: 1152, top: 660, width: 56, height: 18 }, {
    fontSize: 12,
    bold: true,
    color: C.ink2,
    typeface: "Noto Sans Mono CJK SC",
    alignment: "right",
  });
}

function addBookMotif(slide) {
  addRect(slide, "book-shadow", { left: 738, top: 112, width: 376, height: 440 }, "#E7D9BE", "#E7D9BE");
  addRect(slide, "book-left-page", { left: 704, top: 88, width: 196, height: 440 }, C.pale, C.line);
  addRect(slide, "book-right-page", { left: 900, top: 88, width: 234, height: 440 }, "#F8F1E2", C.line);
  addRect(slide, "book-spine", { left: 888, top: 88, width: 24, height: 440 }, "#6F5A3D", "#6F5A3D");
  addRect(slide, "bookmark", { left: 1026, top: 88, width: 28, height: 166 }, C.brass, C.brass);
  addLine(slide, "page-line-1", 742, 166, 118, 0, C.line, 1);
  addLine(slide, "page-line-2", 742, 208, 102, 0, C.line, 1);
  addLine(slide, "page-line-3", 742, 250, 124, 0, C.line, 1);
  addLine(slide, "page-line-4", 940, 166, 146, 0, C.line, 1);
  addLine(slide, "page-line-5", 940, 208, 126, 0, C.line, 1);
  addLine(slide, "page-line-6", 940, 250, 160, 0, C.line, 1);
  addText(slide, "right-visual-label", "K3 -> local QA", { left: 936, top: 454, width: 160, height: 24 }, {
    fontSize: 15,
    color: C.sage,
    bold: true,
    typeface: "Noto Sans Mono CJK SC",
  });
}

function createCover(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = C.paper;
  addRect(slide, "left-rail", { left: 0, top: 0, width: 22, height: 720 }, C.ink, C.ink);
  addLine(slide, "top-rule", 72, 62, 368, 0, C.brass, 2);
  addText(slide, "eyebrow", "KIMI-FIRST PPTX ROUTE", { left: 72, top: 86, width: 360, height: 24 }, {
    fontSize: 13,
    bold: true,
    color: C.brass,
    typeface: "Noto Sans Mono CJK SC",
  });
  addText(slide, "title", "Kimi K3\n首级调用", { left: 72, top: 140, width: 560, height: 188 }, {
    fontSize: 64,
    bold: true,
    color: C.ink,
    typeface: "Noto Serif CJK SC",
    lineSpacing: 0.92,
  });
  addText(slide, "subtitle", "Codex/PAISHU 本地重建与 QA", { left: 76, top: 356, width: 500, height: 44 }, {
    fontSize: 28,
    color: C.ink2,
    typeface: "Noto Sans CJK SC",
  });
  addRect(slide, "status-chip", { left: 76, top: 434, width: 424, height: 64 }, "#EDE2CC", C.line);
  addText(slide, "status-chip-text", "本次实测：Kimi 返回 provider-command-error 后立即 fallback", { left: 96, top: 452, width: 382, height: 34 }, {
    fontSize: 18,
    color: C.ink,
    typeface: "Noto Sans CJK SC",
  });
  addBookMotif(slide);
  addFooter(slide, 1);
  slide.speakerNotes.textFrame.setText([
    "Open by stating that this is a two-slide route proof, not a full courseware deck.",
    "[Sources] User instruction in current Codex task; Kimi manifest: " + MANIFEST,
    "Kimi was called first with K3-256k and thinking high in the prompt envelope. It returned provider-command-error, so Codex/PAISHU materialized the PPTX locally."
  ]);
  slide.speakerNotes.setVisible(true);
}

function flowStation(slide, name, label, body, x, fill, accent = C.brass) {
  addRect(slide, `${name}-box`, { left: x, top: 304, width: 224, height: 138 }, fill, C.line);
  addRect(slide, `${name}-accent`, { left: x, top: 304, width: 224, height: 10 }, accent, accent);
  addText(slide, `${name}-label`, label, { left: x + 18, top: 330, width: 188, height: 32 }, {
    fontSize: 23,
    bold: true,
    color: C.ink,
    typeface: "Noto Sans CJK SC",
  });
  addText(slide, `${name}-body`, body, { left: x + 18, top: 372, width: 188, height: 48 }, {
    fontSize: 16,
    color: C.ink2,
    typeface: "Noto Sans CJK SC",
    lineSpacing: 1.18,
  });
}

function addArrow(slide, name, x) {
  slide.shapes.add({
    geometry: "rightArrow",
    name,
    position: { left: x, top: 348, width: 54, height: 36 },
    fill: C.sage,
    line: { style: "solid", fill: C.sage, width: 0 },
  });
}

function createFlow(presentation) {
  const slide = presentation.slides.add();
  slide.background.fill = "#F8F1E2";
  addRect(slide, "top-band", { left: 0, top: 0, width: 1280, height: 96 }, C.ink, C.ink);
  addText(slide, "eyebrow", "FALLBACK PROOF", { left: 72, top: 38, width: 260, height: 24 }, {
    fontSize: 13,
    bold: true,
    color: "#F4EEDF",
    typeface: "Noto Sans Mono CJK SC",
  });
  addText(slide, "title", "首级生成，\n次级落盘", { left: 72, top: 128, width: 520, height: 130 }, {
    fontSize: 50,
    bold: true,
    color: C.ink,
    typeface: "Noto Serif CJK SC",
    lineSpacing: 0.95,
  });
  addText(slide, "subtitle", "Kimi K3 先跑 carrier source；一旦 provider 明确失败，Codex/PAISHU 本地完成可编辑 PPTX。", { left: 632, top: 142, width: 510, height: 70 }, {
    fontSize: 22,
    color: C.ink2,
    typeface: "Noto Sans CJK SC",
    lineSpacing: 1.24,
  });

  flowStation(slide, "s1", "Kimi K3", "K3-256k\nthinking: high", 92, C.pale, C.brass);
  addArrow(slide, "arrow-1", 328);
  flowStation(slide, "s2", "Carrier", "结构 / 讲稿\n视觉映射", 394, "#F1E8D8", C.sage);
  addArrow(slide, "arrow-2", 630);
  flowStation(slide, "s3", "PAISHU", "本地重建\nPPTX 可编辑", 696, C.pale, C.brass);
  addArrow(slide, "arrow-3", 932);
  flowStation(slide, "s4", "QA", "渲染检查\n失败回转记录", 998, "#F1E8D8", C.sage);

  addRect(slide, "fallback-strip", { left: 92, top: 500, width: 1130, height: 70 }, "#E7D9BE", C.line);
  addText(slide, "fallback-label", "本次结果", { left: 118, top: 519, width: 110, height: 22 }, {
    fontSize: 17,
    bold: true,
    color: C.red,
    typeface: "Noto Sans CJK SC",
  });
  addText(slide, "fallback-copy", "Kimi provider-command-error / attempt_count=1 / fallback_recommended=true。已停止外发，转入本地生成。", { left: 252, top: 517, width: 868, height: 28 }, {
    fontSize: 19,
    color: C.ink,
    typeface: "Noto Sans CJK SC",
  });
  addFooter(slide, 2);
  slide.speakerNotes.textFrame.setText([
    "Explain the difference between call priority and final file authority: Kimi is first-level generation, PAISHU is local materialization and QA authority.",
    "[Sources] User instruction in current Codex task; Kimi manifest: " + MANIFEST,
    "The visible failure strip is included because this deck is a route demo and the user explicitly asked to check the Kimi/Codex fallback behavior."
  ]);
  slide.speakerNotes.setVisible(true);
}

async function main() {
  await fs.mkdir(RENDER_DIR, { recursive: true });
  const presentation = Presentation.create({
    slideSize: { width: 1280, height: 720 },
  });
  createCover(presentation);
  createFlow(presentation);

  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    await writeBlob(path.join(RENDER_DIR, `${stem}.png`), await presentation.export({ slide, format: "png", scale: 1 }));
    const layout = await slide.export({ format: "layout" });
    await fs.writeFile(path.join(RENDER_DIR, `${stem}.layout.json`), await layout.text(), "utf8");
  }
  await writeBlob(path.join(RENDER_DIR, "deck-montage.webp"), await presentation.export({ format: "webp", montage: true, scale: 1 }));
  await fs.writeFile(path.join(RENDER_DIR, "inspect.ndjson"), (await presentation.inspect({
    kind: "slide,textbox,shape,notes,layout",
    maxChars: 16000,
  })).ndjson, "utf8");

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(FINAL_PPTX);
  console.log(JSON.stringify({ ok: true, final_pptx: FINAL_PPTX, rendered: RENDER_DIR }, null, 2));
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
