#!/usr/bin/env node

import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const ACTION_MARKERS = [
  'data-paihang-asset-replace',
  'data-paihang-export-poster',
  'data-paihang-export-word',
  'data-paihang-export-md',
  'data-paihang-download-pdf',
  'data-paihang-export-pptx',
  'data-paihang-edit-save'
];

function count(text, value) {
  return text.split(value).length - 1;
}

function requireCondition(condition, message, failures) {
  if (!condition) failures.push(message);
}

async function main() {
  const input = process.argv[2];
  if (!input) throw new Error('usage: validate_editable_html.mjs <input.html>');
  const text = await readFile(resolve(input), 'utf8');
  const failures = [];
  requireCondition(text.includes('data-paihang-edit-mode="<UserName>_HTML_EDIT_MODE_V1"'), 'missing edit-mode marker', failures);
  requireCondition(text.includes('data-paihang-runtime-revision="4"'), 'missing runtime revision 4', failures);
  requireCondition(count(text, '<button type="button" data-paihang-edit-switch') === 1, 'edit switch must appear exactly once', failures);
  for (const marker of ACTION_MARKERS) requireCondition(count(text, `<button type="button" ${marker}`) === 1, `${marker} must appear exactly once`, failures);
  requireCondition(!text.includes('data-paihang-edit-toggle'), 'legacy duplicate edit toggle is forbidden', failures);
  requireCondition(text.includes('data-paihang-asset-restore'), 'restore-original control is required', failures);
  requireCondition(text.includes('data-paihang-export-root'), 'formal export root is required', failures);
  requireCondition(text.includes('id="paihang-ui-system"'), 'self-contained UI system is required', failures);
  requireCondition(text.includes('data-paihang-layout="prose"'), 'layout profile is required', failures);
  requireCondition(text.includes('--paihang-space-8'), 'spacing token system is required', failures);
  requireCondition(text.includes('.paihang-card'), 'component layout system is required', failures);
  requireCondition(text.includes('@media print'), 'print layout rules are required', failures);
  requireCondition(text.includes('prefers-reduced-motion'), 'reduced-motion rules are required', failures);
  requireCondition(text.includes('data-paihang-size-registry'), 'machine-readable size registry is required', failures);
  requireCondition(text.includes('data-paihang-size-request'), 'size route request is required', failures);
  requireCondition(text.includes('data-paihang-size-plan'), 'resolved size plan is required', failures);
  requireCondition(text.includes('<UserName>_SIZE_ROUTER_V1'), 'size profile runtime is required', failures);
  requireCondition(text.includes('paihang-size-plan-set-v1'), 'persisted carrier size-plan set is required', failures);
  requireCondition(text.includes('cleanContentClone'), 'clean content clone is required', failures);
  requireCondition(text.includes("new window.JSZip()"), 'real DOCX ZIP generation is required', failures);
  requireCondition(text.includes("zip.file('[Content_Types].xml'"), 'DOCX [Content_Types].xml generation is required', failures);
  requireCondition(text.includes("zip.folder('word').file('document.xml'"), 'DOCX word/document.xml generation is required', failures);
  requireCondition(text.includes("resolveSizePlan('docx')"), 'DOCX must resolve a size profile', failures);
  requireCondition(text.includes('w:orient="landscape"'), 'DOCX landscape orientation support is required', failures);
  requireCondition(text.includes("pdf.output('blob')"), 'real jsPDF Blob generation is required', failures);
  requireCondition(text.includes("resolveSizePlan('pdf')"), 'PDF must resolve a size profile', failures);
  requireCondition(text.includes("end.includes('%%EOF')"), 'PDF EOF validation is required', failures);
  requireCondition(text.includes('PNG 文件签名无效'), 'PNG signature validation is required', failures);
  requireCondition(text.includes("resolveSizePlan('png')"), 'PNG must resolve a size profile', failures);
  requireCondition(text.includes('canvasForPngPlan'), 'PNG exact-size conversion is required', failures);
  requireCondition(text.includes('data-paihang-pptx-profile="semantic-document-v1"'), 'PPTX profile is required', failures);
  requireCondition(text.includes('<UserName>_PPTX_EXPORT_V1'), 'PPTX export runtime is required', failures);
  requireCondition(text.includes("resolveSizePlan('pptx')"), 'PPTX must resolve a size profile', failures);
  requireCondition(text.includes('api.build(exportRoot(), plan)'), 'PPTX must consume the resolved size plan', failures);
  requireCondition(text.includes('new window.PptxGenJS()'), 'fresh browser PptxGenJS instance is required', failures);
  requireCondition(text.includes("presentation.write({ outputType: 'blob'"), 'inspectable PPTX Blob generation is required', failures);
  requireCondition(text.includes("'ppt/presentation.xml'"), 'PPTX OOXML validation is required', failures);
  requireCondition(text.includes("/<a:t>/"), 'native PPTX text validation is required', failures);
  requireCondition(text.includes('保存可编辑新版 HTML'), 'editable HTML save path is required', failures);
  requireCondition(text.includes('clone.outerHTML'), 'editable HTML must serialize the complete document', failures);
  requireCondition(!text.includes('function buildImagePdf'), 'header-only PDF fallback is forbidden', failures);
  requireCondition(!text.includes("new Blob([html], { type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'"), 'HTML renamed as DOCX is forbidden', failures);
  requireCondition(text.includes('IMAGE_LIMIT = 5 * 1024 * 1024'), 'image budget is required', failures);
  requireCondition(text.includes('VIDEO_LIMIT = 15 * 1024 * 1024'), 'video budget is required', failures);
  requireCondition(text.includes('TOTAL_MEDIA_LIMIT = 25 * 1024 * 1024'), 'cumulative media budget is required', failures);
  requireCondition(text.includes('点击重试'), 'retry UI is required', failures);
  requireCondition(!/src=["']https?:\/\//i.test(text), 'standalone output contains remote script or media references', failures);
  for (const vendor of ['html2canvas', 'jsPDF', 'JSZip', 'PptxGenJS']) requireCondition(text.includes(`data-paihang-vendor="${vendor}"`), `inlined vendor missing: ${vendor}`, failures);
  if (failures.length) {
    process.stderr.write(JSON.stringify({ ok: false, input: resolve(input), failures }, null, 2) + '\n');
    process.exitCode = 1;
    return;
  }
  process.stdout.write(JSON.stringify({ ok: true, input: resolve(input), top_level_control_count: ACTION_MARKERS.length + 1, non_edit_action_count: ACTION_MARKERS.length, edit_switch_count: 1, output_carrier_count: 6, offline_vendor_count: 4, size_runtime: 'paihang-size-route-result-v1' }) + '\n');
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
