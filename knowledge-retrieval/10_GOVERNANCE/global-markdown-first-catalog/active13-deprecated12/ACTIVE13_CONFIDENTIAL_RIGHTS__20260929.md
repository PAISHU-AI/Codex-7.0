# 13 份现行 confidential 知识：本机来源与权利边界证据

- 核验时间：2026-09-29T15:53:42+08:00；负责人：PAISHU；执行 Owner：CCO；模式：`REVIEW`；`mutation_authority=false`。
- 精确范围：r22 `disposition=active_confidential_local` 的 **13 个完整 ID**。r22 真实 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；正式 80 份 internal 向量 manifest 真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。13-ID 升序逐行 LF、含末尾 LF 的集合 SHA-256 为 `39040e1a437c06383187e136ef520514d4295efa563505f7ee5a0e57b6deb3f9`。
- 为保护机密，本报告只列必需的完整 ID、哈希及资产内局部索引行位；**不抄录 confidential 正文、消息、附件、私有来源路径或内容摘要**。精确物理位置由 r22 同 ID 的 `current_document_path` 及相应资产的局部 `SOURCE_INDEX.md` 在本机解析，不在此报告外送。未联网检索、未调用 Provider，也未打开导出包的消息正文或附件。

## 已核事实与不成立的推断

13/13 份现行正式 MD 实算 SHA 与 r22 一致，前言均为 `active/confidential`、`owner=PAISHU`；13/13 不在正式 80 份 internal 发布清单。它们共同引用同一份本机历史导出包，但资产内的 **18** 个登记 SOURCE 只是引用页或提取包引用页，均非该包的直接登记原件。18/18 实物 SHA 与局部、全局 SOURCE_INDEX 的登记路径/指纹/密级逐项一致，均为 `confidential`。11 项日期审计已覆盖其中 11 项，本批把相同来源/权利边界核到余下 2 项；不重复审读旧消息。

原始导出包仅核文件存在、字节数与 ZIP 中央目录元数据：9,463,170 bytes、3 个成员；不读取成员正文。实算整包 SHA-256 为 `d4934e221d26659b82dbfb7bec52f75b1a3533a4cab30f10504531eba29401d7`，与 13 项中各自引用页所记包指纹一致。包位于这 13 个资产的已登记 SOURCE 层**之外**；引用关系与整包哈希不能证明任何单条消息、附件、第三方表达或改写版本的同一性、作者、许可或隐私放行。`owner=PAISHU` 是知识治理责任字段，不是导出包内所有作品的独立作者证明。

下表 `S1/S2` 是**该 ID 所属资产内**的 `SRC-20260917-001-01/-02`，不能跨资产合并；括号内是本机局部 SOURCE_INDEX 的行号。每项 `R` 均指该完整 ID 对应的原始记录/附件（如有）的权利人及提交权限、PAISHU 编撰贡献与逐段映射、内部检索/Provider 处理/改编/对外再用的明示范围和隐私最小化审查。此为**最小待补证对象**，不是要求把机密原件放入本报告。`unknown` 指本轮登记引用层没有足够的逐件权利证据，不等于违规。

