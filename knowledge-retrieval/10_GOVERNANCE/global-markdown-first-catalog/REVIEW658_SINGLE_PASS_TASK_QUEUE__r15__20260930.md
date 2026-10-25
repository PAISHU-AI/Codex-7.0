# 658 项 review 队列 r15：R03 后历史证据排重导航

- 负责人 PAISHU；`mutation_authority=false`。现行全库台账 [r29](FULL_CORPUS_DISPOSITION_LEDGER__r29__20260930.json) SHA-256 `47fe767a53753b1f45d03c70977e6f7bb08b53506138cff362ee69d51d574ec7`；旧 [r14 队列](REVIEW658_SINGLE_PASS_TASK_QUEUE__r14__20260930.json) SHA-256 `5227cf92107e433e988b5d5108479ca98f636b376e92b8381f8cf430743fd1fc`。本版仅补历史证据定位，不修订正式知识。
- r14 空 `prior_evidence_layers` 的 159 个完整 ID 与 [排重交叉表](REVIEW658_PRIOR_EVIDENCE_GAP_CROSSWALK__20260930.json) 完全同集，159/159 现版 MD 指纹一致；152 项历史来源／主张专项中，145 项与现版 MD 同字节，7 项绑定旧版；另 7 项为时态分流，已另有 [有界处置](REVIEW658_TEMPORAL7_SOURCE_CLAIM_DISPOSITION__20260930.md)。机器版逐 ID 保留报告路径、真 SHA、行位和版本关系。
- 658/658 项的核心治理字段与 r14 相同；`prior_evidence_layers` 空值从 159 降到 0。正式状态仍 93 active／658 review／12 deprecated，激活就绪和外部投影就绪均 0，活动向量仍 80。历史审查只支持所列窄命题与排重，不是现版整文适用、权利、隐私或负责人接受的证明；旧版绑定的 7 项尤其不能继承整文结论。
- 新证据只能按完整 ID、现版 SHA、报告定位及权利／适用性边界定向重开。未改 r14、r29、交叉表、旧专项、正式 KB、SOURCE、四索引、数据库、向量或服务。

<!-- PAISHU_META created_at=2026-09-30T03:28:00+08:00 updated_at=2026-09-30T03:28:00+08:00 last_verified_at=2026-09-30T03:28:00+08:00 authority_scope=project-knowledge-governance source_hash=sha256:5227cf92107e433e988b5d5108479ca98f636b376e92b8381f8cf430743fd1fc freshness_status=current supersedes=REVIEW658_SINGLE_PASS_TASK_QUEUE__r14__20260930.json superseded_by=none -->
