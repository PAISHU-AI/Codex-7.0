# 剩余治理问题与内部 Current 验收结果

截至本轮最终验收，唯一原生队列 revision 199，状态 PARTIAL / CLOSEOUT，
没有 READY、RUNNING、WAITING_APPROVAL 或 FAILED 任务。
原生 closeout 为 MANUAL_CHECK；全局未知项没有被改成通过。

本轮真正完成的修复与验证：

- G07 历史生命周期 snapshot：仅 yonghu 条目 hash 与 updatedAt 变化，
  其余 337 条保留。Canonical Source 与 Live 镜像实际同 SHA
  `4f5e09fd3e5cae0c7afcddb9ebd0c6cb2855d21084545daab0d83e1000bfdfec`。
  原生 Canonical 生命周期检查 338 active、changed/added/removed/suspicious 全空。
- G13 本机隐私权限：Root 在独立平台许可下，将 sessions 与 archived_sessions
  两个根目录 0755→0700。2474 文件正文、文件模式均未修改。
  这证明非特权 POSIX 用户遍历防护，不证明所有隐私场景安全。
- G11 两次受限真实 Custom Agent fixture 读取已有 Root 独立接受。
  只证明这两个任务的实际调用；backend 型号未知，当前 roster 变化另有记录。
- 唯一顺序后继完成必要 exact14 派生刷新。实际 2 changed / 12 same：
  runtime-governance-manifest 与 memories-manifest；后者仅 proposal 455→456。
  Source 代码、Engine、Catalog、校验阈值未改，Host Memory 没有写入。
- 新 SourceSelection、Root V8 envelope、零变化 memory settlement、exact6 A2
  和独立平台许可分别绑定。Current 唯一新包真实替换完成，交付面恰六件。
  ZIP SHA `aee0da1c37018f93f5cf4ff72aa561f84f1d4ce97707f819e2bed129c0cc41c9`，
  481474583 bytes，11835 members，CRC、无重复、338 Skills、snapshot4f、
  七项投影、三份 checksum sidecars 均经过 Root 独立实际验收。
- 原生 BUILD、Parity、Freshness、Checksum、Restore、Release、FinalStatus 全部成功。
  Restore attempt1/max2，scope 338 Skills / 18 Agents / 11 Agent Skills；
  memory_restored=false、整体 raw audit=false 诚实保留。
  完整 Release attempt1/max1、exit0，真实 outer stdout 32592 bytes，
  stderr 753 bytes，与原生 evidence 匹配。测试953为950通过与3既有skip，
  不称953逐项全部通过。
- 两个去敏 AUDIT/REMEDIATE repetition 事件实际各记录一次，3/2 query 候选0。
  SQLite 状态属于受批执行状态，不是 Host Memory。路线 knowledge-only，
  未安装、升级或后台触发任何 Skill/Agent。

严格审计的范围与边界：

前 audit-20261001-093000 与后 audit-20261001-093001 均为独立七件套，
覆盖 G01–G15，25371 inventory records；后审计63 evidence、8 findings，
strict errors[] / overall risky。后审计冻结时 G15 prebuild open，七条 manual。
该历史快照没有倒改；后来真实 Current 构建与完整验证通过由独立回执补充。
记录数量不等于全域语义覆盖率。

残余事实与可执行下一步：

- G05：213 受限项中194缺适用整个 Skill 的权利/许可事实；已有逐项 owner
  补证 packet，没有发送给外部。只能从准确来源、版本、作者/权利方获得证明后
  再审外部分发；本轮包限本机内部使用，未授公开或 Mac/Win 对外发布。
- G08：325 Portable / 174 Live，226 path differences（21共同路径内容不同、
  27 Live-only、178 Portable-only）；当前与 before/after metadata 快照稳定。
  需平台支持的所有权结算及明确事实选择才能解决，不能由报告代替 raw parity。
- G11：真实两次 fixture 调用不证明全部角色、隐式语义路由或 backend 型号。
  如需要全量行为证明，另给具体 bounded 输入与验收矩阵；不重复创建观测任务。
- G12：本机 automations0、40 launch 定义、本用户无 crontab、585 launchctl
  services 已观察；外部账户/远端计划仍未知，需要相应支持接口或 owner 事实。
- G13：两根权限已修；其他隐私场景仍受观察范围限制，不扩大读取私有正文。
- UI 与其他外部验证：当前客户端实际可见性、未知外部能力保持 manual。
  renderer fragment 的生成不能证明 native client 已显示。

必须保留的执行事故：

初始固定 memory collector 解析到 Live 根，可能读取私有 runtime 文件；
没有逐系统调用 trace，不能声称所有21个 collector 私有正文读取为0。
原始事件/流与 incident 保留。Primary 后续只对 exact Canonical Node argv
冻结 child CODEX_HOME 修复，实际 Canonical 补验与后审计入口另有独立验收。
没有改原生谓词、伪造历史成功或删除失败证据。

本轮收尾：原生队列已收口；Root 独占最终独立验收及一次 project-only
proposal closeout。Primary 没有重复 generic hook，没有删除 residue，
没有在最终构建后修改被包捕获的 Source 状态文件。