| 完整 knowledge_id | 现行 MD 真 SHA-256 | 登记 SOURCE 真 SHA-256／局部索引行位 | 权利与隐私结论／下一证据 |
| --- | --- | --- | --- |
| `KB-21-AIGC-TRAINING-PROMOTION-WRITING-CASE-AIGC-TRAINING-PROMOTION-CASE-33F5D85D6ED7` | `fb52e4d52281a147b413d9e16a0a05c6c6ac2986f69b48a5c48e48188d7db95d` | S1(5) `76055172b4636d046196817eb72bb1b98d5cc5208fe09a3bb164e4341b58bbd0`; S2(6) `1b0864fb51c6e1814b3317ce59f34325f33f2f60c2091e16d8f25ca48e334622` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP` | `6b031ac40d015f3665459ba67403a6fe93a0fde842744a4f4dd7c25fd55d65df` | S1(5) `c244f80bc4ca69b9e1242681ae105ca21124a553e7264a16ebd511b155c46f87`; S2(6) `31ffae87c3778f20540a9a75a3a4a339169f2b9e3d9a8c6b973e7df9a17d3c22` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-53-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-9A3CFBC8D1FA` | `227853b617e87fe177342b0c0c177be8dcf816a0b37e87206824ad44162a96d3` | S1(5) `664a39b42fcc38637f46d9eab12043d0d732ddbba832f03d8ce57cd46b530057`; S2(6) `c6dec98099a78b0f62a335a630765a68877cdfeee04c3b6dd77b94631945cd5c` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-61-VIDEO-GENERATION-PROMPT-DIRECTOR-FRAMEWORK-RAG-CARDS-DF1013F5232F` | `0bda198733b66fe3498a6173dec6e0b57f7c769e2c820d38ff51c60982b1ab00` | S1(5) `9c035980d2c25b215fb6e1867c18b4c0eb01bea1fc43e73ea35958201a8b5d1d`; S2(6) `9f3155737ead0945c394834602fe9a10634254339ca3a5761d4349ebce39e78a` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-65-AGENT-PROMPT-INTAKE-SOP` | `1075c7db87177281314607c783896f0072f9c0ec64baf8034fe34a81483eca8e` | S1(5) `1ecc1ae6534681fb3f54c373108b641fa0659b313cb10cc930fb9b35ea965482` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-65-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-SOP-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-E2C9C037F948` | `7e10d5703f4a031a1755599620d61d69489ca75efd8cb52771403fbbded9cbdf` | S1(5) `e1274749184ae0ef1557c602857b95dd3efe93ccea3e2797a2a995a7cf1f0f62` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-82-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-REVIEW-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-7707DD890117` | `1249b2d52d515deca8bed432a0379621c51db2e1d85d935067bfccd360cb5768` | S1(5) `9bf78982ea60148d519d5ab26b0a02c5390988ef8972f1b508547d3b0b6ba409` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-82-LEGAL-TENDER-AND-CONTRACT-PROMPT-BOUNDARY-REVIEW-LEGAL-TENDER-CONTRACT-PROMPT-BOUNDARY-B4A8B87DD563` | `380212666cb0ba344107835bde3daa0a5680c4f445f064a83216ae888ca8d2fc` | S1(5) `ed17b21005fa61ef66a0402626259d49898c864ff94af2b37e8331a14fbd9467` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-84-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-76E945017705` | `89c4a9dde62d8e505bfd0ff3347479ef9a7eb8a7a279ad7b20ec7fbaca935a32` | S1(5) `3d6f3e18b5682771e4bf9168c68166937542a35b1061db9e62c022377f873e2e` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-93-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-E4CBE12313D1` | `06d8f8f558a5e4106a784bd052ea3bf329cde8d40b71f45d9ef665fc99ae98e7` | S1(5) `a02ff75c1383ac583cf05c4495f05bae296326da716c5b5273b21ec4990b1376` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-93-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-3CD5E8B2884F` | `39c57c5a5a596a91426e5a22a3a0d716cbcfd2bf213dcdea6908a735dd5d8d60` | S1(5) `889b1b058e73a3746ce9d640427a9cea8577c7cc96ab6faf2a4f3365a266a7e5` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-93-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-895DAB1E14BC` | `62646f5607a140b91499cbe2d3bbd69267a5cf28a3fa0bf647995aa5ea9d067b` | S1(5) `8fe2621873ec0eb8afff267f54b9fba38c4d85ea10c078e61efddace28ba94b4` | `unknown`；本 ID 的 R，保持 local-only。 |
| `KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-SKILL-FACTORY-LIFECYCLE-F66A73208A3D` | `789adde7138d815b10795afa3b474d9f3e35c51cae7cf78ff461f941a94beb53` | S1(5) `719433be4306ddd41a4175d96a0f29d1d8d920d0e3acf828837d950b51b34e3b`; S2(6) `18af6578b15203ae751e368e9f7c95b933704d8d4f451df87c28dd7710c489e3` | `unknown`；本 ID 的 R，保持 local-only。 |

## 四个使用决策

| 用途 | 本轮可证／不可证 |
| --- | --- |
| 本机内部检索 | 13 项现行 `active/confidential` 是正式治理状态；任何检索仍须服从既有本机访问控制。本报告不授予新访问，也不证明每条原消息、附件或第三方素材权属。 |
| 向 SiliconFlow 或其他 Provider 处理 | 正式 80 项 internal 发布清单对这 13 项为 **13/13 排除**。本报告没有外送、没有 Provider 许可链，也不授权将其加入任何 internal 向量集合。 |
| 改编 | 从引用页及包哈希无法判别原始贡献与改写的权利边界；逐件权利与隐私映射 `unknown`，不批准新的对外改编用途。 |
| 对外分发 | 13/13 `hold`；需要原始贡献者、所含附件/第三方材料、相关个人信息与实际分发载体的逐件证据和明示授权。未知不等于侵权或现有本机知识必须删除。 |

本批没有改正式 KB、登记 SOURCE、四索引、status/access tier、`last_verified_at`、数据库、向量、集合、Provider、Portable、Live、Current，也没有删除或复制原包。下一步只是在负责人许可的本机隔离环境内按 **13 个完整 ID 与相应 source_id** 建立原始记录/附件权利和隐私证据；在此之前不得以本报告将 13 项升为 internal/公开或发送给 Provider。

<!-- PAISHU_META created_at=2026-09-29T15:53:42+08:00 updated_at=2026-09-29T15:57:54+08:00 last_verified_at=2026-09-29T15:57:54+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
