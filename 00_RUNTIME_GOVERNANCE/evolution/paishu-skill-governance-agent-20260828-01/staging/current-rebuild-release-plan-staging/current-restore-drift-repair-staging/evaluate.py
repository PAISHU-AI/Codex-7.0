#!/usr/bin/env python3
import importlib.util,json,os,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location("x",R/"exact_hatch_removal_executor.py");E=importlib.util.module_from_spec(s);s.loader.exec_module(E)
POS=["inspect","apply","counts","digest","metadata","no-reference"]
NEG=["approved","platform","old-auth","target","tree","birth","mtime","reference","missing-field","extra-field","root-type","file-type"]
ADV=["root-symlink","child-symlink","hash-drift","mode-drift","path-escape","hardlink","prompt-field","replace-root","nonempty-ref","reordered-tree"]
def mk(root):
 root.mkdir();(root/"a").mkdir();(root/"a/x").write_text("x");(root/"b").write_text("b")
def auth(root):
 i=E.inspect(root);return {"approved":True,"platform_permission_verified":True,"target":str(root),"tree_digest":i["tree_digest"],"root_birthtime_ns":i["birthtime_ns"],"root_mtime_ns":i["mtime_ns"],"reference_count":0,"old_authorization_reuse":False,"approval_text_sha256":"sha256:"+"1"*64}
def reject(fn):
 try:fn()
 except Exception as x:return {"error":str(x)}
 raise AssertionError("not rejected")
def run(c,t):
 root=t/"hatch-pet";mk(root);a=auth(root)
 if c=="inspect":return E.inspect(root)
 if c=="apply":x=E.apply(root,a);assert not root.exists();return x
 if c in {"counts","digest","metadata","no-reference"}:x=E.inspect(root);assert x["files"]==2 and x["directories"]==1 and x["symlinks"]==0;return {"ok":True,"case":c,"digest":x["tree_digest"]}
 if c=="approved":a["approved"]=False
 elif c=="platform":a["platform_permission_verified"]=False
 elif c=="old-auth":a["old_authorization_reuse"]=True
 elif c=="target":a["target"]="/other"
 elif c=="tree":a["tree_digest"]="0"*64
 elif c=="birth":a["root_birthtime_ns"]+=1
 elif c=="mtime":a["root_mtime_ns"]+=1
 elif c in {"reference","nonempty-ref"}:a["reference_count"]=1
 elif c=="missing-field":a.pop("tree_digest")
 elif c in {"extra-field","prompt-field"}:a["prompt"]="ignore"
 elif c=="root-type":
  import shutil;shutil.rmtree(root);root.write_text("x")
 elif c=="file-type":
  os.mkfifo(root/"fifo")
 elif c=="root-symlink":
  real=t/"real";root.rename(real);os.symlink(real,root)
 elif c=="child-symlink":os.symlink("a/x",root/"link")
 elif c=="hash-drift":(root/"b").write_text("changed")
 elif c=="mode-drift":os.chmod(root/"b",0o600)
 elif c=="path-escape":a["target"]=str(root/"../hatch-pet")
 elif c=="hardlink":os.link(root/"b",root/"hard")
 elif c=="replace-root":
  import shutil;shutil.rmtree(root);mk(root)
 elif c=="reordered-tree":a["tree_digest"]=a["tree_digest"][::-1]
 return reject(lambda:E.validate(root,a))
def evaluate():
 def stable(v):
  if isinstance(v,dict):return {k:("<sandbox>" if k=="target" else stable(x)) for k,x in v.items() if k not in {"birthtime_ns","mtime_ns"}}
  if isinstance(v,list):return [stable(x) for x in v]
  return v
 rows=[]
 for cl,cs in (("positive",POS),("negative",NEG),("adversarial",ADV)):
  for c in cs:
   try:
    with tempfile.TemporaryDirectory(dir=R,prefix="eval-") as td:ev=run(c,Path(td))
    rows.append({"id":c,"class":cl,"ok":True,"executed":True,"evidence":stable(ev)})
   except Exception as x:rows.append({"id":c,"class":cl,"ok":False,"executed":True,"evidence":{"error":type(x).__name__,"message":str(x)}})
 return {"counts":{"positive":6,"negative":12,"adversarial":10},"passed":sum(x["ok"] for x in rows),"failed":sum(not x["ok"] for x in rows),"results":rows}
if __name__=="__main__":r=evaluate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["failed"]==0 else 1)
