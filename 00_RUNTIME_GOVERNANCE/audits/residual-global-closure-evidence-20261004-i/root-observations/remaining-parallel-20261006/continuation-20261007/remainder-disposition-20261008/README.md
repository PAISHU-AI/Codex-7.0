# 精确20项剩余处置候选

本工具是一次性审计交付，不安装或全局激活。旧25项缓存工具与回执、
Canonical、Live、Current、原生R254 Queue及记忆不变。仅接受Root已经
冻结的23条目元数据，不自动发现、glob或递归遍历新目标。

精确删除候选：17个Bud1 `.DS_Store`、两个Root已证明可再生的常规
Python3.14缓存文件，以及文件删除后为空的 `tools/personalize/__pycache__`。
特殊pytest文件、tests缓存目录及 `.pytest_cache` 保留；这是已完成的
report-only处置，不是待修复故障，也不要求候选清零。

## 冻结入口

Root在候选独立验收后，写一个`0600`元数据references文档，只包含四个
精确键，每个值为`{"path":"<原件绝对路径>","sha256":"<原bytes SHA>"}`。
生产引用必须等于新审计目录内以下原件与已冻结SHA，不能自造替代证明：

| 原件 | SHA256 |
|---|---|
| ROOT-REMAINDER23-PREFLIGHT.json | 080e2dfd9817802551a5c89ce38f308b07060deeb7d34e46509cabe6e2647e46 |
| ROOT-REGENERATION2.json | f7e89db3ce76e8234f443c919d35f0ca1e1e984477033d7588b32ae4e92ffd66 |
| ROOT-PROTECTED-PRE-HASHES.json | 6f5805049e8f877e43b3a841462a96fcb206595297e8788e83be0fa913fc4ae9 |
| ROOT-RUNTIME-BASELINE-READBACK.json | c84586ac246854342250c08125d9eed55d1dd5f64cc1f6f80234b93bb8d6c893 |

```bash
remainder_tool='<新审计目录绝对路径>/exact_remainder_cleanup.py'
remainder_project='/Users/hinchamtsang/GPT Codex PAISHU HONE '
python3 -I -S -B "$remainder_tool" freeze \
  --project-root "$remainder_project" \
  --Root-references '<Root的0600 references原件绝对路径>' \
  --Root-references-sha256 '<references真实原bytes SHA>'
```

Root保存stdout为`0600` plan，核对目标顺序严格为19个排序的精确文件
路径后跟唯一tools缓存目录。冻结检查只读，不创建批准；plan内的
approved/mutation_authority/platform_permission/atomic_isolation一直false。
Root两个缓存再生证明逐项七键包含`bytecode_magic`，源SHA保持且重编译
exit0；工具复用原证明，不再重编译，也不删除任何业务Python源文件。

## 独立批准和风险接受

authority schema与完整字段在 `SCHEMA.json`。需要两个独立`0600`原件，
分别为Root-user与platform，绑定精确plan摘要、target_order、源绑定与
工具依赖摘要、四个Root引用摘要、相同唯一receipt_id及fresh有效期限。
CLI另外接收plan与两份批准的原bytes SHA。工具不生成生产批准、不能
自称获得平台许可，也不将这些数据文档称为密码学签名。

Root-user的`risk_acceptance`沿用上一工具的非恶意同用户有限
stat→unlink竞态接受，明确`not_an_atomic_lock=true`。platform此字段null。
本候选新增独立`finder_view_discard`：

```json
{
  "accepted": true,
  "exact_paths": ["<plan.Finder_discard_paths中的精确17项，排序且完整>"],
  "Finder_layout_discarded": true,
  "old_view_restorable": false,
  "knowledge_or_backup_content_authorized": false
}
```

platform的`finder_view_discard`是null。不能把`.DS_Store`可重新生成
解释为旧Finder布局可恢复；Root明确接受丢弃的是这17目录布局元数据。
知识source目录中的这个隐藏文件可移除，不表示知识原文可以删除。
备份目录的这个隐藏文件可移除，不表示备份ZIP可以删除。
两授权的原子保证要求、Host Memory写入、Runtime写入字段全部false。

```bash
python3 -I -S -B "$remainder_tool" apply \
  --plan '<Root冻结plan绝对路径>' \
  --plan-sha256 '<plan原bytes SHA>' \
  --user-authority '<Root-user批准原件绝对路径>' \
  --user-sha256 '<Root-user原bytes SHA>' \
  --platform-authority '<独立platform许可原件绝对路径>' \
  --platform-sha256 '<platform原bytes SHA>'
```

Root才执行生产命令。候选测试凭据只绑定新建synthetic root，不能作为
真实项目批准。Rootprotected metadata绑定20个既定真实文件：直接相邻
非隐藏文档/图片、两Python源、Queue及两备份ZIP。Root做外层实际前后
SHA核验；工具只核metadata原件及绑定，不每次读取知识正文或大ZIP，
不声称全量knowledge或G01-G15新验收。

## 逐变更校验和停止

沿用0fb工具成熟逻辑：每次变更前重新读取所有批准及期限、plan原bytes
及摘要、工具/旧0fb/Canonical只读helper pins、四个Root原件、两直接源
inode与内容，全部剩余及保留条目、精确直接parent目录成员；无目标或
祖先FD保留时运行完整实时lsof，随后nofollow FD再次复核后精确basename
unlink或空目录rmdir。目录只绑定device/inode/mode；文件仍single-link、
类型/inode/mode/size/完整SHA绑定。没有递归删除、rename、quarantine、
恢复、通用apply或自动续跑。

每个剩余DSStore要求精确文件名、regular、single-link、原SHA及实际前
八字节`0000000142756431`；已打开待删FD在最后unlink前再次读header并
复核全内容。两个剩余pyc实际前四字节必须`2b0e0d0a`，并持续匹配Root
七键证明及对应源绑定。Canonical/runtime根不能新增DSStore目标。

closed只接受lsof exit1且空stdout/stderr。明确open拒绝；未知状态、
不可用、超时、stderr或解析异常均拒绝。失败仍保留所有已得到的检测
path/time/status/method/exit及stdio证据。Root risk_acceptance与环境
environment_observation分开，后者不是锁、隔离或未来closed保证。

失败停止剩余项，回执精确保留已删前缀及删除前inode/SHA、未删后缀和
原因；已删不能回滚。竞争者rename或恢复原名冲突不会被工具覆盖。
missing不推断成功，重放前态拒绝。POSIX最后检查到unlink之间仍有有限
名称/inode竞态；不抵御恶意同机写者，不保证原子事务或失败全部保全。

## 验收

stdout、stderr与实际退出码/源码SHA回执按独立轮次prefix保存，旧失败
保留。真实CLI/live-lsof正例仅冻结synthetic根目录1个DSStore、2个精确pyc
和tools空目录；nested DS与其business原文保留，并重建fixture原件引用、
plan与授权。其余API边界测试仍覆盖nested DS，open状态明确synthetic。
真实nested DS的lsof p/f/n已观察为open并拒绝，记录独立保留；外部打开者
身份未知，不声称是工具自身，也不继续追PID或重复等待closed。生产没有
skip策略，真实17DS/20target及全部liveopen约束不变。各类证据分别
标注；测试通过不表示生产授权成立或真实20目标已经删除。
Trace Guard保留授权范围、三hold、Finder不可恢复和所有不确定性；
无独立措辞清理改写，B2=no-op。review/归独立CQO。
