from __future__ import annotations
import importlib.util,json,os,shutil,subprocess,sys,tempfile,unittest
from pathlib import Path
AGENT=Path(__file__).resolve().parents[1];PROJECT=Path(os.environ.get("PAISHU_TEST_PROJECT_ROOT",Path(__file__).resolve().parents[5])).resolve();VALIDATOR=AGENT/"scripts/validate_progressive_routing.py";SCANNER=PROJECT/"portable-runtime/.codex/skills/professional-skill-factory/scripts/audit_next_read.py";SKILLS=("ad-copywriter","master-voice-writer","sdse-strategic-diagnosis");TASKSET=AGENT/"evals/FROZEN-SHADOW-TASKSET.jsonl"
def module(agent=None):
    spec=importlib.util.spec_from_file_location("progressive",VALIDATOR);value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);agent=agent or PROJECT/"portable-runtime/.codex/agents/paishu-ceo-agent";value.AGENT_ROOT=agent;value.REGISTRY=agent/"contracts/progressive-routing-registry.json";value.CATALOG=agent/"contracts/executable-task-catalog.json";value.CAPABILITIES=agent/"contracts/internal-capability-registry.json";value.SCHEMAS=(agent/"contracts/schemas/progressive-routing-registry-v1.schema.json",agent/"contracts/schemas/progressive-routing-node-receipt-l1-v1.schema.json",agent/"contracts/schemas/progressive-routing-node-receipt-l2-v1.schema.json");return value
def footer(target="SKILL.md"):return f"# Fixture\n\n## 📍 Next-Read Recommendations\n\n🧭 `fixture > done` · 契约回执：已完成\n\n- → 回主控 [{target}]({target})\n"
def run(root):return subprocess.run([sys.executable,"-B",str(SCANNER),str(root)],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=30)
class Tests(unittest.TestCase):
    def test_registry(self):
        r=module().validate(PROJECT);self.assertTrue(r["ok"],r["errors"]);self.assertEqual((r["node_count"],r["edge_count"]),(12,11))
    def test_portable_default_resolution(self):
        self.assertTrue(module().validate()["ok"])
    def test_live_context_requires_explicit_root(self):
        with tempfile.TemporaryDirectory() as t:
            detached=Path(t)/"paishu-ceo-agent"
            shutil.copytree(AGENT,detached,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
            value=module(detached)
            with self.assertRaisesRegex(ValueError,"pass --project-root"):value.validate()
            self.assertTrue(value.validate(PROJECT)["ok"])
    def test_reject_relative_project_root(self):
        with self.assertRaisesRegex(ValueError,"must be absolute"):module().validate(Path("."))
    def test_reject_markerless_project_root(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaisesRegex(ValueError,"markers"):module().validate(Path(t).resolve())
    def test_cli_missing_root_returns_manual_check(self):
        with tempfile.TemporaryDirectory() as t:
            detached=Path(t)/"validate_progressive_routing.py";shutil.copy2(VALIDATOR,detached);result=subprocess.run([sys.executable,"-B",str(detached),"--format","json"],text=True,stdout=subprocess.PIPE)
        data=json.loads(result.stdout);self.assertNotEqual(result.returncode,0);self.assertTrue(data["manual_check"]);self.assertEqual(data["resolution_status"],"manual_check")
    def test_taskset(self):
        rows=[json.loads(x) for x in TASKSET.read_text().splitlines() if x];self.assertEqual(len(rows),33);self.assertEqual(len({x["case_id"] for x in rows}),33);self.assertNotIn(".codex/sessions",json.dumps(rows).casefold())
    def test_canonical_scanners(self):
        for name in SKILLS:
            r=run(PROJECT/"portable-runtime/.codex/skills"/name);self.assertEqual(r.returncode,0,r.stdout);self.assertNotIn(".md files scanned          : 0",r.stdout)
    def test_missing_wrong(self):
        self.assertNotEqual(run(Path(tempfile.gettempdir())/"paishu-missing-progressive-root").returncode,0)
        with tempfile.TemporaryDirectory() as t:self.assertNotEqual(run(Path(t)).returncode,0)
    def test_hidden_ancestor(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/".codex/skills/fixture";(root/".hidden").mkdir(parents=True);(root/"SKILL.md").write_text(footer());(root/".hidden/x.md").write_text("x");r=run(root)
        self.assertEqual(r.returncode,0,r.stdout);self.assertIn(".md files scanned          : 1",r.stdout)
    def test_read_error(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"fixture";root.mkdir();(root/"SKILL.md").write_text(footer());(root/"bad.md").write_bytes(b"\xff\xfe");r=run(root)
        self.assertNotEqual(r.returncode,0);self.assertIn("Read errors                : 1",r.stdout)
    def test_symlink_escape(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t);root=base/"fixture";root.mkdir();(root/"SKILL.md").write_text(footer());out=base/"out.md";out.write_text(footer());os.symlink(out,root/"escape.md");r=run(root)
        self.assertNotEqual(r.returncode,0);self.assertIn("Boundary errors            : 1",r.stdout)
    def test_out_of_root(self):
        with tempfile.TemporaryDirectory() as t:
            base=Path(t);root=base/"fixture";root.mkdir();(base/"out.md").write_text(footer());(root/"SKILL.md").write_text(footer("../out.md"));r=run(root)
        self.assertNotEqual(r.returncode,0);self.assertIn("Dead links",r.stdout)
    def test_taskset_bytes_and_agent_relative_package_availability(self):
        import hashlib
        self.assertEqual(TASKSET.relative_to(AGENT).as_posix(), "evals/FROZEN-SHADOW-TASKSET.jsonl")
        self.assertEqual(hashlib.sha256(TASKSET.read_bytes()).hexdigest(), "b071cc58a4e8bec3cdb468777e0eb914ef2376f5a032b068659be04d630f867f")
        with tempfile.TemporaryDirectory() as t:
            package = Path(t) / "package"
            agent = package / "portable-runtime/.codex/agents/paishu-ceo-agent"
            destination = agent / "evals/FROZEN-SHADOW-TASKSET.jsonl"
            destination.parent.mkdir(parents=True)
            shutil.copy2(TASKSET, destination)
            self.assertFalse((package / "00_RUNTIME_GOVERNANCE/audits").exists())
            self.assertEqual(len([json.loads(line) for line in destination.read_text().splitlines() if line]), 33)
            self.assertEqual(destination.read_bytes(), TASKSET.read_bytes())

if __name__=="__main__":unittest.main()
