#!/usr/bin/env node

import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SCRIPT_DIR = dirname(fileURLToPath(import.meta.url));
const SKILL_ROOT = resolve(SCRIPT_DIR, '..');
const TEMPLATE = resolve(SKILL_ROOT, 'assets/template.html');
const MANIFEST = resolve(SKILL_ROOT, 'assets/html-editorial/vendor-manifest.json');
const PPTX_RUNTIME = resolve(SKILL_ROOT, 'assets/html-editorial/pptx-export-runtime.js');
const UI_SYSTEM = resolve(SKILL_ROOT, 'assets/html-editorial/ui-system.css');
const SIZE_REGISTRY = resolve(SKILL_ROOT, 'references/size-profile-registry.json');
const SIZE_RUNTIME = resolve(SKILL_ROOT, 'assets/html-editorial/size-profile-runtime.js');
const SIZE_CARRIERS = ['pdf', 'docx', 'print_html', 'pptx', 'web_deck', 'png', 'ui', 'html'];

function sha256(bytes) {
  return createHash('sha256').update(bytes).digest('hex');
}

function inlineScript(source, name, version, digest) {
  const safe = source.replaceAll('</script', '<\\/script');
  return `<script data-paihang-vendor="${name}" data-version="${version}" data-sha256="${digest}">\n${safe}\n</script>`;
}

function safeJson(value) {
  return JSON.stringify(value).replaceAll('<', '\\u003c');
}

