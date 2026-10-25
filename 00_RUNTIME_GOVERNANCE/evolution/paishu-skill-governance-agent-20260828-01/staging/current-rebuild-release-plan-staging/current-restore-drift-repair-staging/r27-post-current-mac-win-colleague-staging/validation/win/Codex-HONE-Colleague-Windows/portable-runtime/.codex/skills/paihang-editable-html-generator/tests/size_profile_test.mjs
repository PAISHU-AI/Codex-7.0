#!/usr/bin/env node

import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const TEST_DIR = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(TEST_DIR, '..');
const registry = JSON.parse(await readFile(resolve(ROOT, 'references/size-profile-registry.json'), 'utf8'));
await import(`${pathToFileURL(resolve(ROOT, 'assets/html-editorial/size-profile-runtime.js')).href}?test=${Date.now()}`);
const router = globalThis.<UserName>_SIZE_ROUTER_V1;
assert.equal(typeof router?.resolve, 'function');

const index = router.indexRegistry(registry);
assert.equal(index.size, registry.profiles.length);
assert.ok(index.size >= 30);

const base = { schema: 'paihang-size-route-request-v1', carrier: null, intent: 'report', orientation: 'auto', size_profile: 'auto', carrier_profiles: {}, target_platform: null, content_metrics: {}, overrides: {} };
assert.equal(router.resolve(base, 'pdf', registry).profile_id, 'print_a4_portrait');
assert.equal(router.resolve({ ...base, intent: 'wide_table' }, 'pdf', registry).profile_id, 'print_a4_landscape');
assert.equal(router.resolve({ ...base, content_metrics: { table_max_columns: 8 } }, 'docx', registry).profile_id, 'print_a4_landscape');
assert.equal(router.resolve({ ...base, intent: 'presentation' }, 'pptx', registry).profile_id, 'deck_16_9_landscape');
assert.equal(router.resolve({ ...base, intent: 'mobile_story' }, 'pptx', registry).profile_id, 'deck_9_16_portrait');
assert.equal(router.resolve({ ...base, intent: 'social_card' }, 'png', registry).profile_id, 'png_square');
assert.equal(router.resolve({ ...base, intent: 'knowledge_card' }, 'png', registry).profile_id, 'png_editorial_portrait');
assert.equal(router.resolve({ ...base, intent: 'banner' }, 'png', registry).profile_id, 'png_banner_wide');
assert.equal(router.resolve(base, 'html', registry).profile_id, 'html_responsive');
assert.equal(router.resolve({ ...base, orientation: 'portrait' }, 'html', registry).profile_id, 'html_document_portrait');
assert.equal(router.resolve(base, 'ui', registry).profile_id, 'ui_responsive');

const explicit = router.resolve({ ...base, carrier_profiles: { pdf: 'print_a3_landscape' } }, 'pdf', registry);
assert.equal(explicit.profile_id, 'print_a3_landscape');
assert.equal(explicit.selection_basis, 'explicit_carrier_profile');

const custom = router.resolve({ ...base, carrier: 'png', overrides: { width: 640, height: 360, unit: 'px', fit_mode: 'contain' } }, 'png', registry);
assert.equal(custom.profile_id, 'custom_png_640x360_px');
assert.deepEqual(custom.pixel_export, { width: 640, height: 360, unit: 'px' });

const a4mm = router.convertPhysicalBox(index.get('print_a4_portrait').physical_box, 'mm', registry);
const a4twip = router.convertPhysicalBox(index.get('print_a4_portrait').physical_box, 'twip', registry);
assert.ok(Math.abs(a4mm.width - 210) < 0.001 && Math.abs(a4mm.height - 297) < 0.001);
assert.deepEqual(a4twip, { width: 11906, height: 16838, unit: 'twip' });

const platform = router.resolve({ ...base, carrier_profiles: { png: 'png_wechat_cover' }, target_platform: 'wechat' }, 'png', registry);
assert.equal(platform.requires_user_confirmation, true);
assert.ok(platform.warnings.includes('reverify_before_platform_publication'));

assert.throws(() => router.resolve({ ...base, carrier_profiles: { pdf: 'deck_16_9_landscape' } }, 'pdf', registry), /不适用于/);
assert.throws(() => router.normalizeRequest({ ...base, carrier: null, overrides: { width: 100, height: 100, unit: 'px' } }), /必须同时声明 carrier/);

process.stdout.write(JSON.stringify({ ok: true, profile_count: index.size, checked_carriers: ['pdf', 'docx', 'pptx', 'web_deck', 'png', 'ui', 'html'] }) + '\n');
