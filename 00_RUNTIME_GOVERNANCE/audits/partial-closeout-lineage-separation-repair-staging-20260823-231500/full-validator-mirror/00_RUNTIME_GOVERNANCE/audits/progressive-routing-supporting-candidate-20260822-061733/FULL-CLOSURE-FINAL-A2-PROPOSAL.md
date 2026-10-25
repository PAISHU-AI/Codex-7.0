# PAISHU 渐进式路由完整闭环最终 A2 冻结包

状态：`waiting_exact_phased_A2`  
Mutation authority：`false`  
当前执行：只读审查与隔离候选编译；未写 Portable、Live、Current 或 Queue。

## 最终判断

方案 1 的人工裁决已经收敛。Memory 与 Skill 均无剩余 `manual_check`，当前证据足以提出一个可执行的、分阶段 hash-bound A2；它仍不等于已经授权 mutation。实际执行必须从指定 fresh successor 的 STATUS/G01–G15 AUDIT 开始，重新确认所有 prehash，并在每个 Live/Current A2 阶段取得独立平台权限。

## 55 项 Memory 最终处置

- 49 项：`portable-existing-to-live-a2-candidate`
- 3 项：`reviewed-live-intake-to-portable-a1-then-live-a2`
- 3 项：`union-first-portable-aggregate-a1-then-live-a2`
- `manual_check=0`，privacy rejected=0。

完整逐项 path、source authority、privacy、unique-memory、reference、Portable/Live prehash 与 posthash 在 `MEMORY-UNION-FINAL-ALLOWLIST.json`；SHA-256 `ecd2dc5f599b3663e4bf0bd8bc0c6178708c8c1ef4a0b456aa6f88713df0197c`。

## Reviewed Memory candidates

- `reviewed-memory-candidates/MEMORY.candidate.md`：83 Task Groups；SHA-256 `d4302fb2c73e3c0579b0f986aeb0644a3c5240254a4326e226553f0724f81de2`。
- `reviewed-memory-candidates/memory_summary.candidate.md`：fresher reviewed expression + Portable-only reusable preservation；SHA-256 `345637288404636447adbb0db1c12d7a3c82b48180703b543baf22bf46afba88`。
- `reviewed-memory-candidates/raw_memories.candidate.md`：176 Threads；Portable 173 个 thread 全保留，加入 3 个 reviewed Live-only thread；`019fef66…` 同时保留完整 Portable historical block 和更新 current-primary supplement；SHA-256 `37543339eb5507f7f2864b112e607587694313918306859f1f60abe61688d2c2`。
- 三份 reviewed rollout candidates：SHA-256 分别为 `85a3c19c…fafa`、`d9048653…729a`、`39120ee7…3497`；均为重新提炼内容，不是 raw Live byte copy，也不包含 raw session 路径。
- `reviewed-memory-candidates/MEMORY-CANDIDATE-MANIFEST.json`：SHA-256 `2bff3b8c9a6ddfd3de0613c6d14cf81b6b2652afe67f34d8284b8a8df80a117b`。
- 七个正式 Memory candidate/manifest tree digest：`d23f0598c1cb2e288b23ea5ff3f940a8867990283971a954e99ea5e16eb394eb`。

## print-image-reconstruction Skill 审计

结论：`portable-first-personal-runtime-candidate`。

- 实际是 8 个文件、29,066 bytes；首个文件是 `MANIFEST.md`，不是早期 inventory 误写的 `MANIFEST.json`。
- Live、外部项目源和两个 v1.1.0 包逐文件一致；包 SHA-256 均为 `e234887457a14c5ca9c7d950b409759b7b4e1dbf3af51107a5906e3db7c12bdf`。
- 无脚本、symlink、provider、network call、runtime dependency、credential 或 file-mutation command。
- 路由只有 `PAISHU Source Route`；能力与 `scanned-document-reconstructor`、`gpt-image-2-poster-studio`、`paishu-content-file-design` 邻接但不重复。
- 用户提供教程的原件未入包；但未声明更广再分发许可。因此个人 Canonical Portable candidate 可接受，public/colleague redistribution 必须等待独立 rights review。
- Skill audit：`SKILL-AUDIT-PRINT-IMAGE-RECONSTRUCTION.json`。
- Portable promotion plan：`PRINT-IMAGE-RECONSTRUCTION-PORTABLE-PROMOTION-PLAN.json`；target digest `83719afdf984c24e5f36d9dffa678e2fd18ec744c8c5f34beb2d1935dec0a293`；plan digest `97e01bb6658a4475e53c4cc2fac76a1b11d595b396c3f361a9d1f081aac12ef7`。
- Reviewed eight-file candidate tree digest：`b52572a683065161a9284931f74fc2b1cc3c290a9244b91cbbc4d544df1be012`。

