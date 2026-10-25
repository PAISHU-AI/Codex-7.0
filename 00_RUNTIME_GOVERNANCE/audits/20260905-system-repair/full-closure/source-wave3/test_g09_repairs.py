import hashlib,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path.cwd();WAVE=Path(__file__).resolve().parent;MODE=sys.argv.pop(1)
BASE='portable-runtime/.codex/skills/yonghu-preferences/scripts/'
AUDIT=WAVE/MODE/(BASE+'audit-project-memory.mjs');SYSTEM=WAVE/MODE/(BASE+'audit-memory-system.mjs')
REGTEXT=(WAVE/'candidate/docs/INDEX.md').read_text().split('```paishu-doc-metadata-v1\n')[1].split('\n```')[0];REG=json.loads(REGTEXT)

def node(code,*args):
 p=subprocess.run(['node','--input-type=module','-',*map(str,args)],input=code,text=True,capture_output=True)
 if p.returncode:raise AssertionError(p.stderr)
 return json.loads(p.stdout)

def inspect(root):
 s=AUDIT.read_text();functions=s[s.index('function readText('):s.index('function inspectLargeSourceFiles(')];walk=s[s.index('function walk('):s.index('function ensureFile(')]
 code='import fs from "node:fs"; import path from "node:path"; import crypto from "node:crypto"; const ignoredDirs=new Set();\n'+walk+functions+'\nfunction sha256File(p){return "sha256:"+crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");}\nconsole.log(JSON.stringify(inspectDocs(process.argv[2])));'
 return node(code,root)

class MetadataTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve();(self.root/'docs').mkdir()
 def test_inline_metadata_is_accepted(self):
  (self.root/'docs/a.md').write_text('Read When: review\nOwner: reviewer\nUpdate Trigger: change\nValidation: compare\n')
  (self.root/'docs/INDEX.md').write_text('docs/a.md');self.assertEqual(inspect(self.root)['docsWithoutMetadata'],[])
 def test_empty_inline_metadata_rejected(self):
  (self.root/'docs/a.md').write_text('Read When: review\nOwner:\nUpdate Trigger: change\nValidation: compare\n')
  self.assertTrue(inspect(self.root)['docsWithoutMetadata'])
 def registry(self):
  for row in REG['entries']:
   p=self.root/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/row['path']).read_bytes())
  (self.root/'docs/INDEX.md').write_text('```paishu-doc-metadata-v1\n'+json.dumps(REG)+'\n```')
 def test_configured_registry_entries_accepted(self):
  self.registry();result=inspect(self.root);self.assertEqual(result['docsWithoutMetadata'],[]);self.assertEqual(result.get('metadataRegistryErrors'),[])
 def test_registry_source_drift_rejected(self):
  self.registry();p=self.root/REG['entries'][0]['path'];p.write_bytes(p.read_bytes()+b'\n');result=inspect(self.root);self.assertTrue(result.get('metadataRegistryErrors'));self.assertTrue(result['docsWithoutMetadata'])
 def test_unknown_path_and_empty_field_rejected(self):
  for key,value in [('path','docs/unknown.md'),('owner','unknown'),('source_hash','unknown')]:
   self.registry();reg=json.loads(REGTEXT);reg['entries'][0][key]=value;(self.root/'docs/INDEX.md').write_text('```paishu-doc-metadata-v1\n'+json.dumps(reg)+'\n```');self.assertTrue(inspect(self.root).get('metadataRegistryErrors'))

 def test_registry_path_and_symlink_negative_matrix(self):
  cases=['../outside.md','/tmp/outside.md','docs/../outside.md','docs//alias.md','docs/./alias.md','docs\\alias.md']
  for bad in cases:
   self.registry();reg=json.loads(REGTEXT);reg['entries'][0]['path']=bad;(self.root/'docs/INDEX.md').write_text('```paishu-doc-metadata-v1\n'+json.dumps(reg)+'\n```');self.assertTrue(inspect(self.root).get('metadataRegistryErrors'))
  self.registry();reg=json.loads(REGTEXT);reg['entries'].append(dict(reg['entries'][0]));(self.root/'docs/INDEX.md').write_text('```paishu-doc-metadata-v1\n'+json.dumps(reg)+'\n```');self.assertTrue(inspect(self.root).get('metadataRegistryErrors'))
  self.registry();p=self.root/REG['entries'][0]['path'];raw=p.read_bytes();p.unlink();target=self.root/'target.md';target.write_bytes(raw);p.symlink_to(target);self.assertTrue(inspect(self.root).get('metadataRegistryErrors'))
 def test_registry_parent_symlink_unknown_field_and_empty_value(self):
  for extra in [{'unexpected':'field'},{'owner':''}]:
   self.registry();reg=json.loads(REGTEXT);reg['entries'][0].update(extra);(self.root/'docs/INDEX.md').write_text('```paishu-doc-metadata-v1\n'+json.dumps(reg)+'\n```');self.assertTrue(inspect(self.root).get('metadataRegistryErrors'))
  self.registry();parent=(self.root/REG['entries'][0]['path']).parent;real=parent.with_name(parent.name+'-real');parent.rename(real);parent.symlink_to(real,target_is_directory=True);self.assertTrue(inspect(self.root).get('metadataRegistryErrors'))
 def test_global_script_contains_no_project_history_paths(self):
  source=AUDIT.read_text();self.assertNotIn('guizang-paishu-rebrand-reports',source);self.assertNotIn('HISTORICAL_METADATA_PATHS',source)

