# High-Risk Memory Union Plan - 2026-07-23

Scope: `codex_memories` only.

Portable root:
`portable-runtime/.codex/memories`

Live root:
`/Users/hinchamtsang/.codex/memories`

Forbidden actions:
- No memory deletion.
- No Current package build.
- No unrelated Live sync for skills, agents, or agent skills.
- No archive, backup, rollback, or quarantine root creation.

Union rules:
- If a file exists only in Live, copy it to Portable unchanged.
- If a file exists only in Portable, copy it to Live unchanged.
- If a common file differs and the diff contains only Portable-only lines, use the Portable bytes as the no-delete union and write the same bytes to Live.
- Before any write, verify exact pre-hash and missing/existing state for every planned file.
- After writes, verify the complete Portable/Live memory tree has identical relative files and identical SHA-256 hashes.
- Memory tree parity excludes embedded `.git` repository metadata under the memories roots; runtime audit uses content assets, not internal Git object databases.

Planned files and pre-hashes:

| Relative path | Rule | Portable pre-hash | Live pre-hash |
| --- | --- | --- | --- |
| `MEMORY.md` | common union, Portable bytes win because diff is Portable-only | `7c3b45eb752e1615fa7a8f68302410d99507c8b3b68671037a92bfc99e88250e` | `a83ded45873190d488143d9119ec2489a00292be6406db20e4061062675ac694` |
| `memory_summary.md` | common union, Portable bytes win because diff is Portable-only | `b91eb0c3115fdd7c897d8f542126e4cd360aea7e1381331d422113117ed3d90e` | `7b6336cdd3839d6fd532b6a39a31853a1c095f9287719b3ae6984192f28f7ab1` |
| `extensions/ad_hoc/notes/20260723-clear-he-qiujian-info.md` | copy Live to Portable | missing | `95e65b10e37c60e547d1ecf21891900e7545055b3788bf0cdb87e02241c1acb6` |
| `rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md` | copy Portable to Live | `c5b6a9a614376a230536075029753424d83e4246562a2eb325d131c8bd29b3c2` | missing |
| `rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md` | copy Portable to Live | `8ee29c77a4e9403ac24deab644288db2a1e309bd771cde3aaebb2dbcc3066812` | missing |
| `rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md` | copy Portable to Live | `d9a157545ed39996efc6ffc2b6fdda0a67ccaf039f20d2fbcfcc9a7ee1e9a989` | missing |
| `rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md` | copy Portable to Live | `db156f31108c2bbd1d5b0e2b9442a6e877f9b0b3536d3e1206196b72536870d1` | missing |
| `rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md` | copy Portable to Live | `af122a6a187014fa60bf974ca32b933ace4e8e2d4878d95e0da2c5a8c633b11b` | missing |
| `rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md` | copy Portable to Live | `305d9273e6a503003d7b993252c1d5e307df35d68bca0ca9b20b962a83f3b1b7` | missing |
| `rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md` | copy Portable to Live | `dbdf66a101b40a6bec093a2f8a7a6abbc460f25b0be802889cc7cf96aea2c313` | missing |
| `rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md` | copy Portable to Live | `8797d43719e1c9158def7bfb1785fc7914ec62fb90f7ea8c31a1a6b191af4532` | missing |
| `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md` | copy Portable to Live | `b61f4e5975d4f6dcd7154a95472f50da5c67efcc40a8d5f221c8877af5c97175` | missing |

Validation commands:

```bash
python3 -B 00_RUNTIME_GOVERNANCE/remediation/high-risk-memory-union-20260723/apply_memory_union.py
python3 -B scripts/audit_portable_runtime.py
python3 -B scripts/paishu_runtime_health.py --format json
python3 -B scripts/audit_project_memory_evidence.py
```
