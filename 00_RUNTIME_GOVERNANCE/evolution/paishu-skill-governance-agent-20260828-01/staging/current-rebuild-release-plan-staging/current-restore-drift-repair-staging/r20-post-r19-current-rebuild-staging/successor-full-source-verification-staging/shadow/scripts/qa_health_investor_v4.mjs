import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';
import { chromium } from '/Users/hinchamtsang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';

const root = '/Users/hinchamtsang/GPT Codex PAISHU HONE ';
const out = path.join(root, '输出/内容文档/大健康投资包_权威来源标准化终版_v4');
const qa = path.join(out, 'qa');
const deck = path.join(out, '大健康业态投资人方案_权威来源标准化终版_v4.html');
const deckPdf = path.join(out, '大健康业态投资人方案_权威来源标准化终版_v4.pdf');
const longMap = path.join(out, '大健康业态_竖版超长思维导图_权威来源标准化终版_v4.html');
const panorama = path.join(out, '大健康数据资产_全景思维导图_权威来源标准化终版_v3.html');
const chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
fs.mkdirSync(path.join(qa, 'deck'), { recursive: true });

const browser = await chromium.launch({ executablePath: chrome, headless: true, args: ['--no-sandbox', '--disable-gpu'] });
const report = { generated_at: new Date().toISOString(), deck: {}, long_map: {}, panorama: {}, console: [] };

function watch(page, id) {
  page.on('console', msg => {
    if (msg.type() === 'error' || msg.type() === 'warning') report.console.push({ page: id, type: msg.type(), text: msg.text() });
  });
  page.on('pageerror', err => report.console.push({ page: id, type: 'pageerror', text: String(err) }));
}

{
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  watch(page, 'deck');
  await page.goto(pathToFileURL(deck).href, { waitUntil: 'load' });
  await page.emulateMedia({ media: 'screen' });
  const count = await page.locator('.slide').count();
  const pages = [];
  for (let i = 0; i < count; i++) {
    const slide = page.locator('.slide').nth(i);
    await slide.scrollIntoViewIfNeeded();
    await slide.screenshot({ path: path.join(qa, 'deck', `page-${String(i + 1).padStart(2, '0')}.png`) });
    pages.push(await slide.evaluate((el) => {
      const root = el.getBoundingClientRect();
      const visible = [...el.querySelectorAll('*')].filter(node => {
        const s = getComputedStyle(node), r = node.getBoundingClientRect();
        return s.display !== 'none' && s.visibility !== 'hidden' && r.width > 0 && r.height > 0;
      });
      const over = visible.filter(node => {
        const r = node.getBoundingClientRect();
        return r.left < root.left - 1 || r.right > root.right + 1 || r.top < root.top - 1 || r.bottom > root.bottom + 1;
      }).map(node => ({ tag: node.tagName, cls: node.className, text: (node.textContent || '').trim().slice(0, 80) }));
      return { id: el.id, width: root.width, height: root.height, scrollWidth: el.scrollWidth, scrollHeight: el.scrollHeight, overflow_count: over.length, overflow_examples: over.slice(0, 5), title: el.querySelector('h1,h2')?.innerText || '' };
    }));
  }
  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: deckPdf, printBackground: true, preferCSSPageSize: true, displayHeaderFooter: false });
  report.deck = { slide_count: count, pages, all_1920x1080: pages.every(x => x.width === 1920 && x.height === 1080), overflow_free: pages.every(x => x.overflow_count === 0), screenshot_count: count, pdf_exported: fs.existsSync(deckPdf) };
  await page.close();
}

