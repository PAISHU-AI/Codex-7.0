#!/usr/bin/env python3
"""Activate one method whose numeric flag came only from an EXP identifier."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_markdown_first_kq4_documents as activation
from scripts import apply_global_source_date_candidates as tables
from scripts import audit_markdown_first_pre_review_diagnostics as diagnostics
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


KNOWLEDGE_ID="KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-02-PRODUCT-FULFILLMENT-PATTERNS-8A7A6C26F746"


def apply(root:Path,catalog_path:Path,diagnostics_path:Path,proposals_path:Path,
          reviewed_at:str,review_due_at:str,receipt_path:Path)->dict:
    catalog=json.loads(catalog_path.read_text()); docs={x["knowledge_id"]:x for x in catalog["documents"]}
    diag={x["knowledge_id"]:x for x in json.loads(diagnostics_path.read_text())["documents"]}
    props={x["knowledge_id"]:x for x in json.loads(proposals_path.read_text())["proposals"]}
    row=docs[KNOWLEDGE_ID]
    if diag[KNOWLEDGE_ID]["diagnostic_class"]!="KQ2" or props[KNOWLEDGE_ID]["proposed_actions"]!=["verify_quantitative_claims_and_time_scope"]:
        raise ValueError("legacy diagnostic boundary drift")
    if row["source_date"]!="2026-07-29" or row["owner"]!="PAISHU": raise ValueError("source or owner drift")
    path=root/row["document_path"]; text=path.read_text(encoding="utf-8"); core=fidelity.extract_core(text)
    if diagnostics.NUMERIC_CLAIM.search(core): raise ValueError("real quantitative claim remains")
    if "EXP-010 页面" not in core or text.count(boilerplate.BLOCK)!=1: raise ValueError("identifier proof drift")
    rewritten=activation.rewrite_document(text,reviewed_at,review_due_at).replace(boilerplate.BLOCK,"\n",1)
    asset=root/row["asset_path"]; knowledge_index=asset/validator.GOVERNANCE_DIR/"KNOWLEDGE_INDEX.md"
    version_index=asset/validator.GOVERNANCE_DIR/"VERSION_INDEX.md"; tag_index=asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md"
    originals={p:p.read_bytes() for p in (path,knowledge_index,version_index,tag_index)}
    ktext,_=tables.rewrite_table(originals[knowledge_index].decode(),validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],"knowledge_id",{KNOWLEDGE_ID:{"status":"active","freshness_status":"current","last_verified_at":reviewed_at,"review_due_at":review_due_at}})
    vtext,_=tables.rewrite_table(originals[version_index].decode(),validator.INDEX_COLUMNS["VERSION_INDEX.md"],"knowledge_id",{KNOWLEDGE_ID:{"updated_at":reviewed_at}})
    replacements={path:rewritten.encode(),knowledge_index:ktext.encode(),version_index:vtext.encode(),tag_index:activation.render_tag_index(asset,{KNOWLEDGE_ID},reviewed_at).encode()}
    sources={x["global_source_key"]:x for x in catalog["sources"]}; source_hashes={}
    for source_id in row["source_ids"]:
        source=sources[row["asset_path"]+"#"+source_id]; sp=asset/source["relative_path"]; source_hashes[sp]=validator.sha256_file(sp)
    written=[]
    try:
        for p,value in replacements.items():
            if value!=originals[p]: activation.atomic_write(p,value); written.append(p)
        if validator.parse_frontmatter(path).get("status")!="active": raise ValueError("activation incomplete")
        if any(validator.sha256_file(p)!=h for p,h in source_hashes.items()): raise ValueError("source bytes changed")
    except Exception:
        for p in reversed(written): activation.atomic_write(p,originals[p])
        raise
    result={"schema_version":"paishu/kq2-identifier-false-positive-activation-v1","ok":True,
            "knowledge_id":KNOWLEDGE_ID,"documents_activated":1,
            "numeric_flag_resolution":"EXP identifier, not quantitative claim",
            "reviewer":activation.REVIEWER,"reviewed_at":reviewed_at,"review_due_at":review_due_at,
            "source_bytes_unchanged":True,"provider_called":False,"vector_changed":False}
    if receipt_path.exists(): raise ValueError("receipt exists")
    activation.atomic_write(receipt_path,(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode())
    return result


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("root","catalog","diagnostics","proposals","receipt"): p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--reviewed-at",required=True); p.add_argument("--review-due-at",required=True); p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    if not a.apply: raise SystemExit("--apply is required")
    print(json.dumps(apply(a.root.resolve(),a.catalog.resolve(),a.diagnostics.resolve(),a.proposals.resolve(),a.reviewed_at,a.review_due_at,a.receipt.resolve()),ensure_ascii=False,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
