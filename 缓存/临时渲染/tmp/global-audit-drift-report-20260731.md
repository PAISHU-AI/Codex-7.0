# 全局审查诊断漂移报告 20260731

- 生成时间：2026-07-31 03:09:53 
- 审计 JSON：/Users/hinchamtsang/GPT Codex PAISHU HONE /tmp/global-audit-20260731.json
- 审计结果：ok=False
- Codex skills：0 drift
- Codex memories：50 drift
- Custom agents：0 drift
- Agent skills：3 drift

## Codex Memories 漂移分类

- [DIFFER-待裁定] `MEMORY.md` | live: mtime=2026-07-31 01:09:09; size=312785 | portable: mtime=2026-07-28 22:07:31; size=272787 | diff_changed_lines=401

  核心索引 diff 摘要：
  `-# Task Group: China Feishu CLI authentication, scoped document search, and knowledge-base intake`
  `-`
  `-scope: Install and verify the China Feishu CLI, retrieve a bounded set of Feishu documents, and govern imported platform knowledge without overstating authorization or vector-sync status.`
  `-applies_to: cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE external-capability and local-knowledge-base workflows; reuse_rule=Recheck CLI version, Feishu brand, OAuth scopes, resource permission, and vector manifest on every run; do not reuse this as proof that a particular group or asset is currently accessible/published.`
  `-`
  `-## Task 1: Install and verify China Feishu CLI`
  `-`
  `-### rollout_summary_files`
  `-`
  `-- rollout_summaries/2026-07-29T17-26-26-WrDD-feishu_cn_cli_knowledge_base_read_write_binding.md (cwd=/Users/hinchamtsang/GPT Codex PAISHU HONE, rollout_path=/Users/hinchamtsang/.codex/sessions/2026/07/30/rollout-2026-07-30T01-26-26-019faee9-d009-7980-8698-494407e04bb5.jsonl, updated_at=2026-07-30T02:03:55+00:00, thread_id=019faee9-d009-7980-8698-494407e04bb5, China Feishu configuration, scoped knowledge reading, and Wiki-space binding verified)`
  `-`
  `-### keywords`
  `-`
  `-- lark-cli, @larksuite/cli, --brand feishu, --lang zh, auth status --json --verify, doctor.ok, npm EPERM, root-owned cache`

- [LIVE-NEW-未晋升] `extensions/ad_hoc/notes/20260730-021900-feishu-personal-kb-spaces.md` | live: mtime=2026-07-30 10:03:17; size=1719 | portable: missing
- [DIFFER-待裁定] `memory_summary.md` | live: mtime=2026-07-31 01:09:09; size=78142 | portable: mtime=2026-07-28 22:07:19; size=66318 | diff_changed_lines=89

  核心索引 diff 摘要：
  `-- 用户纠正“我不要安装国际版飞书CLI，我要安装中国版飞书CLI”时，必须用 `lark-cli config init --new --brand feishu --lang zh` 实际配置并验证；不能按包名猜品牌。读取飞书资料时，按关键词/链接/文档范围限定，绝不无目标扫描私人空间。`
  `-- 用户指定的哇啊AI知识库、创意艺术知识库、全系AI知识库和 `Codex｜飞书CLI写入知识库` 是 PAISHU 个人飞书 Wiki 范围；读取仍须限定主题/范围。写回必须先确认目标/action，未指定时才默认后者 [ad-hoc note]。`
  `-- 用户要求平台资料“更新一下实效性，然后入库落盘知识库”时，保留来源、复审与合规边界；知识治理通过或 publish-root 刷新不等于已进入向量检索。询问外部能力时，区分命令存在、scope、目标授权和实际验证。`
  `-- 用户要求外部 MCP/插件安装时，默认完成发现、配置和验证闭环；对费用说明，主动区分本地组件、远程 API 认证、provider credits/套餐和写操作风险，未查官方当前价格不要报精确费率。`
  `-- 用户要求从“第1篇开始编号”、检查出刊记录避免重复，并要求本地知识 grounding、外部事实附来源且不虚构案例/数据时，先读对应 automation `memory.md` 和 `knowledge-retrieval/` 源文件；事实与推断分开。公众号 HTML 要可直接复制/二次发布时，采用移动端真实文本流，不留 script、`<style>`、外链 CSS 或 class 依赖。`
  `-- 用户说“设计主题，不是文章主题”或要求“文章正文和标题保持不变”时，视觉重制只改组件、版式、配色和载体实现。之后的电商运营公众号文章默认用“运营档案卡”：封面信息卡→中心判断卡→编号章节→卡片正文→行动收束；它不是固定色盘。`
  `-- 电商文章若要求正式 HTML/PDF/DOCX/PPTX 交付，HTML 只作设计/PDF print 源；DOCX/PPTX 必须原生可编辑并完成逐页 QA。设计合同或任一载体 QA 未完成时，明确标记 `partial`，不得称“可发布终稿”。`
  `-- 用户要求“继续处理 memory 和 AGENTS drift，并重建 Current”时，完成 Portable -> Live -> Current 闭环，但先 union-first 合并 durable memory，且不把同步、重建或清理的独立授权边界混为一项。`
  `-- 用户要求为长记忆、偏好和规则加时间戳并说“写成规则并落盘”时，记录 freshness/supersession metadata；显式当前指令与 canonical authority 始终优先于更新时间。`
  `-- 用户安排飞书群总结时，先说明已安排任务的工作方式并收集频率、时区和交付格式；“每天 22:30，北京时间、md 和 pdf”应保留精确节奏与双格式，不默认回发群聊。第三方群必须用已验证的用户身份，不能走 bot。`
  `-- 用户说“内容100%不变，导出PDF文件，换一个好看的视觉主题”时，只改视觉主题/排版与 HTML 设计源，逐项守住正文和表格；只请求 PDF 不自动补 DOCX/PPTX 套件。`
  `-- 用户要求“落盘成知识库文件”时，默认交付 `README.md`、`source/`、`kb/`、`metadata.yml`、`governance.md` 的可维护资产；清楚区分源语料、向量投影和服务健康。`
  `-- 用户要求按供应商“官方文档按照步骤”安装时，实际读取当前官方文档，完成安装、授权和最终状态验证，而不只给命令教程。`
  `-- 解释中文双关/语义梗时，主动逐句拆解、显式对比断句和语境变化；有多种读法时保留不确定性。`

