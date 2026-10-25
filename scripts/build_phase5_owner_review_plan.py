#!/usr/bin/env python3
"""Compile Phase-5 Owner decisions."""
from __future__ import annotations
import argparse, importlib.util, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("p4owner",HERE/"build_phase4_owner_review_plan.py")
P4=importlib.util.module_from_spec(spec); assert spec and spec.loader; spec.loader.exec_module(P4)

DECISIONS={
"KB-52-AI-CONTENT-ENGINEERING-COURSE-GLOSSARY-D8389F43D982":("accept_active","COO","internal_course_terminology_and_governance_vocabulary_only","2026-07-29"),
"KB-52-AI-CONTENT-ENGINEERING-COURSE-MODULE-C-AI-KNOWLEDGE-BASE-A20D204027D0":("accept_active","COO","internal_owner_authored_course_extension_and_kb_sop_not_original_deck_text","2026-07-29"),
"KB-51-AI-MONETIZATION-MINIMUM-LOOP-03-TOOLS-RESOURCE-CARD-SERVICE-SHEET-64B6B3186F22":("accept_active","COO","internal_resource_inventory_light_service_and_initial_client_dialogue_template","2026-08-02"),
"KB-51-AI-MONETIZATION-MINIMUM-LOOP-04-CONTENT-SALES-DIALOGUE-C37140100349":("accept_active","COO","internal_public_expression_and_low_risk_client_dialogue_method","2026-08-02"),
"KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-03-EVOLUTION-AND-NEW-FORMATS-B020F289412C":("accept_active","COO","internal_business_format_evolution_conceptual_analysis_only","2026-08-05"),
"KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-02-CASE-SCHEMA-AND-EVIDENCE-3BDD5D5FA29C":("keep_review","COO",None,None),
"KB-51-FIRST-PRINCIPLES-BUSINESS-DOC-39CD2F2E57A7":("request_source","COO",None,None),
"KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5":("request_source","CTO",None,None),
"KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872":("request_source","CTO",None,None),
"KB-93-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-E4CBE12313D1":("accept_active","CTO","confidential_local_conceptual_agent_skill_prompt_layer_separation_and_intake_governance_only",None),
"KB-93-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-895DAB1E14BC":("accept_active","CTO","confidential_local_prompt_diagnosis_compression_and_governed_upgrade_method_only",None),
"KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-SKILL-FACTORY-LIFECYCLE-F66A73208A3D":("accept_active","CTO","confidential_local_skill_candidate_lifecycle_and_portable_first_gate_only",None),
"KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-RAG-CARDS-275A0C12CEAC":("keep_review","CTO",None,None),
"KB-62-SELF-MEDIA-WRITING-STYLE-DOC-8A5925556D76":("request_source","CTO",None,None),
"KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-00-METHODOLOGY-MAP-5BCBEA376373":("accept_active","CDO","internal_public_method_orientation_and_paishu_synthesis_not_book_substitute","2026-07-29"),
"KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-03-RAG-QA-525A6DA5970D":("deprecate","CDO",None,None),
"KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D":("accept_active","CDO","internal_safe_rewrite_tool_integration_boundaries_no_source_redistribution_or_execution_authority","2026-08-09"),
"KB-72-LIJIGANG-PROMPT-SYSTEM-DOC-FD2F4CF6301E":("request_source","CDO",None,None),
"KB-72-WITTGENSTEIN-WRITING-APPLICATION-METHOD-MAP-79EDA5A12F9E":("accept_active","CDO","internal_paishu_writing_heuristics_not_philosophy_scholarship_or_quote_authority",None),
"KB-83-ZK-SKILLS-INTAKE-20260809-RISK-AND-DISPOSITION-MATRIX-25768AEF04E2":("accept_active","CCO","internal_fixed_88_package_risk_rights_and_disposition_snapshot_only","2026-08-09"),
"KB-84-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-76E945017705":("accept_active","CCO","confidential_local_ai_skills_public_narrative_review_framework_only","2026-02-22"),
}

def main():
 p=argparse.ArgumentParser();p.add_argument('--queue',required=True,type=Path);p.add_argument('--output-json',required=True,type=Path);p.add_argument('--output-md',required=True,type=Path);a=p.parse_args()
 if a.output_json.exists() or a.output_md.exists():raise SystemExit('outputs must be new')
 P4.DECISIONS=DECISIONS;plan=P4.build(json.loads(a.queue.read_text(encoding='utf-8')));plan['schema_version']='paishu/phase5-owner-review-plan-v1'
 summary=P4.render(plan).replace('第四阶段','第五阶段').replace('12 份建议激活中仅 9 份 internal 可进入后续 internal 向量候选；3 份 confidential 必须保持 local-only。2 份弃用只改治理状态，不删除知识正文或来源。','13 份建议激活中仅 9 份 internal 可进入后续 internal 向量候选；4 份 confidential 必须保持 local-only。1 份弃用只改治理状态，不删除知识正文或来源。')
 a.output_json.write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');a.output_md.write_text(summary,encoding='utf-8');print(json.dumps({'ok':True,'documents':plan['document_count'],'plan_digest':plan['plan_digest']},ensure_ascii=False))
if __name__=='__main__':main()
