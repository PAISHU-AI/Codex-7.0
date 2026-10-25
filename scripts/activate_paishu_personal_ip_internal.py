#!/usr/bin/env python3
"""Activate the three user-confirmed PAISHU personal-IP documents for internal use."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as activation
from scripts import apply_global_source_date_candidates as tables
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


IDS={
"KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3",
"KB-11-PAISHU-PERSONAL-IP-PROFILE-CARD-AFCC04C932AD",
"KB-11-PAISHU-PERSONAL-IP-RETRIEVAL-CARDS-34D06A94A82F",
}
NEW_SOURCE_ID="SRC-20260921-002"
NEW_SOURCE_REL="00_知识源文件_SOURCE/SRC-20260921-002/user-confirmation.md"


def add_fields_and_source(text:str)->str:
    lines=text.splitlines(keepends=True); end=next(i for i,line in enumerate(lines[1:],1) if line.strip()=="---")
    source_line=next(i for i,line in enumerate(lines[1:end],1) if line.startswith("source_ids:"))
    source_ids=validator.split_values(lines[source_line].split(":",1)[1])
    if NEW_SOURCE_ID in source_ids: raise ValueError("new source already linked")
    source_ids.append(NEW_SOURCE_ID); lines[source_line]="source_ids: "+json.dumps(source_ids,ensure_ascii=False)+"\n"
    fields=['known_gaps_preserved: true\n','rights_term_scope: "internal_governance_boundary"\n','numeric_term_scope: "user_confirmed_internal_with_known_gaps"\n']
    for field in fields:
        lines.insert(end,field); end+=1
    return "".join(lines)


def append_source_index(text:str,sha:str)->str:
    if NEW_SOURCE_ID in text: raise ValueError("source index already contains new source")
    linked=", ".join(sorted(IDS))
    row=f"| {NEW_SOURCE_ID} | {NEW_SOURCE_REL} | {sha} | 2026-09-21 | 2026-09-21 | internal | {linked} | current_applicability_confirmation; internal_only; known_gaps_preserved |\n"
    return text.rstrip("\n")+"\n"+row


def apply(root:Path,catalog_path:Path,diagnostics_path:Path,proposals_path:Path,
          reviewed_at:str,review_due_at:str,receipt_path:Path)->dict:
    catalog=json.loads(catalog_path.read_text()); docs={x["knowledge_id"]:x for x in catalog["documents"]}
    diag={x["knowledge_id"]:x for x in json.loads(diagnostics_path.read_text())["documents"]}
    props={x["knowledge_id"]:x for x in json.loads(proposals_path.read_text())["proposals"]}
    asset=root/"10-战略层/11-身份定位与品牌边界/paishu-personal-ip"
    source_path=asset/NEW_SOURCE_REL
    if not source_path.is_file() or source_path.is_symlink(): raise ValueError("confirmation source missing")
    source_sha=validator.sha256_file(source_path)
    replacements={}; knowledge_updates=defaultdict(dict); version_updates=defaultdict(dict)
    for kid in sorted(IDS):
        row=docs[kid]
        if diag[kid]["diagnostic_class"]!="KQ2": raise ValueError("diagnostic drift: "+kid)
        required={"confirm_rights_and_distribution_scope","verify_quantitative_claims_and_time_scope","resolve_or_preserve_pending_markers"}
        if set(props[kid]["proposed_actions"])!=required: raise ValueError("proposal drift: "+kid)
        if row["source_date"]!="2026-07-22" or row["owner"]!="PAISHU": raise ValueError("source or owner drift")
        path=root/row["document_path"]; text=path.read_text(encoding="utf-8")
        if text.count(boilerplate.BLOCK)!=1: raise ValueError("migration block drift")
        rewritten=activation.rewrite_document(text,reviewed_at,review_due_at).replace(boilerplate.BLOCK,"\n",1)
        rewritten=rewritten.replace(fidelity.HISTORICAL_UNKNOWN_HASH_META,"")
        replacements[path]=add_fields_and_source(rewritten).encode()
        knowledge_updates[asset/validator.GOVERNANCE_DIR/"KNOWLEDGE_INDEX.md"][kid]={"status":"active","freshness_status":"current","source_ids":", ".join(row["source_ids"]+[NEW_SOURCE_ID]),"last_verified_at":reviewed_at,"review_due_at":review_due_at}
        version_updates[asset/validator.GOVERNANCE_DIR/"VERSION_INDEX.md"][kid]={"updated_at":reviewed_at}
    source_index=asset/validator.GOVERNANCE_DIR/"SOURCE_INDEX.md"; tag_index=asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md"
    targets=set(replacements)|set(knowledge_updates)|set(version_updates)|{source_index,tag_index}
    originals={p:p.read_bytes() for p in targets}
    for p,u in knowledge_updates.items(): text,_=tables.rewrite_table(originals[p].decode(),validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],"knowledge_id",u); replacements[p]=text.encode()
    for p,u in version_updates.items(): text,_=tables.rewrite_table(originals[p].decode(),validator.INDEX_COLUMNS["VERSION_INDEX.md"],"knowledge_id",u); replacements[p]=text.encode()
    replacements[source_index]=append_source_index(originals[source_index].decode(),source_sha).encode()
    replacements[tag_index]=activation.render_tag_index(asset,IDS,reviewed_at).encode()
    old_sources={}
    for row in catalog["sources"]:
        if row["asset_path"]=="10-战略层/11-身份定位与品牌边界/paishu-personal-ip":
            p=asset/row["relative_path"]; old_sources[p]=validator.sha256_file(p)
    written=[]
    try:
        for p in sorted(targets):
            if replacements[p]!=originals[p]: activation.atomic_write(p,replacements[p]); written.append(p)
        for kid in IDS:
            meta=validator.parse_frontmatter(root/docs[kid]["document_path"])
            if meta.get("status")!="active" or meta.get("known_gaps_preserved")!="true" or NEW_SOURCE_ID not in validator.split_values(meta["source_ids"]): raise ValueError("activation incomplete")
        if any(validator.sha256_file(p)!=h for p,h in old_sources.items()): raise ValueError("registered old source changed")
    except Exception:
        for p in reversed(written): activation.atomic_write(p,originals[p])
        raise
    result={"schema_version":"paishu/personal-ip-internal-activation-v1","ok":True,"documents_activated":3,
            "knowledge_ids":sorted(IDS),"new_source_id":NEW_SOURCE_ID,"new_source_sha256":source_sha,
            "owner":"PAISHU","access_tier":"internal","known_gaps_preserved":True,
            "reviewed_at":reviewed_at,"review_due_at":review_due_at,
            "existing_source_bytes_unchanged":True,"provider_called":False,"vector_changed":False}
    if receipt_path.exists(): raise ValueError("receipt exists")
    activation.atomic_write(receipt_path,(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode()); return result


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("root","catalog","diagnostics","proposals","receipt"): p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--reviewed-at",required=True); p.add_argument("--review-due-at",required=True); p.add_argument("--apply",action="store_true"); a=p.parse_args()
    if not a.apply: raise SystemExit("--apply is required")
    print(json.dumps(apply(a.root.resolve(),a.catalog.resolve(),a.diagnostics.resolve(),a.proposals.resolve(),a.reviewed_at,a.review_due_at,a.receipt.resolve()),ensure_ascii=False,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
