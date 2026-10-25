# F02 Memory Review Settlement Plan - 2026-07-28

Read When: continuing the A2 release closure after `audit_portable_runtime.py` reports `codex_memories` drift.
Owner: PAISHU CEO Agent governance owner + Project assistant.
Update Trigger: before any memory reconciliation, Live-only disposition, Portable promotion, or Current rebuild.
Validation: re-run `python3 scripts/audit_portable_runtime.py` and `bash scripts/final_release_check.sh --source-only` after any approved successor action.

## Scope

This packet is read-only. It does not write Portable memory, Live memory, Current package files, or cleanup targets.

## Identity

- Plan file: `00_RUNTIME_GOVERNANCE/audits/knowledge-release-memory-review-20260728/F02-memory-review-plan.json`
- Plan SHA-256: `sha256:492264145a653c717b641b4370da9495f0c318dd9d2ec9692b993dc8082ef92a`
- Mutation authority: `false`

## Current Difference Summary

- Total memory diffs: `34`
- Same-path conflicts: `5`
- Live-only files: `16`
- Portable-only files: `13`

## Release Decision

Full release remains blocked. Same-path memory conflicts fail closed under `durable-memory-union.md`; Live-only memory cannot be copied into Portable by the union executor. Accepted Live-only durable items need a separate Portable-owned compiled candidate and A3 promotion, or an exact approved Live-only disposition plan.

## Rows

1. `same_path_conflict` `MEMORY.md`
   - class: `durable-runtime-governance`
   - live: `sha256:81a0d44afeb9b537ed236c41ec97b9bc9028977d7bfb0ae387cb768c649f0afc` size `272069` mode `0o600`
   - portable: `sha256:a902e0d8bd777f17c09dae955052db7694f0362476f465949cede234ad9913ab` size `240244` mode `0o600`
   - next: `manual_review_required_same_path_conflict_fail_closed`

2. `live_only` `extensions/ad_hoc/notes/20260726-235100-pdf-full-bleed-background-gate.md`
   - class: `redacted-user-preference`
   - live: `sha256:8c8e4deb71be354c43a4c9648e96ed3bdbaa5dd688b40e46a55c775b70142792` size `1055` mode `0o644`
   - next: `compile_portable_owned_candidate_then_A3_promote_if_accepted`

3. `live_only` `extensions/ad_hoc/notes/20260726-235900-a4-pdf-pagination-gate.md`
   - class: `redacted-user-preference`
   - live: `sha256:3f172a918860485de0452dda2f214172d8cc47d77b07a3504bd32960deefcb1c` size `1613` mode `0o644`
   - next: `compile_portable_owned_candidate_then_A3_promote_if_accepted`

4. `live_only` `extensions/ad_hoc/notes/20260727-193600-pdf-running-header-footer-gate.md`
   - class: `redacted-user-preference`
   - live: `sha256:108594c668c191a2b8c0c4b5725957e0790c4d7f5b6e74a342701c155e4621d5` size `932` mode `0o644`
   - next: `compile_portable_owned_candidate_then_A3_promote_if_accepted`

5. `live_only` `extensions/ad_hoc/notes/20260728-020500-pdf-word-default-layout-standard.md`
   - class: `redacted-user-preference`
   - live: `sha256:45530840e027dc8ea1d89603161f5bb06aa31231171f53a35b92f57c14264095` size `1734` mode `0o644`
   - next: `compile_portable_owned_candidate_then_A3_promote_if_accepted`

6. `live_only` `extensions/ad_hoc/notes/20260728-021000-supersede-old-pdf-layout-notes.md`
   - class: `redacted-user-preference`
   - live: `sha256:6c3a82691beffd6fc1f12f5e0ae05da04d054daf1d6d4aa0b061fa01848308e5` size `1381` mode `0o644`
   - next: `compile_portable_owned_candidate_then_A3_promote_if_accepted`

