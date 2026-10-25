# 财务与数据 Manual12 来源权利核查

状态：partial；本批核查完成，权利闭环未完成。

当前 SourceReview SHA 保持 `64f6b9abda5a33394331e977291a27a8cebc55de4e972a8ae3dcc0f27041b352`。12/12 目标仍为 manual-review-required；候选 0，具体缺口 12，安全排除 0。

发现新证据：历史 PAI-zong-NB 摄取 ledger 的全部 12 条记录均有当前 SKILL.md 与历史原始 SHA 完全一致的路径链。历史 source_bytes_copied=true、inventory_origin=global-codex-sync，但仅有用户声明的本地运行授权；root_license_present=false，adjacent_license_files=[]。这不构成公共再分发许可。

历史原始目录 `/Users/hinchamtsang/Desktop/PAI-zong-NB` 当前不存在。注册 SOURCE_INDEX 只链接内部 README，没有原始 ZIP、上游公共 URL、固定版本、copyright、完整 LICENSE/NOTICE 或改编链。原始 ZIP 的位置仍未知，不能据此声称整个机器上不存在。

全部 12 个目标各有 SKILL.md 与 agents/openai.yaml，未见本地许可证或 NOTICE。24/24 文件前后 SHA 保持一致。没有建立公共项目/URL，因此未发起基于名称猜测的公共查询，也没有发送本地正文。

| Skill | 分类 | 当前 Skill 与历史 SHA |
| --- | --- | --- |
| 3-statement-model | concrete-rights-evidence-gap | matches |
| accounting-bookkeeping | concrete-rights-evidence-gap | matches |
| budget-forecasting | concrete-rights-evidence-gap | matches |
| cashflow-reporting | concrete-rights-evidence-gap | matches |
| comps-analysis | concrete-rights-evidence-gap | matches |
| data-cleaning-table | concrete-rights-evidence-gap | matches |
| dcf-model | concrete-rights-evidence-gap | matches |
| financial-statement-analysis | concrete-rights-evidence-gap | matches |
| invoice-reconciliation | concrete-rights-evidence-gap | matches |
| lbo-model | concrete-rights-evidence-gap | matches |
| merger-model | concrete-rights-evidence-gap | matches |
| statistics-analysis | concrete-rights-evidence-gap | matches |

下一批可发现的不同目标（仍待 Primary 去重冻结）：ai-personalization-brief, ai-video-generation, amazon-aplus-content, email-sms-lifecycle, excel-author, excel-pivot-table, information-research, pdp-cro-audit, product-data-feed-optimization, product-review-mining, shopify-pdp-build-spec。它们有 ledger 中逐条的原始路径及 source_skill_md_sha256/source_tree_sha256，可追溯原始 global-codex-sync 安装回执；此列表不授予分发权，也不启动新批。

仅本授权目录写入审查证据；未调用 professional Skill、未写 Source/Live/Current/Queue/Memory、未进行新 source test/current build。闭环流程与全局验收由 Primary/Root 保持。
