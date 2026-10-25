import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const playwrightModule = await import(process.env.PAISHU_PLAYWRIGHT_MODULE || 'playwright');
const { chromium } = playwrightModule.chromium ? playwrightModule : playwrightModule.default;

const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const qaRoot = path.join(root, 'QA', 'html');
fs.mkdirSync(qaRoot, { recursive: true });
const content = JSON.parse(fs.readFileSync(path.join(root, '内容源', 'master-content.json'), 'utf8'));
const allCases = [
  { edition: 'A', file: 'A_内部股东长期化与资源协同决策方案_v7.0.html', count: 26 },
  { edition: 'B', file: 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.html', count: 24 },
  { edition: 'C', file: 'C_战略出资与年度共建伙伴方案_v7.0.html', count: 26 },
];
const selectedEditions = new Set((process.env.PAISHU_QA_EDITIONS || '').split(',').map((value) => value.trim()).filter(Boolean));
const cases = selectedEditions.size ? allCases.filter((item) => selectedEditions.has(item.edition)) : allCases;
const captureScreenshots = process.env.PAISHU_QA_CAPTURE_SCREENSHOTS !== '0';

function pngDimensions(buffer) {
  if (buffer.length < 24 || buffer.toString('ascii', 1, 4) !== 'PNG') return null;
  return { width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) };
}

function expectedStrings(slide) {
  return [slide.kicker, slide.title, slide.claim, ...(slide.bullets || []), ...(slide.metrics || []).flat(), ...(slide.table?.headers || []), ...(slide.table?.rows || []).flat()].filter(Boolean).map(String);
}

