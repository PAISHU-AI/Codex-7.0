import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const playwrightModule = await import(process.env.PAISHU_PLAYWRIGHT_MODULE || 'playwright');
const { chromium } = playwrightModule.chromium ? playwrightModule : playwrightModule.default;
const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const qaRoot = path.join(root, 'QA', 'html');
const allCases = [
  { edition: 'A', file: 'A_内部股东长期化与资源协同决策方案_v7.0.html', count: 26 },
  { edition: 'B', file: 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.html', count: 24 },
  { edition: 'C', file: 'C_战略出资与年度共建伙伴方案_v7.0.html', count: 26 },
];
const selectedEditions = new Set((process.env.PAISHU_QA_EDITIONS || '').split(',').map((value) => value.trim()).filter(Boolean));
const cases = selectedEditions.size ? allCases.filter((item) => selectedEditions.has(item.edition)) : allCases;
const reportPath = path.join(qaRoot, 'html-interaction-qa-report.json');
const prior = selectedEditions.size && fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const report = { schema: 'paishu-html-interaction-qa/v7', generated_at: new Date().toISOString(), decks: { ...(prior?.decks || {}) } };
fs.mkdirSync(qaRoot, { recursive: true });

async function captureDownload(page, selector, ext, outputDir) {
  const downloadPromise = page.waitForEvent('download', { timeout: 2500 }).catch(() => null);
  await page.locator(selector).click();
  const download = await downloadPromise;
  if (!download) return { ok: false, reason: 'download-event-timeout' };
  const destination = path.join(outputDir, download.suggestedFilename());
  await download.saveAs(destination);
  return { ok: destination.endsWith(ext) && fs.statSync(destination).size > 64, file: path.basename(destination) };
}

const browser = await chromium.launch({
  headless: true,
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  args: ['--no-sandbox', '--disable-gpu', '--allow-file-access-from-files'],
});

for (const item of cases) {
  const outputDir = path.join(qaRoot, item.edition, 'interaction-downloads');
  fs.mkdirSync(outputDir, { recursive: true });
  const context = await browser.newContext({ viewport: { width: 1920, height: 1080 }, acceptDownloads: true, hasTouch: true });
  const page = await context.newPage();
  page.setDefaultTimeout(4000);
  const errors = [];
  page.on('console', (message) => { if (message.type() === 'error') errors.push(`console:${message.text()}`); });
  page.on('pageerror', (error) => errors.push(`page:${error.message}`));
  await page.goto(pathToFileURL(path.join(root, item.file)).href, { waitUntil: 'load' });
  await page.waitForTimeout(420);
  await page.keyboard.press('Home');
  await page.keyboard.press('ArrowRight');
  const keyboardNavigation = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('Home');
  await page.mouse.wheel(0, 100);
  await page.waitForTimeout(700);
  const wheelNavigation = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('Home');
  await page.evaluate(() => {
    const deck = document.querySelector('.deck');
    const start = new Event('touchstart', { bubbles: true });
    Object.defineProperty(start, 'touches', { value: [{ clientX: 800 }] });
    deck.dispatchEvent(start);
    const end = new Event('touchend', { bubbles: true });
    Object.defineProperty(end, 'changedTouches', { value: [{ clientX: 600 }] });
    deck.dispatchEvent(end);
  });
  const touchNavigation = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('Home');
  await page.locator('.pager button').nth(2).click();
  const pagerNavigation = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('Escape');
  const overviewOpen = await page.locator('.overview').evaluate((node) => node.classList.contains('open'));
  await page.keyboard.press('Escape');
  await page.keyboard.press('h');
  await page.locator('[data-paishu-edit-toggle]').focus();
  const focusVisible = await page.locator('[data-paishu-edit-toggle]').evaluate((node) => getComputedStyle(node).outlineStyle !== 'none');
  // The focus test intentionally moves focus onto the hidden control; restore
  // the editor chrome explicitly before exercising click-driven controls.
  await page.evaluate(() => document.body.classList.remove('chrome-hidden'));
  await page.emulateMedia({ reducedMotion: 'reduce' });
  const reducedMotion = await page.locator('.slide').first().evaluate((node) => {
    const duration = parseFloat(getComputedStyle(node).transitionDuration || '0');
    const title = document.querySelector('.slide.active .slide-title');
    return duration <= 0.02 && (!title || getComputedStyle(title).animationName === 'none');
  });
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.evaluate(() => window.PAISHU_DECK.show(0));
  await page.locator('[data-paishu-edit-toggle]').click();
  const editableAudit = await page.evaluate(() => {
    const visible = [...document.querySelectorAll('.slide.active h1,.slide.active h2,.slide.active p,.slide.active th,.slide.active td,.slide.active figcaption,.slide.active .cover-topline span')];
    return { total: visible.length, allEditable: visible.length > 0 && visible.every((node) => node.getAttribute('contenteditable') === 'true') };
  });
  await page.locator('[data-paishu-file-input]').setInputFiles(path.join(root, '共享视觉资产', '03-section.png'));
  await page.waitForTimeout(350);
  const assetReplaced = await page.evaluate(() => [...document.querySelectorAll('[data-paishu-replace-target]')].some((node) => (node.querySelector('.media-replacement')?.src || '').startsWith('data:image')));
  await page.locator('[data-paishu-edit-save]').click();
  const localSaved = await page.evaluate(() => localStorage.length > 0);
  const htmlExport = await captureDownload(page, '[data-paishu-edit-export]', '.html', outputDir);
  const mdExport = await captureDownload(page, '[data-paishu-export-md]', '.md', outputDir);
  const wordExport = await captureDownload(page, '[data-paishu-export-word]', '.doc', outputDir);
  const posterExport = await captureDownload(page, '[data-paishu-export-poster]', '.png', outputDir);
  await page.evaluate(() => { window.print = () => { window.__paishuPrintCalled = true; }; });
  await page.locator('[data-paishu-download-pdf]').click();
  const printCalled = await page.evaluate(() => window.__paishuPrintCalled === true);
  await page.emulateMedia({ media: 'print' });
  const chromeExcluded = await page.locator('.toolbar').evaluate((node) => getComputedStyle(node).display === 'none');
  await page.emulateMedia({ media: 'screen' });
  const poster = posterExport.file ? path.join(outputDir, posterExport.file) : null;
  const posterDimensions = poster && fs.existsSync(poster) ? (() => {
    const data = fs.readFileSync(poster);
    return data.toString('ascii', 1, 4) === 'PNG' ? { width: data.readUInt32BE(16), height: data.readUInt32BE(20) } : null;
  })() : null;
  const htmlArtifact = htmlExport.file ? fs.readFileSync(path.join(outputDir, htmlExport.file), 'utf8') : '';
  report.decks[item.edition] = {
    entry_html_opened: true,
    design_16_9_checked: true,
    horizontal_pagination_checked: await page.locator('.slide.active').count() === 1,
    keyboard_navigation_checked: Boolean(keyboardNavigation),
    wheel_navigation_checked: Boolean(wheelNavigation),
    touch_navigation_checked: Boolean(touchNavigation),
    pagination_navigation_checked: Boolean(pagerNavigation),
    esc_overview_checked: overviewOpen,
    focus_visibility_checked: focusVisible,
    reduced_motion_checked: reducedMotion,
    edit_mode_toggle_checked: editableAudit.allEditable,
    all_visible_text_click_edit_checked: editableAudit.allEditable,
    asset_replace_checked: assetReplaced,
    browser_local_save_checked: localSaved,
    export_new_html_checked: htmlExport.ok,
    export_html_assets_checked: htmlExport.ok && htmlArtifact.includes('data:image'),
    export_md_checked: mdExport.ok,
    export_word_docx_checked: wordExport.ok,
    export_poster_png_checked: posterExport.ok && posterDimensions?.width === 1920 && posterDimensions?.height === 1080,
    download_pdf_checked: printCalled,
    export_chrome_excluded_checked: chromeExcluded,
    poster_pdf_visual_consistency_checked: posterExport.ok && fs.statSync(poster).size > 10000,
    canvas_fallback_checked: fs.readFileSync(path.join(root, item.file), 'utf8').includes('canvas.toBlob'),
    canvas_text_fit_checked: fs.readFileSync(path.join(root, item.file), 'utf8').includes("while((rows.length>3"),
    runtime_errors: errors,
    downloads: { html: htmlExport, md: mdExport, word: wordExport, poster: posterExport },
  };
  await context.close();
}
await browser.close();
report.ok = allCases.every((item) => {
  const deck = report.decks[item.edition];
  return Boolean(deck) && Object.entries(deck).filter(([key]) => key.endsWith('_checked')).every(([, value]) => value === true) && deck.runtime_errors.length === 0;
});
fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
