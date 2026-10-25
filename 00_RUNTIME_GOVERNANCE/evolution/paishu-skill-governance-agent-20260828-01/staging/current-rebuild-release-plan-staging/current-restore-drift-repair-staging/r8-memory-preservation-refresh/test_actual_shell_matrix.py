#!/usr/bin/env python3
import hashlib,json,os,shutil,stat,subprocess,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;C=R/"restore_on_new_mac_candidate.sh"
POS=["empty","reconciled","apply","empty-apply","memory-manifest","no-delete"]
NEG=["conflicts","missing-skills","missing-memory","wrong-hash","relative","manifest-symlink","manifest-hardlink","manifest-mode","schema","unbound","hash-drift","type-drift"]
ADV=["mode-drift","target-symlink","source-symlink","prompt-conflict","agent-conflict","extra-target","memory-hash","skills-hash","delete-static","apply-preserve","transform-rule"]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(root,path,only):
 rows=[]
 for rel in only:
  p=root/rel;s=os.lstat(p);kind="directory" if stat.S_ISDIR(s.st_mode) else "file";rows.append({"path":rel,"type":kind,"mode":stat.S_IMODE(s.st_mode),"size":s.st_size if kind=="file" else 0,"sha256":sha(p) if kind=="file" else None})
 path.write_text(json.dumps({"entries":rows},sort_keys=True));os.chmod(path,0o644);return sha(path)
