# 25 个 confidential ID 的本地时效与使用风险复核

- 日期：2026-09-26（Asia/Shanghai）；模式：`REVIEW`；`mutation_authority=false`。
- 冻结依据：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 的实算 SHA-256 为 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。筛选谓词是 `status=review && access_tier=confidential`，得到 25 个互异当前 ID；25 个的 `disposition` 均为 `review_other`。
- 检查方式：在本机只读 25 份当前正式 Markdown；本报告仅保留 ID、字节指纹、抽象风险码和 PAISHU 私下核对事项。不转录正文、私密个人信息、客户资料、价格、原始引用内容或知识文件路径。没有联网或把这 25 份内容送到外部服务。
- 与既有格式 QA 的关系：这次补做 confidential 正文的本地风险分类；外层格式结论不等于内容复核结论。所有条目维持 `review/confidential/local-only`。

## 完整性与来源关系

| 项目 | 实算结果 | 证据界限 |
| --- | ---: | --- |
| 当前正式 MD 对 r08 字节指纹 | 25/25 相符 | 只锁定本轮读到的字节。 |
| 外层 `source_date` / `last_verified_at` | 25/25 均为 `null` | 不从 ID、标题或生成日期推断来源日期，也不把历史复审日当当前核验。 |
| `review_due_at` | 25/25 为 `2026-09-17`，截至本轮均已过期 | 只能说明待复核，不能自动判失效。 |
| 主 `source_ref` | 25/25 指向已登记 `source-reference.md` | 它是来源指针，不是原始内容或权利证明。 |
| 关联 SOURCE | 39/39 次 ID—来源关系存在，按资产和 source ID 对上本地及全局 SOURCE_INDEX；实算文件 SHA、登记 SHA、访问级别相符。去重后 31 个来源对象。 | 除 25 次主指针外，另有 14 次已登记提取包引用；两种引用均不能代替未检查的上游原始内容。 |

风险码只表示私下核查的方向，不是事实错误、违规、失效或发布许可判定：`T` 复审到期且没有当前验证；`C` 案例、效果或公开叙事需证据；`P` 人员、学员或项目资料的使用边界；`V` 平台、模型、工具能力或版本时效；`R` 第三方作品、引用、授权或归因；`O` 流程、系统或运行时依赖。每行的 `SR` 表示主来源指针；`SR+ER` 表示另有关联的提取包引用。它们都是**证据界限**，不是原件确认。

## 逐 ID 私下核查表

