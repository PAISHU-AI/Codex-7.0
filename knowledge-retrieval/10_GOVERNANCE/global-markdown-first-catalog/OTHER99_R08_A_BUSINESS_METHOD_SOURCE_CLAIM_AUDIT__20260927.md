# `review_other` OTHER99 A：商学方法论总图来源／主张定点核验

- 业务日及实查：2026-09-27（Asia/Shanghai）；知识库唯一负责人：PAISHU；执行：CIO A 组；`mutation_authority=false`。
- **唯一完整 ID**：`KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941`。本报告只审此卡，不将同资产另外七张待复核卡或两张已激活卡计为独立原件／独立核验。
- **冻结绑定**：`OTHER99_R08_THREE_LINEAGE_SELECTION__20260927.md` 实算 SHA-256 `00dfd3103248f1ab3500a40402368d2b3d3b0adaae7230bd3d44de946d59304e`；`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 实算 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。选中正式 MD 和主 SOURCE、本地／全局四索引在落盘前均与冻结选择相同，目标路径原为空。
- **边界**：内部课程／商业材料仅在本机读取；没有把正文送往网页、Provider 或外部检索。历史原始 HTML/PDF 不在本次登记 SOURCE 中，不为其报告本机实算哈希或 PDF 页数。

## 三层来源身份与字节对账

| 层 | 本次实际可读对象和定位 | 已验证的性质 | 不能据此推出 |
| --- | --- | --- | --- |
| 历史原始材料 | 旧来源清单声称 29 件（25 HTML、4 PDF），并给出各自历史 `source_sha256`；清单正文含 `raw_source_copied: false`。当前资产 `00_知识源文件_SOURCE/` 内没有 `.html`／`.pdf` 原件。 | 原件**缺失**，29 个历史指纹不能在本轮对原字节重算。旧 `06_RESEARCH/paishu-business-methodology/source/source-manifest.yml` 与登记副本 `cmp` 字节相同。 | 旧清单里的哈希、页数、发行者身份、课程权属和授权被本轮证明；历史文件缺失也不等于其主张为假。 |
| 已登记派生证据 | 资产根 `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology/00_知识源文件_SOURCE/SRC-20260917-001/` 下，主 `source-manifest.yml` 真 SHA-256 `70834aa62fb4144c377fed1de5da3452f47e38e41a96b2a20cca3ba1faaabb28`；`paragraph-evidence/paragraph-evidence-manifest.yml` 真 SHA-256 `f805375eb6c73033241a03364be19127c6f9ec72516673941e8fdc3ef4247f58`；`paragraph-evidence/paragraphs.jsonl` 真 SHA-256 `886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7`。 | 主 manifest 是**19,370 字节单行**，本机 Ruby/Psych `YAML.load_file` 报 `Psych::SyntaxError`（line 1 column 1），不能作为已解析的 29 条结构化来源记录。其文字标记和旧 `metadata.yml` 同述 `raw_source_copied: false`。下一层段落 manifest 可解析，列 29 个 source record、940 段，四 family 行数为 global 153／philosophy 301／strategy 183／supplement 303；940 行 JSONL 可逐行解析，`access_tier` 均为 internal。四件 PDF 记录中三件段落数为 0；旧 `governance.md` 第 36 行声称“三个 PDF 已抽取逐段证据”，与现存段落清单的数量／覆盖口径不一致，不能沿用为全 PDF 已核结论。 | 派生段落等于原始 HTML/PDF、29 件原件真实指纹已复算、脱敏标记等于全面隐私验收、940 条论断已获真实性核验。段落里的 `source_ref: source/source-manifest.yml#SRC-…` 仍指向旧布局清单；不是正式卡逐句映射到注册来源的完整链。 |
| 正式知识卡 | `10_知识文档_KB/00-methodology-map-fb6e8f948941__20260917.md` 真 SHA-256 `88e7f243953742670ff6db7c6f42c23b371459fb8cb81c9a3e264680025d7ea9`；frontmatter 1–26 行，核心 36–78 行，证据与边界 80–95 行。 | 身份 `knowledge_id` 稳定，`knowledge_types=[judgment]`，`owner=PAISHU`，`access_tier=internal`，当前 `status=review`、`freshness_status=pending_review`、`last_verified_at=null`、`source_date=null`。2026-09-17 约定复核日已过，仅意味着待复核。正文 38 行内嵌旧 `status: active` 是历史元数据文字，不能覆盖 frontmatter／两级索引。 | 该方法论已由 PAISHU 核来源及现时适用、具有商业对外再用权，或可以进入活动向量检索。 |

本地四索引真 SHA-256（KNOWLEDGE／SOURCE／VERSION／TAG）依次为 `129aa5e20e07e00d9d5488e0ee05feeeb3129a2952ba05bf2920a77ff3e30aac`／`cf54e54367df14287175de67ae5e29cf31ed1dbc6b298fbfb588acdeffc4469c`／`e58a4dc6f5b490f6764632f2cb32f4f39af9dfca67c03a3dd3cfab6085c29b9f`／`a1811d9319a75d24ff878e67eac01f8a5e2dab6e6da901f18bfd8826d48997b4`。全局同序为 `b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf`／`f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`／`acdfd9d6ef34e086a87445f956aff91433fb6af0301e47786205241cf4e53c53`／`11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`；均与选择页相同。资产 `SOURCE_INDEX.md` 5–13 行把九个登记编号 `SRC-20260917-001-01` 至 `-09` 逐一绑定**派生文件**真实哈希；其中 `-09` 正是上述主 manifest。全局 `SOURCE_INDEX.md` 第 83 行用资产路径作复合键登记同一 `-09`／同一哈希，避免与其他资产碰巧同号混淆。`KNOWLEDGE_INDEX.md` 本地第 5 行、全局第 70 行与 r08 的本 ID 记录均保留 `review/internal`；这是登记一致性，不是来源真实性或授权证明。