function parseArgs(argv) {
  const output = argv[0];
  if (!output) throw new Error('usage: build_editable_html.mjs <output.html> [--intent <intent>] [--orientation auto|portrait|landscape] [--size-profile <id>] [--carrier-profile <carrier=id>] [--size-request-file <request.json>]');
  const request = {
    schema: 'paihang-size-route-request-v1',
    carrier: null,
    intent: 'report',
    orientation: 'auto',
    size_profile: 'auto',
    carrier_profiles: {},
    target_platform: null,
    content_metrics: {},
    overrides: {}
  };
  let requestFile = null;
  for (let index = 1; index < argv.length; index += 1) {
    const flag = argv[index];
    const value = argv[index + 1];
    if (['--intent', '--orientation', '--size-profile', '--carrier-profile', '--size-request-file'].includes(flag) && !value) throw new Error(`${flag} requires a value`);
    if (flag === '--intent') { request.intent = value; index += 1; }
    else if (flag === '--orientation') { request.orientation = value; index += 1; }
    else if (flag === '--size-profile') { request.size_profile = value; index += 1; }
    else if (flag === '--size-request-file') { requestFile = resolve(value); index += 1; }
    else if (flag === '--carrier-profile') {
      const separator = value.indexOf('=');
      if (separator <= 0 || separator === value.length - 1) throw new Error('--carrier-profile expects carrier=profile_id');
      request.carrier_profiles[value.slice(0, separator)] = value.slice(separator + 1);
      index += 1;
    } else throw new Error(`unsupported argument: ${flag}`);
  }
  return { output: resolve(output), request, requestFile };
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const manifest = JSON.parse(await readFile(MANIFEST, 'utf8'));
  if (manifest.schema_version !== 'paihang-html-editorial/vendor-manifest-v1') throw new Error('vendor manifest schema mismatch');
  const registry = JSON.parse(await readFile(SIZE_REGISTRY, 'utf8'));
  await import(`${pathToFileURL(SIZE_RUNTIME).href}?build=${Date.now()}`);
  const sizeRouter = globalThis.<UserName>_SIZE_ROUTER_V1;
  if (!sizeRouter || typeof sizeRouter.resolve !== 'function') throw new Error('size profile runtime did not initialize');
  const request = sizeRouter.normalizeRequest(args.requestFile ? JSON.parse(await readFile(args.requestFile, 'utf8')) : args.request);
  const resolvedPlans = Object.fromEntries(SIZE_CARRIERS.map((carrier) => [carrier, sizeRouter.resolve(request, carrier, registry)]));
  let html = await readFile(TEMPLATE, 'utf8');
  const markerByName = {
    html2canvas: '<!-- <UserName>_VENDOR_HTML2CANVAS -->',
    jsPDF: '<!-- <UserName>_VENDOR_JSPDF -->',
    JSZip: '<!-- <UserName>_VENDOR_JSZIP -->',
    PptxGenJS: '<!-- <UserName>_VENDOR_PPTXGENJS -->'
  };
  for (const item of manifest.libraries) {
    const marker = markerByName[item.name];
    if (!marker || !html.includes(marker)) throw new Error(`missing template marker for ${item.name}`);
    const filePath = resolve(SKILL_ROOT, 'assets/html-editorial', item.file);
    const licensePath = resolve(SKILL_ROOT, 'assets/html-editorial', item.license_file);
    const [bytes, licenseBytes] = await Promise.all([readFile(filePath), readFile(licensePath)]);
    if (sha256(bytes) !== item.sha256) throw new Error(`vendor hash mismatch: ${item.name}`);
    if (sha256(licenseBytes) !== item.license_sha256) throw new Error(`license hash mismatch: ${item.name}`);
    html = html.replace(marker, () => inlineScript(bytes.toString('utf8'), item.name, item.version, item.sha256));
  }
  const pptxRuntime = (await readFile(PPTX_RUNTIME, 'utf8')).replaceAll('</script', '<\\/script');
  const pptxRuntimeMarker = '<!-- <UserName>_PPTX_RUNTIME -->';
  if (!html.includes(pptxRuntimeMarker)) throw new Error('missing PPTX runtime marker');
  html = html.replace(pptxRuntimeMarker, () => `<script id="paihang-pptx-export-runtime">\n${pptxRuntime}\n</script>`);
  const uiSystem = await readFile(UI_SYSTEM, 'utf8');
  const uiMarker = '<!-- <UserName>_UI_SYSTEM -->';
  if (!html.includes(uiMarker)) throw new Error('missing UI system marker');
  html = html.replace(uiMarker, () => `<style id="paihang-ui-system">\n${uiSystem}\n</style>`);
  const sizeRuntime = (await readFile(SIZE_RUNTIME, 'utf8')).replaceAll('</script', '<\\/script');
  const sizeRuntimeMarker = '<!-- <UserName>_SIZE_RUNTIME -->';
  if (!html.includes(sizeRuntimeMarker)) throw new Error('missing size runtime marker');
  html = html.replace(sizeRuntimeMarker, () => `<script type="application/json" data-paihang-size-registry>${safeJson(registry)}</script>\n<script id="paihang-size-profile-runtime">\n${sizeRuntime}\n</script>`);
  const sizeRequestMarker = '<!-- <UserName>_SIZE_REQUEST -->';
  const sizePlanMarker = '<!-- <UserName>_SIZE_PLAN -->';
  if (!html.includes(sizeRequestMarker) || !html.includes(sizePlanMarker)) throw new Error('missing size request or plan marker');
  html = html.replace(sizeRequestMarker, () => `<script type="application/json" data-paihang-size-request>${safeJson(request)}</script>`);
  html = html.replace(sizePlanMarker, () => `<script type="application/json" data-paihang-size-plan>${safeJson({ schema: 'paihang-size-plan-set-v1', current_carrier: 'html', plans: resolvedPlans })}</script>`);
  if (/<UserName>_VENDOR_(HTML2CANVAS|JSPDF|JSZIP|PPTXGENJS)/.test(html)) throw new Error('unresolved vendor marker');
  if (html.includes('<UserName>_PPTX_RUNTIME')) throw new Error('unresolved PPTX runtime marker');
  if (html.includes('<UserName>_UI_SYSTEM')) throw new Error('unresolved UI system marker');
  if (html.includes('<UserName>_SIZE_RUNTIME') || html.includes('<UserName>_SIZE_REQUEST') || html.includes('<UserName>_SIZE_PLAN')) throw new Error('unresolved size marker');
  await writeFile(args.output, html, 'utf8');
  process.stdout.write(JSON.stringify({ ok: true, output: args.output, bytes: Buffer.byteLength(html), sha256: sha256(Buffer.from(html)), resolved_profiles: Object.fromEntries(Object.entries(resolvedPlans).map(([carrier, plan]) => [carrier, plan.profile_id])) }) + '\n');
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
