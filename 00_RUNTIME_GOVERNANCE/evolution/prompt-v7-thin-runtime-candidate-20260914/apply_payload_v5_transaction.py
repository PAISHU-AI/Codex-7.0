#!/usr/bin/env python3
"""Apply the exact sixteen-file V4 payload with in-memory compensation."""
from __future__ import annotations
import hashlib,importlib.util,json,os,stat,subprocess,sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
P=Path(__file__).resolve().parents[3];S=Path(__file__).resolve().parent;M=S/"V7-ATOMIC-EXACT-PREPOST-MANIFEST-v5.json";Q=P/"00_RUNTIME_GOVERNANCE/queues/queue-20260914-v7-prompt-migration-v5-successor.json";E=P/"portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py";TASK="REMEDIATE-SLICE-b19b019e622788607ea1e3596f752443";RECEIPT=S/"V7-V5-ATOMIC-APPLY-RECEIPT.json";RESULT=S/"v5-slice-success-result.json"
def sha_bytes(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def sha_file(p:Path)->str:return sha_bytes(p.read_bytes())
def atomic(path:Path,body:bytes,mode:int,token:str)->None:
 tmp=path.parent/f".{path.name}.paishu-v5-{token}.tmp";fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL,mode)
 try:os.write(fd,body);os.fsync(fd);os.fchmod(fd,mode)
 finally:os.close(fd)
 os.replace(tmp,path);d=os.open(path.parent,os.O_RDONLY)
 try:os.fsync(d)
 finally:os.close(d)
