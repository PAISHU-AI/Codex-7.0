import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const visualDir = path.join(root, 'Kimi视觉提升');
const promptPath = path.join(visualDir, 'kimi-v7-full-content-visual-only.prompt.md');
const outputPath = path.join(visualDir, 'kimi-k3-visual-upgrade-v7.json');
const rawPath = path.join(visualDir, 'kimi-k3-visual-upgrade-v7.raw.txt');
const prompt = fs.readFileSync(promptPath, 'utf8');
const result = spawnSync('/Users/hinchamtsang/.kimi-code/bin/kimi', [
  '--model', 'kimi-code/k3-256k',
  '--prompt', prompt,
], { encoding: 'utf8', maxBuffer: 30 * 1024 * 1024, timeout: 240000 });

if (result.error) throw result.error;
if (result.status !== 0) {
  fs.writeFileSync(rawPath, `${result.stdout || ''}\n${result.stderr || ''}`, 'utf8');
  throw new Error(`Kimi exited with status ${result.status}: ${(result.stderr || '').slice(0, 1000)}`);
}

const raw = (result.stdout || '').trim();
fs.writeFileSync(rawPath, raw, 'utf8');
const stripped = raw.replace(/^```json\s*/i, '').replace(/\s*```$/, '').trim();
let payload;
try {
  payload = JSON.parse(stripped);
} catch (error) {
  throw new Error(`Kimi did not return parseable JSON: ${error.message}`);
}
if (payload?.schema !== 'kimi-k3-visual-upgrade/v1') throw new Error(`Unexpected Kimi schema: ${payload?.schema || 'missing'}`);
if (payload?.content_lock_acknowledgement?.content_changed !== false) throw new Error('Kimi content lock acknowledgement is not content_changed:false');
fs.writeFileSync(outputPath, `${JSON.stringify(payload, null, 2)}\n`, 'utf8');
fs.writeFileSync(path.join(visualDir, 'kimi-k3-v7-call-receipt.json'), JSON.stringify({
  provider: 'kimi-code/k3-256k',
  prompt_path: path.relative(root, promptPath),
  prompt_sha256: crypto.createHash('sha256').update(prompt).digest('hex'),
  result_path: path.relative(root, outputPath),
  result_sha256: crypto.createHash('sha256').update(JSON.stringify(payload)).digest('hex'),
  content_changed: false,
  execution_note: payload.execution_note || '',
}, null, 2), 'utf8');
console.log(JSON.stringify({ outputPath, content_changed: false, execution_note: payload.execution_note || '' }, null, 2));
