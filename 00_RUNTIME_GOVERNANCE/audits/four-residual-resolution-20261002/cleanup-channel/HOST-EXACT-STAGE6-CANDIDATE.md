# Host task-owned exact-stage6候选

该候选只写本audit，新阶段未修改旧assessment。一次性执行归属Root审核的Host/Primary，Cleaner永不执行。Root消息经Primary传达为候选方向，未伪造成Root A2或platform批准。本文件/计划/源码不是注册Cleaner API，也不改变P0-P4。

## 冻结事实

- 精确根一层名称等于既定六件，全部single-link regular且同设备；与旧冻结文件及根元数据一致。
- 只对/、/private、/private/tmp、精确根的三个已知KEEP名称做lstat，均不存在；无展开其他tmp。根/祖先路径与根内成员无recovery prefix。未扫描全局declared keep registry；无此调用者输入。
- lsof仅精确7路径、-Fpfnt，7个结果rc1/stdout空/stderr空=closed；证据是当次检查快照，不保证后续不再打开。
- 每个文件nlink1、non-symlink与根真实位于工作区外，排除本次观察时的Source/Current硬链接或符号链接别名；不据此声称语义内容非唯一、无引用或replacement已验。

## 与上层边界协调

current AGENT_RUNTIME和本Cleaner developer零写约束不变；candidate源码只是供Host/Primary审阅，不由Cleaner导入/调用/apply，不创建stage transaction。Root/Host必须读取其自身更高指令，若自身也有不可豁免零删除限制，则仍blocked。Root任务指令不能覆盖developer层禁止。

项目post-delivery-automation实际说CEO/build/restore不能替代fresh Cleaner SCAN；workflow §8要求fresh scan/exactplan。本次独立task-owned交易若被Root接受，须把最新明确project-local例外纳入精确A2而非暗中更名绕过。Root必须独立验证latest user authority和例外适用；文件内approved布尔不能制造授权。

候选执行器限定exact6 files+root，A2与platform两份独立证据绑planSHA/executorSHA/order，A2另含Host higher-contract可用、project-local例外、best-effort race接受及replacement/reference/unique-content清除。自行生成这些proof不等于授权，实际authority证据须Host先审。

执行器不run在本Agent。它全批lsof在保留target/ancestor fd前进行，不忽略当前PID；逐级nofollow打开后核ancestor identity+names、known markers、root membership及全file metadata/hash；每件再次closed/hash/name binding，再记before/after不可逆前缀。只有所有六件完成，核same-root绑定+empty后exact rmdir；无rename/rmtree/glob/recursive/resume/fallback。每步receipt JSONL fsync；syscall后receipt写失败保留attempted并要求人工核对，missing无commit receipt不推定success。

最终stat/hash→name-based unlink/rmdir竞态和检查后新打开的handle仍存在，必须Root精确接受best-effort模型；本候选未声称strict expected-inode删除。

## Source/Current影响与验收

一次性审计候选不需改Source/Live/Current注册接口，exact Source改动列表为空，Current无需因该candidate重建。若Root拒绝project-local例外则保留stage，不通过本candidate变通；若需长期能力，另冻结AGENT_RUNTIME.md、cleanup-safety-contract.md、Agent identity TOML、registered CLI/implementation/schema/tests及project governance/workflow对应prehash，走Canonical→Live→Current，而非本轮临时改Source。当前JSON保留实际相关11个Source hash及额外两流程文件hash。

本Agent仅做compile/AST静态验证；候选从未运行、未测fixture、未取得A2或platform证据。Primary需评审代码与实际调用链，再决定是否在自建独立temp fixture作必要验收。普通Cleaner scan未执行且不可声称scan-first已完成。

新阶段仅创建OBSERVATION、CANDIDATE.py、PLAN.json和本说明4件audit artifact；Source/Live/Current/Queue/Memory/目标stage0写，actual released allocated bytes0。
