# 许可来源补证与内部 Current 验收 — G 批

当前结论：PARTIAL。Source、Live 与内部 Current 的限定资产范围通过验收；
原生 required7 中六项成功，发布任务失败且达到 1/1 尝试上限。
全局阶段估算保持 70%，global accepted=false，未对外发布。

## 已实际完成

- 审查15项完整来源树，4项限定来源证据获独立接受并落地：
  netlify-deploy、screenshot、security-threat-model、gsap-react。
  原26个官方文件逐字节一致；原 Apache/MIT 与 GreenSock 版权保留。
  新增 PAISHU 2026 MIT 只覆盖新增记录文字。
- 补齐 fflate 0.8.1、iobuffer 5.4.0、fast-png 6.4.0 三份完整 MIT notice。
  固定 lock、NPM SHA512 SRI、14项 sourcesContent 与官方 tar 成员吻合。
  paishu-editable-html-generator 整体仍为 manual-review-required。
- Source9、Snapshot1、Live9 已真实应用并逐目标接受；派生14项原生事务已完成，
  其中2项内容变化，其余保持原字节。无额外输出、回滚或历史删除。
- 来源清单338项：206 manual-review-required，73 license-recorded-review-before-sharing，
  59 reviewed-license-and-attribution。上述分类不是整包公开分发许可。
- Source953验证退出0，35/35路由、8/8治理用例通过；该输出未给出skip count。
  不能把静态验证升级为全部真实工作流、匿名语义调用或后台模型身份验收。

## 内部 Current

六件永久交付物已一次实际构建和原生结算，精确目录不保留旧版包。

- ZIP：`输出/资产包工作区/Current/PAISHU-Codex-Current.zip`
- SHA-256：`9b05f76680f5298e1dc0767de0644bf4d6644426cf0c420f2d7e696e3f4bf56b`
- 大小：481576820 bytes；成员：11880。
- Root完整CRC、唯一NFC/casefold名字、相对路径、无符号链接、三份侧车均通过。
- 24个关键Source文件按真实canonical v3 project_bytes及品牌投影逐字节匹配。
  首次直接比较SourceReview原始JSON字节失败；它是生成器重序列化，
  decoded内容相同。原失败保留，未修复包、未重复构建或CRC。
- 包内Memory只有CURRENT_PACKAGE_RUNTIME.md；没有恢复或分发完整Host Memory。
- 实际恢复验证：code/Skills/Agents/runtime-prompt通过，memory_restored=false。
- Current freshness和checksum已原生通过；未授予外部分发、服务账号或商标权。

## 原生队列与发布失败

唯一G队列：`queue-20261004-residual-license-host-successor-g.json`。
queue_id：`queue-b4338a1fc282c8e06cd840f1`。
当前revision188：51 SUCCEEDED、39 MANUAL_CHECK、4 SKIPPED、1 FAILED、7 BLOCKED。
无READY、RUNNING、WAITING_APPROVAL或活动租约。

六项原生成功：Current构建、runtime parity、registry discovery、restore、
package freshness、checksum。VERIFY-RELEASE真实exit1，attempts=1/max_attempts=1；
七项依赖收尾任务未执行。不改预算、不改失败、不伪造RUNNING租约。

发布调用漏传内部source-selection三个环境键，进入默认来源审查。
已实际focused复核：default check exit1，具体拦截为
web-design-guidelines attribution-without-license；exact内部a802 check exit0，
raw source review仍false，rights_granted=false，redistribution_authorized=false。
此前“206 manual必然直接拦截”的推断不作为根因证据。
补齐参数后的单次完整诊断真实exit1，耗时225.383秒，
ValueError: release_profile_queue_scope_invalid。
队列已处于CLOSEOUT，不能伪造VERIFY/RUNNING以绕过原生状态门。
Queue前后SHA均为3f61f75c22cbdadcf2e21b0895e474d80edbfb88f948328957404e62b9994286；
诊断不是native retry，没有更改预算或资产，也未取得发布门通过。
独立诊断receipt：G-RELEASE-CORRECTED-ENV-FINAL-DIAGNOSTIC-RECEIPT.json，
SHA-256：70fbf2df554e88ea3f2e0c8ab19fdcebd36d18b777de6c23f7b1065221836d68。

