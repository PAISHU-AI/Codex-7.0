# `review_other` 99：全量字节与三个互斥谱系定点审计集成验收

- 业务日 2026-09-27（Asia/Shanghai）；知识库唯一负责人 PAISHU；CIO Primary；`mutation_authority=false`。[r08 全库前态](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json)真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；[唯一冻结选择](OTHER99_R08_THREE_LINEAGE_SELECTION__20260927.md)真 SHA-256 `00dfd3103248f1ab3500a40402368d2b3d3b0adaae7230bd3d44de946d59304e`。Root 独占 27 日全库总控，本件不回写 r08、总控或健康 r21。
- A/B/C 只写各自一个新报告。Primary 实算三份报告真 SHA、逐 ID 核机器行及证据段落，并以项目原件/索引定点复核关键前态；子 Agent 完成不等于直接接受。[A 商学总图](OTHER99_R08_A_BUSINESS_METHOD_SOURCE_CLAIM_AUDIT__20260927.md) SHA `f5dbcaf4b4bad14caacb0413447de0d2d88e33603dcecef5cfaad9be67245795`；[B 课程平台](OTHER99_R08_B_COURSE_TOOL_SOURCE_CLAIM_AUDIT__20260927.md) SHA `6c63af3573a802b4cea8970558119be4015969b297c5bbfd0dc1952e0b87fddd`；[C 李继刚整理稿](OTHER99_R08_C_LIJIGANG_SOURCE_RIGHTS_AUDIT__20260927.md) SHA `7890e2c395f5c9ca8cb1b2a717c92849b8b0a7617fc6eda9a28b6bb85e0296b3`。三份完整 ID/三资产互斥，均 `review/internal`，没有正式卡版本或索引写入。

## 99 项互斥覆盖与真实字节

r08 的谓词 `status=review && disposition=review_other` 恰 **99 个互异完整 ID**。本阶段逐项按 r08 当前路径实算 **99/99 正式 MD SHA**；对其 `source_ids` 联查资产本地与全局 `SOURCE_INDEX` 的复合来源身份、相对路径、access tier 和 SHA，并实算**469/469 来源关联**、**232/232 去重 SOURCE 文件**；跨 **51 个资产**的本地四索引及全局四索引共 **208 个索引文件**实算 SHA，并对每 ID 的 KNOWLEDGE/VERSION/TAG/SOURCE 当前行、正式 MD 路径和访问层对账。Batch17 于 25 日的 **460 关联/223 对象**属于其旧快照；r08 当前记录比其各多 9，不能把旧数写作现时分母，也不能以新数倒改旧 Batch17。结构/指纹通过不证明主张、有效期、权利或可发布。

| 互斥层 | 完整 ID 数 | 本件可主张到哪一层 | 保留的阻碍 |
| --- | ---: | --- | --- |
| 既有有界专项 | 43 internal | 每 ID 仅绑定当前 14 份不同既有专项中实际命中它的报告和范围；不重审 Batch18/20/23/26/29/32/35/38/39/40、OTHER_REVIEW_WAVE18/36 等。 | 既有来源/主张结论不是整文适用、权利或正式激活；须逐报告读限定。 |
| 本轮新审 | 3 internal | A/B/C 逐一卡实读本地 SOURCE/正式卡，并有条件实读一方外部窄资料；报告真 SHA 如上。 | 三卡均 `review/hold`，没有 PAISHU 正式适用验收或对外许可。 |
| 尚未逐项实质审 | 27 internal | 只核当前 MD/SOURCE/四索引字节与身份，不继承同底层代表卡结论。 | 四张选题同已审 WAIC 汇编；商学另七张、课程另五张共享底层；李继刚另四张已有旧主引用纠错计划；ZK 七张本地为清单/映射而非上游 88 ZIP。分别需独立主张/权利/版本核证。 |
| confidential | 25 | 仅本机外层元数据、路径、字节和索引对账；未读正文语义，未交子 Agent/网页/Provider。 | 保持 local-only、权限不降；实质与权利需本机负责人另案复核。 |
| public | 1 | 现有访问标记和字节/索引核对。 | `public` 不等于隐私、著作权或正式公开发布许可，继续 hold。 |

