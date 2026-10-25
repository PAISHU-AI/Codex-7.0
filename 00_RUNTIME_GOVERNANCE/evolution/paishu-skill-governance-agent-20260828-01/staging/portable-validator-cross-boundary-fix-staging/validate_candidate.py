#!/usr/bin/env python3
import ast,hashlib,json,os,stat
from pathlib import Path
P=Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ");S=P/"portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_progressive_routing.py";C=Path(__file__).parent/"candidate/test_progressive_routing.py";PRE="868fe73ad9c33dbe22edb1a2a259dba669c0b75568f742332d222a13d789e451";POST="1a67212b2d00fafbb4def402b28d299b8253d986b36307486d12cd992d1907c2"
def method_span(text):
 t=ast.parse(text)
 for n in ast.walk(t):
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name=="test_live_context_requires_explicit_root":return n.lineno,n.end_lineno
 raise ValueError("method_missing")
def validate(source=S,candidate=C):
 errs=[]
 for label,p in (("source",source),("candidate",candidate)):
  try:st=os.lstat(p)
  except FileNotFoundError:errs.append(label+"_missing");return {"ok":False,"errors":errs}
  if not stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode) or st.st_nlink!=1:errs.append(label+"_unsafe")
  if stat.S_IMODE(st.st_mode)!=0o644:errs.append(label+"_mode")
 if errs:return {"ok":False,"errors":errs}
 a=source.read_text();b=candidate.read_text();sa=method_span(a);sb=method_span(b);al=a.splitlines(keepends=True);bl=b.splitlines(keepends=True)
 if hashlib.sha256(source.read_bytes()).hexdigest()!=PRE:errs.append("prehash")
 if hashlib.sha256(candidate.read_bytes()).hexdigest()!=POST:errs.append("posthash")
 if al[:sa[0]-1]!=bl[:sb[0]-1] or al[sa[1]:]!=bl[sb[1]:]:errs.append("outside_method_diff")
 m="".join(bl[sb[0]-1:sb[1]])
 for x in ("/Users/hinchamtsang/.codex/agents","shutil.copytree(AGENT,detached","TemporaryDirectory","value.validate(PROJECT)"): 
  if (x.startswith("/Users") and x in m) or (not x.startswith("/Users") and x not in m):errs.append("method_semantics")
 return {"ok":not errs,"errors":errs,"pre":PRE,"post":POST,"method_only":not "outside_method_diff" in errs}
if __name__=="__main__":r=validate();print(json.dumps(r,sort_keys=True,indent=2));raise SystemExit(0 if r["ok"] else 1)
