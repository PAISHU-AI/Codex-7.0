# 本地命令行契约

## 能力与环境
程序：`scripts/trace_guard.py`。Python 3.10+、仅标准库，无网络/模型/凭据调用。输入是用户授权范围内的现有目录；单段文本或单文件可由宿主放入独立工作目录，不能为了扫描而复制无关私人资料。
快照覆盖常规文件、空目录和普通权限位；遇到符号链接、硬链接、特殊文件/权限、大小写或Unicode规范化冲突即阻断，不静默略过。单次最多10,000文件、10,000目录，文件内容合计不超过256MiB。这些是资源上限，不是语义安全阈值。
源与候选必须是可信且没有其他进程同时写入的工作区。程序进行重复指纹核对，但不是对抗恶意同机并发的事务隔离。所有者、ACL、扩展属性和文件时间不纳入快照，不宣称这些元数据无损。

## 六个命令
| 命令 | 参数 | 行为 |
|---|---|---|
| snapshot | `--root DIR [--out FILE]` | 生成文件sha256、大小、权限与目录清单及snapshot_id，不修改输入 |
| scan | `--root DIR [--out FILE]` | 只对支持的文本寻找候选；其他文件列unscanned_files；零命中不证明无痕迹 |
| compare | `--baseline JSON --candidate DIR [--out FILE]` | 与快照比较文件集合、字节、模式和目录；有差异标changed_review_required，不判语义 |
| preview | `--root DIR --baseline JSON --scope JSON --plan JSON [--out FILE]` | 验证基线/范围/补丁并返回差异；允许语义复核not_run，但不写候选 |
| apply | 同preview并加`--dest DIR` | 要求逐条语义复核已有真实passed声明；只在尚不存在的新目录写候选，检查后返回 |
| verify | 同preview并加`--candidate DIR` | 核对候选必须等于精确执行计划的结果，范围外字节/成员/目录/权限不得变 |

省略`--out`时结果写stdout；指定报告路径必须在源与候选目录之外且尚不存在。结果为UTF-8 JSON，退出0表示该命令完成，2表示门禁/输入/不支持条件阻断，3表示其他受控I/O或格式失败。`scan`退出0不是清理通过；`compare`退出0也不代表没有差异，需要查看status。`apply`为空计划时no_change，不创建目录。
只对`.md/.txt/.rst/.adoc`且可完整UTF-8解码、无NUL的内容执行字节补丁；原BOM/CRLF等只要不在批准区间内就逐字节保持。其他后缀必须走原生适配，脚本不会偷偷改文件扩展名。

## baseline格式
由snapshot命令生成，不手工伪造。包含schema_version="1.0"、files映射（sha256/size/mode）、directories、directory_modes和snapshot_id。snapshot_id是其余字段按UTF-8、键排序、紧凑JSON计算的SHA-256；源内容变化使计划失效。

## scope格式
参考`assets/example-scope.json`，实际任务重新建立：
- schema_version：固定"1.0"。
- baseline_id：对应B1快照的snapshot_id。
- purpose：固定"trace_cleanup"。
- authorization_ref：可回溯的用户/主任务授权说明，不是能够验证用户身份的签名。
- windows：允许修改的窗口，每项为path/start/end；相对路径、UTF-8字节下标、半开区间[start,end)。窗口对应实际已审查片段，不开放整个工作目录。
- protected：同样格式的绝对保护区，任何补丁相交即阻断。
- preserve_tokens：明确需要原样保留的文本及数量，字段path/text/count；程序核对B1与B2计数。仅用于辅助，不以计数证明位置/作用/语义正确。
- limits：max_files、max_edits、max_replaced_bytes、max_output_growth_bytes，均为非负整数；布尔值不当整数。由当前许可范围确定，不为通过而扩大。
没有其他隐式allow_all或force字段。文件增加、删除、移动和改名不属于该补丁程序的能力。

## plan格式
参考`assets/example-plan.json`：schema_version="1.0"、baseline_id、scope_sha256和edits。
scope_sha256使用脚本digest_json(scope)的同一JSON规则；绑定范围内容但不是授权身份验证。scope变动需要重新审查与绑定，不能自行改大限制后称原授权仍有效。
每项edit包含id/path/start/end/before/after/disposition/reason/review。
- id唯一；path是安全相对路径；start/end以B1原始字节计算，多个修改均使用B1坐标，不能用前一步修改后的偏移。
- before必须与对应原字节完全相符；片段非空，start<end；after使用UTF-8，before与after相同应删去这条无效计划项。
- disposition为formalize或remove_process_only；after为空时必须是后者，且只允许纯过程信息。理由必须具体。
- review包含status、basis、preserved。status为not_run或passed；basis记录真实语义审查依据；preserved必须包含intent/facts/modality/scope/exceptions/structure六项。
unknown字段、重叠片段、字符边界切断、过期基线、范围外补丁、保护区交叉和预算越界均阻断。

## 语义审查不可由JSON伪造
填写review.status=passed不是做完了语义审查；必须先看原文、候选与有效上下文。程序只能确认该字段已声明并核对机械约束，不会因此输出“语义已证明”。候选输出的semantic_status仍是not_independently_verified。
程序也不能阻止有写权限的人同时篡改基线/范围/计划；宿主须在任务级保持授权和证据不可静默替换。

## 验证范围
verify直接构建按批准补丁应得到的完整结果，再比较候选快照，捕获没有写进计划的改动。快照和精确替换不检查Markdown是否排版正确、URL是否可访问或业务规则是否等价；主流程还要执行G5/G6。
preview的diff用于人/代理阅读。真实约束以字节区间、原文和快照为准，不能凭diff行数相近代替保留验证。

## 输出与回滚
apply只写独占创建的新目录；全部预检先完成，不覆盖B1，不覆盖已经存在的B2。写入失败尝试删除自己创建的候选；这不是全局原子发布，可能留下需处理的失败目录。只有返回candidate_written并完成任务需要的语义/格式门后才可交付。
默认不修改skill自身版本；版本变更由主任务发行规则决定，不作为清理的必需动作。输出目录、scope/plan、日志及报告不要放进被清理原件或正式安装目录。
