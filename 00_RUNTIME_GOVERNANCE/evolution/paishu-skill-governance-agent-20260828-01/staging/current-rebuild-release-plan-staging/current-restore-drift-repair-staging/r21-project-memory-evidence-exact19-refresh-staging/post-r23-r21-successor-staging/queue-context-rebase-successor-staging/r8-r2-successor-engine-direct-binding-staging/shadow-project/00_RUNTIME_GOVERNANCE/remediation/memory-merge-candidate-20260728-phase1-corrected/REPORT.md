# Memory Merge Candidate Phase 1 Corrected

Read When: Before reconciling Portable/Live platform memory for the 2026-07-28 Current rebuild.
Owner: paishu-ceo-agent / ceo-runtime-asset-governance.
Update Trigger: Memory drift review, Portable-owned candidate promotion, or Live mirror plan changes.
Validation: Re-run `python3 -B scripts/audit_portable_runtime.py`; do not rebuild Current until memory parity and Live AGENTS parity are green.

## Status

- mutation_authority=false
- delete_allowed=false
- `$HOME` was read only; no Live or Portable memory root was modified by this candidate generation.
- This corrected candidate supersedes the non-authoritative `memory-merge-candidate-20260728-phase1/` preview.
- Total memory diffs: 34
- Live-only Portable candidates: 16
- Portable-only future Live mirror candidates: 13
- Same-path conflicts requiring review: 5
- Same-path automatic merge count: 0

## Candidate Layout