**43+3+27+25+1=99**，各层按完整 ID 互斥。三张代表卡与同资产其他 27 卡没有自动继承关系。99 项当前状态全部 `review`，复核约定日逾期只意味着待复核，不能自动废弃；本件不刷新正式 `last_verified_at`、不改变 source_date 或 access tier。上一阶段健康 559 项是另一互斥 review 层，不能加入此 99 分母。

## 最高风险与下一精确动作

1. A `KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941`：登记主 SOURCE 的真 SHA 与双索引一致，但它是 **19,370 字节单行 `source-manifest.yml`**，Primary 独立用 Ruby/Psych `YAML.load_file` 得 `Psych::SyntaxError`，即**字节匹配≠结构可解析**。历史 25 HTML+4 PDF 原始载体未留在 SOURCE，旧哈希不可实算；段落 manifest 可解析 29 来源/940 段，四 PDF 中三件为 0 段，与旧治理“三件 PDF 已抽取逐段证据”的笼统口径相冲。正式卡三层经营框架仅是内部待审判断，不能以局部派生段落或内嵌旧 `active` 字样授原件同版、现时适用、商用权利或自动激活。后续如需修结构，另以新来源编号/批次保存规范化 manifest 并绑定转换链，**不覆盖已登记 SOURCE**；逐句定位与隐私权利需另审。
2. B `KB-52-AI-CONTENT-ENGINEERING-COURSE-TOOL-PLATFORM-REGISTER-E2F788EAEFE0`：知识根已登记 SOURCE/结构化 JSON 真 SHA 仍匹配；但 manifest 指向的**桌面可编辑 PPTX** 当前字节 **177,743,259 / `785abff1…`**，不再是 7 月登记的 **177,743,321 / `a3003876…`**。Primary 与 Root 均独立实算此漂移；同路径 PDF 本轮 CIO 实算仍 **13,769,248 / `a906f6f2…`**，实际 227 页。PDF 未漂不证明今日 PPTX 逐页同版。课件中的 Seedance 2.0、可灵、HappyHorse 等只获得**官方存在/限定能力**的窄核；型号、账号权限、当前价格、效果排名、评论/截图/客户资料上传权和外发权利未通过。课件 7/29 权威顺序与今日漂移形成准确目标/前态门，需先重新比对内容和课件来源关系，再谈动态工具更新或正式修订。
3. C `KB-72-LIJIGANG-PROMPT-SYSTEM-DOC-E8A85A941F9D`：正式卡 Core knowledge 与登记的 PAISHU 同题整理 SOURCE 去末尾空白后逐字符一致，主 `source_ref` **正确**；另四张错指卡已有 26 日计划但前态/日期已过，本轮不执行或借用。作者公开 GitHub 仓库仅可窄核《汉语新解》《单词卡片》同名实例；两个仓库的 Apache-2.0 与 BSD-2 许可不能泛化为 PAISHU 整理稿、引语、七武器谱系及模型效果的一揽子再用授权。其 `source_date=null/last_verified_at=null` 继续保持；若后续修归属/标题/引用，应逐句分开 PAISHU 整理、一方作者作品和未核转述，并绑定当时新前态。

本阶段可形成上述三条**精确后续修订/补证候选**，却没有足够的现时适用、权利、敏感级别与目标版本条件来修改正式知识。无权利许可的文本、无原始数据的模型/经营效果、带隐私的课程材料继续 `hold`；不对外发布或送 internal 向量。集成后另由 JSON 对 99 完整 ID 给出逐项当前处置/阻碍与全部真 SHA，复跑 Markdown-first、知识 Skill、在线只读 G10；本页只接受实际通过的结果。正式 KB、SOURCE、四索引、status/access、数据库、向量、集合、Provider、Portable、Live、Current、删除、外发均禁写。

<!-- PAISHU_META created_at=2026-09-27T02:11:25+08:00 updated_at=2026-09-27T02:11:33+08:00 last_verified_at=2026-09-27T02:11:33+08:00 authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=blocked-review supersedes=none superseded_by=none -->