## 最终 exact target set

共 99 个目标：

- Portable Memory A1：6
- Portable Skill A1：8
- Manifest A2：14
- Live Runtime A2：10
- Live Memory A2：55
- Current A2：6

完整 target-set digest：`9693e2fe51f656a3c47abf28d24a7af3123b7e99fb14ef5f96b518a42d967f78`。  
完整 plan digest：`2283a551902b4b93b9eda27eb8aadbe12a27347995c15fbe9606f5615998f76d`。

机器提案：`FULL-CLOSURE-FINAL-A2-PROPOSAL.json`。

## 合法执行顺序与权限

1. 对 rev172 做 hash-bound supersede，以同一 Queue ID 创建提案指定的唯一 fresh successor；先完成 fresh STATUS 与严格七文件 G01–G15 AUDIT。
2. A1：提升 6 个 reviewed Memory candidate 和 8 个 reviewed Skill candidate 到 Canonical Portable；只做 Portable-first。
3. A2：按当前 catalog 对 14 个 Manifest 目标执行一次精确 refresh。
4. A2 + HOME 平台权限：同步 10 个 Live Runtime 和 55 个 Live Memory 精确目标；Skill Live tree 已同 hash，不重复写。
5. 独立 post-audit、fresh-session Registry discovery、post-fresh Memory settlement；`runtime-version.json` 保持不变，Registry 仍为 Shadow-only。
6. A2 + Current replacement 权限：只重建六个 Current 交付面。
7. 执行 runtime parity、restore dry-run、freshness、checksum、full release 与 Queue closeout。

Manifest sequencing 遵循当前 catalog 的 `Portable-first -> Manifest refresh -> Live sync`。若 Live sync 后的 freshness gate 要求第二次 refresh，必须停下并冻结当时新的 14-target prehash/A2；不得复用本提案中的 refresh authority。

## 停止条件

Queue、catalog、capability registry、engine、Audit lineage、source hash、target prehash、target-set digest、plan digest 或 freshness 任一漂移；出现未解决 privacy/unique/reference/provenance/license/overlap；`installed-by-route` 出现；Registry 被改成生产依赖；要求公开/同事包再分发 Skill；或需要 delete/install/provider/publish/permission change/restore apply 时，立即停止。

## 唯一推荐授权句

> 我批准按 FULL-CLOSURE-FINAL-A2-PROPOSAL 的分阶段边界继续同一 Queue lineage：绑定 predecessor Queue queue-6b1f72a1c5752c433a764046 rev172 SHA-256 8eb7b8ddaf886aad29f4dd5e5a36b0b5383fd41f7e593a4c7c6c0f1a5a289b29、完整 target-set digest 9693e2fe51f656a3c47abf28d24a7af3123b7e99fb14ef5f96b518a42d967f78、plan digest 2283a551902b4b93b9eda27eb8aadbe12a27347995c15fbe9606f5615998f76d；先创建提案指定的唯一 fresh successor 并完成 fresh STATUS/G01-G15 AUDIT 与全部 prehash 复验，再依次执行 14 个 Portable-first Memory/Skill A1 targets、14 个 manifest A2 targets、65 个 Live A2 targets 和 6 个 Current A2 targets；每个 A2 阶段仍需适用平台权限，任一 Queue/catalog/registry/engine/source/target/prehash/digest/freshness 漂移即授权失效；不得删除、安装、调用 provider、发布、改权限、执行 restore apply 或把 print-image-reconstruction 纳入 public/colleague redistribution。

## Validation

- 99 个 source/prehash/absence condition 校验通过。
- Full target-set、Full plan、Skill target-set、Skill plan digest 均重新计算一致。
- 17 个 reviewed Memory/Skill candidate 文件按 durable-memory secret patterns 扫描，0 hits。
- 指定 successor Queue、fresh audit、post-audit 路径均保持 absent。
- Portable、Live、Current、runtime-version 和 Queue 没有被本轮修改；没有 lease。