## 代表主张的拆分核验

| 主张及定位 | 可支持到哪一层 | verdict / confidence / use_policy |
| --- | --- | --- |
| C1：正式卡第 40–72 行把“起心动念 → 长期成长”组织成三层经营诊断框架。段落 JSONL `PBM-EVID-SRC-GLOB-01-0001`（第 182 行）涉及动机提问，`PBM-EVID-SRC-PHIL-01-0006`（第 340 行）给经营定义，`PBM-EVID-SRC-STRAT-01-0001`（第 696 行）给事业判断式；三段只是**局部清洗后片段**，卡片八环节与三层模型未见逐句／逐层原件定位。 | 可确认“本地派生材料中有相邻主题，且正式卡表达了 PAISHU 的框架性**判断**”；无法从缺失的原始课程／HTML/PDF 证明这就是原版结构、独创归属或经独立经营实验验证的因果规律。 | `insufficient` / `not_assessed` / `hold`（针对“原件支持且已验证的方法论”）；内部可作待审提纲，不作为确证事实。 |
| C2：第 76–78 行允许内部经营诊断、课程内容再创作、案例分析，同时提示外部案例另行核验。旧 `metadata.yml`／`governance.md` 写 `sanitized-active-internal`、旧 v2 投影 `active`；正式卡却为 `review/pending_review`，并在第 91 行明禁作为 current 或向 Provider／向量发布。 | 权威现时状态应以正式 frontmatter、四索引和 r08 为准；旧内部使用／投影记录只作历史，不是本卡的激活授权。“课程内容再创作”仍受来源权利、案例核验和当前 review 限制。 | `misleading` / `high` / `exclude`（若将旧 active／可再创作解释成当前正式有效或可对外发布）；保留其时点背景，不能删改历史。 |
| C3：来源权利、隐私与现时适用。旧清洗摘要声称移除原机构标签、内部人员与参与者内容；`rejected-spans-summary.yml` 记录 43 个 `sensitive_or_people` 拒收片段且不存原文。 | 这是处理记录而非逐段隐私／版权许可审计；原机构版权页被省略，未见原始载体与合法再用条款。派生段落含公开公司／人物案例和统计／因果叙述，其真实性与再传播权另核。正式 `last_verified_at=null`，无当前经营场景适用性复核。 | `insufficient` / `not_assessed` / `hold`；不得外送、商用重发、改 access、凭相似度激活。 |

## 有界后续修订条件（仅计划，未执行）

1. **先修证据链，不覆盖源**：以现有登记 manifest 与九个 SOURCE 文件哈希为精确前态，保留其原字节；若 PAISHU 确认原始 HTML/PDF 不再可得，应明确“原件未保留”，不能把旧 `source_sha256` 当现时实算。若需可机器解析的来源表，拟在**新来源批次／新来源编号**登记独立的规范化 manifest，记录对旧清单的转换关系、校验方式及不可恢复字段；不得改写 `SRC-20260917-001/source-manifest.yml`。
2. **再做主张级映射**：仅对本总图八环节、三层架构、六步诊断逐句给出 `chunk_id`／原始可得材料定位；归类 `judgment`、事实案例、预测及行动，抽离未经核验的公司数字与因果。其他同资产卡片共享底层，不复制成八次独立来源验收。
3. **权利／隐私／适用门**：PAISHU 核原课程及清洗派生物的持有与再创作权限，必要时取得许可，复查可识别案例与段落；说明内部参考与外部商业交付的不同使用边界，并以当前业务范围作负责人复核。若无原件或授权，继续 `review/internal/hold`；复核日超过不等于失效。
4. **正式变更另立精确计划**：若以上补证成立，再绑定新的 MD／SOURCE／四索引前态、候选版本和访问层，按 Markdown-first 验证后由授权流程决定状态；向量、数据库、Provider、Portable、Live、Current、外发不由本报告授权。

## 机器汇总

| knowledge_id | direct_external_subclaim | first_party_same_version | local_derivative_trace | rights_risk_reviewed | identity／claim／rights 定位 |
| --- | --- | --- | --- | --- | --- |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941` | `null` | `null` | `true`（仅三处段落主题可定位，不是原件／全文证明） | `true` | 正式 MD 1–26、36–95；主 manifest 第 1 行 YAML 解析失败；段落 manifest 1–27、source_records；`paragraphs.jsonl` 第 182／340／696 行；本地 SOURCE_INDEX 5–13、全局 SOURCE_INDEX 83；权利／隐私见旧 `governance.md` 18–39、`rejected-spans-summary.yml` 及本文 C3。 |

**结论**：选中卡的本地字节、九项登记派生 SOURCE 与两级索引可对账，但原始 HTML/PDF 缺失、主 manifest 结构不可解析、原件版次与权利未确认；代表框架只能作为 PAISHU 内部待审判断。维持 `review / pending_review / internal`，不授 `usable`，不修改正式知识或任何派生发布面。

<!-- PAISHU_META created_at=2026-09-27T02:04:03+08:00 updated_at=2026-09-27T02:04:03+08:00 last_verified_at=null authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=blocked-review supersedes=none superseded_by=none -->
