# HEALTH48：敏感与第三方插页安全排除清单

- 业务日：2026-09-29（Asia/Shanghai）；知识负责人：PAISHU；`mutation_authority=false`。本文件只列安全门元数据与真字节指纹，不读、不引、不外搜 21 项原正文或私人题名。
- 输入：r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 `REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` 真 SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`。
- 精确母集：533 项 `review_health_pdf_missing` 中 `local_next_action=reuse_prior_bibliography_then_review_claim_rights_currentness` 的 48 个完整 ID。排除条件：`current_third_party_insert_flagged` 16 项、`prior_evidence_layers` 含 `u7_l12_local_recheck` 8 项、历史 blocker 含 `known_local_only_privacy_or_access_risk` 5 项。三条件**并集 21**；`u7` 与第三方插页重叠 3 项，5 个 local-only blocker 均属于 u7，不能把 16+8+5 直接相加。安全可审子集为 27 项，另报告处理。
- 下表 MD 与登记 SOURCE 的前 12 位仅为人工校对展示；每项完整 64 位 SHA-256、SOURCE ID 和相对路径精确绑定于 r07 同 ID 条目。本轮仅以本机字节哈希重新核对，与 r07 全匹配；未将任何私有指纹用于公开搜索。`third_party_insert`、`u7_l12_local_recheck` 只是待处理风险标记，不等于已证明某个实际人或机构的隐私泄露。

| 完整 knowledge_id | 安全门命中 | MD SHA 前缀 | SOURCE ID / SHA 前缀 | 当前处置 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-37571EE95355` | `third_party_insert` | `886bd5185197` | `SRC-20260917-001-0406` / `0fd2dd71f7b4` | `hold` |
| `KB-71-HEALTH-REPORT-3F8462331A06` | `third_party_insert` | `b3aee7992129` | `SRC-20260917-001-0085` / `f5646b92e984` | `hold` |
| `KB-71-HEALTH-REPORT-410F13B7A1E0` | `third_party_insert` | `8e4fa4b53039` | `SRC-20260917-001-0114` / `488946a13874` | `hold` |
| `KB-71-HEALTH-REPORT-476E33C299B4` | `third_party_insert` | `330d3d16f1ba` | `SRC-20260917-001-0335` / `6b8fd6603f94` | `hold` |
| `KB-71-HEALTH-REPORT-520A68BD3E94` | `third_party_insert` | `ae13deb57b57` | `SRC-20260917-001-0313` / `c197696f8077` | `hold` |
| `KB-71-HEALTH-REPORT-559B88C99767` | `third_party_insert` | `082da1d90c90` | `SRC-20260917-001-0332` / `74ea8cf33525` | `hold` |
| `KB-71-HEALTH-REPORT-5C5A35E6B798` | `third_party_insert,u7_l12_local_recheck` | `b5d0526b6ed8` | `SRC-20260917-001-0337` / `0d6fa1ad02f1` | `hold` |
| `KB-71-HEALTH-REPORT-5CF98CD90673` | `third_party_insert` | `869964ae3f55` | `SRC-20260917-001-0037` / `00e0cc1a206f` | `hold` |
| `KB-71-HEALTH-REPORT-9984A74B6656` | `u7_l12_local_recheck,known_local_only_risk` | `c44f5fd9a547` | `SRC-20260917-001-0201` / `2c488786ea9d` | `hold` |
| `KB-71-HEALTH-REPORT-9EBEB2E0879C` | `u7_l12_local_recheck,known_local_only_risk` | `81d39e28f966` | `SRC-20260917-001-0121` / `32d56639ed3d` | `hold` |
| `KB-71-HEALTH-REPORT-A109028A4D1A` | `third_party_insert,u7_l12_local_recheck` | `4dd8c19b403f` | `SRC-20260917-001-0187` / `018101438b7f` | `hold` |
| `KB-71-HEALTH-REPORT-AC7AE868892D` | `u7_l12_local_recheck,known_local_only_risk` | `843c994ea473` | `SRC-20260917-001-0374` / `7529d49827f8` | `hold` |
| `KB-71-HEALTH-REPORT-B12F37979EB9` | `u7_l12_local_recheck,known_local_only_risk` | `558b0fe6178d` | `SRC-20260917-001-0184` / `0bd20d4a29ed` | `hold` |
| `KB-71-HEALTH-REPORT-C9B2498AFB14` | `third_party_insert` | `8087cd668d0d` | `SRC-20260917-001-0051` / `460aebc6a6a4` | `hold` |
| `KB-71-HEALTH-REPORT-D006C5A1C4F2` | `u7_l12_local_recheck,known_local_only_risk` | `42972eb22f52` | `SRC-20260917-001-0377` / `0dde5a270550` | `hold` |
| `KB-71-HEALTH-REPORT-D55C5B4163BB` | `third_party_insert` | `14a3696bb586` | `SRC-20260917-001-0420` / `8b27570585c6` | `hold` |
| `KB-71-HEALTH-REPORT-DAB948D48A35` | `third_party_insert` | `c573be787ab5` | `SRC-20260917-001-0169` / `3a68a9af871a` | `hold` |
| `KB-71-HEALTH-REPORT-DD396731A7FD` | `third_party_insert` | `b1142c0b8652` | `SRC-20260917-001-0150` / `583d8a8c1b51` | `hold` |
| `KB-71-HEALTH-REPORT-DE81DA0D036A` | `third_party_insert,u7_l12_local_recheck` | `9774f8c4ca1d` | `SRC-20260917-001-0045` / `a7ea36339de6` | `hold` |
| `KB-71-HEALTH-REPORT-E2BDA68C79B2` | `third_party_insert` | `c9f23ccc3338` | `SRC-20260917-001-0300` / `3a7e88a031a7` | `hold` |
| `KB-71-HEALTH-REPORT-F815B8208B0D` | `third_party_insert` | `bd48170e7ede` | `SRC-20260917-001-0098` / `3ce60faee637` | `hold` |

21/21 继续 `review/hold`、`activation_ready=false`，没有执行网络搜索、原正文审查、SOURCE 改写、状态变更或向量发布。后续需本机有权隐私/第三方插页清理计划与具体来源使用权证据；不能用相似网页或缺原 PDF 的书目记录越过此门。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->
