# REVIEW658 全库覆盖与处置计数对账

记录日期：2026-09-28（Asia/Shanghai）  
适用范围：REVIEW658 全库 658 个完整 `knowledge_id`。  
权限边界：本记录仅定义本轮 coverage 与历史 display 的计数语义，不改变 KB/SOURCE、索引、状态、访问级别、向量或外部投影。

## 定义性计数

| 计数名 | 值 | 定义与边界 |
|---|---:|---|
| `coverage_count` | 658 | Unified Matrix 中完整且唯一的 `knowledge_id` 互斥并集；表示全库成员覆盖，不代表 658 项都完成主张核验或正式 KB 验收。 |
| `health_processed` | 559 | 当前会话 processed ledger 与 Matrix `health559` 分区按完整 ID 精确匹配的数量；交集 559，缺失 0，额外 0。 |
| `legacy_disposition_display` | 621 | 本轮历史运行 tally 的显示值。它不是可导出的 counted-ID 集合，也不代表 canonical catalog 的正式状态。 |
| `manual_check` | 37 | `658 - 621` 的未归因差额。当前没有权威逐 ID counted 字段或成员集合，不能推断这 37 个 ID 的身份、归属或处置结果。 |

## 覆盖集合证据

- `REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json` 的真实文件 SHA-256 为 `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`；记录数与唯一完整 ID 数均为 658。其分区为 `health559` 559 条、`other99` 99 条。
- `health_processed` 的 559 个完整 ID 与 Matrix `health559` 精确相等。排序后集合摘要：全库 `b0e6bd5fe12bb0cdec5b5715f637d1df5fb867737e6c7557706223fa265401df`；health559 `c40673dbdcf3069b4b5aa715b605030f0e2f1eab534d132427015b94f6d821c3`。
- `other99` 内部拆为互斥的 `other63`、confidential25、初批 internal11；三者并集为 99。对应集合摘要：other63 `ba51a7c9c009c3343c7cd447cbd6a4eda0a623421def970496d48454d935754d`；confidential25 `a65c727a6a24b944ab6446cb7373edb8209a05418f6360dbd46a78e58096a2b6`；初批11 `4e0a31db1c467e21a9cfd465755518d242df4932c9815736e9c4d526bb6ed943`。559+63+25+11=658，集合两两不重并与 Matrix 完全相等。
- 初批集合依据 `PHASE7_NEXT11_INTERNAL_SELECTION__20260927.json`（SHA-256 `ac48958aa25059f142c43eb17609240827270205b0752501c37adbacfca8ed9c`）；当前覆盖修订 `PHASE7_NEXT11_INTERNAL_SELECTION__r02__20260927.json` SHA-256 为 `15ba7c33f828162436f62f996c33b0d7e2e962f2c61d3bd3311f10d08198f697`。

## 差额不可归因说明

- canonical `catalog.json`（SHA-256 `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`，business date `2026-09-25`）含 763 个唯一 document ID；Matrix 的 658 个 ID 全部匹配，且其 catalog 状态均为 `review`。Catalog 无逐 ID counted/disposition 字段。
- 最新机器可读 `FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json`（生成于 `2026-09-25T23:30:17+08:00`，SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`）有 763 个唯一记录，与 Matrix 658 个 ID 全部相交；它记录历史 disposition/status，但没有本轮逐 ID counted 字段，且早于本轮 tally。
- 对 34 份集成回执按完整 ID 做成员匹配得到 103 个唯一命中；该集合不等于 37，不能据此给差额贴上回执、重复、已验收或其他处置标签。
- 因此，不得从旧 receipt membership、旧 ledger disposition、catalog `review` 状态或 `658-621` 的算术差值推断 37 个 ID。只有取得可复核的逐 ID counted-ID 台账或等效明确计数字段后，才能解除 `manual_check`。

## 校验与写入边界

- Markdown-first validator：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`；本次核对为 `ok=true`、80 assets、853 sources、782 knowledge documents、320 indexes、errors 0、`mutation_authority=false`。
- G10 本机只读审计：`python3 -B scripts/audit_knowledge_governance.py --service-mode off`；结果为 `ok=true`、`audit_mode=read_only`、854/854 metadata complete、findings 0、mutations 0、一个 vector projection 标记 `not_checked`；evidence digest `sha256:21cbc40e139351e35cfd7c87c8f030503ba4cf86ec944003b5344e4c3d8e6ef7`。
- 全库覆盖集合闭合不等于 disposition 计数闭合：本记录最终状态为 `coverage_closed` / `disposition_count_manual_check`。
- 本次仅新增本治理 Markdown；没有正式 KB/SOURCE、四索引、知识状态、密级、向量或外部内容写入。本文不授予后续激活、发布、同步或重建权限。

<!-- PAISHU_META created_at=2026-09-28T11:17:13+08:00 updated_at=2026-09-28T11:17:13+08:00 last_verified_at=2026-09-28T11:17:13+08:00 authority_scope=project source_hash=sha256:2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c freshness_status=blocked-review supersedes=none superseded_by=none -->
