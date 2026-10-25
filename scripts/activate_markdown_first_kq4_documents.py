#!/usr/bin/env python3
"""Activate the evidence-complete KQ4 Markdown-first subset transactionally."""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date
import json
import os
from pathlib import Path
import sys
import tempfile

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_global_source_date_candidates as table_tools
from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import build_markdown_first_refresh_candidate as common
from scripts import validate_markdown_first_knowledge_assets as validator


SCHEMA = "paishu/markdown-first-kq4-activation-receipt-v1"
REVIEWER = "Codex evidence reviewer"
PENDING_WRAPPER = "- Mechanical candidate conversion only; owner review and acceptance are pending."


class ActivationError(ValueError): pass


def require(condition: bool, message: str) -> None:
    if not condition: raise ActivationError(message)


def atomic_write(path: Path, data: bytes) -> None:
    fd, name = tempfile.mkstemp(prefix="." + path.name + ".activate-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data); handle.flush(); os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists(): temporary.unlink()


def rewrite_document(text: str, reviewed_at: str, review_due_at: str) -> str:
    lines = text.splitlines(keepends=True)
    require(lines and lines[0].strip() == "---", "missing frontmatter")
    end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), -1)
    require(end > 0, "missing frontmatter close")
    values = {"status": '"active"', "freshness_status": '"current"',
              "updated_at": f'"{reviewed_at}"', "last_verified_at": f'"{reviewed_at}"',
              "last_reviewed": f'"{reviewed_at}"', "review_due_at": f'"{review_due_at}"'}
    for key, value in values.items():
        matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
        require(len(matches) == 1, f"frontmatter requires one {key}")
        i = matches[0]; newline = "\r\n" if lines[i].endswith("\r\n") else "\n"
        lines[i] = f"{key}: {value}{newline}"
    tag_matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith("tags:")]
    require(len(tag_matches) == 1, "frontmatter requires one tags")
    i = tag_matches[0]
    tags = validator.split_values(lines[i].split(":", 1)[1])
    tags = [tag for tag in tags if tag != "待复核"]
    if "已核验" not in tags: tags.append("已核验")
    newline = "\r\n" if lines[i].endswith("\r\n") else "\n"
    lines[i] = "tags: " + json.dumps(tags, ensure_ascii=False) + newline
    rewritten = "".join(lines)
    require(rewritten.count(PENDING_WRAPPER) == 1, "pending wrapper statement missing or duplicated")
    return rewritten.replace(PENDING_WRAPPER,
        f"- Source and applicability review completed by {REVIEWER} on {reviewed_at}; internal use only.", 1)


def select(catalog: dict, diagnostics: dict, proposals: dict, fidelity_report: dict) -> list[dict]:
    diag = {row["knowledge_id"]: row for row in diagnostics["documents"]}
    props = {row["knowledge_id"]: row for row in proposals["proposals"]}
    passed = {row["knowledge_id"] for row in fidelity_report["rows"] if row["core_body_fidelity"]}
    rows = []
    for row in catalog["documents"]:
        kid = row["knowledge_id"]
        if (diag[kid]["diagnostic_class"] == "KQ4"
                and props[kid]["proposed_actions"] == ["ordinary_source_and_applicability_review"]
                and str(row["source_date"]).casefold() not in validator.NULLS
                and row["status"] == "review" and row["freshness_status"] == "pending_review"
                and row["owner"] == "PAISHU" and kid in passed):
            rows.append(row)
    return sorted(rows, key=lambda row: row["knowledge_id"].encode("utf-8"))


def validate_root(root: Path) -> list[str]:
    errors=[]
    for asset in validator.discover_assets(root):
        e,_=validator.validate_asset(asset,root,date.today()); errors.extend(e)
    return errors


def render_tag_index(asset: Path, selected_ids: set[str], reviewed_at: str) -> str:
    tags: dict[str, list[tuple[str,str]]] = defaultdict(list)
    for path in sorted((asset/validator.KNOWLEDGE_DIR).rglob("*.md")):
        metadata=validator.parse_frontmatter(path)
        values=validator.split_values(metadata["tags"])
        if metadata["knowledge_id"] in selected_ids:
            values=[v for v in values if v!="待复核"]
            if "已核验" not in values: values.append("已核验")
        relative=path.relative_to(asset).as_posix()
        for tag in values: tags[tag].append((metadata["knowledge_id"],relative))
    rows=[]
    for tag,items in sorted(tags.items(),key=lambda x:x[0].encode("utf-8")):
        rows.append({"tag":tag,"knowledge_ids":", ".join(i[0] for i in items),
                     "current_files":", ".join(i[1] for i in items),"updated_at":reviewed_at})
    return "# Tag Index\n\n"+common.table(("tag","knowledge_ids","current_files","updated_at"),rows)


