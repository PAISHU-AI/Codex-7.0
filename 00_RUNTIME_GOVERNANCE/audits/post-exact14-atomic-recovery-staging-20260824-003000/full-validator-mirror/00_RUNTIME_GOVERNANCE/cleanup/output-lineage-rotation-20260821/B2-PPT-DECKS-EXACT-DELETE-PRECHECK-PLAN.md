# B2-PPT-DECKS 精确删除预检计划

- Schema: `paishu-cleaner/exact-delete-precheck-plan-v1`
- Session ID: `output-lineage-rotation-20260821`
- Batch ID: `B2-PPT-DECKS`
- Zone ID: `output-ppt-decks`
- Run ID: `cleaner-54fe9947-89b0-44d7-b994-61c2eb08a637`
- Plan SHA-256: `91b3c8fe9a16e4e19be127dcf31ad8ebd835241b162c7111b6e1abfd3aca9ae0`
- `mutation_authority=false`
- `deletion_authority=false`
- 状态：`complete / no_delete_candidates`

## 版本线

| 顺序 | 处置 | 精确路径 | lstat / metadata tree fingerprint |
|---:|---|---|---|
| v8.0 | KEEP_CURRENT | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/PPT与演示/2027湛江文化中心跨年电音节方案包-v8.0` | `dev=16777232;ino=227128805;mode=0o755;nlink=2;size=64;mtime_ns=1787246766594878804;entries=1;files=0;tree_sha256=be7c1fb2a95fdc45bcf6f8f220c568b5e2aedd85bdecc97253087200f30af55a;fingerprint=0b11159473ce8b1dc63fb97200156880fb3b701ada974f9c3fceb168e9a15bec` |
| v7.0 | KEEP_PREVIOUS | `/Users/hinchamtsang/GPT Codex PAISHU HONE /输出/PPT与演示/2027湛江文化中心跨年电音节方案包-v7.0` | `dev=16777232;ino=226868382;mode=0o755;nlink=23;size=736;mtime_ns=1786823344955750204;entries=497;files=470;tree_sha256=e1dbd4dd36920261f6842b23d048adf442be60612d9ce3c663365b29b4aeaf23;fingerprint=415684d37fbd96c6bd4b34d0354a5e9c7020059c93e56f811fa0f1560349fe72` |

说明：`v8.0` 当前为空目录，但它与 `v7.0` 是同基名相邻两版；只有两版时必须全部保留。

## 精确候选

无。`DELETE_CANDIDATE=0`，预计释放 `0 logical bytes / 0 allocated bytes`，实际释放 `0`。

## 排除项

- `source/内容源`、`QA/qa`、`assets/共享视觉资产`、`rendered/previews/layouts`、`构建/scripts`、制作证据和 inspect 文件全部保护。
- 连续系列、不同交付线、不同载体、仅 1–2 版或证据不足的 8 组线索保持 P3/P4。
- 4 个 symlink 只记录 lstat，未跟随，也不是候选。
- `输出/内容文档` 未审计、未修改。

## 后续复核条件

- 当前计划为空，不得据此执行任何删除、移动、归档或隔离
- 若未来出现 v9.0，必须重新扫描并证明 v7.0/v8.0/v9.0 的完整 lineage，不能复用本 Run ID 或 digest
- 任何后续候选必须重新核对 realpath/device/lstat/open-handle/hold/reference/fingerprint
- 当前 shipped Cleaner 不提供本计划的删除执行路径

本计划无确认 token，不可提交给 APPLY_P0；P0-P4 仅是清理优先级，不是授权或平台权限。
