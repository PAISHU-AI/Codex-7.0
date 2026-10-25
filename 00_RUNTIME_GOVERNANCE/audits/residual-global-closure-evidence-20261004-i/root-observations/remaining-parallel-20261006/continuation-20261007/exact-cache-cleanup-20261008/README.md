# 一次性精确 Python 缓存候选

本目录是审计交付，不是安装、全局激活或 Canonical 修改。运行态与
正式 Cleaner 入口均保持原样。实现复用 Canonical Cleaner 的 nofollow、
祖先及文件描述符绑定校验；不调用旧 rename/递归事务或通用 apply。

生产作用域只有以下两个固定相对路径：

- `tests/__pycache__`
- `services/paishu-vector-knowledge-service/app/paishu_kb/__pycache__`

Root 的再生证明绑定25项成功重编译及源文件 SHA；特殊 pytest 标签
另1项保留。整个缓存集合，包括保留项，必须完整冻结和复核。
测试目录不删除；服务目录只有全部冻结字节码删除且当前为空时才删除。
工具不重编译、不读取记忆正文、不解包备份、不修改保护对象。

## Root 冻结步骤

在候选独立验收通过后，Root 执行下列只读命令并保存 stdout 为
`0600` plan。脚本不生成批准文档，也不把任何计划权限字段改为 true。
`freeze` 是完整路径、类型、来源及内容检查；它不声称已经完成写入前
的实时 open 检测。`apply` 每次变更都会重新检查 open 状态。

```bash
cache_tool='<本目录绝对路径>/exact_cache_cleanup.py'
cache_project='/Users/hinchamtsang/GPT Codex PAISHU HONE '
python3 -I -S -B "$cache_tool" freeze \
  --project-root "$cache_project" \
  --regeneration-proof /tmp/paishu-cache-regeneration-proof.json \
  --proof-sha256 73e301b57966b42f9ab5386a09e5b11e202085ba90ffcb63fc22ecc00e1a6a6f \
  --root-preflight /tmp/paishu-cache-root-preflight.json \
  --root-preflight-sha256 '<Root复核该原件真实SHA>'
```

Root核对冻结集合等于本轮25项目、保留项等于原pytest项目、目录删除
目标只有服务缓存目录，并复核最新脚本及依赖哈希。若 Source、缓存或
证明漂移，则重新取得精确证据和批准，旧凭据不能自动继承。

## 独立授权

完整字段见 `SCHEMA.json`。需要两个独立 `0600` 文档，角色分别是
`Root-user` 与 `platform`。它们绑定同一 plan 摘要、目标顺序、源绑定
摘要、工具与依赖摘要、再生证明SHA、当前有效期限和唯一 receipt_id。
CLI另外接收这两个文档及plan的真实原bytes SHA。

Root-user的 `risk_acceptance` 必须明确包含：

```json
{
  "accepted": true,
  "threat_model": "non-malicious-same-user",
  "stat_to_unlink_race_accepted": true,
  "not_an_atomic_lock": true
}
```

platform文档的 `risk_acceptance` 是 `null`。两文档的
`atomic_guarantee_required`、`host_memory_write_authorized`、
`runtime_write_authorized` 均为 `false`。风险接受由Root依据现有精确
用户授权记录；环境观察不能替代它。工具不验证发起者后台身份，也不
伪称数据文档是密码学签名；Host独立提供并绑定批准原件是前提。

```bash
python3 -I -S -B "$cache_tool" apply \
  --plan '<Root冻结plan绝对路径>' \
  --plan-sha256 '<真实plan原bytes SHA>' \
  --user-authority '<Root-user批准原件绝对路径>' \
  --user-sha256 '<批准原bytes SHA>' \
  --platform-authority '<独立platform许可原件绝对路径>' \
  --platform-sha256 '<许可原bytes SHA>'
```

生产命令只由Root执行。CTO测试批准文档仅绑定新建synthetic fixture，
不能转用于生产。正例测试会删除自己的三个fixture字节码与一个空目录；
保留特殊tag、业务源及测试保护文件。

## 变更边界与失败

每次 unlink/rmdir 之前，重新读取授权与期限、计划及代码SHA、再生
证明、所有直接源 inode/内容SHA、全部剩余及保留缓存的类型与内容和
目录成员，并在无目标/祖先FD保留时进行完整实时 lsof 检测。之后取得
nofollow FD再次验证完整集合与授权，再执行精确 basename 的 dirfd
unlink或空目录rmdir。文件要求single-link；目录绑定device/inode/mode，
目录成员删除带来的目录nlink变化不冒充 inode 漂移。

lsof exit1且stdout/stderr都为空才视为当前closed。明确open拒绝；
不可用、超时、stderr、异常退出或不可解析输出都是unknown并拒绝。
环境回执保存path/time/status/method/exit/stdoutSHA/stderrSHA，即使失败
也保留已得到的观察。没有过滤整个当前PID，也没有用旧Root观察代替
实时检查。

没有 rename、恢复、隔离、递归删除、自动续跑或回滚。发生漂移时停止
剩余项；若已有不可逆删除，回执明确列已完成前缀及每项删除前绑定的
inode/内容SHA、未完成后缀与失败原因。工具不会把missing推断为成功。
外部rename和原名冲突只会导致拒绝；工具不恢复、不覆盖竞争者文件。

POSIX最终名称验证与unlink不是同一个原子操作；lsof是观察而不是锁。
存在同用户进程在最后检查之后换名、写内容或新开文件的有限竞态。
本候选不抵御恶意同机写者，不保证原子隔离、完整事务或失败全保全。
要求原子保证或缺少Root精确风险接受时拒绝执行。未知open状态仍拒绝，
即使Root接受上述有限竞态也不能放宽。

保护Queue及两个真实备份ZIP的SHA只作为Root前态元数据绑定；工具不会
逐字节码重复读取大ZIP。Root在外层独立进行真实保护对象前后SHA核验。
`protected_hash_check` 明示该边界，不能解释为工具已做物理全量复核。

## 验收证据

每轮测试保存独立prefix的stdout、stderr、真实退出码、工具与测试SHA。
旧失败回执保留，不累加成当前通过。优先查看最终验收回执及其准确
`tested_source_hashes`，再查看实际CLI回执。仅synthetic transport的API
负例与真实CLI/live-lsof正例分别标注，不能据测试代码推断生产已批准。

Canonical Cleaner的旧 `python_cache_directory.py`/part05及正式合同
preSHA记录于PLAN；交付时再次核对。Trace Guard只审本候选授权变化，
保留技术限制、旧失败和所有权限字段；无独立清理改写，B2=no-op。
