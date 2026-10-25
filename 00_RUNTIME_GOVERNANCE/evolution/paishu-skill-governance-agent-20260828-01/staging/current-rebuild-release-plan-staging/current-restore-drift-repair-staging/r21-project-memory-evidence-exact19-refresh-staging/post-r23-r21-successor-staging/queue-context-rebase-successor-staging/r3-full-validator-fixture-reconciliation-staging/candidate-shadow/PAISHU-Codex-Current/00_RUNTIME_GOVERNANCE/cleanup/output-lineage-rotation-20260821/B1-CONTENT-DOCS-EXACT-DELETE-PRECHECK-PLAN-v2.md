# B1-CONTENT-DOCS 精确删除预检计划 v2

- Schema: `paishu-cleaner/exact-delete-precheck-plan-v1`
- Revision: `2`
- Session ID: `output-lineage-rotation-20260821`
- Batch ID: `B1-CONTENT-DOCS`
- Zone ID: `output-content-docs`
- Run ID: `cleaner-c96069ca-c8a7-4806-9950-8a707a32fbfb`
- Plan SHA-256: `bc4b5c2de8348ae77a38d2acd2d2b7176f09d8615ae6d2a572e4f7185b2a5b67`
- Supersedes plan SHA-256: `2453500fcc241c754a626e9bcfb26799d707f112e018fa4f55e6fc8ba4e8b77d`
- Superseded plan path: `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/cleanup/output-lineage-rotation-20260821/B1-CONTENT-DOCS-EXACT-DELETE-PRECHECK-PLAN.md`
- Superseded plan file SHA-256: `969a17ef2b0902f7705464df77f7d565c09470337c0df5e0626837f2dfb430ea`
- Superseded plan executable: `false`
- `mutation_authority=false`
- `deletion_authority=false`
- 状态：`manual_check`；不授权、不执行删除。

## 版本线

| 版本 | 处置 | 精确目录 | 完整树绑定 |
|---|---|---|---|
| v5 | KEEP_CURRENT | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_AI新业态投资人终版_v5` | `entries=67;files=61;dirs=6;logical=33234025;allocated=33353728;content_tree_sha256=c90cbf0242c2c17b8e29ce7984cb7324ce4d3bb6dcaf4ac520894f0f2855741b;canonical_tree_fingerprint_sha256=eda9a9d186ac959354b5e944a45a7670f30ce1ca803da306096f2bb797220c76` |
| v4 | KEEP_PREVIOUS | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_权威来源标准化终版_v4` | `entries=51;files=47;dirs=4;logical=16991608;allocated=17104896;content_tree_sha256=36d4567b4aaa56ad22c688310a92b559141160e80f8b0855e5a4c6a42345e77a;canonical_tree_fingerprint_sha256=337076dd87d30e47d9237b535f7fd3bab9265a9e5bfdac4dd69a075827541496` |
| v3 | DELETE_CANDIDATE | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_全网数据审校版_v3` | `entries=41;files=36;dirs=5;logical=18966058;allocated=19046400;content_tree_sha256=b17935b8f250b0389b9b0494da5fa4c8ae29d94efc27c84d4d939f4fce14ecd3;canonical_tree_fingerprint_sha256=1650a3afa7ad7d994822d3777fa946c0011a30226958ee78a48f96e344541fe7` |

## 唯一精确目录候选

- 路径：`/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/内容文档/大健康投资包_全网数据审校版_v3`
- lstat：`dev=16777232;ino=219881020;mode=0o755;nlink=10;size=320;allocated=0;mtime_ns=1786269754287099091`
- Directory binding fingerprint：`a797e580c830b16cf8782653b0e80e880dd8be8b233e41b281b51006218fa99a`
- Content tree SHA-256：`b17935b8f250b0389b9b0494da5fa4c8ae29d94efc27c84d4d939f4fce14ecd3`
- Canonical tree fingerprint SHA-256：`1650a3afa7ad7d994822d3777fa946c0011a30226958ee78a48f96e344541fe7`
- 完整树：41 items / 36 files / 5 directories
- 预计释放：18966058 logical bytes / 19046400 allocated bytes
- 实际释放：0；`writes_performed=false`。

## Package-bound 证明

- 全部 41 个子项都严格位于 v3 顶层目录内，未发现越界路径。
- 无 symlink、hardlink、mount/device crossing、special file、keep/transaction hold 或 open handle。
- 根据本次宿主核对，HTML/PDF、v3/v2 思维导图、evidence ledger、visual contract、QA/rendered artifacts 均为 v3 交付包内部组成，不是共享 source authority。
- 目录删除目标只有 v3 顶层目录本身，不拆分、不扩大。

## Fresh pre-delete conditions

- 重新执行同一 bounded zone 的 fresh SCAN；不得复用本 Run ID、digest 或旧 B1 计划
- 目标必须仍是同一 regular non-symlink directory，且所有绝对路径组件无 symlink
- 完整 41-item tree 必须逐项匹配 device/inode/mode/nlink/size/allocated/mtime/SHA-256 与 canonical tree fingerprint
- 树内不得出现 symlink、hardlink、mount/device crossing、special file、hold 或 open handle
- KEEP_PREVIOUS v4 与 KEEP_CURRENT v5 必须仍存在并匹配各自完整 tree fingerprint
- 确认 caller-supplied package-bound evidence 仍有效，v3 全部子项仍属于同一旧版交付包且无外部共享权威项
- 需要新的精确目录级 owner review、计划绑定授权和独立 host/platform permission
- 当前 shipped Cleaner 没有目录删除 apply path；本计划本身不可执行删除

本计划没有确认 token，不可提交给 APPLY_P0；当前 shipped Cleaner 不支持目录删除。
