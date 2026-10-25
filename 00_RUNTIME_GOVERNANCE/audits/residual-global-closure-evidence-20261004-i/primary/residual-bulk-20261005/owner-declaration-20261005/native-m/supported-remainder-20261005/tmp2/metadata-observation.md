# Exact tmp2 只读观察

状态：blocked / entry_contract_not_accepted。CEO 保留 Primary；未虚构 CEO miss 或 CLEANER_SCOPE_V1。

本文件是 scan-report-v2 非授权观察 envelope，未执行 registered engine scan，无 P0 plan/token。

| exact path | dev:ino | mode | logical | allocated | nlink | mtime_ns |
|---|---|---|---:|---:|---:|---:|
| /private/tmp/paishu-owner-ui-qa.cjs | 16777234:275219111 | 0o644 | 3154 | 4096 | 1 | 1791179911692132617 |
| /private/tmp/paishu-ownership-verified-preview.html | 16777234:275218764 | 0o644 | 85278 | 86016 | 1 | 1791179811101441731 |

两个目标都是普通单链接文件；/private 和 /private/tmp 均非 symlink、非 mount，设备一致。仅观察 exact path，没有 tmp/home 遍历。

SHA-256 未读取：普通临时残留按 Cleaner 合同为 P4 preserve，禁止对保护候选内容哈希。来源仅为 caller 的 task-created 声明；metadata 不能证明归属。open/reference/hold 均 unknown。

预计 Cleaner 可回收 allocated bytes=0；实际释放 allocated bytes=0；cleanup_writes_performed=false，runtime_mutation_performed=false。报告文件创建单列。

能力缺口：CEO 下属观察 handoff 不是 registered Cleaner 入口；P0 runtime 为 zero-mutation，safety contract 的旧 rename/unlink 说明冲突不可激活；P4 无 apply。独立 task-created temporary lifecycle 与 Cleaner 是两种 authority/capability，本报告不能替代前者的批准或执行器。
