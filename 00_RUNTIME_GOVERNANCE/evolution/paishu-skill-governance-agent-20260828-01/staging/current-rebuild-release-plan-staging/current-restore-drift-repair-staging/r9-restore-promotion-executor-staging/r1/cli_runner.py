#!/usr/bin/env python3
import importlib.util,json,os,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent
def load(n,p):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
V=load("v",R/"evaluate_r1.py");E=V.E
class Bomb:
 def __call__(self):raise RuntimeError("fault")
def main(c):
 with tempfile.TemporaryDirectory(dir=R,prefix="cli-") as td:
  ts,ss,ct,approval,a,ap,q=V.setup(Path(td));faults={"after0":"after_0","after1":"after_1","afterterminal":"after_terminal","postverify":"postverify","link":"link","replace":"replace","fsync":"dir_fsync"}
  if c in faults:E.TEST["faults"]={faults[c]:Bomb()}
  if c=="platform":a["platform_permission_verified"]=False
  if c=="approval":a["approval_text_sha256"]="x"
  if c=="contract":d=json.loads(ct.read_text());d["contract_digest"]="x";ct.write_text(json.dumps(d));a["contract_sha256"]=E.sha(ct);a["contract_digest"]="x"
  if c=="schema":(Path(td)/"control/schemas/authorization.json").write_text("{}")
  if c=="source":ss[0].write_text("x")
  if c=="nooverwrite":ts[0].write_text("x")
  if c=="symlink":os.symlink("x",ts[0])
  if c=="hardlink":os.link(ts[2],Path(td)/"hard")
  if c=="mode":os.chmod(ss[0],0o600)
  if c=="receipt":q.write_text("x")
  ap.write_text(json.dumps(a));os.chmod(ap,0o600)
  sys.argv=["x","inspect"] if c=="inspect" else ["x","apply","--contract",str(ct),"--authorization",str(ap),"--receipt",str(q)];return E.main()
if __name__=="__main__":raise SystemExit(main(sys.argv[1]))
