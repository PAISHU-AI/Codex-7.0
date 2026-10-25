import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const content = JSON.parse(await fs.readFile(path.join(root, '内容源', 'master-content.json'), 'utf8'));
const W = 1280;
const H = 720;
const BODY_FONT = 'Alibaba PuHuiTi 3.0';

const configs = {
  A: {
    filename: 'A_内部股东长期化与资源协同决策方案_v7.0.pptx', html: 'A_内部股东长期化与资源协同决策方案_v7.0.html', label: 'A｜内部股东长期化与资源协同决策', descriptor: 'LONG-HORIZON DECISION COCKPIT',
    mode: 'dark', bg: '#031522', paper: '#09263A', ink: '#F4F8FB', muted: '#A8C0CE', accent: '#18D8FF', accent2: '#D8A84E', line: '#29495D', titleFont: BODY_FONT,
  },
  B: {
    filename: 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.pptx', html: 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.html', label: 'B｜文化中心联合共建与年度运营', descriptor: 'CIVIC LANDMARK CO-CREATION',
    mode: 'light', bg: '#EDF3F2', paper: '#FFFFFF', ink: '#092B42', muted: '#5F7683', accent: '#0A5AA8', accent2: '#B98A42', line: '#B6C8CD', titleFont: BODY_FONT,
  },
  C: {
    filename: 'C_战略出资与年度共建伙伴方案_v7.0.pptx', html: 'C_战略出资与年度共建伙伴方案_v7.0.html', label: 'C｜战略出资与年度共建伙伴方案', descriptor: 'CULTURE-TECH PARTNER PRODUCT',
    mode: 'dark', bg: '#090D12', paper: '#151B22', ink: '#F7F8F8', muted: '#B8C2C9', accent: '#FF6548', accent2: '#18D8FF', line: '#36434D', titleFont: BODY_FONT,
  },
};

const assetNames = {
  venue: '04-湛江文化中心-潮流光效.png',
  venueOriginal: '04-湛江文化中心-真实原图.png',
  master: '01-master-cover.png',
  section: '03-section.png',
  sponsor: '05-sponsor.png',
  closing: '06-closing.png',
};
const imageBytes = {};
for (const [key, name] of Object.entries(assetNames)) imageBytes[key] = new Uint8Array(await fs.readFile(path.join(root, '共享视觉资产', name)));