| 当前 `knowledge_id` | 正式 MD SHA-256 | 风险码 | 来源界限 | PAISHU 下一项私下核对 |
| --- | --- | --- | --- | --- |
| `KB-11-PERSONAL-IP-AND-KNOWLEDGE-AGENT-NARRATIVE-REVIEW-PERSONAL-IP-KNOWLEDGE-AGENT-NARRATIVE-D0746D736FBB` | `d21fc0a499b2ed09098b1697af762ef027c0149b56ada9fc271fe5e3e1442803` | T,C,P | SR | 核对个人叙事中可公开的事实、表述授权及当前适用范围。 |
| `KB-21-AIGC-TRAINING-PROMOTION-WRITING-CASE-RAG-CARDS-2BEB59DDFB8E` | `ec186000a1554b7fcd137d6051d1b816b1c43830cfefd84f1f9402e4934d8cfc` | T,C,P,R | SR+ER | 核案例材料、成效口径及相关人员同意范围，再决定能否复用。 |
| `KB-51-AI-PROJECT-REVIEW-CARDS` | `8c41ea7368728e889b61f2ba8bd3f262a90d953cd1b677e9867feceb55170c10` | T,C,P | SR+ER | 核复盘中的项目事实、结果归因和共享权限。 |
| `KB-52-AIGC-COURSE-AND-CULTURAL-VIDEO-LESSON-DESIGN-SOP-AIGC-COURSE-AND-CULTURAL-VIDEO-LESSON-DESIGN-4C7C8CF4551A` | `92fc0d55f6fc2a81d4d8bac45565cb95bb67b3059be33ed1e5151d395266471f` | T,V,R | SR | 核教学素材的引用与改编许可，并按现用工具复测步骤。 |
| `KB-52-AIGC-TRAINING-COURSE-TEMPLATE-GENERALIZATION-SOP-AIGC-TRAINING-TEMPLATE-GENERALIZATION-6EF3461F4F19` | `06a3b14b52ab6d2671a68a29d2ecf58f205954b3db55ef847d4feb6e0d4fe59a` | T,C,R | SR | 核模板适用人群、可迁移依据和被借用素材的使用范围。 |
| `KB-53-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-RAG-CARDS-F4A638A98915` | `98da40c29319c0fa2b25772bb4b374a6802bbb71238d26fdd4feb15f41d82bb6` | T,P,O | SR+ER | 核当前招生流程、资料收集同意与保留边界。 |
| `KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-LONG-IMAGE-PROMPT-SOP-3528B130F545` | `824478f4439c51e31fb7f14c843370fdb3eae881caba95eb94c6a7b7ac0dc5d4` | T,V,R | SR+ER | 核当前生成能力及输入图文的授权范围。 |
| `KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-RAG-CARDS-07F8071C2FD7` | `8bf9d25ed7e2df307e072fbae05f11924b2134b5eea1d8962e2a225fc3960beb` | T,V,R | SR+ER | 将卡片逐项对回所依据流程，再核能力和素材使用权。 |
| `KB-61-VIDEO-GENERATION-PROMPT-DIRECTOR-FRAMEWORK-VIDEO-GENERATION-PROMPT-SOP-E0940199E79F` | `cbc4c927d3a8602215d72d930d2dcf466c51957014077304168b5b98646e5cde` | T,V,R | SR+ER | 核当下模型输入限制、输出边界及参考媒体授权。 |
| `KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-RAG-CARDS-275A0C12CEAC` | `be1d28d3280c95fb46b9f79c162b15785b01912f7e5ece583d2c57dd36bc460c` | T,V,R | SR+ER | 核分镜卡与现行工具能力、角色素材权利及母流程一致性。 |
| `KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-STORYBOARD-PROMPT-SOP-8ED5E0EF8C87` | `ad672c87327a51bf51f7cf1b4d8c9b94903ba62991ab7880a5fabd926b82451e` | T,V,R | SR+ER | 核现行制作步骤、角色/场景来源及可使用范围。 |
| `KB-72-AI-COGNITION-AND-PUBLIC-NARRATIVE-REVIEW-AI-COGNITION-PUBLIC-NARRATIVE-C05E27C1B38F` | `4c44bb381a5ed784253350748ee2604428fb36ea17fdb005f7bc75c596140d3f` | T,C,R | SR | 核公开叙事的事实出处、归因强度及引用许可。 |
| `KB-72-AI-VISUAL-STORYBOARDING-KNOWLEDGE-SYSTEM-VISUAL-STORYBOARDING-KNOWLEDGE-SYSTEM-9D8770BC34C9` | `ad7ebb328e10ebf6b983da701556cbebfa02d9ee3998390b08a328402209db21` | T,V,O | SR | 核方法适用的工具版本与流程前提。 |
| `KB-72-WRITING-METHODOLOGY-PUBLIC-DOMAIN-REVIEW-WRITING-METHODOLOGY-PUBLIC-DOMAIN-767329905BCB` | `80231a621c3d500041bbe14f2ab2d4e2bb16f5e0cc660c6e6f2bc98352594878` | T,R | SR | 核所依文本的版本、著作权状态与必要署名。 |
| `KB-74-AI-AGENT-SECURITY-PUBLIC-ARTICLE-REVIEW-AI-AGENT-SECURITY-PUBLIC-ARTICLE-REVIEW-74FBEA16E161` | `44bf3a6f8bd884d34d6a6a629ab57c453f304177aa0716b18c2b177700867052` | T,O,R | SR | 核安全建议所对应的当前实现、威胁边界和外部引用。 |
| `KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-RAG-CARDS-21CDBE9F59DF` | `1c4703e08674955530d19513cf360c73f429c9f1d11c95aeaa36ef4df6ef6f37` | T,V,O | SR+ER | 核卡片与现行角色路由、工具能力和权限边界一致。 |
| `KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-ROLE-ORCHESTRATION-RESEARCH-A3BDF1EA6628` | `3e43fe72badd80ffe6945b3a689b34945e42ec8e25164962d7baa3b488532a59` | T,V,O | SR+ER | 核研究所描述的版本、可复现行为与运行环境。 |
| `KB-93-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-REVIEW-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-B48124AE166F` | `8048f1189ed731dbe795e472358e7e4d405bc2c66c2f8a6c473dfce7f78eb05f` | T,V,O,R | SR+ER | 核当前 Skill/媒体调用链、商用范围和素材许可。 |
| `KB-93-COMMERCIAL-MULTIMEDIA-SKILL-SYSTEM-REVIEW-RAG-CARDS-EC158418F0B1` | `01b98906f55ca0e6978270ba369d7755348becc227d612725726e3e38dd4de6c` | T,V,O | SR+ER | 核卡片与现行系统定义及可用能力一致。 |
| `KB-93-SKILL-ARCHITECTURE-PATTERNS-REVIEW-RAG-CARDS-95E4CEB16F9A` | `3832474988e9c3ff51fc25a4cb695e6afa58276ace171e85b8a1722c08e5bb8d` | T,O | SR+ER | 核架构规则是否仍符合当前单路由和 Owner 契约。 |
| `KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-RAG-CARDS-3455E7AD40E3` | `f8538d3d48b602c045e45c394b8793750b6557c2fad22cf0ad08d02ede79d61c` | T,O | SR+ER | 核生命周期、审核与晋升条件是否仍与当前治理一致。 |
| `KB-93-VIDEO-GENERATION-PROMPT-PLATFORM-REVIEW-VIDEO-GENERATION-PROMPT-PLATFORM-REVIEW-0A548BAFBD9E` | `4a6c6322e262bb2777d9433887336217028043ed410e0dc2d80846be7e634a07` | T,V,R | SR | 核平台能力、模型版本及参考素材权利。 |
| `KB-93-VISUAL-GENERATION-PROMPT-FRAMEWORKS-REVIEW-VISUAL-GENERATION-PROMPT-FRAMEWORKS-REVIEW-9A39D6700092` | `da943af7569081b8201d22238544070dff3263d22c22e7968dab6f9f28b4760a` | T,V,R | SR | 核视觉生成链当前边界与输入素材权利。 |
| `KB-94-AI-SERVICE-STATUS-CHECK-SOP-AI-SERVICE-STATUS-CHECK-FAB466C435D3` | `4ba82f7bfabb735b4e1691f9013c1d378cc6c57ad900cf134f04fe7f8aa24611` | T,O | SR | 核现行服务名、健康检查方式和访问权限。 |
| `KB-94-LOCAL-AI-CLI-INSTALL-TROUBLESHOOTING-SOP-LOCAL-AI-CLI-INSTALL-TROUBLESHOOTING-0D361D407B76` | `94ebc02290755cd08017d35f94a48cc9165d7abb17d09c600416d53b41511920` | T,V,O | SR | 核支持系统与 CLI 版本、安装来源完整性及执行权限。 |

## 解释与下一步

本表按当前 ID 组织待核事项；风险码来自本地正文主题和有限机器线索，不能当作逐主张事实鉴定。关键词可能出现在限制条款、否定句或旧元数据中。`source-reference.md` 和提取包引用的字节完整性已核，但未对上游原件、作者、许可、个人同意或现时平台能力作证明。尤其 `source_date=null` 应保持未知；补齐日期需直接检查原始载体或可信来源说明，不能从名称推断。

PAISHU 可按表中事项在本地逐项确认：原始内容与提取的对应关系、适用时点、具体使用范围、授权和敏感资料处置。确认结果仍需按准确 ID 和当时 SHA 形成独立审查记录；此报告不更改 `review/confidential/local-only`，也不触及 SOURCE、正式 MD、四索引、根标记、数据库、向量或 Provider。

<!-- PAISHU_META created_at=2026-09-26T02:57:38+08:00 updated_at=2026-09-26T02:57:38+08:00 last_verified_at=2026-09-26T02:57:38+08:00 authority_scope=project-governance-report source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