- Candidate manifest: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/portable-owned-memory-merge-candidate.json`
- Live-only candidate files: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/candidate/live-only-to-portable/`
- Portable-only mirror list: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/portable-only-future-mirror-candidates.json`
- Same-path conflict review: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/same-path-conflicts-review.json`
- Same-path variants: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/review/same-path-conflict-variants/`

## Live-Only Portable Candidates

- `extensions/ad_hoc/notes/20260726-235100-pdf-full-bleed-background-gate.md` -> `candidate/live-only-to-portable/extensions/ad_hoc/notes/20260726-235100-pdf-full-bleed-background-gate.md`
- `extensions/ad_hoc/notes/20260726-235900-a4-pdf-pagination-gate.md` -> `candidate/live-only-to-portable/extensions/ad_hoc/notes/20260726-235900-a4-pdf-pagination-gate.md`
- `extensions/ad_hoc/notes/20260727-193600-pdf-running-header-footer-gate.md` -> `candidate/live-only-to-portable/extensions/ad_hoc/notes/20260727-193600-pdf-running-header-footer-gate.md`
- `extensions/ad_hoc/notes/20260728-020500-pdf-word-default-layout-standard.md` -> `candidate/live-only-to-portable/extensions/ad_hoc/notes/20260728-020500-pdf-word-default-layout-standard.md`
- `extensions/ad_hoc/notes/20260728-021000-supersede-old-pdf-layout-notes.md` -> `candidate/live-only-to-portable/extensions/ad_hoc/notes/20260728-021000-supersede-old-pdf-layout-notes.md`
- `extensions/ad_hoc/notes/20260728-cross-format-native-carrier-output.md` -> `candidate/live-only-to-portable/extensions/ad_hoc/notes/20260728-cross-format-native-carrier-output.md`
- `extensions/ad_hoc/notes/20260728-pptx-standard-layout-output-rule.md` -> `candidate/live-only-to-portable/extensions/ad_hoc/notes/20260728-pptx-standard-layout-output-rule.md`
- `rollout_summaries/2026-07-25T11-39-09-IlEP-theme_adapter_structure_homogeneity_diagnosis.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-25T11-39-09-IlEP-theme_adapter_structure_homogeneity_diagnosis.md`
- `rollout_summaries/2026-07-26T07-16-31-P4Am-a1_a2_terminology_cleanup.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-26T07-16-31-P4Am-a1_a2_terminology_cleanup.md`
- `rollout_summaries/2026-07-26T11-46-36-BXBP-paishu_content_design_agent_architecture_and_current_release.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-26T11-46-36-BXBP-paishu_content_design_agent_architecture_and_current_release.md`
- `rollout_summaries/2026-07-26T15-27-50-Y6jz-ecommerce_content_article_pdf_word_layout_standard.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-26T15-27-50-Y6jz-ecommerce_content_article_pdf_word_layout_standard.md`
- `rollout_summaries/2026-07-26T15-29-51-detE-repair_content_design_auto_routing.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-26T15-29-51-detE-repair_content_design_auto_routing.md`
- `rollout_summaries/2026-07-27T01-01-11-dPfX-daily_ecommerce_article_series_13_html_docx.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-27T01-01-11-dPfX-daily_ecommerce_article_series_13_html_docx.md`
- `rollout_summaries/2026-07-27T06-46-43-Bv7S-codex_desktop_proxy_env_7897.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-27T06-46-43-Bv7S-codex_desktop_proxy_env_7897.md`
- `rollout_summaries/2026-07-27T06-47-30-yHnY-claude_code_install_open_sidebar_login.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-27T06-47-30-yHnY-claude_code_install_open_sidebar_login.md`
- `rollout_summaries/2026-07-27T11-30-22-kRHI-ai_export_knowledge_intake_vector_sync_closure.md` -> `candidate/live-only-to-portable/rollout_summaries/2026-07-27T11-30-22-kRHI-ai_export_knowledge_intake_vector_sync_closure.md`

## Portable-Only Future Mirror Candidates

- `rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md`
- `rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md`
- `rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md`
- `rollout_summaries/2026-07-06T03-35-43-J9u1-ip_agent_web_prototype_plus_frontend_interaction_debug.md`
- `rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md`
- `rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md`
- `rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md`
- `rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md`
- `rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md`
- `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md`
- `rollout_summaries/2026-07-21T08-01-56-rVrv-znt_token_rank_install_and_sync.md`
- `rollout_summaries/2026-07-22T05-03-02-vWtu-paishu_business_methodology_knowledge_base_and_skill_linkage.md`
- `rollout_summaries/2026-07-23T01-01-33-5YYU-daily_ecommerce_article_9_html_docx_delivery.md`

## Same-Path Blockers

- `MEMORY.md`: manual review required; reasons: neither_side_is_byte_prefix, portable_line_set_not_subset_of_live, live_line_set_not_subset_of_portable, current_durable_memory_union_contract_fails_closed_on_same_path_conflict.
- `memory_summary.md`: manual review required; reasons: neither_side_is_byte_prefix, portable_line_set_not_subset_of_live, live_line_set_not_subset_of_portable, current_durable_memory_union_contract_fails_closed_on_same_path_conflict.
- `raw_memories.md`: manual review required; reasons: neither_side_is_byte_prefix, portable_line_set_not_subset_of_live, live_line_set_not_subset_of_portable, current_durable_memory_union_contract_fails_closed_on_same_path_conflict.
- `skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`: manual review required; reasons: neither_side_is_byte_prefix, portable_line_set_not_subset_of_live, live_line_set_not_subset_of_portable, current_durable_memory_union_contract_fails_closed_on_same_path_conflict.
- `skills/paishu-content-file-design/SKILL.md`: manual review required; reasons: neither_side_is_byte_prefix, portable_line_set_not_subset_of_live, live_line_set_not_subset_of_portable, current_durable_memory_union_contract_fails_closed_on_same_path_conflict.

## Next Safe Action

1. Review the five same-path conflicts and decide the Portable-owned merged bytes for each exact path.
2. After review, compile a new Portable candidate that contains all Live-only accepted files plus reviewed same-path merged files.
3. Only then prepare an A2 platform-permission request for exact Portable promotion or Live mirror steps, depending on the accepted candidate boundary.
4. Do not run `build_current_package.py` until `codex_memories` and `live_global_agents_matches_runtime` are both green.
