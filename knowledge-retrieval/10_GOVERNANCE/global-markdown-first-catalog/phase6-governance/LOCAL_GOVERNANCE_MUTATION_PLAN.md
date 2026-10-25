# 第六阶段本地知识治理精确候选计划

- 负责人：PAISHU；Owner 复核提案摘要：`eaab534d82b428808494233bf39eb98d1aabc679b33b19bd42e53f17e79c78db`。
- 本地变更计划摘要：`842e51db2b980d150f919bb0804119b32d8b73e140dc31d3d5f51c514b1bbc62`；状态：待 PAISHU 来源及适用性确认。
- 17份候选中，建议激活3份，保持 review 8份，补源6份。
- 预期本地状态：90 active / 661 review / 12 deprecated → 93 active / 658 review / 12 deprecated。
- 激活分流：2份 internal，1份 confidential。confidential 保持 local-only。
- 本计划只覆盖3份正式Markdown的治理元数据及对应 KNOWLEDGE_INDEX、VERSION_INDEX、TAG_INDEX 和全局目录。SOURCE_INDEX、原始来源与核心知识正文保持不变。
- 向量启用数维持78；2份 internal 的向量投影需另行形成绑定数据库前态、备份与集合清单的计划。

| access | knowledge_id | pre SHA-256 | 预期 post SHA-256 |
|---|---|---|---|
| internal | KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-02-ELEMENTS-AND-INDUSTRY-EXAMPLES-8A40283E3448 | `670f8210f6dd9b2c0da0271a5a212f9b6001ef449461869351bac7f91d0a91db` | `45396c707b9f63bff40f7c0dea29821b96ad9beef2e6fddfec2ff64b0fad86f3` |
| internal | KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-04-VERIFICATION-CHECKLIST-4E504FEF7276 | `b08bea6cdb77557869f8a3e978ef8d075fd21f6b3df3bec041f87765df6f7c60` | `38b1272ef36c35625d38473d5f3ec430fb6da4bfb197b3b43fe1f5e8d7a9054c` |
| confidential | KB-93-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-3CD5E8B2884F | `307e1738048a21bb49d9cbaedd4a3565e41f14fb50d9f0ef91c2ce6de826559a` | `39c57c5a5a596a91426e5a22a3a0d716cbcfd2bf213dcdea6908a735dd5d8d60` |

559份健康行业报告转写文档与其余14份本批候选不在这份状态变更计划内；详细边界见 `BACKLOG_DIAGNOSTIC.md` 与 `REVIEW_WORKSET.md`。批准前不刷新 `last_verified_at`。

<!-- PAISHU_META updated_at=2026-09-24 last_verified_at=2026-09-24 authority_scope=project source_hash=842e51db2b980d150f919bb0804119b32d8b73e140dc31d3d5f51c514b1bbc62 freshness_status=current supersedes=none superseded_by=none -->