def apply(root: Path,catalog_path: Path,diagnostics_path: Path,proposals_path: Path,
          fidelity_path: Path,reviewed_at: str,review_due_at: str,receipt: Path|None)->dict:
    date.fromisoformat(reviewed_at); date.fromisoformat(review_due_at)
    catalog=json.loads(catalog_path.read_text()); diagnostics=json.loads(diagnostics_path.read_text())
    proposals=json.loads(proposals_path.read_text()); fid=json.loads(fidelity_path.read_text())
    require(not validate_root(root),"preflight validation failed")
    selected=select(catalog,diagnostics,proposals,fid); require(len(selected)==21,"KQ4 activation set drift")
    document_updates={}; knowledge_updates=defaultdict(dict); version_updates=defaultdict(dict); assets=defaultdict(set)
    source_hashes={}; core={}
    sources={row["global_source_key"]:row for row in catalog["sources"]}
    for row in selected:
        path=root/row["document_path"]; text=path.read_text(encoding="utf-8")
        document_updates[path]=rewrite_document(text,reviewed_at,review_due_at)
        core[path]=fidelity.extract_core(text)
        asset=root/row["asset_path"]; assets[asset].add(row["knowledge_id"])
        knowledge_updates[asset/validator.GOVERNANCE_DIR/"KNOWLEDGE_INDEX.md"][row["knowledge_id"]]={
            "status":"active","freshness_status":"current","last_verified_at":reviewed_at,"review_due_at":review_due_at}
        version_updates[asset/validator.GOVERNANCE_DIR/"VERSION_INDEX.md"][row["knowledge_id"]]={"updated_at":reviewed_at}
        for sid in row["source_ids"]:
            s=sources[row["asset_path"]+"#"+sid]; sp=asset/s["relative_path"]
            source_hashes[sp]=validator.sha256_file(sp)
    targets=set(document_updates)|set(knowledge_updates)|set(version_updates)
    tag_paths={asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md" for asset in assets}; targets|=tag_paths
    originals={p:p.read_bytes() for p in targets}; replacements={p:t.encode() for p,t in document_updates.items()}
    for p,u in knowledge_updates.items():
        text,_=table_tools.rewrite_table(originals[p].decode(),validator.INDEX_COLUMNS["KNOWLEDGE_INDEX.md"],"knowledge_id",u); replacements[p]=text.encode()
    for p,u in version_updates.items():
        text,_=table_tools.rewrite_table(originals[p].decode(),validator.INDEX_COLUMNS["VERSION_INDEX.md"],"knowledge_id",u); replacements[p]=text.encode()
    for asset,ids in assets.items(): replacements[asset/validator.GOVERNANCE_DIR/"TAG_INDEX.md"]=render_tag_index(asset,ids,reviewed_at).encode()
    written=[]
    try:
        for p in sorted(targets):
            if replacements[p]!=originals[p]: atomic_write(p,replacements[p]); written.append(p)
        require(not validate_root(root),"post-write validation failed")
        for p in document_updates:
            m=validator.parse_frontmatter(p); require(m["status"]=="active" and m["freshness_status"]=="current","activation incomplete")
            require(m["last_verified_at"]==reviewed_at and m["review_due_at"]==review_due_at,"review metadata incomplete")
            require(fidelity.extract_core(p.read_text(encoding="utf-8"))==core[p],"core changed")
        require(all(validator.sha256_file(p)==h for p,h in source_hashes.items()),"source changed")
    except Exception:
        for p in reversed(written): atomic_write(p,originals[p])
        raise
    result={"schema_version":SCHEMA,"ok":True,"activated_documents":len(selected),"reviewer":REVIEWER,
            "reviewed_at":reviewed_at,"review_due_at":review_due_at,"files_changed":len(written),
            "source_bytes_unchanged":True,"core_knowledge_unchanged":True,"current_action":False,
            "vector_action":False,"provider_called":False,"knowledge_ids":[r["knowledge_id"] for r in selected]}
    if receipt:
        require(not receipt.exists(),"receipt exists"); atomic_write(receipt,(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode())
    return result


def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("root","catalog","diagnostics","proposals","fidelity","receipt"): p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--reviewed-at",required=True); p.add_argument("--review-due-at",required=True); p.add_argument("--apply",action="store_true")
    a=p.parse_args()
    if not a.apply: print("--apply is required",file=sys.stderr); return 2
    try:
        print(json.dumps(apply(a.root.resolve(),a.catalog.resolve(),a.diagnostics.resolve(),a.proposals.resolve(),a.fidelity.resolve(),a.reviewed_at,a.review_due_at,a.receipt.resolve(strict=False)),ensure_ascii=False,indent=2)); return 0
    except Exception as e: print("KQ4 activation refused: "+str(e),file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
