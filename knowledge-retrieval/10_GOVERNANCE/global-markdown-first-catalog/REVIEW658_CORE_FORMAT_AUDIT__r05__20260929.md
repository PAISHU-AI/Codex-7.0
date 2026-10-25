# 658 项当前知识正文格式审计 r05 — 2026-09-29

- 负责人 PAISHU；以[现行队列 r06](REVIEW658_SINGLE_PASS_TASK_QUEUE__r06__20260929.json)真 SHA `sha256:30e4e4344f0553fa27a730823d8a691d170d0d065f9ead352c14f46bac921763` 为导航。旧 r04 审计保留为历史前态。
- 按现行字节实测：直接 SOURCE YAML 前缀 **276→248**；未命中 **323→351**；既有安全 hold **59** 份不读正文。
- 精确 28 个当前 MD 路径/哈希发生变化；其余 630 个 review 路径/哈希未变。未命中前缀不等于整文、隐私、权利或现时适用性通过。
- 正式状态、访问级别、SOURCE、活动向量未因本次格式复核变化。剩余 248 份直贴信号待具体来源与风险治理。

<!-- PAISHU_META updated_at=2026-09-29T01:05:55+08:00 last_verified_at=2026-09-29T01:05:55+08:00 authority_scope=project source_hash=sha256:30e4e4344f0553fa27a730823d8a691d170d0d065f9ead352c14f46bac921763 freshness_status=current supersedes=REVIEW658_CORE_FORMAT_AUDIT__r04__20260929.json superseded_by=none -->
