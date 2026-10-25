import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'scripts'))
import rights_source_selection as r
# Root freeze and source samples are read-only fixture inputs, never approvals.
SOURCE=next(p for p in (BASE, *BASE.parents) if (p/'portable-runtime/.codex/skills/graphic-design-rules').is_dir())

class RightsTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve();self.live=self.root/'live';self.live.mkdir()
        self.skills=self.root/'portable-runtime/.codex/skills';self.skills.mkdir(parents=True)
        self.base_count=8
        for n in range(self.base_count):
            name=f'skill-{n:03}';(self.skills/name).mkdir();(self.skills/name/'SKILL.md').write_text('licensed fixture '+name);(self.live/name).mkdir();(self.live/name/'SKILL.md').write_bytes((self.skills/name/'SKILL.md').read_bytes())
        user=self.skills/'yonghu-preferences';(user/'user-skills').mkdir(parents=True);(user/'SKILL.md').write_text('fixture user skill')
        self.selected_count=self.base_count+1;self.raw_count=self.selected_count+len(r.NAMES)
        index=(SOURCE/r.INDEX).read_bytes();(self.root/r.INDEX).write_bytes(index)
        liveuser=self.live/'yonghu-preferences';(liveuser/'user-skills').mkdir(parents=True);(liveuser/'SKILL.md').write_bytes((user/'SKILL.md').read_bytes());(liveuser/'user-skills/installed-professional-skills-index.md').write_bytes(index)
        for relative in r.ROOTS:
            shutil.copytree(SOURCE/relative,self.root/relative)
            shutil.copytree(SOURCE/relative,self.live/Path(relative).name)
        freeze=self.root/r.FREEZE_PATH;freeze.parent.mkdir(parents=True);freeze.write_bytes((SOURCE/r.FREEZE_PATH).read_bytes())
        manifests=self.root/'00_RUNTIME_GOVERNANCE/manifests';manifests.mkdir(parents=True)
        (self.root/r.RUNTIME).write_text(json.dumps({'counts':{'live_codex_skills':self.raw_count,'portable_codex_skills':self.raw_count,'portable_canonical_skill_files':self.raw_count,'portable_canonical_top_level_skill_dirs':self.raw_count,'portable_custom_agents':17,'portable_agent_skills':11}}))
        from current_package_contract import render_condensed_runtime_memory
        raw_note=render_condensed_runtime_memory(json.loads((self.root/r.RUNTIME).read_text())).encode()
        raw_row={'path':'CURRENT_PACKAGE_RUNTIME.md','type':'file','mode':420,'size':len(raw_note),'sha256':r.sha(raw_note)}
        (self.root/r.SOURCE).write_text(json.dumps({'schema_version':'paishu/current-package-source-v1','profile':'current','authority_scope':'package-derived condensed runtime memory source','inventory_digest':r.sha(r.packed([raw_row])),'rows':[raw_row],'supersedes':'fixture','mutation_authority':False}))
        (self.root/r.REVIEW).write_text(json.dumps({'active_route':'PAISHU Source Route','record_count':self.raw_count,'records':[{'name':n} for n in [*(f'skill-{x:03}' for x in range(self.base_count)),'yonghu-preferences',*r.NAMES]]}))
        (manifests/'installed-skills-portable.json').write_text(json.dumps([{'name':n,'folder':n} for n in r.NAMES]+[{'name':'selected','folder':'selected'}]))
        (manifests/'installed-skills-live.json').write_text(json.dumps([{'name':n,'folder':n,'path':str(self.live/n)} for n in r.NAMES]+[{'name':'selected','folder':'selected','path':str(self.live/'selected')}]))
        (manifests/'skill-sources.json').write_text(json.dumps({'portable_canonical_skills':[{'name':n} for n in r.NAMES]+[{'name':'selected'}],'staging_sources':[]}))
        frozen=json.loads(freeze.read_text());now=dt.datetime.now(dt.timezone.utc)
        self.p=dict(schema_version='paishu/rights-source-selection-v1',project_root=str(self.root),canonical_skill_root=str(self.skills),scope='current-and-public-delivery',decision='exclude_pending_rights',excluded=frozen['excluded_trees'],raw_portable_count=self.raw_count,selected_skill_count=self.selected_count,selected_source_inventory_sha256=r.sha(r.packed(r.selected_inventory(self.root))),source_review_manifest_sha256=r.sha((self.root/r.REVIEW).read_bytes()),root_decision_sha256=r.FREEZE,issued_at=(now-dt.timedelta(minutes=1)).isoformat(),expires_at=(now+dt.timedelta(hours=1)).isoformat(),mutation_authority=False)
        self.policy=self.root/'policy.json';self.save()
    def save(self):self.policy.write_bytes(r.packed(self.p));self.digest=r.sha(self.policy.read_bytes())
    def select(self):return r.Selection(self.root,self.policy,self.digest)
    def test_raw_and_selected_counts_are_policy_derived(self):self.assertEqual(self.select().parity(self.live)['selected_skill_count'],self.selected_count);self.assertTrue(self.select().parity(self.live)['raw_skill_parity']);self.assertEqual(self.select().parity(self.live)['live_count'],self.raw_count);self.assertEqual(self.select().parity(self.live)['selected_live_count'],self.selected_count)
    def test_raw_parity_computed_false_on_change(self):
        selected=self.select();self.assertTrue(selected.raw_parity(self.live));(self.live/'skill-000/SKILL.md').write_text('changed');self.assertFalse(selected.raw_parity(self.live));self.assertRaises(ValueError,lambda:selected.parity(self.live))
    def test_parity_view_ignores_modes(self):
        rows=r.inventory(self.live,True);changed=[dict(row,mode=0o700 if row['type']=='directory' else 0o600) for row in rows]
        self.assertNotEqual(r.packed(rows),r.packed(changed));self.assertEqual(r.packed(r.parity_view(rows)),r.packed(r.parity_view(changed)))
    def test_policy_inventory_keeps_modes(self):
        self.p['excluded'][0]['inventory'][0]['mode']=0o600;self.p['excluded'][0]['tree_sha256']=r.sha(r.packed(self.p['excluded'][0]['inventory']));self.save();self.assertRaises(ValueError,self.select)
    def test_raw_extra_empty_dir_detected(self):
        selected=self.select();(self.live/'unexpected-empty').mkdir();self.assertFalse(selected.raw_parity(self.live));self.assertRaises(ValueError,lambda:selected.parity(self.live))
    def test_live_excluded_preserved(self):
        before={name:r.packed(r.inventory(self.live/name)) for name in r.NAMES};self.select().parity(self.live);self.assertEqual(before,{name:r.packed(r.inventory(self.live/name)) for name in r.NAMES})
    def test_live_excluded_drift(self):
        (self.live/r.NAMES[0]/'SKILL.md').write_text('changed');self.assertRaises(ValueError,lambda:self.select().parity(self.live))
    def test_excluded_tree_drift(self):
        (self.root/r.ROOTS[0]/'SKILL.md').write_text('changed');self.assertRaises(ValueError,self.select)
    def test_fourth_exclusion(self):self.p['excluded'].append(dict(self.p['excluded'][0]));self.save();self.assertRaises(ValueError,self.select)
    def test_unexpected_selected_diff(self):
        (self.live/'skill-000/SKILL.md').write_text('unknown');self.assertRaises(ValueError,lambda:self.select().parity(self.live))
    def test_future_addition_requires_new_policy_not_new_code(self):
        selected=self.select()
        for root in (self.skills,self.live):
            skill=root/'future-licensed';skill.mkdir();(skill/'SKILL.md').write_text('licensed future fixture')
        self.assertRaises(ValueError,selected.recheck)
        self.raw_count+=1;self.selected_count+=1
        self.p['raw_portable_count']=self.raw_count;self.p['selected_skill_count']=self.selected_count
        self.p['selected_source_inventory_sha256']=r.sha(r.packed(r.selected_inventory(self.root)))
        runtime=json.loads((self.root/r.RUNTIME).read_text())
        for key in ('live_codex_skills','portable_codex_skills','portable_canonical_skill_files','portable_canonical_top_level_skill_dirs'):runtime['counts'][key]=self.raw_count
        (self.root/r.RUNTIME).write_text(json.dumps(runtime))
        self.save()
        self.assertEqual(self.select().parity(self.live)['selected_skill_count'],self.selected_count)
    def test_missing_root(self):shutil.rmtree(self.root/r.ROOTS[0]);self.assertRaises(OSError,self.select)
    def test_symlink(self):
        p=self.root/r.ROOTS[0]/'SKILL.md';p.unlink();p.symlink_to('other');self.assertRaises(ValueError,self.select)
    def test_hardlink(self):(self.root/r.ROOTS[0]/'alias').hardlink_to(self.root/r.ROOTS[0]/'SKILL.md');self.assertRaises(ValueError,self.select)
    def test_new_empty_directory(self):(self.root/r.ROOTS[0]/'unreviewed').mkdir();self.assertRaises(ValueError,self.select)
    def test_expired(self):self.p['expires_at']='2000-01-01T00:00:00+00:00';self.save();self.assertRaises(ValueError,self.select)
    def test_bad_digest(self):self.digest='0'*64;self.assertRaises(ValueError,self.select)
    def test_root_decision_changed(self):(self.root/r.FREEZE_PATH).write_text('{}');self.assertRaises(ValueError,self.select)
    def test_projected_index_count_note(self):
        from current_package_contract import render_condensed_runtime_memory
        files=self.select().projected_files();runtime=json.loads(files[r.RUNTIME]);self.assertEqual(runtime['counts']['portable_codex_skills'],self.selected_count);self.assertEqual(runtime['raw_source_counts']['portable_codex_skills'],self.raw_count);self.assertIn(f'Skills: {self.selected_count}',render_condensed_runtime_memory(runtime));self.assertEqual(files[r.INDEX],r.project_index((self.live/'yonghu-preferences/user-skills/installed-professional-skills-index.md').read_bytes()));self.assertNotEqual(files[r.INDEX],(self.root/r.INDEX).read_bytes())
        projected=files[r.INDEX].decode();raw=(self.root/r.INDEX).read_text()
        self.assertIn('| Version | 2.34 |',projected);self.assertIn('- 2.34 (2026-09-14):',projected)
        self.assertNotIn('- 2.33 (2026-09-08):',projected)
        for marker in ('agent-eyes','verifying-information-sources','updated_at: 2026-09-14','last_verified_at: 2026-09-14'):
            self.assertIn(marker,raw);self.assertIn(marker,projected)
    def test_projected_runtime_and_both_installed_manifests_use_policy_count(self):
        files=self.select().projected_files()
        runtime=json.loads(files[r.RUNTIME])
        self.assertEqual(runtime['counts']['live_codex_skills'],self.selected_count)
        self.assertEqual(runtime['counts']['portable_codex_skills'],self.selected_count)
        self.assertEqual(runtime['counts']['portable_canonical_skill_files'],self.selected_count)
        self.assertEqual(runtime['counts']['portable_canonical_top_level_skill_dirs'],self.selected_count)
        self.assertEqual(runtime['raw_source_counts']['live_codex_skills'],self.raw_count)
        self.assertEqual(runtime['raw_source_counts']['portable_codex_skills'],self.raw_count)
        for relative in ('00_RUNTIME_GOVERNANCE/manifests/installed-skills-live.json','00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json'):
            rows=json.loads(files[relative])
            self.assertEqual(len(rows),1)
            self.assertEqual([row['name'] for row in rows],['selected'])
            self.assertTrue(all(row.get('name') not in r.NAMES for row in rows))
    def test_formal_source_manifest_is_raw_and_projection_is_selected(self):
        selection=self.select();raw=json.loads((self.root/r.SOURCE).read_bytes());projected=json.loads(selection.projected_files()[r.SOURCE])
        from current_package_contract import render_condensed_runtime_memory
        raw_note=render_condensed_runtime_memory(json.loads((self.root/r.RUNTIME).read_text())).encode()
        selected_note=render_condensed_runtime_memory(json.loads(selection.projected_files()[r.RUNTIME])).encode()
        self.assertEqual(raw['rows'][0]['sha256'],r.sha(raw_note));self.assertEqual(raw['inventory_digest'],r.sha(r.packed(raw['rows'])))
        self.assertEqual(projected['rows'][0]['sha256'],r.sha(selected_note));self.assertEqual(projected['inventory_digest'],r.sha(r.packed(projected['rows'])))
        self.assertNotEqual(raw['rows'],projected['rows'])
        expected=selection.expected({r.SOURCE:r.sha((self.root/r.SOURCE).read_bytes())})
        from current_package_contract import scrub_package_brand_bytes
        self.assertEqual(expected[r.SOURCE],r.sha(scrub_package_brand_bytes(selection.projected_files()[r.SOURCE])))
    def test_v4_profile_binding_validates_projection_but_binds_raw_manifest(self):
        module_path=BASE/'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
        spec=importlib.util.spec_from_file_location('candidate_queue',module_path);queue=importlib.util.module_from_spec(spec);spec.loader.exec_module(queue)
        selection=self.select();binding=queue.selected_profile_binding(self.root,selection)
        self.assertEqual(binding['source_manifest_sha256'],r.sha((self.root/r.SOURCE).read_bytes()))
        projected=json.loads(selection.projected_files()[r.SOURCE])
        self.assertEqual(binding['note_sha256'],projected['rows'][0]['sha256'])
        self.assertEqual(binding['note_size'],projected['rows'][0]['size'])
    def test_public_block_zero_write(self):
        before=set(self.root.iterdir());self.assertRaises(ValueError,lambda:r.public_preflight(self.root));self.assertEqual(before,set(self.root.iterdir()))
    def test_copy_omits_exact_three(self):
        from build_current_package import copy_item
        destination=self.root/'staged-skills'
        copy_item(self.skills,destination,project_root=self.root,source_selection=self.select())
        self.assertTrue((destination/'skill-000/SKILL.md').is_file())
        self.assertFalse(any((destination/n).exists() for n in r.NAMES))
    def test_direct_public_entrypoints(self):
        for name,method in [('build_asset_pack','build'),('build_whitelabel_colleague_packs','main')]:
            spec=importlib.util.spec_from_file_location(name,BASE/'scripts'/f'{name}.py');mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod)
            with patch.object(mod,'PROJECT',self.root):
                if method=='build':self.assertRaises(ValueError,lambda:mod.build('colleague',self.root/'output','fixture',True))
                else:self.assertRaises(ValueError,mod.main)
            self.assertFalse((self.root/'output').exists())
    def restore_probe(self,selection=True,package=False,wrong=False):
        scripts=self.root/'scripts';scripts.mkdir(exist_ok=True)
        for name in ['current_package_contract.py','rights_source_selection.py']:(scripts/name).write_bytes((BASE/'scripts'/name).read_bytes())
        (self.root/'.ai_project.md').write_text('fixture')
        source=self.root/r.SOURCE
        if package:source.write_bytes(self.select().projected_files()[r.SOURCE])
        if package:
            (self.root/'Current.system-prompt-runtime.md').write_text('fixture')
            memory=self.root/'portable-runtime/.codex/memories';memory.mkdir(parents=True)
            from current_package_contract import render_condensed_runtime_memory
            (memory/'CURRENT_PACKAGE_RUNTIME.md').write_text(render_condensed_runtime_memory({'counts':{'portable_codex_skills':self.selected_count,'portable_custom_agents':17,'portable_agent_skills':11}}))
        shell=(BASE/'scripts/restore_on_new_mac.sh').read_text()
        marker='python3 -B - "$PROJECT_ROOT" "$PAISHU_PACKAGE_SOURCE_MANIFEST" "$PAISHU_PACKAGE_SOURCE_SHA256" <<'+chr(39)+'PY'+chr(39)+'\n'
        code=shell.split(marker,1)[1].split('\nPY\n',1)[0]
        env=dict(os.environ);env.pop('PAISHU_RIGHTS_SELECTION',None);env.pop('PAISHU_RIGHTS_SELECTION_SHA256',None);env['HOME']=str(self.root/'isolated-home')
        if selection:env.update(PAISHU_RIGHTS_SELECTION=str(self.policy),PAISHU_RIGHTS_SELECTION_SHA256='0'*64 if wrong else self.digest)
        return subprocess.run([sys.executable,'-B','-',str(self.root),str(source),r.sha(source.read_bytes())],input=code.encode(),capture_output=True,env=env)
    def test_restore_workspace_selected_note(self):
        result=self.restore_probe();self.assertEqual(result.returncode,0,result.stderr);self.assertIn(b'source_context=workspace',result.stdout);self.assertFalse((self.root/'isolated-home').exists())
    def test_restore_policy_bad_digest(self):self.assertNotEqual(self.restore_probe(wrong=True).returncode,0)
    def test_restore_package_without_host_policy(self):
        result=self.restore_probe(selection=False,package=True);self.assertEqual(result.returncode,0,result.stderr);self.assertIn(b'source_context=package',result.stdout)
    def test_restore_default_workspace_accepts_raw(self):
        result=self.restore_probe(selection=False);self.assertEqual(result.returncode,0,result.stderr);self.assertIn(b'source_context=workspace',result.stdout)
    def test_zip_exact(self):
        z=self.root/'test.zip'
        with zipfile.ZipFile(z,'w') as a:a.writestr('PAISHU-Codex-Current/a.txt',b'allowed')
        self.assertEqual(self.select().validate_zip(z,{'a.txt':r.sha(b'allowed')})['selected_skill_count'],self.selected_count)
    def test_zip_relocated_excluded(self):
        z=self.root/'test.zip';data=(self.root/r.ROOTS[0]/'SKILL.md').read_bytes()
        with zipfile.ZipFile(z,'w') as a:a.writestr('PAISHU-Codex-Current/renamed.txt',data)
        self.assertRaises(ValueError,lambda:self.select().validate_zip(z,{'renamed.txt':r.sha(data)}))
    def test_zip_extra(self):
        z=self.root/'test.zip'
        with zipfile.ZipFile(z,'w') as a:a.writestr('PAISHU-Codex-Current/extra.txt',b'allowed')
        self.assertRaises(ValueError,lambda:self.select().validate_zip(z,{}))
    def test_missing_zip_member(self):
        z=self.root/'test.zip'
        with zipfile.ZipFile(z,'w'):pass
        self.assertRaises(ValueError,lambda:self.select().validate_zip(z,{'missing.txt':r.sha(b'allowed')}))

if __name__=='__main__':unittest.main()
