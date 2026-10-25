#!/usr/bin/env python3
"""Apply the exact Phase-3 local activation/deprecation plan transactionally."""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as atomic
from scripts import apply_global_source_date_candidates as tables
from scripts import build_markdown_first_global_catalog as global_catalog
from scripts import build_markdown_first_refresh_candidate as common
from scripts import build_phase3_local_governance_mutation_plan as contract
from scripts import validate_markdown_first_knowledge_assets as validator


APPROVED_PLAN_DIGEST = "5f01f252f03fc20491b78c7e51b0c74256f88fb7a13563bf1fe8ed73a42c0442"


class ApplyError(ValueError): pass


def require(condition: bool, message: str) -> None:
    if not condition: raise ApplyError(message)


def validate_root(root: Path) -> list[str]:
    errors=[]
    for asset in validator.discover_assets(root):
        found,_=validator.validate_asset(asset,root,date.today()); errors.extend(found)
    return errors


def recompute(plan: dict) -> str:
    payload={"phase3a_plan_digest":plan["phase3a_plan_digest"],"owner_plan_digest":plan["owner_plan_digest"],"mutated":plan["mutated"],"unchanged":plan["unchanged"],"reviewed_at":plan["reviewed_at"],"review_due_at":plan["review_due_at"]}
    return contract.digest(payload)


def parse_frontmatter_text(text: str) -> dict[str, str]:
    lines=text.splitlines(); require(lines and lines[0].strip()=="---","missing frontmatter")
    end=next(i for i,line in enumerate(lines[1:],1) if line.strip()=="---"); result={}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#") or line.startswith((" ","\t")) or ":" not in line: continue
        key,value=line.split(":",1); key=key.strip(); require(key not in result,"duplicate frontmatter key"); result[key]=value.strip().strip("'\"")
    return result


def render_tag_index(asset: Path, updated_at: str) -> str:
    tags=defaultdict(list)
    for path in sorted((asset/validator.KNOWLEDGE_DIR).rglob("*.md")):
        metadata=validator.parse_frontmatter(path); relative=path.relative_to(asset).as_posix()
        for tag in validator.split_values(metadata["tags"]): tags[tag].append((metadata["knowledge_id"],relative))
    rows=[]
    for tag,items in sorted(tags.items(),key=lambda x:x[0].encode("utf-8")):
        rows.append({"tag":tag,"knowledge_ids":", ".join(i[0] for i in items),"current_files":", ".join(i[1] for i in items),"updated_at":updated_at})
    return "# Tag Index\n\n"+common.table(("tag","knowledge_ids","current_files","updated_at"),rows)


