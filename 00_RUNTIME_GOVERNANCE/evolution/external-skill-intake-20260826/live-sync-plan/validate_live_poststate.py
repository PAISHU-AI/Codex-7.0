#!/usr/bin/env python3
"""Read-only three-target Live parity and route validation."""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def tree(root):
 rows=[]
 for p in root.rglob("*"):
  if p.is_symlink(): raise ValueError("symlink")
  if p.is_file() and p.name!=".DS_Store" and "__pycache__" not in p.parts and p.suffix not in {".pyc",".pyo"}:
   r=p.relative_to(root).as_posix(); rows.append((r,f"{sha(p)}  ./{r}\n"))
 return "sha256:"+hashlib.sha256("".join(x for _,x in sorted(rows)).encode()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--check",action="store_true",required=True);ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--workspace-root",type=Path,required=True);a=ap.parse_args();p=json.loads(a.plan.read_text());live=Path(p["live_root"]);e=[]
 for t in p["targets"]:
  target=live/t["target"]
  actual=tree(target) if t["kind"]=="skill-tree" else sha(target)
  if actual!=(t.get("post_tree_sha256") or t.get("post_sha256")):e.append(t["target"])
 index=(live/"yonghu-preferences/user-skills/installed-professional-skills-index.md").read_text(); names=[]
 for d in live.iterdir():
  f=d/"SKILL.md"
  if f.is_file():
   m=re.search(r"^name:\s*[\"']?([^\n\"']+)",f.read_text(encoding="utf-8-sig"),re.M)
   if m:names.append(m.group(1).strip())
 routed=[]
 for line in index.splitlines():
  cells=re.findall(r"`([^`]+)`",line)
  if line.startswith("|") and len(cells)>=2 and cells[1] not in {"Engineering","Content / Creative"}:routed.append(cells[1])
 if len(names)!=335 or set(names)!=set(routed) or len(routed)!=len(set(routed)):e.append("route")
 if re.findall(r"^\| Active route \| `([^`]+)` \|$",index,re.M)!=["PAISHU Source Route"]:e.append("active-route")
 print(json.dumps({"schema":"paishu-live-poststate-check/v1","ok":not e,"target_count":3,"live_skill_count":len(names),"active_route_count":1 if "active-route" not in e else 0,"fresh_session_discovery":"separate","errors":e},indent=2));raise SystemExit(0 if not e else 1)
if __name__=="__main__":main()
