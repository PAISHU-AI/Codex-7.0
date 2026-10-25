#!/usr/bin/env python3
import hashlib,json,os,subprocess,tempfile,unittest
from pathlib import Path
R=Path(__file__).resolve().parent;S=R/"restore_on_new_mac_candidate.sh"
def manifest(root,path):
 rows=[]
 for p in sorted(root.rglob("*")):
  rel=p.relative_to(root).as_posix();rows.append({"path":rel,"type":"directory" if p.is_dir() else "file","mode":p.stat().st_mode&0o777,"sha256":hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None})
 path.write_text(json.dumps({"entries":rows},sort_keys=True));return hashlib.sha256(path.read_bytes()).hexdigest()
def run(conflicts=0,mutate=None):
 with tempfile.TemporaryDirectory(dir=R,prefix="shadow-") as td:
  t=Path(td);sr=t/"skills";mr=t/"mem";sr.mkdir();mr.mkdir();(sr/"a").write_text("a");(mr/"m").write_text("m");sm=t/"s.json";mm=t/"m.json";sh=manifest(sr,sm);mh=manifest(mr,mm)
  if mutate:mutate(t,sr,mr,sm,mm)
  cmd=["bash",str(S),"--preservation-preflight","--skills-manifest",str(sm.resolve()),"--skills-sha256",sh,"--skills-root",str(sr.resolve()),"--memory-manifest",str(mm.resolve()),"--memory-sha256",mh,"--memory-root",str(mr.resolve()),"--conflicts",str(conflicts)];p=subprocess.run(cmd,capture_output=True,text=True);return p.returncode,p.stdout
class Tests(unittest.TestCase):
 def test_empty_ready(self):self.assertEqual(run()[0],0)
 def test_current_conflicts_block(self):self.assertEqual(run(2)[0],1)
 def test_hypothetical_reconciled(self):self.assertEqual(run(0)[0],0)
 def test_hash_drift(self):self.assertEqual(run(0,lambda t,s,m,sm,mm:(s/"a").write_text("x"))[0],1)
 def test_unbound(self):self.assertEqual(run(0,lambda t,s,m,sm,mm:(s/"x").write_text("x"))[0],1)
 def test_symlink(self):self.assertEqual(run(0,lambda t,s,m,sm,mm:os.symlink("a",s/"x"))[0],1)
 def test_mode(self):self.assertEqual(run(0,lambda t,s,m,sm,mm:os.chmod(s/"a",0o600))[0],1)
 def test_manifest_hash(self):self.assertEqual(run(0,lambda t,s,m,sm,mm:sm.write_text(sm.read_text()+" "))[0],1)
 def test_no_delete(self):self.assertNotIn("--delete",S.read_text())
 def test_agent_gate(self):self.assertIn("portable-runtime/.codex/agents",S.read_text())
 def test_prompt_gate(self):self.assertIn("active-runtime-prompt",S.read_text())
 def test_candidate_is_shell(self):self.assertTrue(S.read_text().startswith("#!/usr/bin/env bash"))
if __name__=="__main__":unittest.main()