{
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  watch(page, 'long-map');
  await page.goto(pathToFileURL(longMap).href, { waitUntil: 'load' });
  await page.locator('.hero').screenshot({ path: path.join(qa, 'long-map-first-screen.png') });
  await page.screenshot({ path: path.join(qa, 'long-map-full.png'), fullPage: true });
  report.long_map = await page.evaluate(() => {
    const map = document.querySelector('.map');
    const nodes = [...map.querySelectorAll('.root,.primary,.leaf')];
    const overflow = nodes.filter(n => n.offsetLeft - n.offsetWidth / 2 < 0 || n.offsetTop - n.offsetHeight / 2 < 0 || n.offsetLeft + n.offsetWidth / 2 > map.clientWidth || n.offsetTop + n.offsetHeight / 2 > map.clientHeight).map(n => ({ cls: n.className, text: n.textContent.trim().slice(0, 60), center_x: n.offsetLeft, center_y: n.offsetTop, width: n.offsetWidth, height: n.offsetHeight }));
    const boxes = nodes.map(n => ({ n, l: n.offsetLeft - n.offsetWidth / 2, r: n.offsetLeft + n.offsetWidth / 2, t: n.offsetTop - n.offsetHeight / 2, b: n.offsetTop + n.offsetHeight / 2 }));
    const overlaps = [];
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) if (Math.min(boxes[i].r, boxes[j].r) - Math.max(boxes[i].l, boxes[j].l) > 1 && Math.min(boxes[i].b, boxes[j].b) - Math.max(boxes[i].t, boxes[j].t) > 1) overlaps.push([boxes[i].n.textContent.trim().slice(0, 30), boxes[j].n.textContent.trim().slice(0, 30)]);
    return { canvas_width: map.clientWidth, canvas_height: map.clientHeight, root_count: map.querySelectorAll('.root').length, primary_count: map.querySelectorAll('.primary').length, leaf_count: map.querySelectorAll('.leaf').length, trunk_count: map.querySelectorAll('.trunk').length, branch_line_count: map.querySelectorAll('.branch-line').length, child_line_count: map.querySelectorAll('.child-line').length, overflow_count: overflow.length, overflow, overlap_count: overlaps.length, overlaps };
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload({ waitUntil: 'load' });
  await page.screenshot({ path: path.join(qa, 'long-map-mobile-first-screen.png') });
  await page.close();
}

{
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  watch(page, 'panorama');
  await page.goto(pathToFileURL(panorama).href, { waitUntil: 'load' });
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(qa, 'panorama-first-screen.png') });
  await page.locator('.canvas').screenshot({ path: path.join(qa, 'panorama-fit.png') });
  report.panorama = await page.evaluate(() => {
    const map = document.querySelector('.canvas');
    const nodes = [...map.querySelectorAll('.center,.primary,.leaf')];
    const overflow = nodes.filter(n => n.offsetLeft - n.offsetWidth / 2 < 0 || n.offsetTop - n.offsetHeight / 2 < 0 || n.offsetLeft + n.offsetWidth / 2 > map.clientWidth || n.offsetTop + n.offsetHeight / 2 > map.clientHeight).map(n => ({ cls: n.className, text: n.textContent.trim().slice(0, 60), center_x: n.offsetLeft, center_y: n.offsetTop, width: n.offsetWidth, height: n.offsetHeight }));
    const boxes = nodes.map(n => ({ n, l: n.offsetLeft - n.offsetWidth / 2, r: n.offsetLeft + n.offsetWidth / 2, t: n.offsetTop - n.offsetHeight / 2, b: n.offsetTop + n.offsetHeight / 2 }));
    const overlaps = [];
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) if (Math.min(boxes[i].r, boxes[j].r) - Math.max(boxes[i].l, boxes[j].l) > 1 && Math.min(boxes[i].b, boxes[j].b) - Math.max(boxes[i].t, boxes[j].t) > 1) overlaps.push([boxes[i].n.textContent.trim().slice(0, 30), boxes[j].n.textContent.trim().slice(0, 30)]);
    return { canvas_width: map.clientWidth, canvas_height: map.clientHeight, ratio: map.clientWidth / map.clientHeight, center_count: map.querySelectorAll('.center').length, primary_count: map.querySelectorAll('.primary').length, leaf_count: map.querySelectorAll('.leaf').length, main_line_count: map.querySelectorAll('.main-line').length, child_line_count: map.querySelectorAll('.child-line').length, overflow_count: overflow.length, overflow, overlap_count: overlaps.length, overlaps };
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.reload({ waitUntil: 'load' });
  await page.waitForTimeout(200);
  await page.screenshot({ path: path.join(qa, 'panorama-mobile-first-screen.png') });
  await page.close();
}

report.pass = report.deck.slide_count === 12 && report.deck.all_1920x1080 && report.deck.overflow_free && report.long_map.canvas_width === 1440 && report.long_map.canvas_height === 14400 && report.long_map.root_count === 1 && report.long_map.primary_count === 7 && report.long_map.leaf_count >= 28 && report.long_map.overflow_count === 0 && report.long_map.overlap_count === 0 && report.panorama.canvas_width === 5760 && report.panorama.canvas_height === 1920 && report.panorama.center_count === 1 && report.panorama.primary_count === 7 && report.panorama.leaf_count === 21 && report.panorama.overflow_count === 0 && report.panorama.overlap_count === 0 && report.console.length === 0;
fs.writeFileSync(path.join(qa, 'browser-qa.json'), JSON.stringify(report, null, 2));
await browser.close();
console.log(JSON.stringify(report, null, 2));
process.exit(report.pass ? 0 : 1);