class OutputTests(unittest.TestCase):
 def test_actual_audit_same_payload_pipe_and_file(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t).resolve();(root/'docs').mkdir();(root/'.ai_project.md').write_text('fixture')
   src=root/'src';src.mkdir()
   for i in range(8000):(src/(str(i)+'x'*150+'.py')).write_text('\n'*1002)
   with tempfile.TemporaryFile() as output:
    file_run=subprocess.run(['node',str(AUDIT),'--cwd',str(root)],stdout=output,stderr=subprocess.PIPE);output.seek(0);expected=output.read()
   pipe_run=subprocess.run(['node',str(AUDIT),'--cwd',str(root)],capture_output=True)
   self.assertEqual(file_run.returncode,pipe_run.returncode);self.assertEqual(expected,pipe_run.stdout);payload=json.loads(pipe_run.stdout);self.assertEqual(len(payload['largeSourceFiles']),8000);self.assertGreater(len(expected),1623552)
   (WAVE/(MODE+'-actual-output-metrics.json')).write_text(json.dumps({'payload_bytes':len(expected),'pipe_bytes':len(pipe_run.stdout),'same_payload':expected==pipe_run.stdout,'actual_large_source_files':8000}))
 def run_child(self,size):
  s=SYSTEM.read_text();function=s[s.index('function runNode('):s.index('function hasAll(')]
  with tempfile.TemporaryDirectory() as t:
   writer=Path(t)/'writer.mjs';writer.write_text('process.stdout.write(JSON.stringify({payload:"x".repeat('+str(size)+')}));process.exitCode=1;')
   code='import {spawnSync} from "node:child_process";const startDir=process.cwd();const codexHome=startDir;\n'+function+'\nconsole.log(JSON.stringify(runNode(process.argv[2])));'
   return node(code,writer)
 def test_child_buffer_accepts_162mb_diagnostic_payload(self):
  result=self.run_child(1623500);self.assertEqual(result['status'],1);self.assertEqual(len(result['parsed']['payload']),1623500)
 def test_child_overlimit_has_stable_error_no_raw_output(self):
  result=self.run_child(5*1024*1024);self.assertFalse(result['ok']);self.assertEqual(result['parsed']['error_code'],'ENOBUFS');self.assertNotIn('stdout',result['parsed']);self.assertNotIn('stderr',result['parsed'])

class LedgerTests(unittest.TestCase):
 def test_append_only_and_cio_index_preserved(self):
  for rel,count in [('docs/memory/invalidations.jsonl',13),('docs/memory/evidence/index.jsonl',9)]:
   old=(WAVE/'baseline'/rel).read_bytes();new=(WAVE/'candidate'/rel).read_bytes();self.assertTrue(new.startswith(old));self.assertEqual(len(new[len(old):].splitlines()),count)
  cio=(ROOT/'00_RUNTIME_GOVERNANCE/audits/20260905-system-repair/full-closure/project-evidence-review/candidate/docs/INDEX.md').read_bytes();self.assertTrue((WAVE/'candidate/docs/INDEX.md').read_bytes().startswith(cio))

if __name__=='__main__':unittest.main(verbosity=2)