7. `live_only` `extensions/ad_hoc/notes/20260728-cross-format-native-carrier-output.md`
   - class: `redacted-user-preference`
   - live: `sha256:93484e33982a54e5fa9a3081dbafbbcd63f76422eea3f8b3b14731a62bf7ea70` size `1183` mode `0o644`
   - next: `compile_portable_owned_candidate_then_A3_promote_if_accepted`

8. `live_only` `extensions/ad_hoc/notes/20260728-pptx-standard-layout-output-rule.md`
   - class: `redacted-user-preference`
   - live: `sha256:793d2ed171b85457ac7afc1f7bbb2e158e54caf5a12a9332adc891d8e0259c99` size `1277` mode `0o644`
   - next: `compile_portable_owned_candidate_then_A3_promote_if_accepted`

9. `same_path_conflict` `memory_summary.md`
   - class: `durable-runtime-governance`
   - live: `sha256:4b0f5709c81803a9358641c392b97efe75d64faf1b05bc520cd0fbb2edd1e0d0` size `65581` mode `0o600`
   - portable: `sha256:1c8a2b82212e1378ce27eb6db6da5483c555e3cc1b0c799c7bc163bc7afe06a0` size `56637` mode `0o600`
   - next: `manual_review_required_same_path_conflict_fail_closed`

10. `same_path_conflict` `raw_memories.md`
   - class: `durable-runtime-governance`
   - live: `sha256:f0a8a0793045d5be48ff96bb1f47762adb62965d1de7b80e43373f60c89af6d6` size `341024` mode `0o600`
   - portable: `sha256:6f0ed4cb317746416336f3f80483f564c091fd3d32fb7d382b0ca38c5b675172` size `309524` mode `0o600`
   - next: `manual_review_required_same_path_conflict_fail_closed`

11. `portable_only` `rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:c5b6a9a614376a230536075029753424d83e4246562a2eb325d131c8bd29b3c2` size `6964` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

12. `portable_only` `rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:8ee29c77a4e9403ac24deab644288db2a1e309bd771cde3aaebb2dbcc3066812` size `5135` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

13. `portable_only` `rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:d9a157545ed39996efc6ffc2b6fdda0a67ccaf039f20d2fbcfcc9a7ee1e9a989` size `5321` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

14. `portable_only` `rollout_summaries/2026-07-06T03-35-43-J9u1-ip_agent_web_prototype_plus_frontend_interaction_debug.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:5700ee2ff0a93c203d0a0bf8f30e6515d06a158556eb46cffb97e7a538c7e784` size `8475` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

15. `portable_only` `rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:db156f31108c2bbd1d5b0e2b9442a6e877f9b0b3536d3e1206196b72536870d1` size `4958` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

16. `portable_only` `rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:af122a6a187014fa60bf974ca32b933ace4e8e2d4878d95e0da2c5a8c633b11b` size `6598` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

17. `portable_only` `rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:305d9273e6a503003d7b993252c1d5e307df35d68bca0ca9b20b962a83f3b1b7` size `7835` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

18. `portable_only` `rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:dbdf66a101b40a6bec093a2f8a7a6abbc460f25b0be802889cc7cf96aea2c313` size `6390` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

19. `portable_only` `rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:8797d43719e1c9158def7bfb1785fc7914ec62fb90f7ea8c31a1a6b191af4532` size `4464` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

20. `portable_only` `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:b61f4e5975d4f6dcd7154a95472f50da5c67efcc40a8d5f221c8877af5c97175` size `7848` mode `0o600`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

21. `portable_only` `rollout_summaries/2026-07-21T08-01-56-rVrv-znt_token_rank_install_and_sync.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:992769a3689d74555ebe798c9a5c111e1f73736c05710e7b702127aca9415b6c` size `3788` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

22. `portable_only` `rollout_summaries/2026-07-22T05-03-02-vWtu-paishu_business_methodology_knowledge_base_and_skill_linkage.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:4d5cb2b982bcdecbbb07926516490bd1158df1d7c430e33e94f8ec42ed7d1ef0` size `5410` mode `0o644`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

