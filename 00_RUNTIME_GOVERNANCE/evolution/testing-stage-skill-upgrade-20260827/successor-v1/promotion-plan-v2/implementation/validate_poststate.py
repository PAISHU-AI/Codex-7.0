#!/usr/bin/env python3
"""Fixed, no-network production postgate for actual Portable testing Skills."""
import ast, hashlib, importlib.util, json, os, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve(); ROOT=HERE.parents[1]; PROJECT=HERE.parents[6]
HANDLER=ROOT/"handler/promotion_handler.py"; PLAN=ROOT/"implementation/transaction-binding.candidate.json"
spec=importlib.util.spec_from_file_location("promotion_postgate_handler",HANDLER); h=importlib.util.module_from_spec(spec); sys.modules[spec.name]=h; spec.loader.exec_module(h)
QUICK="/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py"
FIXED_COMMANDS=(
 ("python3","-B","00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/promotion-plan-v2/implementation/run_prior_frozen_suite_on_actual.py"),
 ("python3","-B","-m","unittest","discover","-s","00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/tests","-q"),
 ("/opt/anaconda3/bin/python3",QUICK,"portable-runtime/.codex/skills/09-testing"),
 ("/opt/anaconda3/bin/python3",QUICK,"portable-runtime/.codex/skills/40-qa-pro"),
 ("python3","-B","scripts/audit_skill_frontmatter_yaml.py"),
 ("python3","-B","scripts/audit_skill_lifecycle.py"),
 ("python3","-B","scripts/audit_skill_execution_tiers.py"),
 ("python3","-B","scripts/generate_skill_source_review.py","--check"),
 ("python3","-B","scripts/audit_portable_runtime.py"),
)
FIXED_ASSETS={
 "00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/promotion-plan-v2/implementation/run_prior_frozen_suite_on_actual.py":"7128405901f0ddcab49f77b8717f69b10ebf205c2e31c45cfe651b76fe646fdb",
 QUICK:"1fd66498c219616fd9249eacdf16c458412ea9065a9d887fd716aeef03907762",
 "scripts/audit_skill_frontmatter_yaml.py":"dd1be33e6c24ecedef64de5313296b0d0ce4b6b83935508439537c8a74225415",
 "scripts/audit_skill_lifecycle.py":"b4691cf9c5e3355a2278d1bc96a27f94e53c21792a90b11ce1f2e473d950c750",
 "scripts/audit_skill_execution_tiers.py":"56ef1b8a345b025b9281975dc853ff34e5fb9eb9570802ce9940c36ca6329189",
 "scripts/generate_skill_source_review.py":"60f209ec3c23205db690714c0e39f2315f1b3a51396a35ae6fce1052a0e3f632",
 "scripts/audit_portable_runtime.py":"bd91ca63490be804f86163a9eaee25086e7a5ad850f915739b648d06f2d1fc4b",
 "00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/tests/test_candidate_contracts.py":"7cccccf5f1f5ae771759b1de441a06673febee86e8ef6fcc019401aae8ef57f6",
 "00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/tests/test_qa_planner.py":"e3e9089812a2b124c265e6488644e73a9995ab01bd67fee9fb34f042ea60f0a5",
 "00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/tests/test_successor_blockers.py":"472b5b685782bb3f02de9bbd02564d3c4c491f38de891ffed78fac31ec305935",
 "00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/tests/test_candidate_contracts.py":"2315c7b2655aa06da02619a904f15da85eb74263ba63dd5494c27b0206a053b5",
 "00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/tests/test_qa_planner.py":"e3e9089812a2b124c265e6488644e73a9995ab01bd67fee9fb34f042ea60f0a5"
}
for raw,expected in FIXED_ASSETS.items():
 path=Path(raw) if Path(raw).is_absolute() else PROJECT/raw
 if path.is_symlink() or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected: raise SystemExit(1)
plan=h.load_plan(PLAN,HANDLER)
if h.preflight(plan,ROOT,PROJECT)["status"]!="noop": raise SystemExit(1)
candidate=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/candidate/portable-runtime/.codex/skills"
for binding in plan["targets"][:2]:
 name=Path(binding["target"]).name; actual=PROJECT/binding["target"]; post=ROOT/binding["postimage"]
 hashes={h.tree_hash(candidate/name),h.tree_hash(post),h.tree_hash(actual)}
 if len(hashes)!=1 or next(iter(hashes))!=binding["post_tree_sha256"]: raise SystemExit(1)
schema=PROJECT/"portable-runtime/.codex/skills/40-qa-pro/references/test-execution-receipt.schema.json"; json.loads(schema.read_text(encoding="utf-8"))
helper=PROJECT/"portable-runtime/.codex/skills/40-qa-pro/scripts/qa_planner.py"; tree=ast.parse(helper.read_text(encoding="utf-8"))
imports={a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names}|{n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module}
if imports-{"__future__","argparse","collections","hashlib","json","pathlib","re","sys","typing"}: raise SystemExit(1)
text="\n".join(p.read_text(encoding="utf-8",errors="ignore") for name in ("09-testing","40-qa-pro") for p in sorted((PROJECT/"portable-runtime/.codex/skills"/name).rglob("*")) if p.is_file())
for token in ("package.json","npm","node.js","paishu-neutral-capability-runtime","provider endpoint","provider schema","learner","educator","student","xapi","lrs","/Users/"):
 if token.lower() in text.lower(): raise SystemExit(1)
manifest=json.loads((PROJECT/"00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json").read_text(encoding="utf-8"))
if len(manifest)!=336 or sum(row["folder"] in {"09-testing","40-qa-pro"} for row in manifest)!=2: raise SystemExit(1)
env=dict(os.environ); env["PYTHONDONTWRITEBYTECODE"]="1"; results=[]
for index,argv in enumerate(FIXED_COMMANDS):
 completed=subprocess.run(argv,cwd=PROJECT,env=env,capture_output=True,timeout=600,check=False); output=completed.stdout+completed.stderr
 if len(output)>2_000_000: raise SystemExit(1)
 results.append({"index":index,"returncode":completed.returncode,"output_sha256":hashlib.sha256(output).hexdigest(),"output_bytes":len(output)})
 if completed.returncode: print(json.dumps({"status":"fail","results":results},sort_keys=True)); raise SystemExit(1)
print(json.dumps({"status":"pass","actual_target_count":3,"portable_skill_count":336,"commands":results},sort_keys=True))
