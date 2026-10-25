# 本机新二进制 schema 导出计划

状态：PLAN / ready_for_root_review。未运行 CLI、导出、server 或 RPC。
已交付的父目录 REPORT.md、CAPABILITY-DELTA.json 保持字节不变。

## 当前冻结

本机可执行文件路径：`/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex`。
SHA-256：`6b582e8813ce7e8ed4c52814ee5cf230dba647bf2292df747a4003f2657ef201`。
size/inode/mtime 与普通文件状态已冻结，读取期间 stat 稳定。包的公开 `codex-package.json` 显示 version=0.160.0、aarch64-apple-darwin；没有运行 --version，也不把包元数据当实际编译身份。

Primary 的只读 PID/PPID/comm 收据确认两个 codex comm 路径的父进程是 ChatGPT。收据 hash=08aee6c0146314d3dabcec311bab5a91ddbf2739491eed0b04d9351bbdd705bc。这支持路径与父进程关联，不证明加载 image SHA 或每次 inference 后台身份。

## 官方调用路径及副作用

固定 OpenAI/codex commit：afb436df8b70bb5bc57b86d9a3e829968988cd21。
代码文件哈希、来源和完整保存件见 SOURCE-READSET.json。

1. cli/main.rs:1031-1038 初始化 BuildInfo、取进程环境的 remote_control_disabled、进入 arg0_dispatch_or_else。
2. BuildInfo 读取所含 package manifest，写 process-local OnceLock；install-context 调用 find_codex_home，但公开路径只读 metadata/canonicalize。
3. arg0/lib.rs:164-170 在 clap 解析前 load_dotenv、prepare_path_env_var_with_aliases。
4. load_dotenv 读取选定 CODEX_HOME/.env；不应接触真实 Home `.env`。
5. prepare_path_entry_for_codex_aliases:346-405 会 mkdir、chmod、janitor、lock、symlink。release 分支若 CODEX_HOME 在 std::env::temp_dir 下，则在写之前拒绝 helper 创建，输出 warning 后继续。debug 分支仍可在隔离 CODEX_HOME/tmp/arg0 写 helper；不能猜本机编译 cfg。
6. cli/main.rs:1421-1425 的 GenerateJsonSchema 分支只调用 generate_json_with_experimental；没有进入 None 分支的 app-server server runtime。
7. precomputed_exports.rs:98-126 解压 embedded stable/experimental 数据；write_export/validated_relative_path:156-177 验证 normal relative components 并写 --out。JSON 分支不执行 Prettier。
8. profile_v2_for_subcommand:1886-1892 在未传 profile 时立即返回；本计划不传 profile/config/remote/auth/listen 等选项。
9. take_remote_control_disabled_env 的官方最终实现只读并移除子进程环境变量；不创建 remote server。

所以，“整个 CLI 只显式 out 写”无法成立。schema 导出函数只写 out，而启动阶段可能在 CODEX_HOME 写临时 alias。官方 commit 与本机二进制精确对应仍未验证，公开调用路径不能充当本机无副作用证明。

## 精确待审方案

一次 argv、最小子进程 env、写集、超时和处置契约均冻结于 PLAN.json。根目录：
`/private/tmp/paishu-current-schema-6b582e-20261004-7fd2a19c`
当前尚不存在，不创建至 Root 执行审查通过。

子进程支持的 CODEX_HOME 指向该根/codex-home，TMPDIR=/private/tmp，cwd 同根；不修改真实用户 Root 的环境变量。仅导出一次 --experimental 至 schema-current，不重做 G 基线导出。

启动允许的 task-generated 临时副作用和 schema/log 输出一并纳入这个精确根。必须有独立平台限制阻止真实 Home、Source/Live/Current/Queue 写入和网络。普通 workspace-write 权限范围比本计划宽，不能充当精确限制证明。

超时15秒，stdin关闭，stdout/stderr各64KiB；独立前台 process group 必须退出并reap。输出最多1000 JSON、总16MiB、单文件2MiB，验收实际文件哈希与JSON，不预设旧314/440数。超时/异常不重试，也不转server或RPC。

Root 需要审阅的明确剩余条件：本机二进制与公开源码未精确绑定；临时根内可能产生alias/lock/目录清理。仅在Root接受这些边界并获得独立平台隔离后才可执行。导出成功仅证明本机这个可执行文件对应的schema，不证明当前Desktop实际RPC可调用、账号OAuth、Memory字节相等或后台身份。

临时输出验收后，Root须在执行授权中明确精确tmp根的处置；不在本PLAN阶段删除，不归档进工作区，不清理任何其他路径。正式保留收据及必要schema在本子目录新 execution-evidence 载体，原报告不改。