async function writeBlob(filePath, blob) {
  await fs.mkdir(path.dirname(filePath), { recursive: true });
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

function parseHtmlManifest(htmlText) {
  const match = htmlText.match(/<script id="paishu-visual-manifest" type="application\/json">([\s\S]*?)<\/script>/);
  if (!match) throw new Error('HTML visual manifest not found');
  return JSON.parse(match[1]);
}

function addShape(slide, geometry, position, fill = 'none', lineFill = 'none', lineWidth = 0, name) {
  return slide.shapes.add({ geometry, ...(name ? { name } : {}), position, fill, line: { style: 'solid', fill: lineFill, width: lineWidth } });
}

function addText(slide, text, position, style = {}, name) {
  const box = addShape(slide, 'textbox', position, 'none', 'none', 0, name);
  box.text = String(text ?? '');
  box.text.style = {
    typeface: BODY_FONT,
    fontSize: 18,
    color: '#FFFFFF',
    alignment: 'left',
    verticalAlignment: 'top',
    autoFit: 'shrinkText',
    wrap: 'square',
    insets: { top: 1, right: 2, bottom: 1, left: 2 },
    ...style,
  };
  return box;
}

function addLine(slide, left, top, width, height, color, weight = 1, name) {
  return slide.shapes.add({ geometry: 'line', ...(name ? { name } : {}), position: { left, top, width, height }, fill: 'none', line: { style: 'solid', fill: color, width: weight } });
}

function addImage(slide, key, position, alt, fit = 'cover', name) {
  return slide.images.add({ blob: imageBytes[key], contentType: 'image/png', alt, fit, position, geometry: 'rect', ...(name ? { name } : {}) });
}

function sourceNote(slideData) {
  if (!slideData.source_ids?.length) return '内部策划口径｜数据、价格、容量与执行边界以正式核验为准';
  return slideData.source_ids.map(id => `${id} ${content.sources[id]?.label || id}`).join('｜');
}

function mediaKey(slideData, edition) {
  if (slideData.type === 'cover') return edition === 'C' ? 'sponsor' : 'venue';
  if (slideData.type === 'closing') return 'closing';
  if (slideData.visual === 'venue') return edition === 'B' && slideData.id === 'B04' ? 'venueOriginal' : 'venue';
  if (slideData.visual === 'sponsor') return 'sponsor';
  if (slideData.visual === 'section') return 'section';
  if (slideData.visual === 'master-cover') return 'master';
  if (['statement','feature'].includes(slideData.type)) return 'section';
  return null;
}

function mediaNote(key) {
  if (key === 'venue') return '湛江文化中心｜真实照片的灯光视觉化处理';
  if (key === 'venueOriginal') return '湛江文化中心｜用户提供的真实照片';
  if (key === 'sponsor') return '活动氛围概念视觉｜不代表真实客流或已签约品牌';
  return '潮汐光轨概念视觉｜不代表真实场景或最终搭建';
}

function titleSize(title) {
  const n = [...title].length;
  return n > 28 ? 35 : n > 21 ? 39 : 44;
}

function addHeader(slide, cfg, slideData, layout) {
  addLine(slide, 72, 43, 1136, 0, cfg.accent, 2, `top-rule-${slideData.id}`);
  addText(slide, slideData.kicker || slideData.id, { left: 72, top: 52, width: 570, height: 24 }, { fontSize: 11, bold: true, color: cfg.accent, characterSpacing: 2 }, `kicker-${slideData.id}`);
  addText(slide, `${cfg.label}  ·  ${layout}`, { left: 758, top: 52, width: 450, height: 24 }, { fontSize: 9, bold: true, color: cfg.muted, alignment: 'right', characterSpacing: 1 }, `edition-${slideData.id}`);
  addText(slide, slideData.title, { left: 72, top: 94, width: 1128, height: 70 }, { typeface: cfg.titleFont, fontSize: titleSize(slideData.title), bold: true, color: cfg.ink, lineSpacing: .93 }, `title-${slideData.id}`);
  if (slideData.claim) addText(slide, slideData.claim, { left: 72, top: 168, width: 1090, height: 48 }, { fontSize: 17, color: cfg.muted, lineSpacing: 1.05 }, `claim-${slideData.id}`);
}

function addFooter(slide, cfg, slideData, index, total) {
  addLine(slide, 72, 674, 1136, 0, cfg.line, 1, `footer-rule-${slideData.id}`);
  addText(slide, sourceNote(slideData), { left: 72, top: 683, width: 940, height: 20 }, { fontSize: 9, color: cfg.muted }, `source-${slideData.id}`);
  addText(slide, `${String(index + 1).padStart(2,'0')} / ${String(total).padStart(2,'0')}`, { left: 1080, top: 680, width: 128, height: 22 }, { fontSize: 10, bold: true, color: cfg.ink, alignment: 'right', characterSpacing: 1 }, `page-${slideData.id}`);
}

function listRows(slide, cfg, items, frame, options = {}) {
  const cols = options.cols || (items.length <= 3 ? 1 : 2);
  const rows = Math.ceil(items.length / cols);
  const colGap = options.colGap ?? 48;
  const colW = (frame.width - colGap * (cols - 1)) / cols;
  const rowH = frame.height / rows;
  items.forEach((item, i) => {
    const col = i % cols;
    const row = Math.floor(i / cols);
    const x = frame.left + col * (colW + colGap);
    const y = frame.top + row * rowH;
    addLine(slide, x, y, colW, 0, cfg.line, 1);
    addText(slide, String(i + 1).padStart(2,'0'), { left: x, top: y + 12, width: 38, height: 18 }, { fontSize: 9, bold: true, color: cfg.accent, characterSpacing: 1 });
    addText(slide, item, { left: x + 48, top: y + 10, width: colW - 48, height: rowH - 15 }, { fontSize: options.fontSize || (items.length >= 7 ? 15 : 17), bold: true, color: cfg.ink, verticalAlignment: 'middle', lineSpacing: 1.02 });
  });
}

function renderList(slide, cfg, slideData) {
  listRows(slide, cfg, slideData.bullets || [], { left: 72, top: 248, width: 1136, height: 396 }, { cols: (slideData.bullets || []).length <= 3 ? 1 : 2 });
}

function renderMetrics(slide, cfg, slideData) {
  const metrics = slideData.metrics || [];
  const n = metrics.length;
  const width = 1136 / Math.max(n,1);
  addLine(slide, 72, 250, 1136, 0, cfg.accent, 2);
  addLine(slide, 72, 470, 1136, 0, cfg.line, 1);
  metrics.forEach(([value,label], i) => {
    const x = 72 + i * width;
    if (i) addLine(slide, x, 250, 0, 220, cfg.line, 1);
    addText(slide, String(i + 1).padStart(2,'0'), { left: x + 18, top: 270, width: 40, height: 18 }, { fontSize: 9, bold: true, color: cfg.accent2 });
    addText(slide, value, { left: x + 18, top: 307, width: width - 36, height: 82 }, { fontSize: n >= 4 ? 38 : 54, bold: true, color: cfg.accent, verticalAlignment: 'middle' });
    addText(slide, label, { left: x + 20, top: 400, width: width - 40, height: 48 }, { fontSize: 15, bold: true, color: cfg.muted, verticalAlignment: 'middle' });
  });
  listRows(slide, cfg, slideData.bullets || [], { left: 72, top: 512, width: 1136, height: 118 }, { cols: 2, fontSize: 14 });
}

function renderTable(slide, cfg, slideData) {
  const headers = slideData.table?.headers || [];
  const rows = slideData.table?.rows || [];
  const values = [headers, ...rows];
  const tableH = rows.length >= 5 ? 300 : 280;
  const table = slide.tables.add({ rows: values.length, columns: headers.length, left: 72, top: 246, width: 1136, height: tableH, columnWidths: Array.from({ length: headers.length }, () => 1136 / headers.length), values });
  for (let r = 0; r < values.length; r++) {
    for (let c = 0; c < headers.length; c++) {
      const cell = table.getCell(r,c);
      cell.fill = r === 0 ? (cfg.mode === 'light' ? cfg.ink : cfg.paper) : (r % 2 ? cfg.bg : cfg.paper);
      cell.text.style = { typeface: BODY_FONT, fontSize: r === 0 ? 12 : 12, bold: r === 0 || c === 0, color: r === 0 ? (cfg.mode === 'light' ? '#FFFFFF' : cfg.accent) : cfg.ink, alignment: c === 0 ? 'left' : 'center', verticalAlignment: 'middle', autoFit: 'shrinkText', insets: { top: 4, right: 5, bottom: 4, left: 6 } };
    }
  }
  listRows(slide, cfg, slideData.bullets || [], { left: 72, top: 553, width: 1136, height: 88 }, { cols: 2, fontSize: 13 });
}

function renderTimeline(slide, cfg, slideData) {
  const items = slideData.bullets || [];
  const cols = 3;
  const colGap = 44;
  const rowGap = 26;
  const colW = (1136 - colGap * 2) / 3;
  const rowH = (392 - rowGap) / 2;
  items.forEach((item, i) => {
    const col = i % cols;
    const row = Math.floor(i / cols);
    const x = 72 + col * (colW + colGap);
    const y = 248 + row * (rowH + rowGap);
    addLine(slide, x, y, colW, 0, cfg.accent, 2);
    addText(slide, String(i + 1).padStart(2,'0'), { left: x, top: y + 17, width: 38, height: 18 }, { fontSize: 9, bold: true, color: cfg.accent2, characterSpacing: 1 });
    addText(slide, item, { left: x, top: y + 52, width: colW - 6, height: rowH - 62 }, { fontSize: 16, bold: true, color: cfg.ink, lineSpacing: 1.06, verticalAlignment: 'middle' });
  });
}

function renderSplit(slide, cfg, slideData, edition) {
  listRows(slide, cfg, slideData.bullets || [], { left: 72, top: 245, width: 620, height: 400 }, { cols: 1, fontSize: (slideData.bullets || []).length > 5 ? 15 : 16 });
  const key = mediaKey(slideData, edition) || 'venue';
  addImage(slide, key, { left: 734, top: 245, width: 474, height: 400 }, mediaNote(key), 'cover', `media-${slideData.id}`);
  addShape(slide, 'rect', { left: 734, top: 245, width: 474, height: 4 }, cfg.accent, 'none', 0);
  addShape(slide, 'rect', { left: 734, top: 605, width: 474, height: 40 }, '#071019', 'none', 0);
  addText(slide, mediaNote(key), { left: 752, top: 617, width: 438, height: 15 }, { fontSize: 9, color: '#E9F3F7', alignment: 'right' });
}

function renderFeature(slide, cfg, slideData, edition) {
  addText(slide, edition === 'C' ? '×' : '↗', { left: 72, top: 310, width: 180, height: 180 }, { fontSize: 126, color: cfg.accent, bold: false, verticalAlignment: 'middle' }, `feature-symbol-${slideData.id}`);
  listRows(slide, cfg, slideData.bullets || [], { left: 264, top: 245, width: 470, height: 400 }, { cols: 1, fontSize: 15 });
  const key = mediaKey(slideData, edition) || 'section';
  addImage(slide, key, { left: 774, top: 245, width: 434, height: 400 }, mediaNote(key), 'cover', `media-${slideData.id}`);
  addShape(slide, 'rect', { left: 774, top: 245, width: 434, height: 4 }, cfg.accent, 'none', 0);
  addShape(slide, 'rect', { left: 774, top: 607, width: 434, height: 38 }, '#071019', 'none', 0);
  addText(slide, mediaNote(key), { left: 790, top: 618, width: 400, height: 14 }, { fontSize: 8, color: '#E9F3F7', alignment: 'right' });
}

function renderCover(slide, cfg, slideData, edition, closing = false) {
  const key = closing ? 'closing' : (edition === 'C' ? 'sponsor' : 'venue');
  const lightCover = cfg.mode === 'light';
  const panelFill = lightCover ? '#F3F7F5' : '#04101A';
  const titleFill = lightCover ? cfg.ink : '#F6FAFC';
  const claimFill = lightCover ? cfg.muted : '#BCD1DB';
  const bulletFill = lightCover ? cfg.ink : '#F1F7F9';
  const bulletRule = lightCover ? '#A8BEC5' : '#42606E';
  addImage(slide, key, { left: 0, top: 0, width: W, height: H }, mediaNote(key), 'cover', `hero-${slideData.id}`);
  addShape(slide, 'rect', { left: 0, top: 0, width: 735, height: H }, panelFill, 'none', 0, `cover-panel-${slideData.id}`);
  addLine(slide, 72, 44, 590, 0, cfg.accent, 2);
  addText(slide, cfg.descriptor, { left: 72, top: 53, width: 370, height: 20 }, { fontSize: 10, bold: true, color: cfg.accent, characterSpacing: 2 });
  addText(slide, closing ? 'NEXT ACTION' : '2027 / ZHANJIANG', { left: 478, top: 53, width: 184, height: 20 }, { fontSize: 9, bold: true, color: lightCover ? cfg.muted : '#B8CBD4', alignment: 'right', characterSpacing: 1 });
  addText(slide, slideData.kicker || cfg.label, { left: 72, top: closing ? 132 : 146, width: 560, height: 25 }, { fontSize: 11, bold: true, color: cfg.accent, characterSpacing: 2 });
  const coverTitleSize = closing ? 48 : (edition === 'C' ? 54 : 62);
  addText(slide, slideData.title, { left: 68, top: closing ? 178 : 194, width: 612, height: closing ? 160 : 132 }, { typeface: cfg.titleFont, fontSize: coverTitleSize, bold: true, color: titleFill, lineSpacing: .9, verticalAlignment: 'middle' }, `title-${slideData.id}`);
  addText(slide, slideData.claim || '', { left: 72, top: closing ? 354 : 342, width: 570, height: 76 }, { fontSize: closing ? 17 : 20, bold: true, color: claimFill, lineSpacing: 1.03 }, `claim-${slideData.id}`);
  const bullets = slideData.bullets || [];
  const cols = 2;
  const colW = 270;
  bullets.forEach((item, i) => {
    const col = i % cols;
    const row = Math.floor(i / cols);
    const x = 72 + col * 302;
    const y = (closing ? 500 : 478) + row * 76;
    addLine(slide, x, y, colW, 0, bulletRule, 1);
    addText(slide, String(i + 1).padStart(2,'0'), { left: x, top: y + 10, width: 28, height: 15 }, { fontSize: 8, bold: true, color: cfg.accent2 });
    addText(slide, item, { left: x + 34, top: y + 8, width: colW - 34, height: 54 }, { fontSize: 12, bold: true, color: bulletFill, lineSpacing: 1.02 });
  });
  addShape(slide, 'rect', { left: 884, top: 649, width: 324, height: 30 }, '#071019', 'none', 0);
  addText(slide, mediaNote(key), { left: 896, top: 657, width: 300, height: 13 }, { fontSize: 8, color: '#D8E7EC', alignment: 'right' });
}

function renderGeneral(slide, cfg, slideData, edition) {
  if (slideData.type === 'metrics' || slideData.type === 'waterfall' || slideData.metrics) return renderMetrics(slide,cfg,slideData);
  if (['table','scenarios','compare'].includes(slideData.type)) return renderTable(slide,cfg,slideData);
  if (['timeline','journey'].includes(slideData.type)) return renderTimeline(slide,cfg,slideData);
  if (['statement','feature'].includes(slideData.type)) return renderFeature(slide,cfg,slideData,edition);
  if (slideData.type === 'split' || mediaKey(slideData,edition)) return renderSplit(slide,cfg,slideData,edition);
  return renderList(slide,cfg,slideData);
}

function notesFor(slideData, cfg, edition, htmlHash) {
  const sourceLines = (slideData.source_ids || []).map(id => `- ${id}｜${content.sources[id]?.label || id}｜${content.sources[id]?.url || ''}`);
  const assetKey = mediaKey(slideData,edition);
  const assetLine = assetKey ? `- Visual asset: ${mediaNote(assetKey)}｜${assetNames[assetKey]}` : '- Visual asset: none';
  return [
    `页ID：${slideData.id}`,
    `HTML视觉源：${cfg.html}`,
    `HTML SHA-256：${htmlHash}`,
    `讲述重点：${slideData.claim || slideData.title}`,
    `口径提示：${content.meta.planning_note}`,
    '[Sources]',
    assetLine,
    ...(sourceLines.length ? sourceLines : ['- 内部策划假设，待询价、踏勘、审批与合同确认。']),
    '[/Sources]',
  ].join('\n');
}

async function buildDeck(edition) {
  const cfg = configs[edition];
  const htmlText = await fs.readFile(path.join(root,cfg.html),'utf8');
  const htmlHash = crypto.createHash('sha256').update(htmlText).digest('hex');
  const manifest = parseHtmlManifest(htmlText);
  const slidesData = content.decks[edition].slides;
  if (manifest.slides.length !== slidesData.length) throw new Error(`${edition}: HTML manifest count mismatch`);
  const presentation = Presentation.create({ slideSize: { width: W, height: H } });
  const previewDir = path.join(root,'QA','pptx',`${edition}-authoring-preview`);
  await fs.mkdir(previewDir,{recursive:true});
  for (const [index,slideData] of slidesData.entries()) {
    const layout = manifest.slides[index].layout;
    const slide = presentation.slides.add();
    slide.background.fill = cfg.bg;
    if (slideData.type === 'cover' || slideData.type === 'closing') renderCover(slide,cfg,slideData,edition,slideData.type === 'closing');
    else { addHeader(slide,cfg,slideData,layout); renderGeneral(slide,cfg,slideData,edition); addFooter(slide,cfg,slideData,index,slidesData.length); }
    slide.speakerNotes.textFrame.setText(notesFor(slideData,cfg,edition,htmlHash));
    await writeBlob(path.join(previewDir,`slide-${String(index+1).padStart(2,'0')}.png`),await presentation.export({slide,format:'png',scale:1}));
    await fs.writeFile(path.join(previewDir,`slide-${String(index+1).padStart(2,'0')}.layout.json`),await (await slide.export({format:'layout'})).text());
  }
  await writeBlob(path.join(root,'QA','pptx',`${edition}-authoring-montage.webp`),await presentation.export({format:'webp',montage:true,scale:1}));
  const inspect = await presentation.inspect({kind:'slide,textbox,shape,image,table,notes',maxChars:500000});
  await fs.writeFile(path.join(root,'制作证据',`pptx-inspect-${edition}.ndjson`),inspect.ndjson,'utf8');
  const output = path.join(root,cfg.filename);
  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(output);
  return {edition,output,slides:slidesData.length,html:cfg.html,html_sha256:htmlHash};
}

try {
  const results=[];
  for (const edition of ['A','B','C']) results.push(await buildDeck(edition));
  await fs.writeFile(path.join(root,'制作证据','pptx-build-receipt.json'),JSON.stringify({schema:'paishu-html-to-native-editable-pptx/v7',generated_at:new Date().toISOString(),results},null,2));
  console.log(JSON.stringify({schema:'paishu-html-to-native-editable-pptx/v7',results},null,2));
} catch (error) {
  console.error('PAISHU_PPTX_BUILD_ERROR');
  console.error(error?.name || 'Error');
  console.error(error?.message || String(error));
  const concise = String(error?.stack || '').split('\n').filter(line => !line.includes('artifact_tool.mjs')).slice(0,12).join('\n');
  if (concise) console.error(concise);
  process.exitCode = 1;
}