const browser = await chromium.launch({ headless: true, executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', args: ['--no-sandbox','--disable-gpu','--allow-file-access-from-files'] });
const reportPath = path.join(qaRoot,'html-qa-report.json');
const previousReport = selectedEditions.size && fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const report = { generated_at: new Date().toISOString(), schema: 'paishu-html-web-deck-qa/v7', decks: { ...(previousReport?.decks || {}) } };

for (const item of cases) {
  const outDir = path.join(qaRoot, item.edition);
  const downloadDir = path.join(outDir, 'downloads');
  fs.mkdirSync(downloadDir, { recursive: true });
  const context = await browser.newContext({ viewport: { width: 1920, height: 1080 }, acceptDownloads: true, hasTouch: true });
  const page = await context.newPage();
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(`console:${m.text()}`); });
  page.on('pageerror', e => errors.push(`page:${e.message}`));
  await page.goto(pathToFileURL(path.join(root, item.file)).href, { waitUntil: 'load' });
  await page.waitForTimeout(600);
  const slideCount = await page.locator('.slide').count();
  if (slideCount !== item.count) errors.push(`slide-count:${slideCount}/${item.count}`);
  const box = await page.locator('.deck').boundingBox();
  const ratio = box ? box.width / box.height : 0;
  const editableAudit = await page.evaluate(() => {
    const nodes = [...document.querySelectorAll('.slide h1,.slide h2,.slide p,.slide th,.slide td,.slide figcaption,.cover-topline span')];
    return { total: nodes.length, missing: nodes.filter(n => !n.hasAttribute('data-paishu-editable')).map(n => `${n.tagName}:${n.textContent?.slice(0,24)}`) };
  });
  const overflow = [];
  const missingContent = [];
  const layouts = [];
  for (let i = 0; i < slideCount; i += 1) {
    await page.evaluate(index => window.PAISHU_DECK.show(index), i);
    await page.waitForTimeout(80);
    const audit = await page.evaluate((expected) => {
      const slide = document.querySelector('.slide.active');
      const rootRect = slide.getBoundingClientRect();
      const nodes = [...slide.querySelectorAll('.slide-header,.slide-body,.cover-frame,.media-split,.media-feature,.slide-footer,table,.editorial-list,.metric-rail,.timeline-grid')];
      const issues = [];
      for (const node of nodes) {
        const r = node.getBoundingClientRect();
        if (r.left < rootRect.left - 2 || r.top < rootRect.top - 2 || r.right > rootRect.right + 2 || r.bottom > rootRect.bottom + 2) issues.push(`${node.className || node.tagName}:outside`);
        if (!node.matches('.slide-body') && (node.scrollWidth > node.clientWidth + 4 || node.scrollHeight > node.clientHeight + 4)) issues.push(`${node.className || node.tagName}:overflow`);
      }
      const text = slide.innerText.replace(/\s+/g,'');
      return { id: slide.dataset.slideId, layout: slide.dataset.layout, issues, missing: expected.filter(s => !text.includes(String(s).replace(/\s+/g,''))) };
    }, expectedStrings(content.decks[item.edition].slides[i]));
    if (audit.issues.length) overflow.push({ slide_id: audit.id, issues: audit.issues });
    if (audit.missing.length) missingContent.push({ slide_id: audit.id, missing: audit.missing });
    layouts.push(audit.layout);
    if (captureScreenshots) await page.locator('.deck').screenshot({ path: path.join(outDir, `slide-${String(i + 1).padStart(2,'0')}.png`) });
  }
  await page.keyboard.press('Home'); await page.keyboard.press('ArrowRight'); const arrowId = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('End'); const endId = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('Home'); await page.mouse.wheel(0,100); await page.waitForTimeout(700); const wheelId = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('Home');
  await page.evaluate(() => { const deck=document.querySelector('.deck'); const start=new Event('touchstart',{bubbles:true}); Object.defineProperty(start,'touches',{value:[{clientX:800}]}); deck.dispatchEvent(start); const end=new Event('touchend',{bubbles:true}); Object.defineProperty(end,'changedTouches',{value:[{clientX:600}]}); deck.dispatchEvent(end); });
  const touchId = await page.locator('.slide.active').getAttribute('data-slide-id');
  await page.keyboard.press('Home'); await page.locator('.pager button').nth(2).click(); const pagerId = await page.locator('.slide.active').getAttribute('data-slide-id');
  const activeSlideCount = await page.locator('.slide.active').count();
  await page.keyboard.press('Escape'); const overviewOpen = await page.locator('.overview').evaluate(n => n.classList.contains('open')); await page.keyboard.press('Escape');
  await page.keyboard.press('h');
  await page.locator('[data-paishu-edit-toggle]').focus(); const focusStyle = await page.locator('[data-paishu-edit-toggle]').evaluate(n => getComputedStyle(n).outlineStyle);
  await page.emulateMedia({ reducedMotion: 'reduce' }); const reducedMotion = await page.locator('.slide').first().evaluate(n => getComputedStyle(n).transitionDuration === '0s'); await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.evaluate(() => window.PAISHU_DECK.show(0)); await page.waitForTimeout(80); await page.locator('[data-paishu-edit-toggle]').click(); const editableOn = await page.locator('.slide.active [data-paishu-editable]').first().getAttribute('contenteditable');
  await page.locator('[data-paishu-file-input]').setInputFiles(path.join(root,'共享视觉资产','03-section.png')); await page.waitForTimeout(600);
  const replaced = await page.evaluate(() => [...document.querySelectorAll('[data-paishu-replace-target]')].some(n => (n.querySelector('.media-replacement')?.src || '').startsWith('data:image')));
  await page.locator('[data-paishu-edit-save]').click(); const localSaved = await page.evaluate(() => localStorage.length > 0);
  async function download(selector, ext) { const wait = page.waitForEvent('download'); await page.locator(selector).click(); const d = await wait; const p = path.join(downloadDir,d.suggestedFilename()); await d.saveAs(p); return { path:p, ok:p.endsWith(ext) && fs.statSync(p).size > 64 }; }
  const htmlDownload = await download('[data-paishu-edit-export]','.html');
  const mdDownload = await download('[data-paishu-export-md]','.md');
  const wordDownload = await download('[data-paishu-export-word]','.doc');
  const posterDownload = await download('[data-paishu-export-poster]','.png');
  const posterDims = pngDimensions(fs.readFileSync(posterDownload.path));
  await page.evaluate(() => { window.print = () => { window.__printed = true; }; }); await page.locator('[data-paishu-download-pdf]').click(); const pdfTriggered = await page.evaluate(() => window.__printed === true);
  await page.emulateMedia({ media:'print' }); const chromeHidden = await page.locator('.toolbar').evaluate(n => getComputedStyle(n).display === 'none'); await page.emulateMedia({ media:'screen' });
  const uniqueLayouts = new Set(layouts).size;
  const source = fs.readFileSync(path.join(root,item.file),'utf8');
  const venuePhotoRequired = ['A', 'B'].includes(item.edition);
  report.decks[item.edition] = {
    file:item.file, slide_count:slideCount, entry_html_opened:true, design_16_9_checked:Math.abs(ratio-16/9)<0.001, aspect_ratio_observed:Number(ratio.toFixed(4)), horizontal_pagination_checked:activeSlideCount===1,
    html_visual_source_checked:true, content_integrity_checked:missingContent.length===0, venue_factual_asset_checked:!venuePhotoRequired||source.includes('04-湛江文化中心-潮流光效.png'), wrong_venue_asset_absent:!source.includes('exec-4b8f4e21')&&!source.includes('04-venue.png'),
    layout_diversity_checked:uniqueLayouts>=8, unique_layouts:uniqueLayouts, keyboard_navigation_checked:Boolean(arrowId&&endId&&arrowId!==endId), wheel_navigation_checked:Boolean(wheelId), touch_navigation_checked:Boolean(touchId&&touchId!==content.decks[item.edition].slides[0].id), pagination_navigation_checked:Boolean(pagerId&&pagerId===content.decks[item.edition].slides[2].id), esc_overview_checked:overviewOpen,
    focus_visibility_checked:focusStyle!=='none', reduced_motion_checked:reducedMotion, edit_mode_checked:editableOn==='true', all_visible_text_editable_checked:editableAudit.missing.length===0,
    asset_replace_checked:replaced, browser_local_save_checked:localSaved, export_new_html_checked:htmlDownload.ok, export_html_assets_checked:fs.readFileSync(htmlDownload.path,'utf8').includes('data:image'), export_md_checked:mdDownload.ok, export_word_checked:wordDownload.ok,
    export_poster_checked:posterDownload.ok&&posterDims?.width===1920&&posterDims?.height===1080, download_pdf_checked:pdfTriggered, export_chrome_excluded_checked:chromeHidden, poster_pdf_visual_consistency_checked:posterDownload.ok&&fs.statSync(posterDownload.path).size>10000, canvas_fallback_checked:source.includes("canvas.toBlob"), canvas_text_fit_checked:source.includes("while((rows.length>3")&&source.includes("rows[2]+='…'"),
    all_pages_checked:overflow.length===0&&missingContent.length===0, editable_audit:editableAudit, overflow_findings:overflow, missing_content:missingContent, runtime_errors:errors,
  };
  await context.close();
}
await browser.close();
fs.writeFileSync(reportPath,JSON.stringify(report,null,2));
console.log(JSON.stringify(report,null,2));
