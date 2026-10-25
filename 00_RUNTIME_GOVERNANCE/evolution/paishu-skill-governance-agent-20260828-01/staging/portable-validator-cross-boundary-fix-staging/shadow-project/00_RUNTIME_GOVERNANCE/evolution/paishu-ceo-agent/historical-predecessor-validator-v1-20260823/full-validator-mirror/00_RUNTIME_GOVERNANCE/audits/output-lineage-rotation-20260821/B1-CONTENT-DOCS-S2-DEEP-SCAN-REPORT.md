# PAISHU Cleaner S2_DEEP 扫描报告

- Schema: `paishu-cleaner/scan-report-v2`
- Status: `complete`
- Session / Batch / Zone: `output-lineage-rotation-20260821` / `B1-CONTENT-DOCS` / `output-content-docs`
- Run ID: `cleaner-13608567-ddb2-4f4b-9ccc-bd12ff1ef4b1`
- Plan digest: `2453500fcc241c754a626e9bcfb26799d707f112e018fa4f55e6fc8ba4e8b77d`
- Root: `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档`
- `mutation_authority=false` / `deletion_authority=false` / `cleanup_writes_performed=false`

## 扫描边界

- 访问条目：1629 / 250000；预算未耗尽。
- Symlink：3 个，仅 lstat，未跟随。
- 未跨 device/mount；未审计 `输出/PPT与演示`。
- SHA-256 仅计算 2 个旧版候选与 4 个对应保留文件；未做全树重复哈希。

## Lineage

| 版本 | 处置 | 说明 |
|---|---|---|
| v5 | KEEP_CURRENT | AI + 大健康新业态投资人报告 HTML/PDF |
| v4 | KEEP_PREVIOUS | 大健康投资人方案 HTML/PDF |
| v3 | DELETE_CANDIDATE | 仅精确 HTML/PDF；版本目录及 QA/台账/合同/思维导图保护 |

证明：同一“大健康投资人报告”主题、v3→v4→v5 单调版本序列、同角色 HTML/PDF 载体，以及 v3 QA summary、v4/v5 release manifest 的路径/大小/SHA-256 与实际文件一致。

## P0-P4

- P0：0。
- P1：0。
- P2：0。
- P3：2 个精确旧版候选，预计 2756841 logical bytes / 2760704 allocated bytes；仅 precheck，不可执行。
- P4：源、QA、assets、rendered、preview、scripts、设计源及 3 个 symlink 均保护。

## Unknown

共 10 组潜在线索因只有 1–2 版、载体不同、候选/正式关系不明或属于 QA/rendered 证据而保留。完整清单见 JSON。

## 汇总

- Lineage：1
- KEEP_CURRENT：2 个文件
- KEEP_PREVIOUS：2 个文件
- DELETE_CANDIDATE：2 个文件
- 预计释放：2756841 logical bytes / 2760704 allocated bytes
- Unknown：10 组
- 实际释放：0；未删除、移动或改写任何交付物。

精确预检计划：`/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/cleanup/output-lineage-rotation-20260821/B1-CONTENT-DOCS-EXACT-DELETE-PRECHECK-PLAN.md`（plan SHA-256 `2453500fcc241c754a626e9bcfb26799d707f112e018fa4f55e6fc8ba4e8b77d`）。
