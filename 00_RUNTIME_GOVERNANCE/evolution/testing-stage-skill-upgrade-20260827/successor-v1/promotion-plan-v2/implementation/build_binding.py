#!/usr/bin/env python3
"""Build implementation-only manifests and candidate binding from frozen images."""
import hashlib, importlib.util, json, shutil, stat, sys
from pathlib import Path

HERE=Path(__file__).resolve(); ROOT=HERE.parents[1]; PROJECT=HERE.parents[6]
HANDLER=ROOT/"handler/promotion_handler.py"; VALIDATOR=ROOT/"implementation/validate_poststate.py"
spec=importlib.util.spec_from_file_location("promotion_handler_builder",HANDLER); h=importlib.util.module_from_spec(spec); sys.modules[spec.name]=h; spec.loader.exec_module(h)
def dump(path,payload): path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def file_record(target,pre,post):
 return {"kind":"file","target":target,"preimage":pre.relative_to(ROOT).as_posix(),"postimage":post.relative_to(ROOT).as_posix(),"pre_sha256":h.sha_file(pre),"pre_bytes":pre.stat().st_size,"pre_mode":f"0o{stat.S_IMODE(pre.stat().st_mode):03o}","post_sha256":h.sha_file(post),"post_bytes":post.stat().st_size,"post_mode":f"0o{stat.S_IMODE(post.stat().st_mode):03o}"}
def tree_record(target,pre,post):
 return {"kind":"tree","target":target,"preimage":pre.relative_to(ROOT).as_posix(),"postimage":post.relative_to(ROOT).as_posix(),"pre_tree_sha256":h.tree_hash(pre),"pre_inventory":h.tree_inventory(pre),"pre_directories":h.directory_inventory(pre),"post_tree_sha256":h.tree_hash(post),"post_inventory":h.tree_inventory(post),"post_directories":h.directory_inventory(post)}
targets=[
 tree_record(h.TARGETS[0],ROOT/"preimages"/h.TARGETS[0],ROOT/"postimages"/h.TARGETS[0]),
 tree_record(h.TARGETS[1],ROOT/"preimages"/h.TARGETS[1],ROOT/"postimages"/h.TARGETS[1]),
 file_record(h.TARGETS[2],ROOT/"preimages"/h.TARGETS[2],ROOT/"postimages"/h.TARGETS[2]),
]
pre_manifest={"schema":"paishu-testing-stage-preimages/v2","mutation_authority":False,"target_count":3,"targets":[{"target":x["target"],**{k:v for k,v in x.items() if k.startswith("pre_") or k=="preimage"}} for x in targets]}
pre_path=ROOT/"preimages/preimages-manifest.json"; dump(pre_path,pre_manifest)
post_manifest={"schema":"paishu-testing-stage-postimages/v2","mutation_authority":False,"target_count":3,"targets":[{"target":x["target"],**{k:v for k,v in x.items() if k.startswith("post_") or k=="postimage"}} for x in targets]}
post_path=ROOT/"postimages/postimages-manifest.json"; dump(post_path,post_manifest)
plan={"schema":"paishu-testing-stage-transaction-binding-candidate/v2","plan_id":"testing-stage-successor-v1-three-target-promotion-v2","status":"IMPLEMENTATION_READY_AWAITING_CEO_FREEZE","mutation_authority":False,"apply_performed":False,"logical_target_count":3,"targets":targets,"target_set_sha256":h.sha_bytes(h.canonical(targets)),"exclusions":list(h.EXCLUSIONS),"preimages_manifest":"preimages/preimages-manifest.json","preimages_manifest_sha256":h.sha_file(pre_path),"postimages_manifest":"postimages/postimages-manifest.json","postimages_manifest_sha256":h.sha_file(post_path),"handler":{"path":"handler/promotion_handler.py","sha256":h.sha_file(HANDLER),"mode":f"0o{stat.S_IMODE(HANDLER.stat().st_mode):03o}"},"postgate":{"argv":list(h.POSTGATE_ARGV),"sha256":h.sha_file(VALIDATOR)}}
plan["plan_sha256"]=h.sha_bytes(h.canonical(plan)); plan_path=ROOT/"implementation/transaction-binding.candidate.json"; dump(plan_path,plan)
pre=json.loads((ROOT/"preimages"/h.TARGETS[2]).read_text()); post=json.loads((ROOT/"postimages"/h.TARGETS[2]).read_text()); before={r["folder"]:r for r in pre}; after={r["folder"]:r for r in post}; changes=[]
for folder in sorted(before):
 fields={k:[before[folder].get(k),after[folder].get(k)] for k in sorted(set(before[folder])|set(after[folder])) if before[folder].get(k)!=after[folder].get(k)}
 if fields: changes.append({"folder":folder,"fields":fields})
