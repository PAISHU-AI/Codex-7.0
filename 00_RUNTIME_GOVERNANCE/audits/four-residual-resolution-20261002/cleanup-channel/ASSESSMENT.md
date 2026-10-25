# Exact stage6 处置通道评估

结论：现行 Cleaner 通道不支持该六件的删除；物理 fd-relative unlink/rmdir 能力存在，不能把“注册 CLI 无入口”说成“操作系统没有能力”。本次为 CEO retained 的只读支持评估，未触发独立 CLEANER_SCOPE_V1、未生成 scan-report、未启动 apply。

六件及根与前轮已记录 device/inode/mode/uid/nlink/size/hash 完全一致；SHA 读取采用逐级 O_NOFOLLOW dirfd、O_NONBLOCK、fstat 与读后 name-binding 复核。不展开任何其他 tmp，不展示六件内容。当前 scope 只允许 stat/hash，因此 exact-six 目录成员、hold、引用和open-state仍unknown，不能声称全谓词已通过。

## 合同与源码

- Canonical Portable AGENT_RUNTIME §§2/6与本 Agent developer 边界：P0永远blocked零写、不得创建transaction/rename/unlink/rmdir；P1 preview-only，P3 report-only，P4 preserve。
- Canonical cleanup-safety-contract P0 matrix/authorization 段却描述recovery rename→unlink，并增加尚未授权的 pycache candidate；同一源树内存在真实合同冲突，不能以时间戳或API分支推翻更高执行边界。
- cleanup_engine.py逐part SHA绑定加载；part_06.main只注册scan/apply-p0/preview-p1。apply-p0调用没有传mutation_authority，part_05.apply_p0默认False并返回mutation_authority_required。
- part_05._delete_manifest含recovery rename和pycache direct unlink/rmdir。apply_approved_pycache_v1有真实whole-plan两阶段预检、hash/ancestor/member/open/receipt谓词，但限定.pyc和__pycache__且无stage6授权。不得改名或伪标签调用。
- build_current_package.main stage-only成功分支validate→return，无成功stage处置入口；其异常rmtree不可改造或调用为成功处置。
- 精确文件和函数范围及完整Source/Live SHA全部在CHANNEL-ASSESSMENT.json，Portable/Live相等情况按文件逐一记录。

## 最小一致化与Owner executor方案边界

当前本 Agent 可完成证据冻结和方案评估，不能自授权删除，也不能把通用A2/platform设为True绕过合同。Owner可向Root提出一次性、精确stage6交易合同候选；它必须明确是新的Owner executor授权，而非现有Cleaner、P0、pycache或builder capability。Root最新明确授权可处理project规则例外，但不能覆盖本Agent更高零删除限制；若选择该方案，由获授权的实际Owner执行面承担，不由本Cleaner实现或apply。

一次性候选必须绑定精确7路径（6文件+根）、Source/执行器SHA、plan digest、当前device/inode/mode/uid/nlink/size/hash/ancestor链、final_disposition和独立platform权限。必须先补齐封闭目录成员、无额外项、无hold/secret/active使用/unique memory/引用、外部open态明确closed、根同设备非mount等缺口；根本身rmdir须明确纳入审批，不能借普通P0子目标规则扩张。若保留严格conditional-inode-delete保证，macOS/Python仍blocked；若Root愿接受明确最佳努力name-based竞争窗口，需在该专用交易contract明确改变保证，不能伪称原保证成立。

安全实现候选限literal exact basenames、逐级nofollow retained dirfd、whole-batch预检后逐件重验+hash、exact os.unlink(name,dir_fd=rootfd)，只在全部文件成功并证明当前同inode根empty后os.rmdir(rootname,dir_fd=parentfd)。任何漂移即停，部分失败记录不可逆completed prefix与remaining suffix；恢复必须同plan+真实receipt；missing无receipt不推定成功。禁止rename、rmtree、recursive helper、glob、quarantine、临时seed或假pycache标签。即使紧邻stat→unlink也不能消除最终basename替换TOCTOU。

如果做一次性audit交易候选，可保持Canonical Source/Live/Current不变并只写本audit，不声称已有授权，也无需为提出方案重建Current。若选择将stage6通道作为长期Cleaner能力，需Canonical contract/runtime/identity与schema/registeredCLI/implementation/negative tests一致化，再独立Portable promotion、Live mirror/fresh discovery和Current重建验收；不能只改doc冒充可用入口。仅将cleanup-safety-contract陈旧P0文字修正为当前零写是另一项Source治理修改，不自动产生stage6能力，亦使相关Current freshness待重新验证。

本次Source/Live/Current/Queue/Memory/目标stage写入均0；仅创建本目录JSON与本Markdown。实际释放allocated bytes=0。此报告不是可执行cleanup plan，也未完成普通scan-first流程。
