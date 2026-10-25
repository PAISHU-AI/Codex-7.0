#!/usr/bin/env python3
"""Capture the canonical generator in memory and publish only an isolated candidate."""
from __future__ import annotations
import contextlib,hashlib,importlib.util,io,json,os,stat
from pathlib import Path
from unittest import mock

PROJECT=Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
GENERATOR=PROJECT/'scripts/generate_runtime_governance_manifests.py'
GENERATOR_SHA256='5e9e2ef05d065898eceecdcabee302c07d639b3b87b8c3706d57165c82851239'
TARGET=PROJECT/'00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json'
OUTPUT=PROJECT/'00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s2-portable-plan/s2c-runtime-manifest-plan/r2/candidate/runtime-governance-manifest.json'
EXPECTED_OUTPUTS={
 'manifests/runtime-governance-manifest.json','manifests/installed-skills-live.json','manifests/installed-skills-portable.json',
 'manifests/custom-agents-live.json','manifests/custom-agents-portable.json','manifests/skill-sources.json',
 'manifests/prompts-manifest.md','manifests/rules-manifest.md','manifests/memories-manifest.md',
 'manifests/installed-skills-manifest.md','manifests/skill-sources-manifest.md',
 'skills/installed-by-compatibility-group/Engineering/README.md',
 'skills/installed-by-compatibility-group/Content Creative/README.md','README.md'}
FORBIDDEN_SUBSTRINGS=('/evolution/','/shadow-project','/s2c-runtime-manifest-plan')

class CaptureError(RuntimeError):pass
def sha(data):return hashlib.sha256(data).hexdigest()
def load_generator(path=GENERATOR,expected=GENERATOR_SHA256):
 data=path.read_bytes()
 if sha(data)!=expected:raise CaptureError('canonical generator hash drift')
 spec=importlib.util.spec_from_file_location('canonical_runtime_manifest_generator',path);module=importlib.util.module_from_spec(spec);assert spec.loader;spec.loader.exec_module(module)
 if module.PROJECT!=PROJECT or module.OUT!=PROJECT/'00_RUNTIME_GOVERNANCE' or module.PORTABLE!=PROJECT/'portable-runtime':raise CaptureError('canonical generator authority constants drift')
 return module
def capture_payload(module=None):
 g=module or load_generator();captured={};out=g.OUT
 def capture(path,text):
  p=Path(path)
  try:rel=p.relative_to(out).as_posix()
  except ValueError as exc:raise CaptureError('captured path outside canonical OUT') from exc
  if rel in captured:raise CaptureError('duplicate captured output')
  captured[rel]=text
 def forbidden_write(*args,**kwargs):raise CaptureError('non-write-helper side effect blocked')
 target_before=(TARGET.read_bytes(),os.lstat(TARGET))
 stdout=io.StringIO()
 with mock.patch.object(g,'write',side_effect=capture),mock.patch.object(g.shutil,'copy2',side_effect=forbidden_write),mock.patch.object(g.shutil,'copy',side_effect=forbidden_write),mock.patch.object(g.shutil,'copytree',side_effect=forbidden_write),mock.patch.object(g.shutil,'move',side_effect=forbidden_write),mock.patch.object(g.shutil,'rmtree',side_effect=forbidden_write),contextlib.redirect_stdout(stdout):
  g.main()
 target_after=(TARGET.read_bytes(),os.lstat(TARGET))
 identity=lambda st:(st.st_dev,st.st_ino,stat.S_IMODE(st.st_mode),st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_nlink)
 if target_before[0]!=target_after[0] or identity(target_before[1])!=identity(target_after[1]):raise CaptureError('real target changed during capture')
 if set(captured)!=EXPECTED_OUTPUTS:raise CaptureError('unexpected captured output set')
 raw=captured['manifests/runtime-governance-manifest.json'].encode('utf-8');value=json.loads(raw)
 if json.loads(stdout.getvalue())!=value.get('counts'):raise CaptureError('generator stdout/counts mismatch')
 paths=value.get('paths',{});expected_paths={'project':str(PROJECT),'live_codex_skills':str(g.LIVE_SKILLS),'live_codex_memories':str(g.LIVE_MEMORIES),'live_custom_agents':str(g.LIVE_CUSTOM_AGENTS),'live_agent_skills':str(g.LIVE_AGENT_SKILLS),'portable_runtime':str(g.PORTABLE),'portable_custom_agents':str(g.PORTABLE_CUSTOM_AGENTS)}
 if paths!=expected_paths:raise CaptureError('authority paths mismatch')
 if any(token in json.dumps(paths,sort_keys=True) for token in FORBIDDEN_SUBSTRINGS):raise CaptureError('shadow or staging path captured')
 if value.get('active_route')!='PAISHU Source Route' or value.get('active_route_count')!=1:raise CaptureError('route contract drift')
 return raw,{'captured_output_count':len(captured),'target_sha256_before':'sha256:'+sha(target_before[0]),'target_identity_unchanged':True,'paths':paths}
def write_new(path,data):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 try:
  view=memoryview(data);offset=0
  while offset<len(view):
   n=os.write(fd,view[offset:])
   if n<=0:raise CaptureError('short write')
   offset+=n
  os.fchmod(fd,0o644);os.fsync(fd)
 finally:os.close(fd)
 parent=os.open(path.parent,os.O_RDONLY|os.O_NOFOLLOW)
 try:os.fsync(parent)
 finally:os.close(parent)
def main():
 if OUTPUT.exists():raise CaptureError('candidate already exists')
 raw,evidence=capture_payload();write_new(OUTPUT,raw)
 print(json.dumps({'ok':True,'candidate_sha256':'sha256:'+sha(raw),**evidence},sort_keys=True))
if __name__=='__main__':main()
