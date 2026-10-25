#!/usr/bin/env node

import assert from 'node:assert/strict';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.<UserName>_PLAYWRIGHT_PATH || 'playwright');

const TEST_DIR = dirname(fileURLToPath(import.meta.url));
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
const remoteRequests = [];
page.on('console', (message) => { if (message.type() === 'error' || message.type() === 'warning') consoleErrors.push(`${message.type()}: ${message.text()}`); });
page.on('pageerror', (error) => consoleErrors.push(`pageerror: ${error.message}`));
page.on('request', (request) => { if (/^https?:/i.test(request.url())) remoteRequests.push(request.url()); });

async function clickAndSave(targetPage, selector, filename) {
  const [download] = await Promise.all([targetPage.waitForEvent('download'), targetPage.click(selector)]);
  const target = resolve(evidence, filename);
  await download.saveAs(target);
  return target;
}

try {
  await page.goto(pathToFileURL(fixture).href, { waitUntil: 'load' });
  await page.waitForTimeout(1000);
  assert.deepEqual(await page.evaluate(() => ({
    html2canvas: typeof window.html2canvas,
    jspdf: typeof window.jspdf?.jsPDF,
    jszip: typeof window.JSZip,
    pptxgenjs: typeof window.PptxGenJS,
    sizeRouter: typeof window.<UserName>_SIZE_ROUTER_V1?.resolveEmbedded
  })), { html2canvas: 'function', jspdf: 'function', jszip: 'function', pptxgenjs: 'function', sizeRouter: 'function' });
  assert.equal(await page.locator('[data-paihang-edit-switch]').count(), 1);
  assert.equal(await page.locator('[data-paihang-editor-actions] > button').count(), 8);
  assert.deepEqual(await page.evaluate(() => {
    const root = document.querySelector('[data-paihang-export-root]');
    const style = getComputedStyle(root);
    return {
      h1: root.querySelectorAll('h1').length,
      horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth,
      layout: root.dataset.paihangLayout,
      pptxProfile: root.dataset.paihangPptxProfile,
      bodyFontSize: style.fontSize,
      bodyLineHeight: style.lineHeight
    };
  }), {
    h1: 1,
    horizontalOverflow: false,
    layout: 'prose',
    pptxProfile: 'semantic-document-v1',
    bodyFontSize: '16px',
    bodyLineHeight: '27.2px'
  });
  const sizeState = await page.evaluate(() => {
    const root = document.querySelector('[data-paihang-export-root]');
    const planSet = JSON.parse(document.querySelector('[data-paihang-size-plan]')?.textContent || '{}');
    return { rootProfile: root?.dataset.paihangSizeProfile || null, rootOrientation: root?.dataset.paihangOrientation || null, htmlPlanProfile: planSet.plans?.html?.profile_id || null, schema: planSet.schema || null };
  });
  assert.equal(sizeState.schema, 'paihang-size-plan-set-v1');
  assert.equal(sizeState.rootProfile, sizeState.htmlPlanProfile);

  await page.click('[data-paihang-edit-switch]');
  await page.locator('[data-paihang-field-id="title"]').fill('浏览器真实链路验证标题');
  assert.equal(await page.locator('[data-paihang-field-id="title"]').textContent(), '浏览器真实链路验证标题');

  const originalSrc = await page.locator('[data-paihang-replaceable-asset]').getAttribute('src');
  await page.click('[data-paihang-asset-replace]');
  const fileChooserPromise = page.waitForEvent('filechooser');
  await page.click('[data-paihang-asset-choose]');
  const chooser = await fileChooserPromise;
  const replacementSvg = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675"><rect width="1200" height="675" fill="#dbeafe"/><circle cx="600" cy="300" r="140" fill="#2563eb"/><text x="600" y="560" text-anchor="middle" font-size="64" font-family="Arial" fill="#1e3a8a">Replacement media</text></svg>');
  await chooser.setFiles({ name: 'replacement.svg', mimeType: 'image/svg+xml', buffer: replacementSvg });
  await page.waitForTimeout(750);
  const replaceState = await page.evaluate(() => {
    const image = document.querySelector('[data-paihang-replaceable-asset]');
    return { filename: image?.dataset.paihangFilename || null, naturalWidth: image?.naturalWidth || 0, status: document.querySelector('[data-paihang-status]')?.textContent || '' };
  });
  assert.equal(replaceState.filename, 'replacement.svg', JSON.stringify(replaceState));
  assert.ok(replaceState.naturalWidth > 0, JSON.stringify(replaceState));
  assert.match(await page.locator('[data-paihang-replaceable-asset]').getAttribute('src'), /^data:image\/svg\+xml;base64,/);

  const outputs = {};
  outputs.pptx = await clickAndSave(page, '[data-paihang-export-pptx]', 'browser-export.pptx');
  await page.click('[data-paihang-asset-restore]');
  assert.equal(await page.locator('[data-paihang-replaceable-asset]').getAttribute('src'), originalSrc);
  await page.click('[data-paihang-asset-close]');

  outputs.docx = await clickAndSave(page, '[data-paihang-export-word]', 'browser-export.docx');
  outputs.md = await clickAndSave(page, '[data-paihang-export-md]', 'browser-export.md');
  outputs.png = await clickAndSave(page, '[data-paihang-export-poster]', 'browser-export.png');
  outputs.pdf = await clickAndSave(page, '[data-paihang-download-pdf]', 'browser-export.pdf');
  outputs.html = await clickAndSave(page, '[data-paihang-edit-save]', 'browser-export.html');
  await page.screenshot({ path: resolve(evidence, 'browser-page.png'), fullPage: true });

  const mobile = await browser.newPage({ viewport: { width: 375, height: 812 } });
  const mobileErrors = [];
  const mobileRemoteRequests = [];
  mobile.on('console', (message) => { if (message.type() === 'error' || message.type() === 'warning') mobileErrors.push(`${message.type()}: ${message.text()}`); });
  mobile.on('pageerror', (error) => mobileErrors.push(`pageerror: ${error.message}`));
  mobile.on('request', (request) => { if (/^https?:/i.test(request.url())) mobileRemoteRequests.push(request.url()); });
  await mobile.goto(pathToFileURL(fixture).href, { waitUntil: 'load' });
  await mobile.waitForTimeout(300);
  assert.deepEqual(await mobile.evaluate(() => ({
    controls: document.querySelectorAll('[data-paihang-editor-actions] > button').length,
    h1: document.querySelectorAll('[data-paihang-export-root] h1').length,
    horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth
  })), { controls: 8, h1: 1, horizontalOverflow: false });
  assert.equal(mobileErrors.length, 0, mobileErrors.join('\n'));
  assert.equal(mobileRemoteRequests.length, 0, mobileRemoteRequests.join('\n'));
  await mobile.screenshot({ path: resolve(evidence, 'browser-page-mobile.png'), fullPage: true });
  await mobile.close();

  assert.match(await readFile(outputs.md, 'utf8'), /浏览器真实链路验证标题/);
  const savedHtml = await readFile(outputs.html, 'utf8');
  assert.match(savedHtml, /浏览器真实链路验证标题/);
  assert.match(savedHtml, /data-paihang-edit-switch/);
  assert.match(savedHtml, /data-paihang-vendor="PptxGenJS"/);
  assert.match(savedHtml, /data-paihang-size-registry/);
  assert.match(savedHtml, /data-paihang-size-request/);
  assert.match(savedHtml, /data-paihang-size-plan/);

  const reopened = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  const reopenedErrors = [];
  const reopenedRemoteRequests = [];
  reopened.on('console', (message) => { if (message.type() === 'error' || message.type() === 'warning') reopenedErrors.push(`${message.type()}: ${message.text()}`); });
  reopened.on('pageerror', (error) => reopenedErrors.push(`pageerror: ${error.message}`));
  reopened.on('request', (request) => { if (/^https?:/i.test(request.url())) reopenedRemoteRequests.push(request.url()); });
  await reopened.goto(pathToFileURL(outputs.html).href, { waitUntil: 'load' });
  await reopened.waitForTimeout(500);
  assert.deepEqual(await reopened.evaluate(() => ({
    title: document.querySelector('[data-paihang-field-id="title"]')?.textContent,
    controls: document.querySelectorAll('[data-paihang-editor-actions] > button').length,
    html2canvas: typeof window.html2canvas,
    jspdf: typeof window.jspdf?.jsPDF,
    jszip: typeof window.JSZip,
    pptxgenjs: typeof window.PptxGenJS,
    sizeRouter: typeof window.<UserName>_SIZE_ROUTER_V1?.resolveEmbedded
  })), {
    title: '浏览器真实链路验证标题',
    controls: 8,
    html2canvas: 'function',
    jspdf: 'function',
    jszip: 'function',
    pptxgenjs: 'function',
    sizeRouter: 'function'
  });
  outputs.reopened_pptx = await clickAndSave(reopened, '[data-paihang-export-pptx]', 'browser-export-reopened.pptx');
  assert.equal(reopenedErrors.length, 0, reopenedErrors.join('\n'));
  assert.equal(reopenedRemoteRequests.length, 0, reopenedRemoteRequests.join('\n'));
  await reopened.close();

  assert.equal(consoleErrors.length, 0, consoleErrors.join('\n'));
  assert.equal(remoteRequests.length, 0, remoteRequests.join('\n'));
  const result = { ok: true, fixture, evidence, outputs, console_errors: consoleErrors, remote_requests: remoteRequests, saved_html_offline_reopen: true, mobile_layout_pass: true, size_state: sizeState };
  await writeFile(resolve(evidence, 'browser-test-result.json'), JSON.stringify(result, null, 2) + '\n', 'utf8');
  process.stdout.write(JSON.stringify(result) + '\n');
} finally {
  await browser.close();
}