保留的失败还包括后置报告首次缺两条Finding ID；Primary补齐精确两条ID后，
按原2次预算真实retry通过。原stdout/stderr、首次失败、修复与新结果均保留。
Source953、派生14与Current构建没有因此重复执行。

## 四项原始剩余问题

1. 完整分发许可：本批新增4项限定来源验收和3份组件notice。
   历史213项没有追溯获得授权。四项格式差异仍需改动声明条件；
   Figma特定条款、Vercel完整许可、局部安全适配权属、PptxGenJS/JSZip内层映射、
   Joseph Myers、wrapper、avatar/QR/hero等未接受。未知来源不得改成PAISHU MIT。
2. Host Memory：325 Portable/173 Live，230原始差异，raw_memory_parity=false。
   G前后观察快照相同，但相对旧F epoch已变化；未改旧settlement以隐藏漂移。
   本机公开CLI stable314/104 RPC、experimental440/167 RPC导出已核实；
   memory/status只提供聚合状态，memory/reset及memoryMode也不是精确原字节对账。
   Host Memory始终observe-only，本批零正文写入。
3. Agent与隐私：36个注册文件Source/Live逐字节相同，Host公开支持18名称；
   本G仅新增fresh Eyes命名观察。旧F17有限职责与1边界样本保持历史范围，
   不改称全部18的本G完整工作流。不证明匿名选择、执行后台、外部OAuth资源授权
   或全局隐私。现有公开工具/模式字段未提供所需逐调用backend attestation。
4. 外部六件临时产物：前批已有实际处置证据，本G没有重复删除或扩大清理。

selected code parity通过；Quark536运行态项只看metadata、没有读正文，
3个既有目录mode差异保留，raw disk parity仍false。

## 后续续行边界

完整发布诊断只读，原native Release预算1/1已耗尽。
受支持的retry API按该预算拒绝续试；不得把post7的2次预算冒用于Release。
下一次原生推进须先冻结受支持的同ID续行方案、当前Source与Memory绑定、
精确对象和实际调用环境；当前没有把独立诊断转成原生成功的已验证接口。
对外发布须取得适用来源授权，Host精确Memory及后台身份须宿主提供相应能力。

交付收据、独立接受、失败、命令与来源记录均留在本审计目录。
本批交付closeout仅允许一份mutation_authority=false项目proposal和只读残留报告。
不写全局记忆，不启动后台任务，不把残留候选当作删除授权。

## 交付closeout实证

项目hook仅执行一次，exit0；生成一份0600、mutation_authority=false proposal。
只读残留报告列50候选，未删除、未同步Host或Portable/Live Memory。
11个精确保护文件的前后哈希相同（包括Source/Live引擎、清单、snapshot、Queue和Current6）。
Root收据：ROOT-G-POST-DELIVERY-CLOSEOUT-RECEIPT.json；
SHA-256：dc2a3cabbaae340c9babd0fc81c51f5b0f1486ad72f6066f1d3f6f8e86c742dd。
项目proposal：memory_staging/post-delivery/20261004-032632-530165-G许可补证与内部包限定交付-20261004.md。
Primary最终证据包2709ab86c6750121156559888893e3a0b2088e447cec9c392715d61bf0c33981
已由Root核对七门状态、尝试预算、收据哈希及G15两项真实结算。

<!-- PAISHU_META updated_at=2026-10-03T19:27:54.058413+00:00 last_verified_at=2026-10-03T19:27:54.058413+00:00 authority_scope=project-audit source_hash=sha256:425c45b5499eb58aa3c89e16c41c82a6c215d478e33336dfbf8bee52ef6cc78e freshness_status=current supersedes=none superseded_by=none -->
