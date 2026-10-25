# HEALTH485：65 项本机安全停读清单

- 业务日：2026-09-29（Asia/Shanghai）；知识负责人：PAISHU；`mutation_authority=false`。本文件仅为元数据及现存字节指纹证据；65 项原正文、私有题名、联系人与第三方插页未读、未外搜。
- 冻结前态：r22 全库台账 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 队列 SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；写前现行控制页 SHA-256 `3f16cb311e3c34661b268acfac490908bab942b9f951772e835c083c84476578`（只读导航检查点，不是授权来源）。
- 集合：r22 的健康 PDF 缺失 533 项，排除已审 HEALTH48 精确 48 项后为 485；`prior_local_only_stop=true` 27 与 `current_third_party_insert_flagged=true` 40，交集 2，并集 **65**；余安全 420。两类标记是风险门而非已证明隐私泄露或版权侵权。65 项均维持 `review/hold`、`activation_ready=false`。
- 下表只显示真 SHA 的 12 位校对前缀；各 ID 的完整 64 位 SHA、SOURCE ID/路径可由 r07 同 ID 行复核。本轮对 65 份 MD 与 65 份登记 SOURCE 仅做字节哈希，不解码或读取内容；哈希不能替代隐私、权利、来源身份和现时适用性审查。

| 完整 knowledge_id | 风险门 | MD SHA 前缀 | 登记 SOURCE ID / SHA 前缀 | 处置 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-00D0D3324467` | `third_party` | `152e0b447400` | `SRC-20260917-001-0052` / `ec77aa5fd828` | `hold` |
| `KB-71-HEALTH-REPORT-0245ECC43677` | `local_only` | `6572bae5fc1d` | `SRC-20260917-001-0247` / `1cc0f480987d` | `hold` |
| `KB-71-HEALTH-REPORT-04E31FC3D018` | `third_party` | `bdcd1b583366` | `SRC-20260917-001-0139` / `0870416e5503` | `hold` |
| `KB-71-HEALTH-REPORT-08E6F14445FE` | `local_only` | `85aaac20b233` | `SRC-20260917-001-0285` / `0bca492b4036` | `hold` |
| `KB-71-HEALTH-REPORT-0AC5ECC9A054` | `local_only` | `dff078ef726f` | `SRC-20260917-001-0429` / `dd91960fb576` | `hold` |
| `KB-71-HEALTH-REPORT-0C4725DEA3F4` | `third_party` | `78fd47627384` | `SRC-20260917-001-0410` / `283ec509f776` | `hold` |
| `KB-71-HEALTH-REPORT-16CA714B14D2` | `local_only` | `7c33cda1f131` | `SRC-20260917-001-0333` / `2a4869d869f8` | `hold` |
| `KB-71-HEALTH-REPORT-1B2CDA94C4AA` | `local_only` | `362f2c605bdd` | `SRC-20260917-001-0276` / `c7e52ab46d46` | `hold` |
| `KB-71-HEALTH-REPORT-1E2CE583D6AC` | `third_party` | `d917c3535c1a` | `SRC-20260917-001-0039` / `69dc94adcf40` | `hold` |
| `KB-71-HEALTH-REPORT-202593FDB7B8` | `third_party` | `58a9ec63b89b` | `SRC-20260917-001-0104` / `653c669fdb35` | `hold` |
| `KB-71-HEALTH-REPORT-21898D5DAC8F` | `local_only` | `608c0c8d156f` | `SRC-20260917-001-0418` / `63fa73c3b065` | `hold` |
| `KB-71-HEALTH-REPORT-24E59CF38171` | `third_party` | `38548bcedbbf` | `SRC-20260917-001-0207` / `d14abd80388f` | `hold` |
| `KB-71-HEALTH-REPORT-2CE502F4D326` | `local_only` | `37da9539fa37` | `SRC-20260917-001-0208` / `5869c014a73e` | `hold` |
| `KB-71-HEALTH-REPORT-2E7E5093BCCA` | `local_only+third_party` | `e1053a668593` | `SRC-20260917-001-0209` / `fefe464fad5c` | `hold` |
| `KB-71-HEALTH-REPORT-30185F13A8C9` | `local_only` | `f32eb2f5827b` | `SRC-20260917-001-0008` / `904209b33177` | `hold` |
| `KB-71-HEALTH-REPORT-31D96E6583DC` | `third_party` | `851a270b5d4c` | `SRC-20260917-001-0046` / `cf74a831419b` | `hold` |
| `KB-71-HEALTH-REPORT-419B4E3B38BD` | `local_only` | `6ed70e7292f9` | `SRC-20260917-001-0345` / `601f89c80f8e` | `hold` |
| `KB-71-HEALTH-REPORT-507C57A57C8D` | `third_party` | `07a3ade563d7` | `SRC-20260917-001-0301` / `ccfaf0987736` | `hold` |
| `KB-71-HEALTH-REPORT-5433290925A7` | `local_only` | `a7dde693c065` | `SRC-20260917-001-0081` / `861b29350bad` | `hold` |
| `KB-71-HEALTH-REPORT-5BEC464980E2` | `third_party` | `a5c18363667a` | `SRC-20260917-001-0435` / `24aae2032c9d` | `hold` |
| `KB-71-HEALTH-REPORT-6111ACC30972` | `third_party` | `3127ce5c978d` | `SRC-20260917-001-0162` / `72b999105082` | `hold` |
| `KB-71-HEALTH-REPORT-66ECDED413C7` | `local_only+third_party` | `c7e3c792f365` | `SRC-20260917-001-0164` / `e61405556c44` | `hold` |
| `KB-71-HEALTH-REPORT-687EB7A22CAA` | `local_only` | `d3b5ed46482d` | `SRC-20260917-001-0082` / `c93b9e0d68e6` | `hold` |
| `KB-71-HEALTH-REPORT-70EA714B9AA2` | `third_party` | `ec690f7ce1ba` | `SRC-20260917-001-0063` / `bd0e6e235377` | `hold` |
| `KB-71-HEALTH-REPORT-710BFAFB3D1B` | `third_party` | `fc0f6042e2ec` | `SRC-20260917-001-0147` / `b4af7550225f` | `hold` |
| `KB-71-HEALTH-REPORT-74B77D7B546B` | `third_party` | `136883cd2ac7` | `SRC-20260917-001-0478` / `d03a3ea61b21` | `hold` |
| `KB-71-HEALTH-REPORT-750383BC195C` | `third_party` | `4c662e1df544` | `SRC-20260917-001-0283` / `f48373cd707b` | `hold` |
| `KB-71-HEALTH-REPORT-769544E7ABC9` | `local_only` | `95c59881810b` | `SRC-20260917-001-0251` / `dad5bc3ed771` | `hold` |
| `KB-71-HEALTH-REPORT-785E2BC61F42` | `third_party` | `5f4cf31d8cee` | `SRC-20260917-001-0437` / `5e0051184f63` | `hold` |
| `KB-71-HEALTH-REPORT-83D024A7FA19` | `third_party` | `1d0291cb0453` | `SRC-20260917-001-0157` / `28b9f481e8d7` | `hold` |
| `KB-71-HEALTH-REPORT-85B2ECAF9975` | `third_party` | `cbe8d8e5383b` | `SRC-20260917-001-0275` / `249e13a94e3d` | `hold` |
| `KB-71-HEALTH-REPORT-8D2015D613DB` | `local_only` | `dbd718cac86e` | `SRC-20260917-001-0464` / `6c69ed7150ec` | `hold` |
| `KB-71-HEALTH-REPORT-9615906D404C` | `third_party` | `316c75a7672b` | `SRC-20260917-001-0083` / `e1c855bd7b4d` | `hold` |
| `KB-71-HEALTH-REPORT-9E98947FE6BF` | `local_only` | `9f937ed7eac1` | `SRC-20260917-001-0143` / `b67349d909ef` | `hold` |
| `KB-71-HEALTH-REPORT-A1EF7CAECE7A` | `third_party` | `af85a50e8891` | `SRC-20260917-001-0034` / `b9a4b3325419` | `hold` |
| `KB-71-HEALTH-REPORT-A5AD6E2C30DB` | `third_party` | `d1e668dca10e` | `SRC-20260917-001-0272` / `189aadc388fb` | `hold` |
| `KB-71-HEALTH-REPORT-A5F526D85C1B` | `third_party` | `86c5173ace71` | `SRC-20260917-001-0134` / `fae833f08c90` | `hold` |
| `KB-71-HEALTH-REPORT-A6C78654622A` | `local_only` | `b9e179b02c81` | `SRC-20260917-001-0537` / `577ebc7627a8` | `hold` |
| `KB-71-HEALTH-REPORT-ADBBCB99A91B` | `third_party` | `34f7ae36dfab` | `SRC-20260917-001-0057` / `72948a51988d` | `hold` |
| `KB-71-HEALTH-REPORT-ADDCD8585EEF` | `local_only` | `835f8d98280e` | `SRC-20260917-001-0439` / `916f450f4f05` | `hold` |
| `KB-71-HEALTH-REPORT-AEAB9885E011` | `local_only` | `4b7d8237a4c9` | `SRC-20260917-001-0263` / `fadcf220a236` | `hold` |
| `KB-71-HEALTH-REPORT-AFBEAE1117F4` | `third_party` | `1d25b903fcdd` | `SRC-20260917-001-0035` / `76aed4fdce91` | `hold` |
| `KB-71-HEALTH-REPORT-B0208DF235FF` | `third_party` | `6e8941bacc9d` | `SRC-20260917-001-0062` / `059851ca2793` | `hold` |
| `KB-71-HEALTH-REPORT-B2CA7032B723` | `third_party` | `d74bdcfdb99a` | `SRC-20260917-001-0103` / `566e6a9cb502` | `hold` |
| `KB-71-HEALTH-REPORT-BAA5A42AD693` | `third_party` | `9b5817853ae4` | `SRC-20260917-001-0534` / `d9629042786a` | `hold` |
| `KB-71-HEALTH-REPORT-BBDA3B962F67` | `local_only` | `02549dbe3569` | `SRC-20260917-001-0241` / `50a6b27ab0da` | `hold` |
| `KB-71-HEALTH-REPORT-BEDEB0CAF4A7` | `local_only` | `1fff775d38e9` | `SRC-20260917-001-0324` / `1ee2b60c10a1` | `hold` |
| `KB-71-HEALTH-REPORT-C382882D26FF` | `third_party` | `b0fcee8136cb` | `SRC-20260917-001-0107` / `f5e87576c4b4` | `hold` |
| `KB-71-HEALTH-REPORT-C598CD5536C1` | `local_only` | `47957f7fa527` | `SRC-20260917-001-0433` / `954eaab05846` | `hold` |
| `KB-71-HEALTH-REPORT-C5EBCE44D24C` | `third_party` | `5d317c431af9` | `SRC-20260917-001-0060` / `cf9783929d8c` | `hold` |
| `KB-71-HEALTH-REPORT-C66862EA3405` | `third_party` | `f6b33150f403` | `SRC-20260917-001-0347` / `c2213c7a9328` | `hold` |
| `KB-71-HEALTH-REPORT-C78D94DBB70C` | `third_party` | `f5abbfd13d93` | `SRC-20260917-001-0116` / `b743ce4add2b` | `hold` |
| `KB-71-HEALTH-REPORT-CB6F45307E9B` | `third_party` | `9bd2c0ded7e6` | `SRC-20260917-001-0065` / `d3d6cbb8f32a` | `hold` |
| `KB-71-HEALTH-REPORT-CC0C7A2F3F45` | `local_only` | `607c8ba5fc1c` | `SRC-20260917-001-0156` / `673ce355bb24` | `hold` |
| `KB-71-HEALTH-REPORT-CE2463E3F8CD` | `third_party` | `8acdbeaeefea` | `SRC-20260917-001-0396` / `d883cfb4eb8c` | `hold` |
| `KB-71-HEALTH-REPORT-D01774ECED70` | `local_only` | `59fb9a7be2ee` | `SRC-20260917-001-0030` / `6a0c47051aab` | `hold` |
| `KB-71-HEALTH-REPORT-D478AD002ADC` | `third_party` | `3c2e7c2fb2ba` | `SRC-20260917-001-0068` / `d6de8c4af788` | `hold` |
| `KB-71-HEALTH-REPORT-D639DB33C8F6` | `third_party` | `49110b398ad7` | `SRC-20260917-001-0102` / `f6c2574106d8` | `hold` |
| `KB-71-HEALTH-REPORT-DA8D43BFE79A` | `local_only` | `925f707f0291` | `SRC-20260917-001-0327` / `1ce774e79e0d` | `hold` |
| `KB-71-HEALTH-REPORT-EF34AD2FBB82` | `third_party` | `e2961c781743` | `SRC-20260917-001-0444` / `eda813624d5a` | `hold` |
| `KB-71-HEALTH-REPORT-F1A60040E897` | `third_party` | `ecba1fe2e7f6` | `SRC-20260917-001-0067` / `dab726770654` | `hold` |
| `KB-71-HEALTH-REPORT-FB564BB8307A` | `third_party` | `440a7a1faef8` | `SRC-20260917-001-0111` / `4dbbb3270bb3` | `hold` |
| `KB-71-HEALTH-REPORT-FBD789507EB0` | `third_party` | `88b86a87516f` | `SRC-20260917-001-0106` / `b101e5707822` | `hold` |
| `KB-71-HEALTH-REPORT-FBE00D7BD1C5` | `local_only` | `8610d7ee650c` | `SRC-20260917-001-0459` / `5b38fc8ec985` | `hold` |
| `KB-71-HEALTH-REPORT-FF7D4595A984` | `local_only` | `6e802e084fa9` | `SRC-20260917-001-0538` / `8c55bdb3e2f6` | `hold` |

后续仅可在本机有权的隐私/第三方插页/历史原件流程中逐项核对；不得借公开相似网页跳过停读门，不改访问级别、正式知识、SOURCE、四索引、控制页、向量、数据库或 Provider。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->

