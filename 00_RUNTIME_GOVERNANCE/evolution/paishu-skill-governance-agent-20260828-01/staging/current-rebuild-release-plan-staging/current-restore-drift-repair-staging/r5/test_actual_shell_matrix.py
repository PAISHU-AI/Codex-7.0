#!/usr/bin/env python3
import hashlib,json,os,shutil,stat,subprocess,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;C=R/"restore_on_new_mac_candidate.sh"
POS=["empty","reconciled","apply","skills-manifest","memory-manifest","no-delete"]
NEG=["conflicts","missing-skills","missing-memory","wrong-hash","relative","manifest-symlink","manifest-hardlink","manifest-mode","schema","unbound","hash-drift","type-drift"]
ADV=["mode-drift","target-symlink","source-symlink","prompt-conflict","agent-conflict","extra-target","memory-hash","skills-hash","delete-static","apply-preserve"]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def manifest(root,path,only):
 rows=[]
 for rel in only:
  p=root/rel;s=os.lstat(p);kind="directory" if stat.S_ISDIR(s.st_mode) else "file";rows.append({"path":rel,"type":kind,"mode":stat.S_IMODE(s.st_mode),"sha256":sha(p) if kind=="file" else None})
 path.write_text(json.dumps({"entries":rows},sort_keys=True));os.chmod(path,0o644);return sha(path)
def fixture(td,cid):
 t=Path(td);p=t/"project";home=t/"home";(p/"scripts").mkdir(parents=True);shutil.copy2(C,p/"scripts/restore_on_new_mac.sh");(p/"scripts/verify_restored_runtime.sh").write_text("#!/bin/sh\nexit 0\n");os.chmod(p/"scripts/verify_restored_runtime.sh",0o755)
 for rel in ("portable-runtime/.codex/skills","portable-runtime/.codex/memories","portable-runtime/.codex/agents","portable-runtime/.agents/skills"): (p/rel).mkdir(parents=True)
 (p/"00_RUNTIME_GOVERNANCE/state").mkdir(parents=True);(p/"skill_system/codex-v5").mkdir(parents=True);(p/"00_RUNTIME_GOVERNANCE/state/runtime-version.json").write_text(json.dumps({"active_prompt_files":{"runtime":"runtime.md"}}));(p/"skill_system/codex-v5/runtime.md").write_text("prompt")
 for rel in (".codex/skills",".codex/memories",".codex/agents",".agents/skills"): (home/rel).mkdir(parents=True)
 (p/"portable-runtime/.codex/skills/new").mkdir();(p/"portable-runtime/.codex/skills/new/SKILL.md").write_text("new");(home/".codex/skills/keep").mkdir();(home/".codex/skills/keep/x").write_text("keep");(p/"portable-runtime/.codex/skills/c1").mkdir();(home/".codex/skills/c1").mkdir();(p/"portable-runtime/.codex/skills/c1/a").write_text("p");(home/".codex/skills/c1/a").write_text("l");(p/"portable-runtime/.codex/skills/c2").mkdir();(home/".codex/skills/c2").mkdir();(p/"portable-runtime/.codex/skills/c2/a").write_text("p");(home/".codex/skills/c2/a").write_text("l")
 (home/".codex/memories/keep").write_text("memory");sm=t/"skills.json";mm=t/"memory.json";sh=manifest(home/".codex/skills",sm,["keep","keep/x"]);mh=manifest(home/".codex/memories",mm,["keep"])
 if cid in {"reconciled","apply","skills-manifest","memory-manifest","no-delete","apply-preserve"}:
  (home/".codex/skills/c1/a").write_text("p");(home/".codex/skills/c2/a").write_text("p")
 if cid=="empty":shutil.rmtree(home);home.mkdir()
 env={**os.environ,"HOME":str(home),"PAISHU_SKILLS_PRESERVATION_MANIFEST":str(sm.resolve()),"PAISHU_SKILLS_PRESERVATION_SHA256":sh,"PAISHU_MEMORY_PRESERVATION_MANIFEST":str(mm.resolve()),"PAISHU_MEMORY_PRESERVATION_SHA256":mh}
 if cid=="missing-skills":env.pop("PAISHU_SKILLS_PRESERVATION_MANIFEST")
 if cid=="missing-memory":env.pop("PAISHU_MEMORY_PRESERVATION_MANIFEST")
 if cid in {"wrong-hash","skills-hash"}:env["PAISHU_SKILLS_PRESERVATION_SHA256"]="0"*64
 if cid=="memory-hash":env["PAISHU_MEMORY_PRESERVATION_SHA256"]="0"*64
 if cid=="relative":env["PAISHU_SKILLS_PRESERVATION_MANIFEST"]="skills.json"
 if cid=="manifest-symlink":q=t/"real.json";sm.rename(q);os.symlink(q,sm)
 if cid=="manifest-hardlink":os.link(sm,t/"hard")
 if cid=="manifest-mode":os.chmod(sm,0o666)
 if cid=="schema":sm.write_text("{}")
 if cid in {"unbound","extra-target"}:(home/".codex/skills/extra").mkdir()
 if cid=="hash-drift":(home/".codex/skills/keep/x").write_text("drift")
 if cid=="type-drift":(home/".codex/memories/keep").unlink();(home/".codex/memories/keep").mkdir()
 if cid=="mode-drift":os.chmod(home/".codex/skills/keep/x",0o600)
 if cid=="target-symlink":os.symlink("keep/x",home/".codex/skills/link")
 if cid=="source-symlink":os.symlink("new/SKILL.md",p/"portable-runtime/.codex/skills/link")
 if cid=="prompt-conflict":(home/".codex/AGENTS.md").write_text("wrong")
 if cid=="agent-conflict":(p/"portable-runtime/.codex/agents/a").write_text("p");(home/".codex/agents/a").write_text("l")
 mode="--apply" if cid in {"apply","apply-preserve"} else "--dry-run";proc=subprocess.run(["bash",str(p/"scripts/restore_on_new_mac.sh"),mode],cwd=p,env=env,capture_output=True,text=True);preserved=(home/".codex/skills/keep/x").exists() if home.exists() else True;copied=(home/".codex/skills/new/SKILL.md").exists() if mode=="--apply" else True;return proc.returncode,proc.stdout+proc.stderr,preserved,copied
def main():
 rows=[]
 for cl,cases in (("positive",POS),("negative",NEG),("adversarial",ADV)):
  for cid in cases:
   with tempfile.TemporaryDirectory(dir=R,prefix="matrix-") as td:code,out,preserved,copied=fixture(td,cid)
   expect=0 if cid in POS or cid=="apply-preserve" else 1;ok=code==expect and (preserved or cid=="empty") and copied and "--delete" not in C.read_text();rows.append({"id":cid,"class":cl,"ok":ok,"exit":code,"ready1":"restore_dry_run_ready=1" in out,"preserved":preserved,"copied":copied})
 result={"counts":{"positive":6,"negative":12,"adversarial":10},"passed":sum(x["ok"] for x in rows),"failed":sum(not x["ok"] for x in rows),"results":rows};print(json.dumps(result,sort_keys=True,indent=2));raise SystemExit(0 if result["failed"]==0 else 1)
if __name__=="__main__":main()
