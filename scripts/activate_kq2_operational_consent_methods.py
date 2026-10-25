#!/usr/bin/env python3
"""Activate four KQ2 methods whose rights-term hits mean operational consent."""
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
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import remove_active_candidate_boilerplate as boilerplate
from scripts import validate_markdown_first_knowledge_assets as validator


IDS = {
    "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-04-PRODUCT-AND-SKU-LIFECYCLE-E4F58C1DFC7A",
    "KB-51-ECOMMERCE-OPERATING-METHODOLOGY-00-FOUR-LAYER-TWELVE-LOOP-B2539B0CF40F",
    "KB-51-ECOMMERCE-OPERATING-METHODOLOGY-03-DELIVERY-PROFIT-METHODS-D5813F196677",
    "KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-03-PROFIT-REPURCHASE-PATTERNS-38968C2D44EF",
}
FORBIDDEN_RIGHTS = re.compile(r"版权|许可|商业使用|commercial|license|rights", re.IGNORECASE)


def apply(root: Path, catalog_path: Path, diagnostics_path: Path,
          proposals_path: Path, reviewed_at: str, review_due_at: str,
          receipt_path: Path) -> dict:
    catalog=json.loads(catalog_path.read_text(encoding="utf-8"))
    diagnostics={x["knowledge_id"]:x for x in json.loads(diagnostics_path.read_text(encoding="utf-8"))["documents"]}
    proposals={x["knowledge_id"]:x for x in json.loads(proposals_path.read_text(encoding="utf-8"))["proposals"]}
    documents={x["knowledge_id"]:x for x in catalog["documents"]}
    sources={x["global_source_key"]:x for x in catalog["sources"]}
    replacements={}; knowledge_updates=defaultdict(dict); version_updates=defaultdict(dict)
    assets=defaultdict(set); source_hashes={}
    for knowledge_id in sorted(IDS):
        row=documents[knowledge_id]
        if diagnostics[knowledge_id]["diagnostic_class"]!="KQ2": raise ValueError("diagnostic drift: "+knowledge_id)
        if proposals[knowledge_id]["proposed_actions"] != ["confirm_rights_and_distribution_scope"]:
            raise ValueError("proposal drift: "+knowledge_id)
        if row["source_date"]!="2026-07-29" or row["owner"]!="PAISHU": raise ValueError("source or owner drift")
        path=root/row["document_path"]; text=path.read_text(encoding="utf-8")
        core=fidelity.extract_core(text)
        if FORBIDDEN_RIGHTS.search(core): raise ValueError("true distribution-rights term present: "+knowledge_id)
        if "授权" not in core and "权益" not in core: raise ValueError("expected operational consent term missing")
        if text.count(boilerplate.BLOCK)!=1: raise ValueError("migration wrapper drift")
        rewritten=activation.rewrite_document(text,reviewed_at,review_due_at).replace(boilerplate.BLOCK,"\n",1)
        replacements[path]=rewritten.encode()
        asset=root/row["asset_path"]; assets[asset].add(knowledge_id)
        knowledge_updates[asset/validator.GOVERNANCE_DIR/"KNOWLEDGE_INDEX.md"][knowledge_id]={
            "status":"active","freshness_status":"current","last_verified_at":reviewed_at,"review_due_at":review_due_at}
        version_updates[asset/validator.GOVERNANCE_DIR/"VERSION_INDEX.md"][knowledge_id]={"updated_at":reviewed_at}
        for source_id in row["source_ids"]:
            source=sources[row["asset_path"]+"#"+source_id]; source_path=asset/source["relative_path"]
            source_hashes[source_path]=validator.sha256_file(source_path)
    targets=set(replacements)|set(knowledge_updates)|set(version_updates)
    targets|={asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md" for asset in assets}
    originals={path:path.read_bytes() for path in targets}
    for path,updates in knowledge_updates.items():
        text,_=tables.rewrite_table(originals[path].decode(),validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],"knowledge_id",updates); replacements[path]=text.encode()
    for path,updates in version_updates.items():
        text,_=tables.rewrite_table(originals[path].decode(),validator.INDEX_COLUMNS["VERSION_INDEX.md"],"knowledge_id",updates); replacements[path]=text.encode()
    for asset,ids in assets.items(): replacements[asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md"]=activation.render_tag_index(asset,ids,reviewed_at).encode()
    written=[]
    try:
        for path in sorted(targets):
            if replacements[path]!=originals[path]: activation.atomic_write(path,replacements[path]); written.append(path)
        for knowledge_id in IDS:
            meta=validator.parse_frontmatter(root/documents[knowledge_id]["document_path"])
            if meta.get("status")!="active" or meta.get("last_verified_at")!=reviewed_at: raise ValueError("activation incomplete")
        if any(validator.sha256_file(path)!=digest for path,digest in source_hashes.items()): raise ValueError("source bytes changed")
    except Exception:
        for path in reversed(written): activation.atomic_write(path,originals[path])
        raise
    result={"schema_version":"paishu/kq2-operational-consent-activation-v1","ok":True,
            "documents_activated":4,"knowledge_ids":sorted(IDS),"reviewer":activation.REVIEWER,
            "reviewed_at":reviewed_at,"review_due_at":review_due_at,
            "rights_term_classification":"operational consent/service responsibility only",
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
    result=apply(a.root.resolve(),a.catalog.resolve(),a.diagnostics.resolve(),a.proposals.resolve(),a.reviewed_at,a.review_due_at,a.receipt.resolve())
    print(json.dumps(result,ensure_ascii=False,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
