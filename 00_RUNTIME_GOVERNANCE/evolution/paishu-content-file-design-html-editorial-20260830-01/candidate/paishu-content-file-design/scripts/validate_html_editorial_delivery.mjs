#!/usr/bin/env node

import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const ACTION_MARKERS = [
  'data-paishu-asset-replace',
  'data-paishu-export-poster',
  'data-paishu-export-word',
  'data-paishu-export-md',
  'data-paishu-download-pdf',
  'data-paishu-edit-save'
];

function count(text, value) {
  return text.split(value).length - 1;
}

function requireCondition(condition, message, failures) {
  if (!condition) failures.push(message);
}

async function main() {
  const input = process.argv[2];
  if (!input) throw new Error('usage: validate_html_editorial_delivery.mjs <input.html>');
  const text = await readFile(resolve(input), 'utf8');
  const failures = [];
  requireCondition(text.includes('data-paishu-edit-mode="PAISHU_HTML_EDIT_MODE_V1"'), 'missing edit-mode marker', failures);
  requireCondition(text.includes('data-paishu-runtime-revision="2"'), 'missing runtime revision 2', failures);
  requireCondition(count(text, '<button type="button" data-paishu-edit-switch') === 1, 'edit switch must appear exactly once', failures);
  for (const marker of ACTION_MARKERS) requireCondition(count(text, `<button type="button" ${marker}`) === 1, `${marker} must appear exactly once`, failures);
  requireCondition(!text.includes('data-paishu-edit-toggle'), 'legacy duplicate edit toggle is forbidden', failures);
  requireCondition(text.includes('data-paishu-asset-restore'), 'restore-original control is required', failures);
  requireCondition(text.includes('data-paishu-export-root'), 'formal export root is required', failures);
  requireCondition(text.includes('cleanContentClone'), 'clean content clone is required', failures);
  requireCondition(text.includes("new window.JSZip()"), 'real DOCX ZIP generation is required', failures);
  requireCondition(text.includes("zip.file('[Content_Types].xml'"), 'DOCX [Content_Types].xml generation is required', failures);
  requireCondition(text.includes("zip.folder('word').file('document.xml'"), 'DOCX word/document.xml generation is required', failures);
  requireCondition(text.includes("pdf.output('blob')"), 'real jsPDF Blob generation is required', failures);
  requireCondition(text.includes("end.includes('%%EOF')"), 'PDF EOF validation is required', failures);
  requireCondition(text.includes('PNG 文件签名无效'), 'PNG signature validation is required', failures);
  requireCondition(text.includes('保存可编辑新版 HTML'), 'editable HTML save path is required', failures);
  requireCondition(text.includes('clone.outerHTML'), 'editable HTML must serialize the complete document', failures);
  requireCondition(!text.includes('function buildImagePdf'), 'header-only PDF fallback is forbidden', failures);
  requireCondition(!text.includes("new Blob([html], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'"), 'HTML renamed as DOCX is forbidden', failures);
  requireCondition(text.includes('IMAGE_LIMIT = 5 * 1024 * 1024'), 'image budget is required', failures);
  requireCondition(text.includes('VIDEO_LIMIT = 15 * 1024 * 1024'), 'video budget is required', failures);
  requireCondition(text.includes('TOTAL_MEDIA_LIMIT = 25 * 1024 * 1024'), 'cumulative media budget is required', failures);
  requireCondition(text.includes('点击重试'), 'retry UI is required', failures);
  requireCondition(!/src=["']https?:\/\//i.test(text), 'standalone output contains remote script or media references', failures);
  for (const vendor of ['html2canvas', 'jsPDF', 'JSZip']) requireCondition(text.includes(`data-paishu-vendor="${vendor}"`), `inlined vendor missing: ${vendor}`, failures);
  if (failures.length) {
    process.stderr.write(JSON.stringify({ ok: false, input: resolve(input), failures }, null, 2) + '\n');
    process.exitCode = 1;
    return;
  }
  process.stdout.write(JSON.stringify({ ok: true, input: resolve(input), top_level_action_count: ACTION_MARKERS.length, edit_switch_count: 1, offline_vendor_count: 3 }) + '\n');
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
