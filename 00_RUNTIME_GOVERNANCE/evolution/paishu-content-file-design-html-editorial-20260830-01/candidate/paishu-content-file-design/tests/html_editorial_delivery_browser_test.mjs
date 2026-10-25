#!/usr/bin/env node

import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PAISHU_PLAYWRIGHT_PATH || 'playwright');

const TEST_DIR = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(TEST_DIR, '..');
const fixture = resolve(process.argv[2]);
const evidence = resolve(process.argv[3]);
await mkdir(evidence, { recursive: true });

const browser = await chromium.launch({
  headless: true,
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  args: ['--allow-file-access-from-files']
});
const page = await browser.newPage({ viewport: { width: 1440, height: 1200 }, acceptDownloads: true });
const consoleErrors = [];
page.on('console', (message) => { if (message.type() === 'error' || message.type() === 'warning') consoleErrors.push(`${message.type()}: ${message.text()}`); });
page.on('pageerror', (error) => consoleErrors.push(`pageerror: ${error.message}`));

async function clickAndSave(selector, filename) {
  const [download] = await Promise.all([page.waitForEvent('download'), page.click(selector)]);
  const target = resolve(evidence, filename);
  await download.saveAs(target);
  return target;
}

try {
  await page.goto(pathToFileURL(fixture).href, { waitUntil: 'load' });
  await page.waitForTimeout(1000);
  const dependencyTypes = await page.evaluate(() => ({
    html2canvas: typeof window.html2canvas,
    jspdf: typeof window.jspdf?.jsPDF,
    jszip: typeof window.JSZip
  }));
  assert.deepEqual(dependencyTypes, { html2canvas: 'function', jspdf: 'function', jszip: 'function' }, `offline dependency globals invalid: ${JSON.stringify(dependencyTypes)}\n${consoleErrors.join('\n')}`);
  assert.equal(await page.locator('[data-paishu-edit-switch]').count(), 1);
  assert.equal(await page.locator('[data-paishu-editor-actions] > button').count(), 6);
  await page.click('[data-paishu-edit-switch]');
  await page.locator('[data-paishu-field-id="title"]').fill('浏览器真实链路验证标题');
  assert.equal(await page.locator('[data-paishu-field-id="title"]').textContent(), '浏览器真实链路验证标题');

  const originalSrc = await page.locator('[data-paishu-replaceable-asset]').getAttribute('src');
  await page.click('[data-paishu-asset-replace]');
  const fileChooserPromise = page.waitForEvent('filechooser');
  await page.click('[data-paishu-asset-choose]');
  const chooser = await fileChooserPromise;
  const tinyPng = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2mVQAAAAASUVORK5CYII=', 'base64');
  await chooser.setFiles({ name: 'tiny.png', mimeType: 'image/png', buffer: tinyPng });
  await page.waitForFunction(() => document.querySelector('[data-paishu-replaceable-asset]')?.dataset.paishuFilename === 'tiny.png');
  assert.match(await page.locator('[data-paishu-replaceable-asset]').getAttribute('src'), /^data:image\/png;base64,/);
  await page.click('[data-paishu-asset-restore]');
  assert.equal(await page.locator('[data-paishu-replaceable-asset]').getAttribute('src'), originalSrc);
  await page.click('[data-paishu-asset-close]');

  const outputs = {};
  outputs.docx = await clickAndSave('[data-paishu-export-word]', 'browser-export.docx');
  outputs.md = await clickAndSave('[data-paishu-export-md]', 'browser-export.md');
  outputs.png = await clickAndSave('[data-paishu-export-poster]', 'browser-export.png');
  outputs.pdf = await clickAndSave('[data-paishu-download-pdf]', 'browser-export.pdf');
  outputs.html = await clickAndSave('[data-paishu-edit-save]', 'browser-export.html');
  await page.screenshot({ path: resolve(evidence, 'browser-page.png'), fullPage: true });

  const markdown = await readFile(outputs.md, 'utf8');
  assert.match(markdown, /浏览器真实链路验证标题/);
  const savedHtml = await readFile(outputs.html, 'utf8');
  assert.match(savedHtml, /浏览器真实链路验证标题/);
  assert.match(savedHtml, /data-paishu-edit-switch/);
  assert.match(savedHtml, /data-paishu-vendor="html2canvas"/);
  assert.equal(consoleErrors.length, 0, consoleErrors.join('\n'));
  const result = { ok: true, fixture, evidence, outputs, console_errors: consoleErrors };
  await writeFile(resolve(evidence, 'browser-test-result.json'), JSON.stringify(result, null, 2) + '\n', 'utf8');
  process.stdout.write(JSON.stringify(result) + '\n');
} finally {
  await browser.close();
}
