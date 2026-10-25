#!/usr/bin/env node

import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const SKILL_ROOT = resolve(SCRIPT_DIR, '..');
const TEMPLATE = resolve(SKILL_ROOT, 'references/html-edit-mode-module.html');
const MANIFEST = resolve(SKILL_ROOT, 'assets/html-editorial/vendor-manifest.json');

function sha256(bytes) {
  return createHash('sha256').update(bytes).digest('hex');
}

function inlineScript(source, name, version, digest) {
  const safe = source.replaceAll('</script', '<\\/script');
  return `<script data-paishu-vendor="${name}" data-version="${version}" data-sha256="${digest}">\n${safe}\n</script>`;
}

async function main() {
  const output = process.argv[2];
  if (!output) throw new Error('usage: build_html_editorial_delivery.mjs <output.html>');
  const manifest = JSON.parse(await readFile(MANIFEST, 'utf8'));
  if (manifest.schema_version !== 'paishu-html-editorial/vendor-manifest-v1') throw new Error('vendor manifest schema mismatch');
  let html = await readFile(TEMPLATE, 'utf8');
  const markerByName = {
    html2canvas: '<!-- PAISHU_VENDOR_HTML2CANVAS -->',
    jsPDF: '<!-- PAISHU_VENDOR_JSPDF -->',
    JSZip: '<!-- PAISHU_VENDOR_JSZIP -->'
  };
  for (const item of manifest.libraries) {
    const marker = markerByName[item.name];
    if (!marker || !html.includes(marker)) throw new Error(`missing template marker for ${item.name}`);
    const filePath = resolve(SKILL_ROOT, 'assets/html-editorial', item.file);
    const licensePath = resolve(SKILL_ROOT, 'assets/html-editorial', item.license_file);
    const [bytes, licenseBytes] = await Promise.all([readFile(filePath), readFile(licensePath)]);
    if (sha256(bytes) !== item.sha256) throw new Error(`vendor hash mismatch: ${item.name}`);
    if (sha256(licenseBytes) !== item.license_sha256) throw new Error(`license hash mismatch: ${item.name}`);
    html = html.replace(marker, inlineScript(bytes.toString('utf8'), item.name, item.version, item.sha256));
  }
  if (/PAISHU_VENDOR_(HTML2CANVAS|JSPDF|JSZIP)/.test(html)) throw new Error('unresolved vendor marker');
  await writeFile(resolve(output), html, 'utf8');
  process.stdout.write(JSON.stringify({ ok: true, output: resolve(output), bytes: Buffer.byteLength(html), sha256: sha256(Buffer.from(html)) }) + '\n');
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
