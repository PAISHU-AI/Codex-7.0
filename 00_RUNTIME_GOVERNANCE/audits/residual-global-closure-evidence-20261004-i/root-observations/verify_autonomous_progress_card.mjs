import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('/Users/hinchamtsang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const root = '/Users/hinchamtsang/GPT Codex PAISHU HONE ';
const out = path.join(root, '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations');
const fragment = '/Users/hinchamtsang/.codex/visualizations/2026/09/30/01a0f093-4713-7721-8a02-b86eef0dbc61/paishu-autonomous-remainder-verified.html';
const temp = await fs.mkdtemp(path.join(os.tmpdir(), 'paishu-card-qa-autonomous-'));
let browser;
try {
  const preview = path.join(temp, 'preview.html');
  execFileSync('/opt/homebrew/bin/python3', ['-B', '/Users/hinchamtsang/.codex/plugins/cache/openai-bundled/visualize/1.0.46/skills/visualize/scripts/render.py', fragment, preview]);
  browser = await chromium.launch({headless: true, executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', args: ['--disable-background-networking']});
  const rows = [];
  for (const width of [736, 320]) {
    for (const colorScheme of ['light', 'dark']) {
      const context = await browser.newContext({viewport: {width, height: 520}, colorScheme});
      const page = await context.newPage();
      await page.goto('file://' + preview);
      const frame = page.frameLocator('iframe');
      await frame.locator('#pp-percent').waitFor();
      const percent = await frame.locator('#pp-percent').innerText();
      assert.equal(percent, '70');
      assert((await frame.locator('.pp-root').innerText()).includes('39条已对照；6条历史覆盖；9接口已调用'));
      const roleText = await frame.locator('.pv7-roles').innerText();
      assert(roleText.includes('刘亦菲') && roleText.includes('治理专家吉恩'));
      const style = await frame.locator('.pp-window').evaluate(el => ({
        radius: getComputedStyle(el).borderRadius,
        background: getComputedStyle(el).backgroundColor,
        rootOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
        cardWidth: el.getBoundingClientRect().width,
        viewportWidth: document.documentElement.clientWidth,
      }));
      assert.equal(style.radius, '24px');
      assert.equal(style.rootOverflow, false);
      assert(style.cardWidth <= style.viewportWidth);
      const name = `AUTONOMOUS-VERIFIED-CARD-${width}-${colorScheme}.png`;
      await page.screenshot({path: path.join(out, name), fullPage: true});
      rows.push({width, colorScheme, percent, ...style, screenshot: name});
      await context.close();
    }
  }
  const result = {schema: 'paishu/autonomous-card-render-qa-v1', actual_headless_Chrome_render: true, fresh_browser_no_user_profile: true, exact_canonical_fragment: true, cases: rows, native_Codex_visibility_proven: false};
  await fs.writeFile(path.join(out, 'ROOT-AUTONOMOUS-VERIFIED-CARD-RENDER-QA.json'), JSON.stringify(result, null, 2) + '\n', {flag: 'wx'});
  process.stdout.write(JSON.stringify(result));
} finally {
  if (browser) await browser.close();
  await fs.rm(temp, {recursive: true, force: true});
}
