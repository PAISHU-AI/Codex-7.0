#!/usr/bin/env python3
import hashlib,json,os,subprocess,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;P=R/"fresh-restored-r3/PAISHU-Codex-Current";S=P/"scripts/restore_on_new_mac.sh";M=P/"00_RUNTIME_GOVERNANCE/manifests"
CASES=[*( (f"P{i:02}","positive","ok") for i in range(1,7)),
 ("N01","negative","empty_hash"),("N02","negative","transform_hash"),("N03","negative","source_hash"),("N04","negative","empty_missing"),("N05","negative","transform_missing"),("N06","negative","source_missing"),("N07","negative","empty_relative"),("N08","negative","transform_relative"),("N09","negative","source_relative"),("N10","negative","old_source"),("N11","negative","self_zip"),("N12","negative","unknown_arg"),
 ("A01","adversarial","empty_symlink"),("A02","adversarial","transform_symlink"),("A03","adversarial","source_symlink"),("A04","adversarial","empty_hardlink"),("A05","adversarial","transform_hardlink"),("A06","adversarial","source_hardlink"),("A07","adversarial","empty_mode"),("A08","adversarial","transform_mode"),("A09","adversarial","duplicate_json"),("A10","adversarial","memory_symlink")]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(case):
 cid,kind,action=case
 with tempfile.TemporaryDirectory(prefix="r13-r1-shell-") as td:
  t=Path(td);home=t/"home";home.mkdir();env={**os.environ,"HOME":str(home),"PYTHONDONTWRITEBYTECODE":"1"};args=[str(S),"--dry-run"]
  copies={}
  for key,name in (("EMPTY","current-canonical-empty-directories.json"),("TRANSFORM","current-package-transform-manifest.json"),("SOURCE","current-package-source-manifest.json")):
   p=t/name;p.write_bytes((M/name).read_bytes());os.chmod(p,0o644);copies[key]=p;env[f"PAISHU_{'CANONICAL_EMPTY' if key=='EMPTY' else 'PACKAGE_'+key}_MANIFEST"]=str(p);env[f"PAISHU_{'CANONICAL_EMPTY' if key=='EMPTY' else 'PACKAGE_'+key}_SHA256"]=sha(p)
  if action.endswith("_hash"):env[f"PAISHU_{'CANONICAL_EMPTY' if action.startswith('empty') else 'PACKAGE_TRANSFORM' if action.startswith('transform') else 'PACKAGE_SOURCE'}_SHA256"]="0"*64
  elif action.endswith("_missing"):env[f"PAISHU_{'CANONICAL_EMPTY' if action.startswith('empty') else 'PACKAGE_TRANSFORM' if action.startswith('transform') else 'PACKAGE_SOURCE'}_MANIFEST"]=str(t/"missing")
  elif action.endswith("_relative"):env[f"PAISHU_{'CANONICAL_EMPTY' if action.startswith('empty') else 'PACKAGE_TRANSFORM' if action.startswith('transform') else 'PACKAGE_SOURCE'}_MANIFEST"]="relative.json"
  elif action in {"old_source","self_zip","duplicate_json"}:
   p=copies["SOURCE"]
   if action=="old_source":v=json.loads(p.read_text());v["rows"][0]["sha256"]="60230c"+"0"*58;p.write_text(json.dumps(v))
   elif action=="self_zip":v=json.loads(p.read_text());v["zip_sha256"]="0"*64;p.write_text(json.dumps(v))
   else:p.write_text('{"schema_version":"x","schema_version":"y"}')
   env["PAISHU_PACKAGE_SOURCE_SHA256"]=sha(p)
  elif action=="unknown_arg":args=[str(S),"--forbidden"]
  elif action=="memory_symlink":
   m=home/".codex/memories";m.mkdir(parents=True);(m/"bad").symlink_to(t/"outside")
  elif action.endswith("_symlink"):
   key=action.split("_")[0].upper();p=copies[key];real=t/(p.name+".real");p.rename(real);p.symlink_to(real);env[f"PAISHU_{'CANONICAL_EMPTY' if key=='EMPTY' else 'PACKAGE_'+key}_MANIFEST"]=str(p)
  elif action.endswith("_hardlink"):
   key=action.split("_")[0].upper();p=copies[key];link=t/(p.name+".link");os.link(p,link)
  elif action.endswith("_mode"):
   key=action.split("_")[0].upper();os.chmod(copies[key],0o666)
  cp=subprocess.run(args,cwd=P,env=env,text=True,capture_output=True,timeout=20);text=cp.stdout+cp.stderr;ok=cp.returncode==0 if kind=="positive" else cp.returncode!=0
  markers=sorted(x for x in ("restore_dry_run_ready=1","restore_dry_run_ready=0","source_manifest_drift","source_manifest_schema","unsafe_memory","unknown_arg") if x in text)
  return {"id":cid,"class":kind,"executed":True,"ok":ok,"evidence":{"action":action,"exit":cp.returncode,"markers":markers,"entry_output":False,"delete_flag":"--delete" in text}}
def main():
 rows=[run(x) for x in CASES];print(json.dumps({"schema_version":"paishu/r13-r1-actual-shell-eval-v1","counts":{"positive":6,"negative":12,"adversarial":10,"total":28},"all_passed":all(x["ok"] for x in rows),"cases":rows},sort_keys=True,separators=(",",":")))
if __name__=="__main__":main()
