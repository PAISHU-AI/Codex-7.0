const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

const root = path.resolve(__dirname, '..');
const reportPath = path.join(root, 'AI加大健康新业态_投资人报告_核验终版_v5.html');
const mapPath = path.join(root, 'AI加大健康新业态_全景思维导图_核验终版_v5.html');
const contract = JSON.parse(fs.readFileSync(path.join(root, 'document-visual-design-contract.json'), 'utf8'));
const reportQa = path.join(root, 'qa', 'report');
const mapQa = path.join(root, 'qa', 'mindmap');
fs.mkdirSync(reportQa, { recursive: true });
fs.mkdirSync(mapQa, { recursive: true });

const result = { report: {}, mindmap: {}, console_errors: [], page_errors: [], ok: false };

function compact(s) { return String(s || '').replace(/\s+/g, ''); }

(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    args: ['--no-sandbox', '--disable-gpu', '--font-render-hinting=none']
  });
  const context = await browser.newContext({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, acceptDownloads: true });
  const page = await context.newPage();
  page.on('console', msg => { if (msg.type() === 'error') result.console_errors.push(msg.text()); });
  page.on('pageerror', err => result.page_errors.push(String(err)));

  await page.goto(pathToFileURL(reportPath).href, { waitUntil: 'load' });
  await page.waitForTimeout(400);
  result.report.slide_count = await page.locator('.slide').count();
  result.report.editable_count = await page.locator('[data-paishu-editable]').count();
  result.report.pages = [];

  for (let i = 0; i < result.report.slide_count; i++) {
    const pageId = String(i + 1).padStart(2, '0');
    const slide = page.locator(`#slide-${pageId}`);
    await slide.evaluate(el => el.scrollIntoView({ behavior: 'instant', inline: 'start' }));
    await page.waitForTimeout(90);
    const inspection = await slide.evaluate((el) => {
      const canvas = el.querySelector('.canvas');
      const c = canvas.getBoundingClientRect();
      const title = el.querySelector('h1');
      const titleLines = title ? [...title.children].filter(n => n.tagName === 'SPAN').map(n => n.textContent.trim()) : [];
      const wrappedTitleLines = title ? [...title.children].filter(n => n.tagName === 'SPAN').map(n => {
        const r = n.getBoundingClientRect();
        const lh = parseFloat(getComputedStyle(n).lineHeight);
        return { text: n.textContent.trim(), height: r.height, lineHeight: lh, wrapped: Number.isFinite(lh) ? r.height > lh * 1.35 : false };
      }) : [];
      const outside = [];
      el.querySelectorAll('.sheet *').forEach(n => {
        if (n.closest('[data-paishu-editor-chrome]')) return;
        const style = getComputedStyle(n);
        if (style.display === 'none' || style.visibility === 'hidden') return;
        const text = [...n.childNodes].filter(x => x.nodeType === 3).map(x => x.textContent).join('').trim();
        if (!text) return;
        const r = n.getBoundingClientRect();
        if (r.width < 1 || r.height < 1) return;
        if (r.left < c.left - 2 || r.top < c.top - 2 || r.right > c.right + 2 || r.bottom > c.bottom + 2) outside.push({ tag: n.tagName, cls: n.className, text: text.slice(0, 42), rect: [r.left, r.top, r.right, r.bottom] });
      });
      const scrollOverflow = [...el.querySelectorAll('.panel,.layer-item,.sector,.node,.case,.mstep')].filter(n => n.scrollHeight > n.clientHeight + 2 || n.scrollWidth > n.clientWidth + 12).map(n => ({ cls: n.className, text: n.textContent.trim().slice(0, 50), size: [n.clientWidth, n.clientHeight, n.scrollWidth, n.scrollHeight] }));
      return { canvas: [c.width, c.height], titleLines, wrappedTitleLines, outside, scrollOverflow };
    });
    const locked = contract.pages[i].title_line_break_lock;
    inspection.locked = locked;
    inspection.title_lock_match = inspection.titleLines.length === locked.length && inspection.titleLines.every((v, j) => compact(v) === compact(locked[j]));
    await page.screenshot({ path: path.join(reportQa, `page-${pageId}.png`), fullPage: false });
    result.report.pages.push(inspection);
  }

  // Navigation and overview smoke tests.
  await page.keyboard.press('Home');
  await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(700);
  result.report.current_after_keyboard = (await page.locator('#current').textContent()).trim();
  result.report.keyboard_navigation = result.report.current_after_keyboard === '02';
  await page.keyboard.press('Escape');
  result.report.esc_overview = await page.locator('#overview').evaluate(el => el.classList.contains('open'));
  await page.keyboard.press('Escape');
  result.report.overview_closed = !(await page.locator('#overview').evaluate(el => el.classList.contains('open')));

  // Edit/save/export smoke test in isolated browser storage.
  await page.locator('[data-paishu-edit-toggle]').click();
  result.report.edit_mode_active = await page.locator('body').getAttribute('data-paishu-edit-active') === 'true';
  result.report.contenteditable_count = await page.locator('[contenteditable="true"]').count();
  const editTarget = page.locator('[data-paishu-editable]').first();
  const originalText = await editTarget.textContent();
  await editTarget.fill('EDIT_MODE_SMOKE_TEST');
  await page.locator('[data-paishu-edit-save]').click();
  result.report.local_save = (await page.evaluate(() => Object.keys(localStorage).some(k => k.startsWith('paishu-html-draft:'))));
  const downloadPromise = page.waitForEvent('download');
  await page.locator('[data-paishu-edit-export]').click();
  const download = await downloadPromise;
  await download.saveAs(path.join(reportQa, 'edited-export-smoke.html'));
  result.report.export_html = fs.existsSync(path.join(reportQa, 'edited-export-smoke.html'));
  await page.evaluate(() => localStorage.clear());
  await page.goto(pathToFileURL(reportPath).href, { waitUntil: 'load' });
  result.report.source_unchanged_after_edit_test = (await page.locator('[data-paishu-editable]').first().textContent()) === originalText;

  // Mind-map desktop QA.
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto(pathToFileURL(mapPath).href, { waitUntil: 'load' });
  await page.waitForTimeout(300);
  result.mindmap.dimensions = await page.evaluate(() => ({ scrollHeight: document.documentElement.scrollHeight, scrollWidth: document.documentElement.scrollWidth, viewport: [innerWidth, innerHeight] }));
  result.mindmap.branch_count = await page.locator('.branch').count();
  result.mindmap.node_count = await page.locator('.node').count();
  result.mindmap.first_screen_has_title = await page.locator('.hero h1').isVisible();
  result.mindmap.first_screen_has_root = await page.locator('.first-root').isVisible();
  result.mindmap.first_screen_has_entry = await page.locator('.entry').isVisible();
  await page.screenshot({ path: path.join(mapQa, 'first-screen-desktop.png'), fullPage: false });
  const branches = page.locator('.branch');
  result.mindmap.branches = [];
  for (let i = 0; i < await branches.count(); i++) {
    const b = branches.nth(i);
    await b.scrollIntoViewIfNeeded();
    await page.waitForTimeout(80);
    const box = await b.locator('.branch-card').boundingBox();
    result.mindmap.branches.push({ index: i + 1, box, title: (await b.locator('h2').textContent()).trim() });
    await page.screenshot({ path: path.join(mapQa, `branch-${String(i + 1).padStart(2, '0')}.png`), fullPage: false });
  }
  await page.goto(pathToFileURL(mapPath).href, { waitUntil: 'load' });
  await page.screenshot({ path: path.join(mapQa, 'full-map.png'), fullPage: true });

  // Mind-map mobile first screen and first branch.
  await page.setViewportSize({ width: 430, height: 932 });
  await page.goto(pathToFileURL(mapPath).href, { waitUntil: 'load' });
  await page.waitForTimeout(250);
  result.mindmap.mobile_no_horizontal_overflow = await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1);
  await page.screenshot({ path: path.join(mapQa, 'first-screen-mobile.png'), fullPage: false });
  await page.locator('.branch').first().scrollIntoViewIfNeeded();
  await page.screenshot({ path: path.join(mapQa, 'first-branch-mobile.png'), fullPage: false });

  // Mind-map edit/save/export smoke test.
  await page.locator('[data-paishu-edit-toggle]').click();
  result.mindmap.edit_mode_active = await page.locator('body').getAttribute('data-paishu-edit-active') === 'true';
  result.mindmap.contenteditable_count = await page.locator('[contenteditable="true"]').count();
  await page.locator('[data-paishu-editable]').first().fill('MAP_EDIT_SMOKE_TEST');
  await page.locator('[data-paishu-edit-save]').click();
  result.mindmap.local_save = await page.evaluate(() => Object.keys(localStorage).some(k => k.startsWith('paishu-html-draft:')));
  const mapDownloadPromise = page.waitForEvent('download');
  await page.locator('[data-paishu-edit-export]').click();
  const mapDownload = await mapDownloadPromise;
  await mapDownload.saveAs(path.join(mapQa, 'edited-export-smoke.html'));
  result.mindmap.export_html = fs.existsSync(path.join(mapQa, 'edited-export-smoke.html'));
  await page.evaluate(() => localStorage.clear());

  result.report.hard_failures = [];
  if (result.report.slide_count !== 16) result.report.hard_failures.push('slide_count');
  if (result.report.pages.some(p => !p.title_lock_match || p.wrappedTitleLines.some(x => x.wrapped))) result.report.hard_failures.push('title_line_lock');
  if (result.report.pages.some(p => p.outside.length || p.scrollOverflow.length)) result.report.hard_failures.push('overflow');
  if (!result.report.keyboard_navigation || !result.report.esc_overview || !result.report.overview_closed) result.report.hard_failures.push('navigation');
  if (!result.report.edit_mode_active || !result.report.local_save || !result.report.export_html) result.report.hard_failures.push('edit_mode');
  result.mindmap.hard_failures = [];
  if (result.mindmap.dimensions.scrollHeight < 12000) result.mindmap.hard_failures.push('not_long_enough');
  if (result.mindmap.branch_count !== 8 || result.mindmap.node_count < 45) result.mindmap.hard_failures.push('mindmap_structure');
  if (!result.mindmap.first_screen_has_title || !result.mindmap.first_screen_has_root || !result.mindmap.first_screen_has_entry) result.mindmap.hard_failures.push('first_screen');
  if (!result.mindmap.mobile_no_horizontal_overflow) result.mindmap.hard_failures.push('mobile_overflow');
  if (!result.mindmap.edit_mode_active || !result.mindmap.local_save || !result.mindmap.export_html) result.mindmap.hard_failures.push('edit_mode');
  result.ok = !result.console_errors.length && !result.page_errors.length && !result.report.hard_failures.length && !result.mindmap.hard_failures.length;

  await browser.close();
  fs.writeFileSync(path.join(root, 'qa', 'browser-qa.json'), JSON.stringify(result, null, 2));
  console.log(JSON.stringify({ ok: result.ok, report: result.report.hard_failures, mindmap: result.mindmap.hard_failures, console_errors: result.console_errors.length, page_errors: result.page_errors.length }, null, 2));
})().catch(err => { console.error(err); process.exit(1); });
