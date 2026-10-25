# 658 review 全量剩余项 sweep：Primary 集成验收

- 验收时点：2026-09-26T17:58:21+08:00；Primary=CIO；只读治理证据，`mutation_authority=false`。
- r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、health r07 `d789d1fa2aa273ebd34faddaa1c202c4d2791f475454fe71025baf13d0a03b55`、总控 `0000547b062a7e9a9f6225c9f4e2c3f9d1e5ccdd7d4bc8afa10434c375042efb`、r02 `ddedcb7b070c55f1dc950ee88d31a2e8f89067a5ec4416a929c974cedd211e65` 前态逐字节匹配。
- health 分区 JSON `c032f5feaa0d9d84107d301bf84ad9436a73faa4172a299e21c5eba87002be97`，other 分区 JSON `f0684f0b40026c69484942f68b9f79ac6da6cb5613586ac4c4900b6aaa734a36`，高风险候选窄 QA（Primary 修复输入 SHA 后）`c587c49528c877dca3e2ea8e909050724044901310252fe99b9e499b84c4531f` 均逐字节核收；分区写面互斥。
- 最终 JSON `FULL_CORPUS_REMAINDER_SWEEP__20260926.json` SHA-256 `b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0`；配套 MD SHA-256 `0a8da0611e9f862a084db824133331bf374581549614aac7f00d3a68562ace18`。
- 独立核对：r08 review 658 唯一 = health 559 + other 99，交集 0；其他访问 73/25/1；658 MD 与 1036 SOURCE 关联当前真 SHA、已有报告输入 SHA 均匹配；r08 7 个索引/目录/投影前态哈希未漂移。
- 既有证据不降格：health 68 项已做有界审计，70 个代表主张外证 true、13 个一方版次 true、92 个权利风险已审；other 52+21 项有专项/波次有界报告，25 confidential 只本地元数据，1 public 只格式时间。缺一方原表/整文权利/Owner 接受时均保持 hold。
- 可执行正式动作 0；签到表六写目标当前真 SHA 已在配套报告/JSON 单列，但旧计划至少三前态漂移，仍缺外部可恢复备份、PAISHU 精确 A2 和平台权限。唯一 public 记忆卡另做本地私密 Owner 核查，不预选 internal/restricted 降权。五政策/八 PDF mismatch 也仅 proposal-only；不改正式知识/索引/访问/向量。
- 初次 QA 子报告错抄 r07 SHA，由 Primary 直接修正，修后 QA 真 SHA 如上；没有以错误子报告通过验收。
- 最终文件落盘后只读复验：Markdown-first `ok=true`、80 资产/853 SOURCE/782 Markdown/320 索引、`errors=[]`；知识 Skill 闭环 `ok=true`、`errors=[]`；在线 G10 `audit_mode=read_only`、0 Finding、0 mutation、活动 80/80、`changed_documents=missing_documents=enabled_extras=0`。五政策候选预检也只读重跑：`ok=true`、`execution_ready=false`、`mutation_authority=false`，没有执行正式切换。

<!-- PAISHU_META created_at=2026-09-26T17:58:21+08:00 updated_at=2026-09-26T17:58:21+08:00 last_verified_at=2026-09-26T17:58:21+08:00 authority_scope=project-governance-evidence source_hash=sha256:b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0 freshness_status=current supersedes=none superseded_by=none -->
