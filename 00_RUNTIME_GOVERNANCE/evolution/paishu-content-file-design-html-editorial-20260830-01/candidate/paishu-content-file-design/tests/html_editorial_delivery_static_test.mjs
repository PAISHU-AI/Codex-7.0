#!/usr/bin/env node

import assert from 'node:assert/strict';
import { mkdtemp, readFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const TEST_DIR = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(TEST_DIR, '..');
const temp = await mkdtemp(resolve(tmpdir(), 'paishu-html-editorial-'));
const output = resolve(temp, 'fixture.html');

const build = spawnSync(process.execPath, [resolve(ROOT, 'scripts/build_html_editorial_delivery.mjs'), output], { encoding: 'utf8' });
assert.equal(build.status, 0, build.stderr || build.stdout);
const validate = spawnSync(process.execPath, [resolve(ROOT, 'scripts/validate_html_editorial_delivery.mjs'), output], { encoding: 'utf8' });
assert.equal(validate.status, 0, validate.stderr || validate.stdout);
const html = await readFile(output, 'utf8');
assert.equal((html.match(/<button type="button" data-paishu-edit-switch/g) || []).length, 1);
assert.equal((html.match(/data-paishu-editor-actions/g) || []).length >= 2, true);
assert.equal(html.includes('buildImagePdf'), false);
assert.equal(html.includes('PAISHU_VENDOR_HTML2CANVAS'), false);
assert.equal(html.includes('data-paishu-vendor="html2canvas"'), true);
assert.equal(html.includes('data-paishu-vendor="jsPDF"'), true);
assert.equal(html.includes('data-paishu-vendor="JSZip"'), true);
process.stdout.write(JSON.stringify({ ok: true, fixture: output, bytes: Buffer.byteLength(html) }) + '\n');