if len(pre)!=336 or len(post)!=336 or [x["folder"] for x in changes] != ["09-testing","40-qa-pro"] or any(set(x["fields"])!={"description"} for x in changes): raise SystemExit("installed manifest consistency failure")
def snapshot_digest(root):
 rows=[]
 for p in [root,*sorted(root.rglob("*"))]:
  if p.is_symlink(): raise SystemExit("shadow symlink rejected")
  rel="." if p==root else p.relative_to(root).as_posix(); mode=f"0o{stat.S_IMODE(p.stat().st_mode):03o}"
  rows.append({"path":rel,"kind":"directory" if p.is_dir() else "file","mode":mode,**({"sha256":h.sha_file(p),"bytes":p.stat().st_size} if p.is_file() else {})})
 return h.sha_bytes(h.canonical(rows))
current_skills=PROJECT/"portable-runtime/.codex/skills"; shadow_skills=ROOT/"shadow/portable-runtime/.codex/skills"; candidate_skills=PROJECT/"00_RUNTIME_GOVERNANCE/evolution/testing-stage-skill-upgrade-20260827/successor-v1/candidate/portable-runtime/.codex/skills"
folders=sorted(x["folder"] for x in pre)
shadow_folders=sorted(p.name for p in shadow_skills.iterdir() if p.is_dir() and (p/"SKILL.md").is_file())
other=[{"folder":name,"tree_sha256":snapshot_digest(current_skills/name)} for name in folders if name not in {"09-testing","40-qa-pro"}]
shadow_other=[{"folder":name,"tree_sha256":snapshot_digest(shadow_skills/name)} for name in shadow_folders if name not in {"09-testing","40-qa-pro"}]
if folders!=shadow_folders or other!=shadow_other: raise SystemExit("shadow portable consistency failure")
shadow_consistency={"skill_count":len(folders),"frozen_folder_set_sha256":h.sha_bytes(h.canonical(folders)),"unchanged_skill_count":len(other),"unchanged_skill_set_sha256":h.sha_bytes(h.canonical(other)),"concurrent_exclusions":[{"path":"portable-runtime/.codex/skills/skill-runtime-health-workbench","tree_sha256":snapshot_digest(current_skills/"skill-runtime-health-workbench")}],"overlays":[{"folder":name,"candidate_tree_sha256":h.tree_hash(candidate_skills/name),"shadow_tree_sha256":h.tree_hash(shadow_skills/name),"match":h.tree_hash(candidate_skills/name)==h.tree_hash(shadow_skills/name)} for name in ("09-testing","40-qa-pro")],"required_inputs":[{"path":path,"source_sha256":h.sha_file(PROJECT/path),"shadow_sha256":h.sha_file(ROOT/"shadow"/path)} for path in ("scripts/generate_runtime_governance_manifests.py","00_RUNTIME_GOVERNANCE/state/runtime-version.json","portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md","portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md")]}
if not all(x["match"] for x in shadow_consistency["overlays"]) or not all(x["source_sha256"]==x["shadow_sha256"] for x in shadow_consistency["required_inputs"]): raise SystemExit("shadow input binding failure")
shadow_manifest=ROOT/"shadow/00_RUNTIME_GOVERNANCE/manifests"; disposed=[]
for p in sorted(shadow_manifest.glob("*")):
 if p.is_file(): disposed.append({"path":p.relative_to(ROOT).as_posix(),"sha256":h.sha_file(p),"bytes":p.stat().st_size,"disposition":"excluded-and-disposed"})
old_receipt=ROOT/"implementation/generation-receipt.json"
if not disposed and old_receipt.is_file(): disposed=json.loads(old_receipt.read_text(encoding="utf-8")).get("other_generated_outputs",[])
receipt={"schema":"paishu-testing-stage-generation-receipt/v2","generator":{"source":"scripts/generate_runtime_governance_manifests.py","shadow_copy":"shadow/scripts/generate_runtime_governance_manifests.py","sha256":h.sha_file(ROOT/"shadow/scripts/generate_runtime_governance_manifests.py"),"argv":["python3","-B","scripts/generate_runtime_governance_manifests.py"],"cwd":"shadow","environment":{"HOME":"shadow/home"}},"shadow_consistency":shadow_consistency,"portable_skill_rows":336,"published_postimage":"postimages/00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json","changed_rows":changes,"other_generated_outputs":disposed,"six_derived_exclusions":[{"target":x,"sha256":h.sha_file(PROJECT/x)} for x in h.EXCLUSIONS[:6]],"binding":{"path":"implementation/transaction-binding.candidate.json","sha256":h.sha_file(plan_path),"plan_sha256":plan["plan_sha256"]},"mutation_authority":False}
dump(ROOT/"implementation/generation-receipt.json",receipt)
for p in [ROOT/"shadow/00_RUNTIME_GOVERNANCE/manifests",ROOT/"shadow/00_RUNTIME_GOVERNANCE/skills",ROOT/"shadow/00_RUNTIME_GOVERNANCE/README.md"]:
 if p.is_dir(): shutil.rmtree(p)
 elif p.exists(): p.unlink()
print(json.dumps({"targets":3,"rows":336,"changes":2,"plan_sha256":plan["plan_sha256"]},sort_keys=True))
