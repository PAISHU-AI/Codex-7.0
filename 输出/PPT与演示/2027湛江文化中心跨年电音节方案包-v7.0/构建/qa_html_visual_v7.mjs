import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const playwrightModule = await import(process.env.PAISHU_PLAYWRIGHT_MODULE || 'playwright');
const { chromium } = playwrightModule.chromium ? playwrightModule : playwrightModule.default;
const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const qaRoot = path.join(root, 'QA', 'html');
const content = JSON.parse(fs.readFileSync(path.join(root, '内容源', 'master-content.json'), 'utf8'));
const allCases = [
  { edition: 'A', file: 'A_内部股东长期化与资源协同决策方案_v7.0.html', count: 26 },
  { edition: 'B', file: 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.html', count: 24 },
  { edition: 'C', file: 'C_战略出资与年度共建伙伴方案_v7.0.html', count: 26 },
];
const selectedEditions = new Set((process.env.PAISHU_QA_EDITIONS || '').split(',').map((value) => value.trim()).filter(Boolean));
const cases = selectedEditions.size ? allCases.filter((item) => selectedEditions.has(item.edition)) : allCases;
const clean = (value) => String(value || '').replace(/\s+/g, '');
const reportPath = path.join(qaRoot, 'html-visual-qa-report.json');
const priorReport = selectedEditions.size && fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const report = { schema: 'paishu-html-visual-qa/v7', generated_at: new Date().toISOString(), decks: { ...(priorReport?.decks || {}) } };
fs.mkdirSync(qaRoot, { recursive: true });

const browser = await chromium.launch({
  headless: true,
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  args: ['--no-sandbox', '--disable-gpu', '--allow-file-access-from-files'],
});

for (const item of cases) {
  const outDir = path.join(qaRoot, item.edition);
  fs.mkdirSync(outDir, { recursive: true });
  const context = await browser.newContext({ viewport: { width: 1920, height: 1080 } });
  const page = await context.newPage();
  const runtimeErrors = [];
  page.on('console', (message) => { if (message.type() === 'error') runtimeErrors.push(`console:${message.text()}`); });
  page.on('pageerror', (error) => runtimeErrors.push(`page:${error.message}`));
  await page.goto(pathToFileURL(path.join(root, item.file)).href, { waitUntil: 'load' });
  await page.waitForTimeout(500);
  const slideCount = await page.locator('.slide').count();
  const bound = await page.locator('.deck').boundingBox();
  const expectedSlides = content.decks[item.edition].slides;
  const missing = [];
  const overflow = [];
  const layouts = [];
  const perSlide = [];
  for (let i = 0; i < slideCount; i += 1) {
    await page.evaluate((index) => window.PAISHU_DECK.show(index), i);
    // Wait beyond the 340 ms slide transition so screenshots evaluate the
    // settled visual state rather than a deliberate in-between fade frame.
    await page.waitForTimeout(420);
    const audit = await page.evaluate((expected) => {
      const slide = document.querySelector('.slide.active');
      const rootRect = slide.getBoundingClientRect();
      const problems = [];
      const nodes = [...slide.querySelectorAll('.slide-header,.slide-body,.cover-frame,.media-split,.media-feature,.slide-footer,table,.editorial-list,.metric-rail,.timeline-grid')];
      for (const node of nodes) {
        const r = node.getBoundingClientRect();
        if (r.left < rootRect.left - 2 || r.top < rootRect.top - 2 || r.right > rootRect.right + 2 || r.bottom > rootRect.bottom + 2) problems.push(`${node.className || node.tagName}:outside`);
        if (!node.matches('.slide-body') && (node.scrollWidth > node.clientWidth + 4 || node.scrollHeight > node.clientHeight + 4)) problems.push(`${node.className || node.tagName}:overflow`);
      }
      const text = slide.innerText.replace(/\s+/g, '');
      return { id: slide.dataset.slideId, layout: slide.dataset.layout, problems, text };
    }, expectedSlides[i] || {});
    const expectedStrings = [expectedSlides[i]?.kicker, expectedSlides[i]?.title, expectedSlides[i]?.claim, ...(expectedSlides[i]?.bullets || []), ...(expectedSlides[i]?.metrics || []).flat(), ...(expectedSlides[i]?.table?.headers || []), ...(expectedSlides[i]?.table?.rows || []).flat()].filter(Boolean);
    const absent = expectedStrings.filter((value) => !audit.text.includes(clean(value)));
    if (audit.problems.length) overflow.push({ slide_id: audit.id, problems: audit.problems });
    if (absent.length) missing.push({ slide_id: audit.id, strings: absent });
    layouts.push(audit.layout);
    perSlide.push({ id: audit.id, layout: audit.layout, overflow: audit.problems, missing: absent });
    await page.locator('.deck').screenshot({ path: path.join(outDir, `slide-${String(i + 1).padStart(2, '0')}.png`) });
  }
  const source = fs.readFileSync(path.join(root, item.file), 'utf8');
  report.decks[item.edition] = {
    file: item.file,
    slide_count: slideCount,
    expected_slide_count: item.count,
    slide_count_checked: slideCount === item.count,
    design_16_9_checked: Boolean(bound) && Math.abs((bound.width / bound.height) - (16 / 9)) < 0.001,
    horizontal_pagination_checked: await page.locator('.slide.active').count() === 1,
    content_integrity_checked: missing.length === 0,
    all_pages_checked: overflow.length === 0 && missing.length === 0 && slideCount === item.count,
    visual_screenshots_checked: fs.readdirSync(outDir).filter((file) => /^slide-\d+\.png$/.test(file)).length === item.count,
    layout_diversity_checked: new Set(layouts).size >= 8,
    unique_layouts: new Set(layouts).size,
    venue_factual_asset_checked: !['A', 'B'].includes(item.edition) || source.includes('04-湛江文化中心-潮流光效.png'),
    wrong_venue_asset_absent: !source.includes('exec-4b8f4e21') && !source.includes('04-venue.png'),
    runtime_errors: runtimeErrors,
    overflow_findings: overflow,
    missing_content: missing,
    per_slide: perSlide,
  };
  await context.close();
}
await browser.close();
report.ok = allCases.every((item) => {
  const deck = report.decks[item.edition];
  return Boolean(deck) && deck.slide_count_checked && deck.design_16_9_checked && deck.horizontal_pagination_checked && deck.content_integrity_checked && deck.all_pages_checked && deck.visual_screenshots_checked && deck.layout_diversity_checked && deck.venue_factual_asset_checked && deck.wrong_venue_asset_absent && deck.runtime_errors.length === 0;
});
fs.writeFileSync(reportPath, JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