def fixture(td,cid):
 t=Path(td);p=t/"project";home=t/"home";(p/"scripts").mkdir(parents=True);shutil.copy2(C,p/"scripts/restore_on_new_mac.sh");(p/"scripts/verify_restored_runtime.sh").write_text("#!/bin/sh\nexit 0\n");os.chmod(p/"scripts/verify_restored_runtime.sh",0o755)
 for rel in ("portable-runtime/.codex/skills","portable-runtime/.codex/memories","portable-runtime/.codex/agents","portable-runtime/.agents/skills"): (p/rel).mkdir(parents=True)
 (p/"00_RUNTIME_GOVERNANCE/state").mkdir(parents=True);(p/"skill_system/codex-v5").mkdir(parents=True);(p/"00_RUNTIME_GOVERNANCE/state/runtime-version.json").write_text(json.dumps({"active_prompt_files":{"runtime":"runtime.md"}}));(p/"skill_system/codex-v5/runtime.md").write_text("prompt")
 for rel in (".codex/skills",".codex/memories",".codex/agents",".agents/skills"): (home/rel).mkdir(parents=True)
 (p/"portable-runtime/.codex/skills/new").mkdir();(p/"portable-runtime/.codex/skills/new/SKILL.md").write_text("new");(home/".codex/skills/keep").mkdir();(home/".codex/skills/keep/x").write_text("keep");(p/"portable-runtime/.codex/skills/c1").mkdir();(home/".codex/skills/c1").mkdir();(p/"portable-runtime/.codex/skills/c1/a").write_text("p");(home/".codex/skills/c1/a").write_text("l");(p/"portable-runtime/.codex/skills/c2").mkdir();(home/".codex/skills/c2").mkdir();(p/"portable-runtime/.codex/skills/c2/a").write_text("p");(home/".codex/skills/c2/a").write_text("l")
 package=Path("00_RUNTIME_GOVERNANCE/evolution/paishu-skill-governance-agent-20260828-01/staging/current-rebuild-release-plan-staging/restored-candidate/PAISHU-Codex-Current/portable-runtime/.codex/skills").resolve();portable=Path("portable-runtime/.codex/skills").resolve();xrels=["prototype-distiller/LICENSE","user-insight-commander/CHANGELOG.md"]
 for rel in xrels:
  (p/"portable-runtime/.codex/skills"/rel).parent.mkdir(parents=True,exist_ok=True);(home/".codex/skills"/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(package/rel,p/"portable-runtime/.codex/skills"/rel);shutil.copy2(portable/rel,home/".codex/skills"/rel)
 (home/".codex/memories/keep").write_text("memory");sm=t/"skills.json";mm=t/"memory.json";sh=manifest(home/".codex/skills",sm,["keep","keep/x"]);mh=manifest(home/".codex/memories",mm,["keep"]);canonical=t/"canonical";canonical.mkdir();rels=["ai-training-courseware-expert/{engines,shared,references,scripts,examples}","structured-text-pipeline/references","tender-writing-expert/{engines,shared,references}"];pairs=["1b8d75cddd44f89fe2b58cfd87fe3bcb0e28066683687b2403ba740138a303cc","6faf56d861f787e0e937eddb0a34642ca93e082a4e089f9d457e25c5ac60eb1d","6cc6a6b0290ba783e91c9bb018146b29b8c51c0d1731c746d6bd18f06d8309e5"];entries=[]
 for rel in rels:
  cp=canonical/rel;lp=home/".codex/skills"/rel;cp.mkdir(parents=True);lp.mkdir(parents=True);(p/"portable-runtime/.codex/skills"/rel).parent.mkdir(parents=True,exist_ok=True);ps=os.lstat(cp);ls=os.lstat(lp);entries.append({"path":rel,"portable_realpath":str(cp.resolve()),"portable":{"inode":ps.st_ino,"mtime_ns":ps.st_mtime_ns,"mode":493,"type":"directory","empty":True,"symlink":False},"live":{"inode":ls.st_ino,"mtime_ns":ls.st_mtime_ns,"mode":493,"type":"directory","empty":True,"symlink":False},"pair_fingerprint_sha256":pairs[len(entries)]})
 cm=t/"canonical.json";cm.write_text(json.dumps({"schema_version":"paishu/restore-canonical-empty-directory-manifest-v1","entries":entries},sort_keys=True));ch=hashlib.sha256(cm.read_bytes()).hexdigest()
 if cid in {"reconciled","apply","skills-manifest","memory-manifest","no-delete","apply-preserve"}:
  (home/".codex/skills/c1/a").write_text("p");(home/".codex/skills/c2/a").write_text("p")
 if cid in {"empty","empty-apply"}:shutil.rmtree(home);home.mkdir()
 tm=R.parent/"r7-package-transform-reconciliation/EXACT2-TRANSFORM-MANIFEST.json";env={**os.environ,"HOME":str(home),"PAISHU_SKILLS_PRESERVATION_MANIFEST":str(sm.resolve()),"PAISHU_SKILLS_PRESERVATION_SHA256":sh,"PAISHU_MEMORY_PRESERVATION_MANIFEST":str(mm.resolve()),"PAISHU_MEMORY_PRESERVATION_SHA256":mh,"PAISHU_CANONICAL_EMPTY_MANIFEST":str(cm.resolve()),"PAISHU_CANONICAL_EMPTY_SHA256":ch,"PAISHU_PACKAGE_TRANSFORM_MANIFEST":str(tm.resolve()),"PAISHU_PACKAGE_TRANSFORM_SHA256":hashlib.sha256(tm.read_bytes()).hexdigest()}
 if cid=="missing-skills":env.pop("PAISHU_SKILLS_PRESERVATION_MANIFEST")
 if cid=="missing-memory":env.pop("PAISHU_MEMORY_PRESERVATION_MANIFEST")
 if cid=="wrong-hash":env["PAISHU_CANONICAL_EMPTY_SHA256"]="0"*64
 if cid=="skills-hash":env["PAISHU_SKILLS_PRESERVATION_SHA256"]="0"*64
 if cid=="memory-hash":env["PAISHU_MEMORY_PRESERVATION_SHA256"]="0"*64
 if cid=="skills-hash":env["PAISHU_PACKAGE_TRANSFORM_SHA256"]="0"*64
 if cid=="transform-rule":d=json.loads(tm.read_text());d["rows"][0]["replacement"]["to"]="OTHER";q=t/"transform.json";q.write_text(json.dumps(d));env["PAISHU_PACKAGE_TRANSFORM_MANIFEST"]=str(q.resolve());env["PAISHU_PACKAGE_TRANSFORM_SHA256"]=hashlib.sha256(q.read_bytes()).hexdigest()
 if cid=="relative":env["PAISHU_CANONICAL_EMPTY_MANIFEST"]="canonical.json"
 if cid=="manifest-symlink":q=t/"real.json";cm.rename(q);os.symlink(q,cm)
 if cid=="manifest-hardlink":os.link(cm,t/"hard")
 if cid=="manifest-mode":os.chmod(cm,0o666)
 if cid=="schema":cm.write_text("{}");env["PAISHU_CANONICAL_EMPTY_SHA256"]=hashlib.sha256(cm.read_bytes()).hexdigest()
 if cid in {"unbound","extra-target"}:(home/".codex/skills/extra").mkdir()
 if cid=="hash-drift":d=json.loads(cm.read_text());d["entries"][0]["pair_fingerprint_sha256"]="0"*64;cm.write_text(json.dumps(d));env["PAISHU_CANONICAL_EMPTY_SHA256"]=hashlib.sha256(cm.read_bytes()).hexdigest()
 if cid=="type-drift":q=home/".codex/skills"/rels[0];shutil.rmtree(q);q.write_text("x")
 if cid=="mode-drift":os.chmod(home/".codex/skills"/rels[0],0o700)
 if cid=="target-symlink":q=home/".codex/skills"/rels[0];shutil.rmtree(q);os.symlink(canonical/rels[0],q)
 if cid=="source-symlink":q=canonical/rels[0];shutil.rmtree(q);os.symlink(canonical/rels[1],q)
 if cid=="prompt-conflict":(home/".codex/AGENTS.md").write_text("wrong")
 if cid=="agent-conflict":(p/"portable-runtime/.codex/agents/a").write_text("p");(home/".codex/agents/a").write_text("l")
 mode="--apply" if cid in {"apply","apply-preserve","empty-apply"} else "--dry-run";proc=subprocess.run(["bash",str(p/"scripts/restore_on_new_mac.sh"),mode],cwd=p,env=env,capture_output=True,text=True);preserved=(home/".codex/skills/keep/x").exists() if home.exists() else True;copied=(home/".codex/skills/new/SKILL.md").exists() if mode=="--apply" else True
 if mode=="--apply":
  expected=["fd4b3e68dc1f7970dd7f0245bb66e998dd892a0e0767ab88f3cb4c9f7fe72dbf","fb24c9052ec8938a695e9107c68d8870f8448eec9f9afada6d6d71bddc9488f3"] if cid=="empty-apply" else ["5ee53d4dd67b4b7a8df9a99d4b139580339cda36f47697ebab4ab430f8582827","350d6097e09787c22448798daaddb7a51f8483f0194c3a7b757a23f6af05c860"]
  copied=copied and all((home/".codex/skills"/rel).is_file() and hashlib.sha256((home/".codex/skills"/rel).read_bytes()).hexdigest()==expected[i] for i,rel in enumerate(xrels))
 return proc.returncode,proc.stdout+proc.stderr,preserved,copied
def main():
 rows=[]
 for cl,cases in (("positive",POS),("negative",NEG),("adversarial",ADV)):
  for cid in cases:
   with tempfile.TemporaryDirectory(dir=R,prefix="matrix-") as td:code,out,preserved,copied=fixture(td,cid)
   expect=0 if cid in POS or cid=="apply-preserve" else 1;ok=code==expect and (preserved or cid in {"empty","empty-apply"}) and copied and "--delete" not in C.read_text();rows.append({"id":cid,"class":cl,"ok":ok,"exit":code,"ready1":"restore_dry_run_ready=1" in out,"preserved":preserved,"copied":copied})
 result={"counts":{"positive":6,"negative":12,"adversarial":11},"passed":sum(x["ok"] for x in rows),"failed":sum(not x["ok"] for x in rows),"results":rows};print(json.dumps(result,sort_keys=True,indent=2));raise SystemExit(0 if result["failed"]==0 else 1)
if __name__=="__main__":main()
