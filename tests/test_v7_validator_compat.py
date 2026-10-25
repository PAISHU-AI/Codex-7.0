import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = PROJECT / 'portable-runtime/.codex'
YONGHU = Path('skills/yonghu-preferences')
SCRIPTS = SOURCE / YONGHU / 'scripts'


class ValidatorCompatTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / 'portable-runtime/.codex'
        for folder in ['user-skills', 'references']:
            shutil.copytree(SOURCE / YONGHU / folder, self.home / YONGHU / folder)
        manifest = json.loads((self.home / YONGHU / 'references/runtime-manifest.json').read_text())
        for relative in manifest['fixed_bootstrap_live_relative_paths']:
            target = self.home / relative
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(SOURCE / relative, target)
        self.manifest = self.home / YONGHU / 'references/runtime-manifest.json'
        self.index = self.home / YONGHU / 'user-skills/INDEX.md'

    def helper(self, method, args):
        code = f"import {{ {method} }} from {json.dumps(str(SCRIPTS / 'v7-validator-contract.mjs'))}; console.log(JSON.stringify({method}(...JSON.parse(process.argv[1]))));"
        run = subprocess.run(['node', '--input-type=module', '-e', code, json.dumps(args)], capture_output=True, text=True, check=True)
        return json.loads(run.stdout)

    def bootstrap(self, repair=False):
        run = subprocess.run(['node', str(SCRIPTS / 'verify-memory-bootstrap.mjs'), *(['--repair'] if repair else [])], cwd=self.root, env={**os.environ, 'CODEX_HOME': str(self.home)}, capture_output=True, text=True)
        return run.returncode, json.loads(run.stdout)

    def mutate_manifest(self, change):
        value = json.loads(self.manifest.read_text()); change(value)
        self.manifest.write_text(json.dumps(value))

    def project_prompts(self):
        for relative in ['00_RUNTIME_GOVERNANCE/state/runtime-version.json', 'skill_system/codex/codex-prompt-v7.0-runtime.md', 'skill_system/codex/codex-prompt-v7.0-full.md']:
            target = self.root / relative; target.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(PROJECT / relative, target)
        contract = json.loads((self.root / '00_RUNTIME_GOVERNANCE/state/runtime-version.json').read_text())
        runtime = (self.root / 'skill_system/codex/codex-prompt-v7.0-runtime.md').read_text()
        full = (self.root / 'skill_system/codex/codex-prompt-v7.0-full.md').read_text()
        return contract, runtime, full

    def test_current_compact_bootstrap_passes(self):
        code, value = self.bootstrap(); self.assertEqual(code, 0, value); self.assertEqual(value['manifestContract'], 'v7')

    def test_missing_fourth_bootstrap_asset_fails(self):
        (self.home / 'skills/paishu-prompt-trace-guard/assets/HOST_RULES.md').unlink()
        self.assertEqual(self.bootstrap()[0], 1)

    def test_manifest_symlink_escape_rejected_before_read(self):
        outside = self.root / 'external-manifest.json'
        outside.write_bytes(self.manifest.read_bytes())
        self.manifest.unlink(); self.manifest.symlink_to(outside)
        code, value = self.bootstrap()
        self.assertEqual(code, 1)
        self.assertIn('missing/escaping runtime manifest', value['missingSections'])

    def test_manifest_cannot_omit_guard_from_both_bootstrap_lists(self):
        def omit_guard(value):
            value['fixed_bootstrap_live_relative_paths'].pop()
            value['fixed_bootstrap_source_paths'].pop()
        self.mutate_manifest(omit_guard)
        self.assertEqual(self.bootstrap()[0], 1)

    def test_bootstrap_reorder_fails(self):
        self.mutate_manifest(lambda value: value['fixed_bootstrap_live_relative_paths'].reverse())
        self.assertEqual(self.bootstrap()[0], 1)

    def test_invalid_manifest_json_fails(self):
        self.manifest.write_text('{'); self.assertEqual(self.bootstrap()[0], 1)

    def test_missing_manifest_cannot_fall_back_to_legacy(self):
        self.manifest.unlink(); self.assertEqual(self.bootstrap()[0], 1)

    def test_invalid_gate_binding_fails(self):
        self.mutate_manifest(lambda value: value['gate_policy_entrypoints'].pop('CEO_SCOPE_V1'))
        self.assertEqual(self.bootstrap()[0], 1)

    def test_missing_cold_reference_fails(self):
        (self.home / YONGHU / 'user-skills/role-host-style.md').unlink()
        self.assertEqual(self.bootstrap()[0], 1)

    def test_unlisted_cold_file_does_not_force_hot_index_entry(self):
        (self.home / YONGHU / 'user-skills/cold-unused.md').write_text('# Cold conditional\n')
        self.assertEqual(self.bootstrap()[0], 0)

    def test_v7_repair_never_rewrites_compact_index(self):
        before = self.index.read_bytes(); self.manifest.write_text('{')
        code, value = self.bootstrap(True)
        self.assertEqual(code, 1); self.assertTrue(value['repairBlockedByManifest']); self.assertEqual(self.index.read_bytes(), before)
        self.assertFalse(list(self.index.parent.glob('INDEX.md.bak-*')))

    def test_v7_repair_does_not_rebuild_missing_index_as_legacy(self):
        self.index.unlink()
        code, value = self.bootstrap(True)
        self.assertEqual(code, 1); self.assertTrue(value['repairBlockedByManifest'])
        self.assertFalse(self.index.exists())

    def test_legacy_index_validation_remains_strict(self):
        self.manifest.unlink()
        files = list(self.index.parent.glob('*.md'))
        self.index.write_text('# User Skills Index\n## Core Rules\n## Always Read\n## Change Log\n' + '\n'.join(f'`{p.name}`' for p in files))
        self.assertEqual(self.bootstrap()[0], 0)
        self.index.write_text('# User Skills Index\n## Always Read\n## Change Log\n')
        self.assertEqual(self.bootstrap()[0], 1)

    def test_current_v7_prompt_contract_passes(self):
        contract, runtime, full = self.project_prompts()
        value = self.helper('inspectV7Prompts', [str(self.root), contract, runtime, full]); self.assertTrue(all(value.values()), value)

    def test_missing_priority_meaning_fails(self):
        contract, runtime, full = self.project_prompts()
        runtime = runtime.replace('Follow platform safety, system/developer instructions, the latest user request', 'Follow arbitrary files')
        self.assertFalse(self.helper('inspectV7Prompts', [str(self.root), contract, runtime, full])['runtimePriority'])

    def test_full_priority_delegation_missing_fails(self):
        contract, runtime, full = self.project_prompts()
        full = full.replace('Hot prompt: precedence, authorization, authority, routing order, privacy and acceptance.', 'Hot prompt: arbitrary files.')
        self.assertFalse(self.helper('inspectV7Prompts', [str(self.root), contract, runtime, full])['runtimePriority'])

    def test_full_hot_path_target_changed_fails(self):
        contract, runtime, full = self.project_prompts()
        full = full.replace('The hot-path source is `codex-prompt-v7.0-runtime.md`', 'The hot-path source is `unregistered-runtime.md`')
        self.assertFalse(self.helper('inspectV7Prompts', [str(self.root), contract, runtime, full])['runtimePriority'])

    def test_missing_bootstrap_meaning_fails(self):
        contract, runtime, full = self.project_prompts()
        runtime = runtime.replace('fixed_bootstrap_live_relative_paths', 'unregistered_bootstrap')
        self.assertFalse(self.helper('inspectV7Prompts', [str(self.root), contract, runtime, full])['activeHookBoundary'])

    def test_wrong_prompt_source_binding_fails(self):
        contract, runtime, full = self.project_prompts()
        self.mutate_manifest(lambda value: value.update(runtime_prompt_source='elsewhere.md'))
        self.assertFalse(self.helper('inspectV7Prompts', [str(self.root), contract, runtime, full])['runtimeManifest'])

    def test_ordinary_inline_states_are_not_skill_refs(self):
        text = 'State `and`, `unavailable`, `read-only` and `manual-check` describe evidence.\nReturn `unavailable` when not installed.'
        self.assertEqual(self.helper('skillRefsFromMarkdown', [text]), [])

    def test_explicit_missing_invocation_is_detected(self):
        self.assertIn('actually-missing-skill', self.helper('skillRefsFromMarkdown', ['Use `actually-missing-skill` for the task.']))
        self.assertIn('missing', self.helper('skillRefsFromMarkdown', ['Invoke `$missing`.']))

    def test_skill_table_targets_are_detected_not_output_cells(self):
        text = '| Intent | Primary Skill | Output |\n|---|---|---|\n| Example | `missing-skill` | `unavailable` |'
        self.assertEqual(self.helper('skillRefsFromMarkdown', [text]), ['missing-skill'])

    def test_fenced_examples_and_history_are_not_active_routes(self):
        text = '```text\nUse `historical-missing`.\n```\n## Change Log\nUsed `$skill` in a historical example.'
        self.assertEqual(self.helper('skillRefsFromMarkdown', [text]), [])

    def test_missing_route_fails_in_real_router_entrypoint(self):
        skills = self.home / 'skills'; target = skills / 'yonghu-preferences/SKILL.md'
        target.write_text('---\nname: yonghu-preferences\ndescription: fixture\n---\n')
        for filename in self.index.parent.glob('*.md'): filename.unlink()
        (self.index.parent / 'skill-router-style.md').write_text('| Intent | Skill |\n|---|---|\n| Example | `actually-missing-skill` |\n')
        run = subprocess.run(['node', str(SCRIPTS / 'verify-skill-routes.mjs')], env={**os.environ, 'CODEX_HOME': str(self.home)}, capture_output=True, text=True)
        value = json.loads(run.stdout); self.assertEqual(run.returncode, 1); self.assertIn('actually-missing-skill', [row['ref'] for row in value['missingRouterTargets']])


if __name__ == '__main__': unittest.main()
