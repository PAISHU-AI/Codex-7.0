#!/usr/bin/env python3
import hashlib,importlib.util,json,os,shutil,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location("e",R/"restore_promotion_executor_r1.py");E=importlib.util.module_from_spec(s);s.loader.exec_module(E)
POS=["inspect","success","create2","replace","receipt","order"];NEG=["source","prehash","no-overwrite","platform","approved","fields","contract","approval","receipt-exists","target-order","mode","target-symlink"];ADV=["after0","after1","link","replace-fault","dir-fsync","afterterminal","created-drift","source-symlink","target-hardlink","extra-binding"]
class Bomb:
 def __init__(self,fn=None):self.x=False;self.fn=fn
 def __call__(self):
  if not self.x:self.x=True;self.fn and self.fn();raise RuntimeError("fault")
def setup(t):
 control=t/"control";control.mkdir();(control/"schemas").mkdir();shutil.copy2(R/"schemas/authorization.json",control/"schemas/authorization.json");shutil.copy2(R/"schemas/receipt.json",control/"schemas/receipt.json");targets=[t/"m1.json",t/"m2.json",t/"restore.sh"];sources=[t/"s1",t/"s2",t/"s3"]
 for i,s in enumerate(sources):shutil.copy2(E.SOURCES[i],s)
 shutil.copy2(Path("scripts/restore_on_new_mac.sh"),targets[2]);E.TEST={"targets":targets,"sources":sources,"control":control,"faults":{}}
 body={"schema_version":"paishu/restore-promotion-exact3-r1-contract-v1","target_count":3,"terminal_index":2,"authorization_schema_sha256":"sha256:"+E.sha(control/"schemas/authorization.json"),"receipt_schema_sha256":"sha256:"+E.sha(control/"schemas/receipt.json"),"plan_sha256":"sha256:plan","evaluation_sha256":"sha256:eval","shadow_sha256":"sha256:shadow"};body["contract_digest"]="sha256:"+hashlib.sha256(E.canonical(body)).hexdigest();c=control/"contract.json";c.write_text(json.dumps(body));bindings=E.rows();approval=control/"approval.txt";req=[E.executor_sha(),E.sha(c),body["contract_digest"],body["authorization_schema_sha256"],body["receipt_schema_sha256"],body["plan_sha256"],body["evaluation_sha256"],body["shadow_sha256"],E.DIGEST,str(bindings),"platform_permission_verified=true"];approval.write_text("\n".join(req));os.chmod(approval,0o600);a={"approved":True,"platform_permission_verified":True,"executor_sha256":E.executor_sha(),"contract_sha256":E.sha(c),"contract_digest":body["contract_digest"],"authorization_schema_sha256":body["authorization_schema_sha256"],"receipt_schema_sha256":body["receipt_schema_sha256"],"plan_sha256":body["plan_sha256"],"evaluation_sha256":body["evaluation_sha256"],"shadow_sha256":body["shadow_sha256"],"target_binding_digest":E.DIGEST,"bindings":bindings,"approval_text_path":str(approval),"approval_text_sha256":"sha256:"+E.sha(approval)};ap=control/"auth.json";ap.write_text(json.dumps(a));os.chmod(ap,0o600);q=control/"receipt.json";return targets,sources,c,approval,a,ap,q
def reject(fn):
 try:fn()
 except Exception as x:return {"error":str(x)}
 raise AssertionError("not rejected")
def run(c,t):
 ts,ss,ct,approval,a,ap,q=setup(t)
 if c in POS:
  if c=="inspect":return E.inspect()
  x=E.apply(ap,ct,q);assert x["state"]=="COMMITTED" and x["terminal"] and x["durable"];return {"state":x["state"],"case":c}
 if c=="source":ss[0].write_text("x")
 elif c=="prehash":ts[2].write_text("x")
 elif c=="no-overwrite":ts[0].write_text("x")
 elif c=="platform":a["platform_permission_verified"]=False
 elif c=="approved":a["approved"]=False
 elif c=="fields":a["extra"]=1
 elif c=="contract":d=json.loads(ct.read_text());d["contract_digest"]="x";ct.write_text(json.dumps(d));a["contract_sha256"]=E.sha(ct);a["contract_digest"]="x"
 elif c=="approval":a["approval_text_sha256"]="x"
 elif c=="receipt-exists":q.write_text("x")
 elif c=="target-order":a["bindings"].reverse()
 elif c=="mode":os.chmod(ss[0],0o600)
 elif c=="target-symlink":os.symlink("x",ts[0])
 elif c in {"after0","after1"}:E.TEST["faults"]={c.replace("after","after_"):Bomb()}
 elif c=="link":E.TEST["faults"]={"link":Bomb()}
 elif c=="replace-fault":E.TEST["faults"]={"replace":Bomb()}
 elif c=="dir-fsync":E.TEST["faults"]={"dir_fsync":Bomb()}
 elif c=="afterterminal":E.TEST["faults"]={"after_terminal":Bomb()}
 elif c=="created-drift":E.TEST["faults"]={"after_0":Bomb(lambda:ts[0].write_text("third"))}
 elif c=="source-symlink":ss[0].unlink();os.symlink(E.SOURCES[0],ss[0])
 elif c=="target-hardlink":os.link(ts[2],t/"hard")
 elif c=="extra-binding":a["bindings"].append(a["bindings"][0])
 ap.write_text(json.dumps(a));os.chmod(ap,0o600)
 if c in ADV:
  try:x=E.apply(ap,ct,q)
  except Exception as e:return {"state":"REJECTED","case":c,"error_class":type(e).__name__}
  assert x["state"] in {"COMPENSATED","COMPENSATION_BLOCKED","SETTLEMENT_REQUIRED"};return {"state":x["state"],"case":c}
 return reject(lambda:E.validate_auth(ap,ct,q) if c not in {"source","prehash","no-overwrite","mode","target-symlink","source-symlink","target-hardlink"} else E.inspect())
def evaluate():
 rows=[]
 for cl,cs in (("positive",POS),("negative",NEG),("adversarial",ADV)):
  for c in cs:
   try:
    with tempfile.TemporaryDirectory(dir=R,prefix="eval-") as td:ev=run(c,Path(td))
    if c=="inspect":ev={"ok":ev["ok"],"terminal_index":ev["terminal_index"],"mutation":ev["mutation"],"target_binding_digest":ev["target_binding_digest"]}
    rows.append({"id":c,"class":cl,"ok":True,"evidence":ev})
   except Exception as x:rows.append({"id":c,"class":cl,"ok":False,"evidence":{"error":type(x).__name__}})
 E.TEST=None;return {"counts":{"positive":6,"negative":12,"adversarial":10},"passed":sum(x["ok"] for x in rows),"failed":sum(not x["ok"] for x in rows),"results":rows}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
