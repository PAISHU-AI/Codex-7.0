#!/usr/bin/env python3
"""Freeze Phase-5 local governance post-hashes."""
from __future__ import annotations
import argparse, importlib.util, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('p4mutation',HERE/'build_phase4_local_governance_mutation_plan.py')
P4=importlib.util.module_from_spec(spec);assert spec and spec.loader;spec.loader.exec_module(P4)

digest=P4.digest
transform=P4.transform
REVIEWED_AT=P4.REVIEWED_AT

EFFECTIVE_IDS={
'KB-93-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-E4CBE12313D1',
'KB-93-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-895DAB1E14BC',
'KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-SKILL-FACTORY-LIFECYCLE-F66A73208A3D',
'KB-83-ZK-SKILLS-INTAKE-20260809-RISK-AND-DISPOSITION-MATRIX-25768AEF04E2',
'KB-84-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-76E945017705'}
P4.EFFECTIVE_FROM={key:'2026-09-23' for key in EFFECTIVE_IDS}

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',required=True,type=Path);p.add_argument('--owner-plan',required=True,type=Path);p.add_argument('--output-json',required=True,type=Path);p.add_argument('--output-md',required=True,type=Path);a=p.parse_args()
 if a.output_json.exists() or a.output_md.exists():raise SystemExit('outputs must be new')
 P4.EFFECTIVE_FROM={key:'2026-09-23' for key in EFFECTIVE_IDS};plan=P4.build(a.root.resolve(),json.loads(a.owner_plan.read_text(encoding='utf-8')));plan['schema_version']='paishu/phase5-local-governance-mutation-plan-v1';plan['expected_local_after']={'active':90,'review':661,'deprecated':12};plan['vector_enabled_expected']=69
 a.output_json.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 lines=['# 第五阶段本地知识治理执行计划','',f"- 计划摘要：`{plan['plan_digest']}`",f"- 精确覆盖：{plan['document_count']} 份",f"- 正式变更：{plan['mutated_count']} 份（激活 13、弃用 1）",f"- 保持 review：{plan['unchanged_count']} 份",f"- 激活访问分流：{json.dumps(plan['activation_access_counts'],ensure_ascii=False)}",f"- 预期本地状态：{json.dumps(plan['expected_local_after'],ensure_ascii=False)}",'- 向量保持 69；本计划不写数据库、不调用 Provider。','','| 决策 | access | knowledge_id | pre | post |','|---|---|---|---|---|']
 for r in plan['mutated']:lines.append(f"| {r['decision']} | {r['access_tier']} | {r['knowledge_id']} | `{r['pre_sha256']}` | `{r['post_sha256']}` |")
 lines+=['','批准后只改14份正式Markdown治理元数据/说明及派生索引；核心知识、来源字节、其余661份review和69份向量不变。4份confidential保持local-only。',''];a.output_md.write_text('\n'.join(lines),encoding='utf-8');print(json.dumps({'ok':True,'mutated':plan['mutated_count'],'plan_digest':plan['plan_digest']},ensure_ascii=False))
if __name__=='__main__':main()
