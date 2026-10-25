#!/usr/bin/env python3
"""Add the reviewed operational-consent scope to the exact four-document cohort."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import activate_kq2_operational_consent_methods as cohort
from scripts import activate_markdown_first_kq4_documents as activation
from scripts import validate_markdown_first_knowledge_assets as validator


def insert(text: str) -> str:
    lines=text.splitlines(keepends=True)
    end=next(i for i,line in enumerate(lines[1:],1) if line.strip()=="---")
    if any(line.startswith("rights_term_scope:") for line in lines[1:end]):
        raise ValueError("rights_term_scope already exists")
    lines.insert(end,'rights_term_scope: "operational_consent"\n')
    return "".join(lines)


def apply(root: Path, catalog_path: Path, receipt_path: Path) -> dict:
    catalog=json.loads(catalog_path.read_text(encoding="utf-8"))
    docs={x["knowledge_id"]:x for x in catalog["documents"]}
    paths=[root/docs[kid]["document_path"] for kid in sorted(cohort.IDS)]
    originals={path:path.read_bytes() for path in paths}; written=[]
    try:
        for path in paths:
            meta=validator.parse_frontmatter(path)
            if meta.get("status")!="active" or meta.get("freshness_status")!="current":
                raise ValueError("document is not active/current")
            activation.atomic_write(path,insert(originals[path].decode()).encode()); written.append(path)
        for path in paths:
            if validator.parse_frontmatter(path).get("rights_term_scope")!="operational_consent":
                raise ValueError("scope write incomplete")
    except Exception:
        for path in reversed(written): activation.atomic_write(path,originals[path])
        raise
    result={"schema_version":"paishu/kq2-operational-consent-scope-v1","ok":True,
            "documents_updated":4,"knowledge_ids":sorted(cohort.IDS),
            "rights_term_scope":"operational_consent","provider_called":False,"vector_changed":False}
    if receipt_path.exists(): raise ValueError("receipt exists")
    activation.atomic_write(receipt_path,(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode())
    return result


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True); p.add_argument("--catalog",type=Path,required=True)
    p.add_argument("--receipt",type=Path,required=True); p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    if not a.apply: raise SystemExit("--apply is required")
    print(json.dumps(apply(a.root.resolve(),a.catalog.resolve(),a.receipt.resolve()),ensure_ascii=False,indent=2)); return 0


if __name__=="__main__": raise SystemExit(main())
