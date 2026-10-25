#!/usr/bin/env python3
"""Freeze exact Phase-3 local activation/deprecation post-hashes."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import audit_markdown_first_refresh_fidelity as fidelity
from scripts import validate_markdown_first_knowledge_assets as validator


REVIEWED_AT = "2026-09-23"
REVIEW_DUE_AT = "2027-03-23"
SUPERSEDED_BY = {
    "KB-53-AIGC-TRAINING-OPS-MESSAGE-TEMPLATE-SOP-AIGC-TRAINING-OPS-MESSAGE-TEMPLATE-AB27FDCC4965": "KB-53-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-9A3CFBC8D1FA",
    "KB-51-AI-MONETIZATION-MINIMUM-LOOP-02-SEVEN-DAY-TEST-SOP-015A1ABF0089": "KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3",
}


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def set_field(lines: list[str], end: int, key: str, value: str) -> None:
    matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith(key + ":")]
    if len(matches) != 1: raise ValueError("frontmatter field mismatch: " + key)
    i = matches[0]; newline = "\r\n" if lines[i].endswith("\r\n") else "\n"
    lines[i] = f"{key}: {value}{newline}"


def rewrite_frontmatter(text: str, decision: str, scope: str | None) -> str:
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---": raise ValueError("missing frontmatter")
    end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    if decision == "accept_active":
        values = {"status": '"active"', "freshness_status": '"current"', "updated_at": f'"{REVIEWED_AT}"',
                  "last_verified_at": f'"{REVIEWED_AT}"', "last_reviewed": f'"{REVIEWED_AT}"', "review_due_at": f'"{REVIEW_DUE_AT}"'}
        replacement_tag = "已核验"
    elif decision == "deprecate":
        values = {"status": '"deprecated"', "freshness_status": '"deprecated"', "updated_at": f'"{REVIEWED_AT}"',
                  "last_reviewed": f'"{REVIEWED_AT}"'}
        replacement_tag = "已弃用"
    else:
        raise ValueError("unsupported mutation decision")
    for key, value in values.items(): set_field(lines, end, key, value)
    tag_matches = [i for i, line in enumerate(lines[1:end], 1) if line.startswith("tags:")]
    if len(tag_matches) != 1: raise ValueError("tags field mismatch")
    i = tag_matches[0]; tags = [tag for tag in validator.split_values(lines[i].split(":",1)[1]) if tag != "待复核"]
    if replacement_tag not in tags: tags.append(replacement_tag)
    newline = "\r\n" if lines[i].endswith("\r\n") else "\n"; lines[i] = "tags: " + json.dumps(tags, ensure_ascii=False) + newline
    if scope:
        if any(line.startswith("acceptance_scope:") for line in lines[1:end]): raise ValueError("acceptance_scope already exists")
        lines.insert(end, f'acceptance_scope: "{scope}"\n')
    return "".join(lines)


def rewrite_active_governance(text: str) -> str:
    active_line = f"- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `{REVIEWED_AT}`; source date remains `null` where the original states no date."
    pairs = {
        "- Mechanical candidate conversion only; owner review and acceptance are pending.": active_line,
        "- Mechanically preserved content; applicability and factual currency remain pending review.": active_line,
        "- Exception migration candidate; current selection is not changed.": "- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.",
        "- Semantic home and stable ID: `accepted_for_landing`; content applicability review and freshness verification remain pending.": "- Semantic home, stable ID, source evidence, and current applicability were accepted by PAISHU for governed use.",
        "- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.": "- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.",
        "- This is a landed non-current review document. Semantic home and stable ID are `accepted_for_landing`; content applicability review, freshness verification, and current selection remain pending.": "- Current governed local knowledge accepted by PAISHU; confidential access remains mandatory and vector publication is not authorized.",
        "- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.": "- Treat this as current governed local knowledge; provider/vector/runtime publication requires separate authorization.",
        "- Do not treat this landed review document as current in the registered corpus or publish it to a provider/vector/runtime.": "- Treat this as current governed local knowledge; provider/vector/runtime publication requires separate authorization and access enforcement.",
        "- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.": "- No provider, vector, database, runtime, or CURRENT_SELECTION change is authorized by this local activation.",
        "- Generated `2026-09-17`; `last_verified_at` remains null.": f"- Generated `2026-09-17`; source and applicability reviewed by PAISHU on `{REVIEWED_AT}`; `last_verified_at={REVIEWED_AT}`; `source_date` remains `null` when unstated.",
        "- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.": f"- PAISHU source and applicability review completed on `{REVIEWED_AT}`; registered source bytes remain preserved.",
    }
    result=text
    for old,new in pairs.items(): result=result.replace(old,new)
    forbidden=("owner acceptance remain pending","owner review and acceptance are pending","applicability and factual currency remain pending review","landed non-current review document","non-current review candidate","`last_verified_at` remains null","current selection is not changed")
    if any(token in result for token in forbidden): raise ValueError("stale governance marker remains")
    return result


def transform(text: str, decision: str, scope: str | None, knowledge_id: str) -> str:
    core=fidelity.extract_core(text)
    value=rewrite_frontmatter(text,decision,scope)
    if decision=="accept_active": value=rewrite_active_governance(value)
    if decision=="deprecate" and knowledge_id in SUPERSEDED_BY:
        lines=value.splitlines(keepends=True); end=next(i for i,line in enumerate(lines[1:],1) if line.strip()=="---")
        set_field(lines,end,"superseded_by",f'"{SUPERSEDED_BY[knowledge_id]}"'); value="".join(lines)
    if fidelity.extract_core(value)!=core: raise ValueError("core knowledge changed")
    return value


def build(root: Path, catalog: dict, phase3a: dict, owner_plan: dict) -> dict:
    decisions={row["knowledge_id"]:(row["recommendation"],None,row) for row in phase3a["documents"]}
    for row in owner_plan["documents"]: decisions[row["knowledge_id"]]=(row["recommendation"],row.get("acceptance_scope"),row)
    mutated=[]; unchanged=[]
    for kid,(decision,scope,row) in sorted(decisions.items()):
        path=root/row["document_path"]; before=path.read_text(encoding="utf-8")
        if decision in {"accept_active","deprecate"}:
            after=transform(before,decision,scope,kid)
            mutated.append({"knowledge_id":kid,"decision":decision,"document_path":row["document_path"],"access_tier":row["access_tier"],"pre_sha256":hashlib.sha256(before.encode()).hexdigest(),"post_sha256":hashlib.sha256(after.encode()).hexdigest(),"acceptance_scope":scope,"superseded_by":SUPERSEDED_BY.get(kid)})
        else:
            unchanged.append({"knowledge_id":kid,"decision":decision,"document_path":row["document_path"],"document_sha256":hashlib.sha256(before.encode()).hexdigest(),"access_tier":row["access_tier"]})
    counts=Counter(row["decision"] for row in mutated+unchanged)
    payload={"phase3a_plan_digest":phase3a["plan_digest"],"owner_plan_digest":owner_plan["plan_digest"],"mutated":mutated,"unchanged":unchanged,"reviewed_at":REVIEWED_AT,"review_due_at":REVIEW_DUE_AT}
    return {"schema_version":"paishu/phase3-local-governance-mutation-plan-v1","owner":"PAISHU","document_count":len(decisions),"decision_counts":dict(sorted(counts.items())),"mutated_count":len(mutated),"unchanged_count":len(unchanged),"activation_access_counts":dict(sorted(Counter(r["access_tier"] for r in mutated if r["decision"]=="accept_active").items())),"phase3a_plan_digest":phase3a["plan_digest"],"owner_plan_digest":owner_plan["plan_digest"],"reviewed_at":REVIEWED_AT,"review_due_at":REVIEW_DUE_AT,"mutated":mutated,"unchanged":unchanged,"expected_local_after":{"active":65,"review":689,"deprecated":9},"vector_enabled_expected":52,"audit_contract_finding":"KG-VECTOR-ENABLED-EXTRA=52 remains separate; never disable current 52 to clear it","plan_digest":digest(payload),"mutation_authority":False,"knowledge_mutated":False,"indexes_changed":False,"vector_changed":False,"database_changed":False}


def render(plan: dict) -> str:
    lines=["# 第三阶段本地知识治理执行计划","",f"- 计划摘要：`{plan['plan_digest']}`",f"- 精确覆盖：{plan['document_count']}份",f"- 正式变更：{plan['mutated_count']}份（激活9、弃用9）",f"- 保持review：{plan['unchanged_count']}份",f"- 激活访问分流：{json.dumps(plan['activation_access_counts'],ensure_ascii=False)}",f"- 预期本地状态：{json.dumps(plan['expected_local_after'],ensure_ascii=False)}","- 向量保持52；本计划不写数据库。","- 旧审计合同告警独立处理，禁止通过禁用52份消除。","","| 决策 | access | knowledge_id | pre | post |","|---|---|---|---|---|"]
    for row in plan["mutated"]: lines.append(f"| {row['decision']} | {row['access_tier']} | {row['knowledge_id']} | `{row['pre_sha256']}` | `{row['post_sha256']}` |")
    lines.extend(["","批准后仅修改上述18份正式Markdown的治理元数据/迁移说明及对应四索引；核心知识、来源字节、其余689份review和当前52份向量均不变。9份弃用文档与来源均保留。",""])
    return "\n".join(lines)


def main()->int:
    p=argparse.ArgumentParser(); p.add_argument("--root",required=True,type=Path); p.add_argument("--catalog",required=True,type=Path); p.add_argument("--phase3a",required=True,type=Path); p.add_argument("--owner-plan",required=True,type=Path); p.add_argument("--output-json",required=True,type=Path); p.add_argument("--output-md",required=True,type=Path); a=p.parse_args()
    if a.output_json.exists() or a.output_md.exists(): raise SystemExit("outputs must be new")
    result=build(a.root.resolve(),json.loads(a.catalog.read_text()),json.loads(a.phase3a.read_text()),json.loads(a.owner_plan.read_text())); a.output_json.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); a.output_md.write_text(render(result),encoding="utf-8"); print(json.dumps({"ok":True,"mutated":result["mutated_count"],"plan_digest":result["plan_digest"]},ensure_ascii=False)); return 0
if __name__=="__main__": raise SystemExit(main())