23. `portable_only` `rollout_summaries/2026-07-23T01-01-33-5YYU-daily_ecommerce_article_9_html_docx_delivery.md`
   - class: `redacted-rollout-summary`
   - portable: `sha256:4eece09aee8de0c1abb0d5eedf839f9b9ae3b1a0386aff722fac3a5efa7f02ba` size `3486` mode `0o600`
   - next: `A4_mirror_portable_to_live_after_conflicts_resolved`

24. `live_only` `rollout_summaries/2026-07-25T11-39-09-IlEP-theme_adapter_structure_homogeneity_diagnosis.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:894364e0ff98d27c40014d799b1ac5174f99d8a3c0604a009312f82fae2b4e94` size `3522` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

25. `live_only` `rollout_summaries/2026-07-26T07-16-31-P4Am-a1_a2_terminology_cleanup.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:89431fc7aca6a1fedc1cae45ec9b9dafb1e00a2033f511c627c08ac425dc9d7e` size `4448` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

26. `live_only` `rollout_summaries/2026-07-26T11-46-36-BXBP-paishu_content_design_agent_architecture_and_current_release.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:a570670b6ea8bd78ea4ccf761d1f452e639012009667d60eb2d1adcb58c0a44a` size `7140` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

27. `live_only` `rollout_summaries/2026-07-26T15-27-50-Y6jz-ecommerce_content_article_pdf_word_layout_standard.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:9aabb1521418a66bf7866cf843bc35bd70cb5091c1bacdd32d4a707bc9e9448d` size `7376` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

28. `live_only` `rollout_summaries/2026-07-26T15-29-51-detE-repair_content_design_auto_routing.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:463ce0faca8f1df143d4c931a68428c57644c02bafd0a039ea97fd5e58a6e80b` size `4982` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

29. `live_only` `rollout_summaries/2026-07-27T01-01-11-dPfX-daily_ecommerce_article_series_13_html_docx.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:5110171d4583a296fdd2a8535961932edd076bff1ec9883b6951032203db6c6b` size `4608` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

30. `live_only` `rollout_summaries/2026-07-27T06-46-43-Bv7S-codex_desktop_proxy_env_7897.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:cdf6d6bbbd24cb8c726c4b76cd9ff06723625625132702eef212c11608a912f0` size `3031` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

31. `live_only` `rollout_summaries/2026-07-27T06-47-30-yHnY-claude_code_install_open_sidebar_login.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:4f9a3e543ba6e791582cd53f2896b16e11d9960c438b5c0434072119e4c51132` size `5447` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

32. `live_only` `rollout_summaries/2026-07-27T11-30-22-kRHI-ai_export_knowledge_intake_vector_sync_closure.md`
   - class: `redacted-rollout-summary`
   - live: `sha256:1ecea448bf0956e55a0c464ac126a8467c1d5825920705cc2956e4b4ce6af4d6` size `6634` mode `0o644`
   - next: `review_rollout_summary_then_A3_promote_or_explicit_live_disposition`

33. `same_path_conflict` `skills/knowledge-gated-ecommerce-article-delivery/SKILL.md`
   - class: `durable-runtime-governance`
   - live: `sha256:d2e5554d21ba6eb658b388400394133adf1676e5e3cbf6a456b6e33b27e92a50` size `5062` mode `0o644`
   - portable: `sha256:6d4e0e4f900b6d286cb26e8c8ba7060e7ce4b3fce63cb878b29e9b9726972d38` size `4725` mode `0o644`
   - next: `manual_review_required_same_path_conflict_fail_closed`

34. `same_path_conflict` `skills/paishu-content-file-design/SKILL.md`
   - class: `durable-runtime-governance`
   - live: `sha256:0503613218fa2e34b3a3ed1dc0101eff6987b70a837f15636c21e93a920aab71` size `9539` mode `0o644`
   - portable: `sha256:aa890ecffbd7ca1ec1b42e9639d69b6bfe10e0d321f64343e5cee6c951ebf047` size `7732` mode `0o644`
   - next: `manual_review_required_same_path_conflict_fail_closed`
