import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const qaDir = path.join(root, 'QA', 'html');
fs.mkdirSync(qaDir, { recursive: true });
const sourcePath = path.join(root, '内容源', 'master-content.json');
const sourceText = fs.readFileSync(sourcePath, 'utf8');
const content = JSON.parse(sourceText);
const sha256 = (value) => crypto.createHash('sha256').update(value).digest('hex');
const esc = (value = '') => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');

const configs = {
  A: 'A_内部股东长期化与资源协同决策方案_v7.0.html',
  B: 'B_湛江文化中心联合共建与年度运营合作方案_v7.0.html',
  C: 'C_战略出资与年度共建伙伴方案_v7.0.html',
};

function slideStrings(slide) {
  const sourceLabels = (slide.source_ids || []).map((id) => `${id} ${content.sources[id]?.label || id}`);
  return [
    slide.kicker,
    slide.title,
    slide.claim,
    ...(slide.bullets || []),
    ...(slide.metrics || []).flat(),
    ...(slide.table?.headers || []),
    ...(slide.table?.rows || []).flat(),
    ...(sourceLabels.length ? sourceLabels : ['内部策划口径｜数据、价格、容量与执行边界以正式核验为准']),
  ].filter(Boolean).map(String);
}

const sendManifestPath = path.join(root, 'Kimi视觉提升', 'kimi-external-send-manifest.json');
const sendManifest = fs.existsSync(sendManifestPath) ? JSON.parse(fs.readFileSync(sendManifestPath, 'utf8')) : null;
const report = {
  schema: 'zj2027-abc-content-lock-qa/v7',
  generated_at: new Date().toISOString(),
  canonical_content: {
    source: '内容源/master-content.json',
    sha256: sha256(sourceText),
    external_send_authorized: sendManifest?.full_content_authorized_by_user === true,
    external_send_hash_matches: sendManifest?.content_sha256 === sha256(sourceText),
  },
  decks: {},
};

for (const [edition, filename] of Object.entries(configs)) {
  const output = path.join(root, filename);
  const slides = content.decks[edition].slides;
  const result = { file: filename, expected_slides: slides.length, html_exists: fs.existsSync(output) };
  if (result.html_exists) {
    const html = fs.readFileSync(output, 'utf8');
    const ids = [...html.matchAll(/data-slide-id="([^"]+)"/g)].map((match) => match[1]);
    const expectedIds = slides.map((slide) => slide.id);
    const expectedStrings = slides.flatMap(slideStrings);
    const missing = expectedStrings.filter((value) => !html.includes(esc(value)));
    result.actual_slides = ids.length;
    result.slide_order_matches = JSON.stringify(ids) === JSON.stringify(expectedIds);
    result.visible_source_string_count = expectedStrings.length;
    result.missing_visible_source_strings = missing;
    result.all_visible_source_text_present = missing.length === 0;
    result.version_marker_v7_present = html.includes('v7.0');
    result.stale_v5_marker_absent = !html.includes('v5.0');
  }
  report.decks[edition] = result;
}

report.pass = report.canonical_content.external_send_authorized
  && report.canonical_content.external_send_hash_matches
  && Object.values(report.decks).every((deck) => deck.html_exists && deck.actual_slides === deck.expected_slides && deck.slide_order_matches && deck.all_visible_source_text_present && deck.version_marker_v7_present && deck.stale_v5_marker_absent);

fs.writeFileSync(path.join(qaDir, 'content-lock-report.json'), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