def run(argv:list[str])->dict:
 c=subprocess.run(argv,cwd=P,text=True,capture_output=True,check=False,env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1"});text=c.stdout+c.stderr
 return {"argv":argv,"exit_code":c.returncode,"stdout_sha256":sha_bytes(c.stdout.encode()),"stderr_sha256":sha_bytes(c.stderr.encode()),"output_tail":text[-800:]}
def main()->int:
 if RECEIPT.exists() or RESULT.exists():raise SystemExit("receipt/result already exists")
 if sha_file(M)!="5d0ec541ad63cca2e7f4f1b51f2984b4e2d37cef6f5246a2aabf8b8be638dd57":raise SystemExit("manifest drift")
 spec=importlib.util.spec_from_file_location("v4_apply_engine",E);engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine);q=engine.load_queue(Q);record=q["tasks"][TASK]
 if q["revision"]!=114 or record["status"]!="RUNNING" or not isinstance(record.get("lease"),dict):raise SystemExit("Queue claim state invalid")
 manifest=json.loads(M.read_text());loaded=[];preimages={};created=[];changed=[]
 communication=P/"portable-runtime/.codex/skills/yonghu-preferences/user-skills/communication-style.md";communication_pre=sha_file(communication)
 for i,row in enumerate(manifest["targets"]):
  t=Path(row["target_realpath"]);payload=Path(row["payload_path"]);body=payload.read_bytes()
  if sha_bytes(body)!=row["candidate_post_sha256"]:raise SystemExit("payload drift")
  pre=row["source_pre_sha256"]
  if pre=="missing":
   if t.exists() or t.is_symlink():raise SystemExit("missing prestate drift")
   mode=0o755 if t.parent.name=="scripts" and t.suffix==".py" else 0o644;old=None
  else:
   if not t.is_file() or t.is_symlink() or sha_file(t)!=pre:raise SystemExit("prehash drift")
   old=t.read_bytes();mode=stat.S_IMODE(t.stat().st_mode);preimages[str(t)]=(old,mode)
  loaded.append((i,t,body,mode,pre,row["candidate_post_sha256"]))
 token=f"{os.getpid()}"
 validations=[];compensated=False
 try:
  for i,t,body,mode,pre,post in loaded:
   atomic(t,body,mode,f"{token}-{i}");changed.append(str(t));
   if pre=="missing":created.append(str(t))
  for _,t,_,_,_,post in loaded:
   if sha_file(t)!=post:raise RuntimeError("posthash mismatch")
  commands=[
   [sys.executable,"-B","scripts/audit_runtime_version_contract.py"],
   [sys.executable,"-B","scripts/validate_runtime_manifest.py","--root",str(P)],
   [sys.executable,"-B","scripts/validate_prompt_slimming_contract.py","--root",str(P)],
   [sys.executable,"-B","scripts/validate_runtime_routing_controls.py","--format","json"],
   [sys.executable,"-B","tests/test_validate_prompt_slimming_contract.py"],
   [sys.executable,"-B","-m","unittest","tests/test_validate_runtime_routing_controls.py"],
  ]
  for argv in commands:
   v=run(argv);validations.append(v)
   if v["exit_code"]!=0:raise RuntimeError("validator failed:"+argv[-1])
  if sha_file(communication)!=communication_pre:raise RuntimeError("communication-style changed")
  behavior=sum(line.startswith("| B") for line in (S/"BEHAVIOR-ACCEPTANCE-MATRIX.md").read_text().splitlines())
  if behavior!=26:raise RuntimeError("behavior account mismatch")
 except Exception as exc:
  compensated=True
  for target in reversed(changed):
   p=Path(target)
   if target in preimages:
    old,mode=preimages[target];atomic(p,old,mode,f"restore-{token}-{len(changed)}")
   else:
    try:p.unlink()
    except FileNotFoundError:pass
  for _,t,_,_,pre,_ in loaded:
   expected=pre
   current="missing" if not t.exists() else sha_file(t)
   if current!=expected:raise SystemExit("compensation verification failed")
  receipt={"schema_version":"paishu-prompt-v7/v5-atomic-apply-receipt-v1","status":"rolled_back","error_class":"validation","error_code":"POST_APPLY_VALIDATION_FAILED","detail":str(exc),"target_count":16,"changed_before_compensation":len(changed),"compensation_performed":True,"final_target_state":"prestate_restored","validations":validations,"runtime_mutation_performed":False}
  RECEIPT.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n");return 1
 post={str(t):post for _,t,_,_,_,post in loaded};approval=record["approval"];lease=record["lease"];changed_pre={str(t):pre for _,t,_,_,pre,_ in loaded}
 a3={"schema_version":engine.A3_NO_OVERWRITE_POST_HASH_RECEIPT_SCHEMA,"queue_id":q["queue_id"],"task_id":TASK,"approval_bundle_sha256":approval["plan_authorization_bundle_sha256"],"prehash_digest":engine.sha256_bytes(engine.canonical_json(changed_pre)),"lease_token_sha256":engine.sha256_bytes(lease["token"].encode()),"post_hashes":post}
 receipt={"schema_version":"paishu-prompt-v7/v5-atomic-apply-receipt-v1","status":"applied","queue_revision_at_apply":114,"manifest_sha256":sha_file(M),"target_count":16,"posthash_verified":16,"created_count":len(created),"updated_count":16-len(created),"communication_style_sha256":communication_pre,"behavior_case_count":26,"validations":validations,"compensation_performed":False,"excluded_surfaces_modified":False,"runtime_mutation_performed":True,"applied_at":datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds")};RECEIPT.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
 result={"schema_version":engine.RESULT_SCHEMA,"task_id":TASK,"outcome":"SUCCEEDED","redacted_summary":"Applied the exact compatibility-preserving V5 sixteen-file source transaction; all post-hashes and source validators passed, with no Live, Current, Host-memory, provider, install, permission, cleanup or publication action.","evidence_refs":["v4-manifest-sha256:"+sha_file(M),"posthash:16/16","runtime-version:pass","prompt-manifest-routing:pass"],"verification_evidence":["six source validator commands passed","communication-style unchanged","26 behavior cases accounted"],"runtime_mutation":True,"sensitive_data_included":False,"raw_session_content_included":False,"a3_no_overwrite_post_hash_receipt":a3};RESULT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n");return 0
if __name__=="__main__":raise SystemExit(main())