- [DIFFER-待裁定] `raw_memories.md` | live: mtime=2026-07-31 01:05:48; size=395133 | portable: mtime=2026-07-28 16:00:42; size=341024 | diff_changed_lines=876

  核心索引 diff 摘要：
  `-rollout_path: /Users/hinchamtsang/.codex/archived_sessions/rollout-2026-07-06T11-35-43-019f357f-024f-7971-9bb7-ff506a547b81.jsonl`
  `+rollout_path: /Users/hinchamtsang/.codex/sessions/2026/07/06/rollout-2026-07-06T11-35-43-019f357f-024f-7971-9bb7-ff506a547b81.jsonl`
  `-rollout_path: /Users/hinchamtsang/.codex/archived_sessions/rollout-2026-07-12T21-43-38-019f5691-b86a-78b3-9835-297e096cf365.jsonl`
  `+rollout_path: /Users/hinchamtsang/.codex/sessions/2026/07/12/rollout-2026-07-12T21-43-38-019f5691-b86a-78b3-9835-297e096cf365.jsonl`
  `-updated_at: 2026-07-30T04:05:31+00:00`
  `+updated_at: 2026-07-23T07:21:19+00:00`
  `-rollout_summary_file: 2026-07-21T08-01-56-rVrv-token_rank_archive_sync_and_localhost_endpoint_recovery.md`
  `-`
  `-description: Token Rank 接入后发现原版扫描限制导致归档漏算，随后持久修复扫描范围并恢复失效 token/localhost 配置问题；最高价值结论是必须验证扫描覆盖与后台自动任务，不能把 curl/bash 或 accepted 回执直接当作完整成功`
  `- task: token-rank-install-archive-sync-recovery`
  `- task_group: external-service-sync-macos`
  `- task_outcome: partial`
  `- cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE `
  `- keywords: znt-tokenrank, archived_sessions, LaunchAgent, localhost:3017, connection-refused, 401, accepted, replaced, 30-day-scan, token-redaction`

- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md` | live: missing | portable: mtime=2026-07-18 22:52:15; size=6964
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md` | live: missing | portable: mtime=2026-07-15 01:11:50; size=5135
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md` | live: missing | portable: mtime=2026-07-16 22:37:31; size=5321
- [DIFFER-待裁定] `rollout_summaries/2026-07-06T03-35-43-J9u1-ip_agent_web_prototype_content_standard_and_guanghe_source_l.md` | live: mtime=2026-07-31 01:05:48; size=5998 | portable: mtime=2026-07-26 05:17:32; size=6000 | diff_changed_lines=2
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-06T03-35-43-J9u1-ip_agent_web_prototype_plus_frontend_interaction_debug.md` | live: missing | portable: mtime=2026-07-18 22:52:15; size=8475
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md` | live: missing | portable: mtime=2026-07-16 22:37:31; size=4958
- [DIFFER-待裁定] `rollout_summaries/2026-07-12T13-43-38-HwaN-rag_knowledge_boundaries_ai_self_media_verification.md` | live: mtime=2026-07-31 01:05:48; size=6477 | portable: mtime=2026-07-23 02:30:03; size=6479 | diff_changed_lines=2
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md` | live: missing | portable: mtime=2026-07-18 22:52:15; size=6598
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md` | live: missing | portable: mtime=2026-07-18 22:52:15; size=7835
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md` | live: missing | portable: mtime=2026-07-20 10:12:45; size=6390
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md` | live: missing | portable: mtime=2026-07-20 10:12:45; size=4464
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md` | live: missing | portable: mtime=2026-07-21 17:25:27; size=7848
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-21T08-01-56-rVrv-token_rank_archive_sync_and_localhost_endpoint_recovery.md` | live: mtime=2026-07-31 01:05:48; size=6128 | portable: missing
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-21T08-01-56-rVrv-token_rank_archive_sync_overwrite_fix.md` | live: missing | portable: mtime=2026-07-25 02:56:18; size=3619
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-21T08-01-56-rVrv-znt_token_rank_install_and_sync.md` | live: missing | portable: mtime=2026-07-22 03:36:37; size=3788
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-22T05-03-02-vWtu-paishu_business_methodology_knowledge_base_and_skill_linkage.md` | live: missing | portable: mtime=2026-07-23 02:30:03; size=5410
- [DIFFER-待裁定] `rollout_summaries/2026-07-22T08-43-55-nOth-paishu_three_year_plan_article_html_identity_correction.md` | live: mtime=2026-07-31 01:05:48; size=4873 | portable: mtime=2026-07-23 10:44:05; size=4875 | diff_changed_lines=2
- [PORTABLE-ONLY-未镜像] `rollout_summaries/2026-07-23T01-01-33-5YYU-daily_ecommerce_article_9_html_docx_delivery.md` | live: missing | portable: mtime=2026-07-23 21:44:28; size=3486
- [DIFFER-待裁定] `rollout_summaries/2026-07-24T08-04-43-uX71-midea_business_model_diagnosis_pdf_report.md` | live: mtime=2026-07-31 01:05:48; size=4641 | portable: mtime=2026-07-25 03:41:10; size=4643 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-24T08-26-31-Dz4t-taichuan_business_model_and_c_end_v2_report.md` | live: mtime=2026-07-31 01:05:48; size=4929 | portable: mtime=2026-07-26 05:17:32; size=4931 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-24T14-11-03-MXuV-waic_2026_ai_knowledge_base_and_content_topic_library.md` | live: mtime=2026-07-31 01:05:48; size=8001 | portable: mtime=2026-07-26 05:17:32; size=8003 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-24T16-44-41-4cEL-haier_business_model_diagnosis_pdf_report.md` | live: mtime=2026-07-31 01:05:48; size=3615 | portable: mtime=2026-07-26 05:17:32; size=3617 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-24T18-46-04-DqoP-global_runtime_drift_audit_and_repair_20260725.md` | live: mtime=2026-07-31 01:05:48; size=5049 | portable: mtime=2026-07-26 05:17:32; size=5051 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-24T19-08-11-XwLz-paishu_system_architecture_image_generation_and_content_file.md` | live: mtime=2026-07-31 01:05:48; size=6407 | portable: mtime=2026-07-26 05:17:32; size=6409 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-25T11-39-09-IlEP-theme_adapter_structure_homogeneity_diagnosis.md` | live: mtime=2026-07-31 01:05:48; size=3520 | portable: mtime=2026-07-28 16:00:42; size=3522 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-26T07-16-31-P4Am-a1_a2_terminology_cleanup.md` | live: mtime=2026-07-31 01:05:48; size=4446 | portable: mtime=2026-07-28 16:00:42; size=4448 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-26T11-46-36-BXBP-paishu_content_design_agent_architecture_and_current_release.md` | live: mtime=2026-07-31 01:05:48; size=7138 | portable: mtime=2026-07-28 16:00:42; size=7140 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-26T15-27-50-Y6jz-ecommerce_content_article_pdf_word_layout_standard.md` | live: mtime=2026-07-31 01:05:48; size=7374 | portable: mtime=2026-07-28 16:00:42; size=7376 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-26T15-29-51-detE-repair_content_design_auto_routing.md` | live: mtime=2026-07-31 01:05:48; size=4980 | portable: mtime=2026-07-28 16:00:42; size=4982 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-27T06-46-43-Bv7S-codex_desktop_proxy_env_7897.md` | live: mtime=2026-07-31 01:05:48; size=3029 | portable: mtime=2026-07-28 16:00:42; size=3031 | diff_changed_lines=2
- [DIFFER-待裁定] `rollout_summaries/2026-07-27T11-30-22-kRHI-ai_export_knowledge_intake_vector_sync_closure.md` | live: mtime=2026-07-31 01:05:48; size=6632 | portable: mtime=2026-07-28 16:00:42; size=6634 | diff_changed_lines=2
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-28T01-00-45-zWNv-runtime_drift_memory_agents_current_rebuild_release.md` | live: mtime=2026-07-31 01:05:48; size=6844 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-28T14-15-12-qu3x-freshness_supersession_standard_current_release.md` | live: mtime=2026-07-31 01:05:48; size=5184 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-29T05-20-43-ZwXz-ecommerce_article_13_four_carrier_delivery_partial_qa.md` | live: mtime=2026-07-31 01:05:48; size=4776 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-29T05-45-27-Rz1w-ecommerce_knowledge_base_audit_module_c_extension_vector_syn.md` | live: mtime=2026-07-31 01:05:48; size=5845 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-29T07-45-04-27ZI-ai_second_brain_issue_1_html_delivery.md` | live: mtime=2026-07-31 01:05:48; size=3791 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-29T15-01-37-8eEL-install_x_twitter_mcp_and_explain_api_costs.md` | live: mtime=2026-07-31 01:05:48; size=3426 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-29T17-26-26-WrDD-feishu_cn_cli_knowledge_base_read_write_binding.md` | live: mtime=2026-07-31 01:05:48; size=7573 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-30T01-01-38-RAtk-ecommerce_article_operations_archive_card_default.md` | live: mtime=2026-07-31 01:05:48; size=4817 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-30T01-45-52-KO8Q-feishu_daily_group_summary_scheduled_task.md` | live: mtime=2026-07-31 01:05:48; size=4214 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-30T02-39-07-5Myo-ai_video_prompt_pdf_export_and_knowledge_base_landing.md` | live: mtime=2026-07-31 01:05:48; size=6665 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-30T04-33-55-1dfB-feishu_daily_summary_auth_thread_prompt_alignment.md` | live: mtime=2026-07-31 01:05:48; size=3283 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-30T05-06-49-kmV2-agent_mail_cli_install_oauth_verification.md` | live: mtime=2026-07-31 01:05:48; size=3310 | portable: missing
- [LIVE-NEW-未晋升] `rollout_summaries/2026-07-30T10-48-30-neQl-chinese_wordplay_meaning_explanations.md` | live: mtime=2026-07-31 01:05:48; size=1568 | portable: missing
- [LIVE-NEW-未晋升] `skills/feishu-daily-group-summary` | live: mtime=2026-07-31 01:09:02; size=96 | portable: missing
- [DIFFER-待裁定] `skills/knowledge-gated-ecommerce-article-delivery/SKILL.md` | live: mtime=2026-07-30 18:52:35; size=7197 | portable: mtime=2026-07-27 15:46:31; size=5062 | diff_changed_lines=33

## Agent Skills 漂移

- Files /Users/hinchamtsang/.agents/skills/agently-mail/SKILL.md and /Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.agents/skills/agently-mail/SKILL.md differ
- Only in /Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.agents/skills/agently-mail: agents
- Only in /Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.agents/skills/agently-mail: references

Portable `agently-mail` 文件清单与 SHA-256：
- `SKILL.md` sha256=c0b84b53a64c6432101618c56efc1dfea7c2aaa12995157bb10094788e38ab19 | mtime=2026-07-17 03:23:23; size=11599
- `agents/openai.yaml` sha256=8ff7c6c439f542bd5a6d29bd7db1aa604c07f4ea440bff0147a9a6d9d70bfc6a | mtime=2026-07-17 03:23:23; size=295
- `references/setup-and-auth.md` sha256=1dc6279b1080296b2906ab0f0bd2850af68a2a32661e6d53d945caf174d6b200 | mtime=2026-07-17 03:23:24; size=990

Live `agently-mail` 基线：
- `SKILL.md` sha256=aa0a96ac4a903edfb50a0d6bced1ace03494a8bad52c784f2e20124e1a4c6aa5 | mtime=2026-07-30 13:08:20; size=10325
- `agents/openai.yaml` missing | missing
- `references/setup-and-auth.md` missing | missing

## 修复计划 v1

### 桶A：agent_skills Portable -> Live 补齐

- 动作：用 Portable `agently-mail` 三文件补齐 Live：覆盖 `SKILL.md`，新建 `agents/openai.yaml`、`references/setup-and-auth.md`。
- 方向：Portable -> Live。
- 目标路径：/Users/hinchamtsang/.agents/skills/agently-mail
- 所需授权：A2 Live 写入 + 平台文件权限；Kimi v4 已记录用户对桶 A 的 A2 授权，执行前仍须通过冻结哈希 preflight。
- 风险：低；但只限三文件，不触碰 memories、Portable、Current 或其他 Live 文件。

### 桶B：Live-only 新记忆 -> 审阅晋升候选

- 动作：逐条按 freshness/supersession 标准审阅 Live-only 文件，候选分类为建议晋升、建议仅保留 Live、需人工裁定。
- 方向：Live evidence -> Portable candidate，不直接写入。
- 所需授权：后续 A2 exact plan；本轮不执行。
- 风险：高；Live-only 包含近期运行产物，禁止用 Portable 覆盖。
- 候选：`extensions/ad_hoc/notes/20260730-021900-feishu-personal-kb-spaces.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-21T08-01-56-rVrv-token_rank_archive_sync_and_localhost_endpoint_recovery.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-28T01-00-45-zWNv-runtime_drift_memory_agents_current_rebuild_release.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-28T14-15-12-qu3x-freshness_supersession_standard_current_release.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-29T05-20-43-ZwXz-ecommerce_article_13_four_carrier_delivery_partial_qa.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-29T05-45-27-Rz1w-ecommerce_knowledge_base_audit_module_c_extension_vector_syn.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-29T07-45-04-27ZI-ai_second_brain_issue_1_html_delivery.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-29T15-01-37-8eEL-install_x_twitter_mcp_and_explain_api_costs.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-29T17-26-26-WrDD-feishu_cn_cli_knowledge_base_read_write_binding.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-30T01-01-38-RAtk-ecommerce_article_operations_archive_card_default.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-30T01-45-52-KO8Q-feishu_daily_group_summary_scheduled_task.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-30T02-39-07-5Myo-ai_video_prompt_pdf_export_and_knowledge_base_landing.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-30T04-33-55-1dfB-feishu_daily_summary_auth_thread_prompt_alignment.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-30T05-06-49-kmV2-agent_mail_cli_install_oauth_verification.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-30T10-48-30-neQl-chinese_wordplay_meaning_explanations.md` -> 需人工裁定
- 候选：`skills/feishu-daily-group-summary` -> 需人工裁定

### 桶C：Portable-only 残留 -> 镜像或 superseded 裁定

- 动作：逐条判断是否应镜像到 Live，或标记为已 superseded。
- 方向：Portable evidence -> Live mirror candidate，不直接写入。
- 所需授权：后续 A2 exact plan；本轮不执行。
- 风险：中；旧 rollout 可能已被新索引吸收。
- 候选：`rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-06T03-35-43-J9u1-ip_agent_web_prototype_plus_frontend_interaction_debug.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-21T08-01-56-rVrv-token_rank_archive_sync_overwrite_fix.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-21T08-01-56-rVrv-znt_token_rank_install_and_sync.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-22T05-03-02-vWtu-paishu_business_methodology_knowledge_base_and_skill_linkage.md` -> 需人工裁定
- 候选：`rollout_summaries/2026-07-23T01-01-33-5YYU-daily_ecommerce_article_9_html_docx_delivery.md` -> 需人工裁定

### 桶D：DIFFER 核心索引与同名文件 -> 合并策略

- 动作：逐文件做 diff 级合并，核心索引 `MEMORY.md`、`memory_summary.md`、`raw_memories.md` 需先生成候选 union，再验证引用与 supersession。
- 方向：不允许整体覆盖；只允许经审阅的 union candidate。
- 所需授权：后续 A2 exact plan；本轮不执行。
- 风险：高；错误合并会污染长期记忆 authority。
- 候选：`MEMORY.md` -> DIFFER-待裁定
- 候选：`memory_summary.md` -> DIFFER-待裁定
- 候选：`raw_memories.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-06T03-35-43-J9u1-ip_agent_web_prototype_content_standard_and_guanghe_source_l.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-12T13-43-38-HwaN-rag_knowledge_boundaries_ai_self_media_verification.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-22T08-43-55-nOth-paishu_three_year_plan_article_html_identity_correction.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-24T08-04-43-uX71-midea_business_model_diagnosis_pdf_report.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-24T08-26-31-Dz4t-taichuan_business_model_and_c_end_v2_report.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-24T14-11-03-MXuV-waic_2026_ai_knowledge_base_and_content_topic_library.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-24T16-44-41-4cEL-haier_business_model_diagnosis_pdf_report.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-24T18-46-04-DqoP-global_runtime_drift_audit_and_repair_20260725.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-24T19-08-11-XwLz-paishu_system_architecture_image_generation_and_content_file.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-25T11-39-09-IlEP-theme_adapter_structure_homogeneity_diagnosis.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-26T07-16-31-P4Am-a1_a2_terminology_cleanup.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-26T11-46-36-BXBP-paishu_content_design_agent_architecture_and_current_release.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-26T15-27-50-Y6jz-ecommerce_content_article_pdf_word_layout_standard.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-26T15-29-51-detE-repair_content_design_auto_routing.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-27T06-46-43-Bv7S-codex_desktop_proxy_env_7897.md` -> DIFFER-待裁定
- 候选：`rollout_summaries/2026-07-27T11-30-22-kRHI-ai_export_knowledge_intake_vector_sync_closure.md` -> DIFFER-待裁定
- 候选：`skills/knowledge-gated-ecommerce-article-delivery/SKILL.md` -> DIFFER-待裁定

## 桶 A 执行记录

- 执行时间：2026-07-31 03:11:25 +0800
- 授权边界：仅 `agently-mail` Agent Skill 三文件 Portable -> Live；不触碰 memories、Portable、Current、cleanup 或其他 Live 文件。
- Preflight：
  - Portable `SKILL.md` sha256=`c0b84b53a64c6432101618c56efc1dfea7c2aaa12995157bb10094788e38ab19`
  - Portable `agents/openai.yaml` sha256=`8ff7c6c439f542bd5a6d29bd7db1aa604c07f4ea440bff0147a9a6d9d70bfc6a`
  - Portable `references/setup-and-auth.md` sha256=`1dc6279b1080296b2906ab0f0bd2850af68a2a32661e6d53d945caf174d6b200`
  - Live baseline `SKILL.md` sha256=`aa0a96ac4a903edfb50a0d6bced1ace03494a8bad52c784f2e20124e1a4c6aa5`; `agents/` 与 `references/` 不存在。
- Postcheck：
  - Live `SKILL.md` sha256=`c0b84b53a64c6432101618c56efc1dfea7c2aaa12995157bb10094788e38ab19`
  - Live `agents/openai.yaml` sha256=`8ff7c6c439f542bd5a6d29bd7db1aa604c07f4ea440bff0147a9a6d9d70bfc6a`
  - Live `references/setup-and-auth.md` sha256=`1dc6279b1080296b2906ab0f0bd2850af68a2a32661e6d53d945caf174d6b200`
- 后验审计：`tmp/global-audit-20260731-after-bucket-a.json` 显示 `diffs.agent_skills=[]`；整体 `ok=false` 仍由 `diffs.codex_memories=50` 导致。

## 收口验证

- Runtime health：`tmp/runtime-health-20260731-after-bucket-a.json`，overall=`REVIEW`；Codex skills/custom agents/agent skills 通过，Codex memories 失败。
- Runtime version contract：`tmp/audit-runtime-version-contract-20260731.json`，`ok=true`，runtime_version=`6.0`。
- Current freshness：`tmp/current-package-freshness-20260731-after-bucket-a.json`，Portable->package=`current`，source->package=`stale`，source missing=183、extra=15、changed=42，checksum=`ok`。
- Release 状态：未达 release green；需要先处理桶 B-D memory 裁定，再按单独授权决定是否重建 Current。
