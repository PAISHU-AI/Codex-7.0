# PAISHU Cleaner S2_DEEP Batch 2 扫描报告

- Schema: `paishu-cleaner/scan-report-v2`
- Status: `complete`
- Session / Batch / Zone: `output-lineage-rotation-20260821` / `B2-PPT-DECKS` / `output-ppt-decks`
- Run ID: `cleaner-54fe9947-89b0-44d7-b994-61c2eb08a637`
- Plan digest: `91b3c8fe9a16e4e19be127dcf31ad8ebd835241b162c7111b6e1abfd3aca9ae0`
- Root: `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/PPT与演示`
- `mutation_authority=false` / `deletion_authority=false` / `cleanup_writes_performed=false`

## 扫描边界

- 访问条目：946 / 250000；预算未耗尽。
- Symlink：4 个，仅 lstat，未跟随。
- 未跨 device/mount；未审计或修改 `输出/内容文档`。
- 无删除候选，因此没有对普通文件执行 SHA-256；两版目录使用完整 metadata tree fingerprint。

## Lineage

| 版本 | 处置 | 状态 |
|---|---|---|
| v8.0 | KEEP_CURRENT | 空目录，但属于明确命名的当前版本位置，保护 |
| v7.0 | KEEP_PREVIOUS | 完整交付包，保护 |

证明：两个顶层目录基名完全相同、版本号相邻且单调；zone 中不存在第三个同基名版本。只有两版时全部保留。

## P0-P4

- P0/P1/P2：0。
- P3：8 组 unknown，版本不足或交付线/载体关系不明。
- P4：电音节 v7.0/v8.0、源/QA/assets/rendered/构建/制作证据及 4 个 symlink 全部保护。

## 汇总

- Lineage：1
- KEEP_CURRENT：1 个目录版本
- KEEP_PREVIOUS：1 个目录版本
- DELETE_CANDIDATE：0
- 预计释放：0 bytes
- Unknown：8 组
- Symlink：4
- 实际释放：0；未删除、移动或改写任何交付物。

精确预检计划：`/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/cleanup/output-lineage-rotation-20260821/B2-PPT-DECKS-EXACT-DELETE-PRECHECK-PLAN.md`（plan SHA-256 `91b3c8fe9a16e4e19be127dcf31ad8ebd835241b162c7111b6e1abfd3aca9ae0`）。
