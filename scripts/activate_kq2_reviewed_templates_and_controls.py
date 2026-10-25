#!/usr/bin/env python3
"""Activate four reviewed template/control documents with scoped markers."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as activation
from scripts import apply_global_source_date_candidates as tables
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


SCOPES={
"KB-12-ECOMMERCE-PRODUCT-INTAKE-TEMPLATE-PRODUCT-INTAKE-TEMPLATE-80E33933466E":"template_fields",
"KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-05-CHANNEL-BRAND-AND-CUSTOMER-LIFECYCLE-8ACA216F15E0":"operational_consent",
"KB-51-ECOMMERCE-OPERATING-SYSTEM-00-KNOWLEDGE-MAP-61F51670BCD1":"operational_consent",
"KB-51-ECOMMERCE-OPERATIONS-PLAYBOOK-ECOMMERCE-OPERATIONS-PLAYBOOK-3464DE448012":"operational_consent",
}
FORBIDDEN=re.compile(r"版权|许可|商业使用|commercial|license|rights",re.IGNORECASE)


def insert_fields(text:str,scope:str)->str:
    lines=text.splitlines(keepends=True); end=next(i for i,line in enumerate(lines[1:],1) if line.strip()=="---")
    if any(line.startswith(("intentional_placeholders:","rights_term_scope:")) for line in lines[1:end]):
        raise ValueError("scope field already exists")
    lines.insert(end,'intentional_placeholders: true\n'); end+=1
    lines.insert(end,f'rights_term_scope: "{scope}"\n')
    return "".join(lines)


def apply(root:Path,catalog_path:Path,diagnostics_path:Path,proposals_path:Path,
          reviewed_at:str,review_due_at:str,receipt_path:Path)->dict:
    catalog=json.loads(catalog_path.read_text()); docs={x["knowledge_id"]:x for x in catalog["documents"]}
    diag={x["knowledge_id"]:x for x in json.loads(diagnostics_path.read_text())["documents"]}
    props={x["knowledge_id"]:x for x in json.loads(proposals_path.read_text())["proposals"]}
    sources={x["global_source_key"]:x for x in catalog["sources"]}
    replacements={}; knowledge_updates=defaultdict(dict); version_updates=defaultdict(dict); assets=defaultdict(set); source_hashes={}
    for kid,scope in sorted(SCOPES.items()):
        row=docs[kid]
        if diag[kid]["diagnostic_class"]!="KQ2" or props[kid]["proposed_actions"]!=["confirm_rights_and_distribution_scope","resolve_or_preserve_pending_markers"]:
            raise ValueError("diagnostic/proposal drift: "+kid)
        if row["source_date"]!="2026-07-29" or row["owner"]!="PAISHU": raise ValueError("source or owner drift")
        path=root/row["document_path"]; text=path.read_text(encoding="utf-8"); core=text.split("## Core knowledge",1)[1]
        if scope=="operational_consent" and FORBIDDEN.search(core.replace("触达许可","")): raise ValueError("distribution rights present: "+kid)
        if scope=="template_fields" and "【待补充】" not in core: raise ValueError("template evidence missing")
        if text.count(boilerplate.BLOCK)!=1: raise ValueError("migration wrapper drift")
        rewritten=activation.rewrite_document(text,reviewed_at,review_due_at).replace(boilerplate.BLOCK,"\n",1)
        replacements[path]=insert_fields(rewritten,scope).encode()
        asset=root/row["asset_path"]; assets[asset].add(kid)
        knowledge_updates[asset/validator.GOVERNANCE_DIR/"KNOWLEDGE_INDEX.md"][kid]={"status":"active","freshness_status":"current","last_verified_at":reviewed_at,"review_due_at":review_due_at}
        version_updates[asset/validator.GOVERNANCE_DIR/"VERSION_INDEX.md"][kid]={"updated_at":reviewed_at}
        for sid in row["source_ids"]:
            src=sources[row["asset_path"]+"#"+sid]; sp=asset/src["relative_path"]; source_hashes[sp]=validator.sha256_file(sp)
    targets=set(replacements)|set(knowledge_updates)|set(version_updates)|{a/validator.GOVERNANCE_DIR/"TAG_INDEX.md" for a in assets}
    originals={p:p.read_bytes() for p in targets}
    for p,u in knowledge_updates.items(): text,_=tables.rewrite_table(originals[p].decode(),validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],"knowledge_id",u); replacements[p]=text.encode()
    for p,u in version_updates.items(): text,_=tables.rewrite_table(originals[p].decode(),validator.INDEX_COLUMNS["VERSION_INDEX.md"],"knowledge_id",u); replacements[p]=text.encode()
    for a,ids in assets.items(): replacements[a/validator.GOVERNANCE_DIR/"TAG_INDEX.md"]=activation.render_tag_index(a,ids,reviewed_at).encode()
    written=[]
    try:
        for p in sorted(targets):
            if replacements[p]!=originals[p]: activation.atomic_write(p,replacements[p]); written.append(p)
        for kid,scope in SCOPES.items():
            meta=validator.parse_frontmatter(root/docs[kid]["document_path"])
            if meta.get("status")!="active" or meta.get("rights_term_scope")!=scope or meta.get("intentional_placeholders")!="true": raise ValueError("activation incomplete")
        if any(validator.sha256_file(p)!=h for p,h in source_hashes.items()): raise ValueError("source bytes changed")
    except Exception:
        for p in reversed(written): activation.atomic_write(p,originals[p])
        raise
    result={"schema_version":"paishu/kq2-reviewed-template-control-activation-v1","ok":True,"documents_activated":4,
            "knowledge_ids":sorted(SCOPES),"scopes":SCOPES,"reviewer":activation.REVIEWER,
            "reviewed_at":reviewed_at,"review_due_at":review_due_at,"source_bytes_unchanged":True,
            "provider_called":False,"vector_changed":False}
    if receipt_path.exists(): raise ValueError("receipt exists")
    activation.atomic_write(receipt_path,(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()); return result


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("root","catalog","diagnostics","proposals","receipt"): p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--reviewed-at",required=True); p.add_argument("--review-due-at",required=True); p.add_argument("--apply",action="store_true"); a=p.parse_args()
    if not a.apply: raise SystemExit("--apply is required")
    print(json.dumps(apply(a.root.resolve(),a.catalog.resolve(),a.diagnostics.resolve(),a.proposals.resolve(),a.reviewed_at,a.review_due_at,a.receipt.resolve()),ensure_ascii=False,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