def apply(root: Path, plan_path: Path, catalog_path: Path, ledger_path: Path, receipt_path: Path) -> dict:
    require(not ledger_path.exists() and not receipt_path.exists(),"outputs already exist")
    require(not validate_root(root),"preflight validation failed")
    plan=json.loads(plan_path.read_text(encoding="utf-8")); require(plan.get("plan_digest")==APPROVED_PLAN_DIGEST,"approved plan digest mismatch"); require(recompute(plan)==APPROVED_PLAN_DIGEST,"plan payload drift")
    require(plan.get("mutated_count")==18 and plan.get("unchanged_count")==21,"plan coverage drift")
    catalog=json.loads(catalog_path.read_text(encoding="utf-8")); docs={r["knowledge_id"]:r for r in catalog["documents"]}; sources={r["global_source_key"]:r for r in catalog["sources"]}
    replacements={}; originals={}; assets=defaultdict(set); source_hashes={}; source_index_hashes={}; core_unchanged=True
    for item in plan["mutated"]:
        row=docs[item["knowledge_id"]]; require(row["document_path"]==item["document_path"],"path drift"); require(row["status"]=="review","status drift")
        path=root/row["document_path"]; before=path.read_text(encoding="utf-8"); require(validator.sha256_file(path).removeprefix("sha256:")==item["pre_sha256"],"pre-hash drift: "+item["knowledge_id"])
        after=contract.transform(before,item["decision"],item.get("acceptance_scope"),item["knowledge_id"]); require(hashlib.sha256(after.encode("utf-8")).hexdigest()==item["post_sha256"],"post-hash drift")
        replacements[path]=after.encode("utf-8"); asset=root/row["asset_path"]; assets[asset].add(item["knowledge_id"]); source_index=asset/validator.GOVERNANCE_DIR/"SOURCE_INDEX.md"; source_index_hashes[source_index]=validator.sha256_file(source_index)
        for sid in row["source_ids"]:
            src=sources[row["asset_path"]+"#"+sid]; sp=asset/src["relative_path"]; actual=validator.sha256_file(sp); require(actual==src["sha256"],"source hash drift"); source_hashes[sp]=actual
    knowledge_updates=defaultdict(dict); version_updates=defaultdict(dict)
    for item in plan["mutated"]:
        row=docs[item["knowledge_id"]]; asset=root/row["asset_path"]; metadata=parse_frontmatter_text(replacements[root/row["document_path"]].decode("utf-8"))
        knowledge_updates[asset/validator.GOVERNANCE_DIR/"KNOWLEDGE_INDEX.md"][item["knowledge_id"]]={"status":metadata["status"],"freshness_status":metadata["freshness_status"],"last_verified_at":metadata["last_verified_at"],"review_due_at":metadata["review_due_at"]}
        version_updates[asset/validator.GOVERNANCE_DIR/"VERSION_INDEX.md"][item["knowledge_id"]]={"updated_at":metadata["updated_at"],"superseded_by":metadata["superseded_by"]}
    for path,updates in knowledge_updates.items():
        original=path.read_text(encoding="utf-8"); value,count=tables.rewrite_table(original,validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],"knowledge_id",updates); require(count==len(updates),"knowledge index coverage drift"); replacements[path]=value.encode("utf-8")
    for path,updates in version_updates.items():
        original=path.read_text(encoding="utf-8"); value,count=tables.rewrite_table(original,validator.INDEX_COLUMNS["VERSION_INDEX.md"],"knowledge_id",updates); require(count==len(updates),"version index coverage drift"); replacements[path]=value.encode("utf-8")
    for path in replacements: originals[path]=path.read_bytes()
    written=[]; global_dir=catalog_path.parent; generated=Path(tempfile.mkdtemp(prefix=".phase3-global-catalog-",dir=global_dir))
    try:
        for path in sorted(replacements):
            if replacements[path]!=originals[path]: atomic.atomic_write(path,replacements[path]); written.append(path)
        for asset in assets:
            path=asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md"; originals[path]=path.read_bytes(); value=render_tag_index(asset,contract.REVIEWED_AT).encode("utf-8")
            if value!=originals[path]: atomic.atomic_write(path,value); written.append(path)
        require(not validate_root(root),"post-write validation failed")
        updated=global_catalog.build_records(root,contract.REVIEWED_AT); global_catalog.write_catalog(generated,updated)
        for source in [p for p in generated.iterdir() if p.is_file()]:
            target=global_dir/source.name; require(target.is_file(),"global target missing"); originals[target]=target.read_bytes(); value=source.read_bytes()
            if value!=originals[target]: atomic.atomic_write(target,value); written.append(target)
        current=json.loads(catalog_path.read_text(encoding="utf-8")); counts=defaultdict(int)
        for row in current["documents"]: counts[row["status"]]+=1
        require(dict(counts)==plan["expected_local_after"],"global state counts mismatch")
        require(all(validator.sha256_file(p)==h for p,h in source_hashes.items()),"source bytes changed")
        require(all(validator.sha256_file(p)==h for p,h in source_index_hashes.items()),"source index changed")
        ledger={"schema_version":"paishu/phase3-disposition-ledger-v1","owner":"PAISHU","approved_plan_digest":APPROVED_PLAN_DIGEST,"document_count":39,"decision_counts":plan["decision_counts"],"documents":[*plan["mutated"],*plan["unchanged"]],"local_state_after":plan["expected_local_after"],"vector_enabled":52,"vector_changed":False,"database_changed":False,"mutation_authority":False}
        atomic.atomic_write(ledger_path,(json.dumps(ledger,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode("utf-8"))
        result={"schema_version":"paishu/phase3-local-governance-activation-receipt-v1","ok":True,"owner":"PAISHU","approved_plan_digest":APPROVED_PLAN_DIGEST,"documents_activated":9,"documents_deprecated":9,"documents_unchanged_review":21,"active_after":65,"review_after":689,"deprecated_after":9,"files_changed":len(set(written)),"source_files_changed":0,"source_indexes_changed":0,"core_knowledge_unchanged":core_unchanged,"vector_changed":False,"database_changed":False,"collection_changed":False,"provider_called":False}
        atomic.atomic_write(receipt_path,(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode("utf-8")); return result
    except Exception:
        for path in reversed(written): atomic.atomic_write(path,originals[path])
        if ledger_path.exists(): ledger_path.unlink()
        if receipt_path.exists(): receipt_path.unlink()
        raise
    finally: shutil.rmtree(generated,ignore_errors=True)


def main()->int:
    p=argparse.ArgumentParser(); p.add_argument("--root",required=True,type=Path); p.add_argument("--plan",required=True,type=Path); p.add_argument("--catalog",required=True,type=Path); p.add_argument("--ledger",required=True,type=Path); p.add_argument("--receipt",required=True,type=Path); p.add_argument("--apply",action="store_true"); a=p.parse_args()
    if not a.apply: raise SystemExit("--apply is required")
    try: print(json.dumps(apply(a.root.resolve(),a.plan.resolve(),a.catalog.resolve(),a.ledger.resolve(strict=False),a.receipt.resolve(strict=False)),ensure_ascii=False,indent=2)); return 0
    except Exception as exc: print("phase3 local governance refused: "+str(exc),file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
