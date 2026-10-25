# PAISHU Cleaner S2_DEEP Batch 1 Revision 2 扫描报告

- Schema: `paishu-cleaner/scan-report-v2`
- Status: `complete`
- Revision: `2`
- Session / Batch / Zone: `output-lineage-rotation-20260821` / `B1-CONTENT-DOCS` / `output-content-docs`
- Run ID: `cleaner-c96069ca-c8a7-4806-9950-8a707a32fbfb`
- Plan digest: `bc4b5c2de8348ae77a38d2acd2d2b7176f09d8615ae6d2a572e4f7185b2a5b67`
- Supersedes old plan digest: `2453500fcc241c754a626e9bcfb26799d707f112e018fa4f55e6fc8ba4e8b77d`
- Old plan status: `superseded / executable=false`
- `mutation_authority=false` / `deletion_authority=false` / `cleanup_writes_performed=false`

## 修订结论

- v3 完整顶层目录改列为唯一 `DELETE_CANDIDATE`：41 items，36 regular files。
- v4 完整顶层目录为 `KEEP_PREVIOUS`；v5 完整顶层目录为 `KEEP_CURRENT`。
- 预计释放：18966058 logical bytes / 19046400 allocated bytes。
- 原 B1 仅含两个主文件的计划已被本 revision supersede，不得执行。

## 安全证据

- v3 及所有绝对路径组件均为真实目录，无 symlink。
- v3 树内无 symlink、regular-file hardlink、mount/device crossing、special file、hold 或 open handle。
- v3 Content tree SHA-256：`b17935b8f250b0389b9b0494da5fa4c8ae29d94efc27c84d4d939f4fce14ecd3`
- v3 Canonical tree fingerprint：`1650a3afa7ad7d994822d3777fa946c0011a30226958ee78a48f96e344541fe7`
- v4 Canonical tree fingerprint：`337076dd87d30e47d9237b535f7fd3bab9265a9e5bfdac4dd69a075827541496`
- v5 Canonical tree fingerprint：`eda9a9d186ac959354b5e944a45a7670f30ce1ca803da306096f2bb797220c76`

## P0-P4

- P0/P1/P2：0。
- P3：1 个精确目录级旧版本候选；报告与预检计划均不可执行。
- P4：v4/v5 两个完整保留目录。

## 汇总

- Lineage：1
- KEEP_CURRENT：1 个完整目录
- KEEP_PREVIOUS：1 个完整目录
- DELETE_CANDIDATE：1 个完整目录
- Tree items：41
- 预计释放：18966058 logical / 19046400 allocated bytes
- Unknown：0（当前修订目标内）
- 实际释放：0；没有删除、移动或改写任何交付物。

修订预检计划：`/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/cleanup/output-lineage-rotation-20260821/B1-CONTENT-DOCS-EXACT-DELETE-PRECHECK-PLAN-v2.md`（plan SHA-256 `bc4b5c2de8348ae77a38d2acd2d2b7176f09d8615ae6d2a572e4f7185b2a5b67`）。
