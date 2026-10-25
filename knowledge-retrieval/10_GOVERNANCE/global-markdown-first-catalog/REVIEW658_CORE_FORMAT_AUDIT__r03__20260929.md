# 658 项当前知识正文格式审计 r03 — 2026-09-29

- 负责人 PAISHU；以[现行队列 r04](REVIEW658_SINGLE_PASS_TASK_QUEUE__r04__20260929.json)真 SHA `sha256:ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168` 为导航。旧 r02 审计保留为历史前态。
- 按现行字节实测：直接 SOURCE YAML 前缀 **425→375**；未命中 **174→224**；既有安全 hold **59** 份不读正文。
- 精确 50 个当前 MD 路径/哈希发生变化；其余 608 个 review 路径/哈希未变。未命中前缀不等于整文、隐私、权利或现时适用性通过。
- 正式状态、访问级别、SOURCE、活动向量未因本次格式复核变化。剩余 375 份直贴信号待具体来源与风险治理。

<!-- PAISHU_META updated_at=2026-09-29T00:05:24+08:00 last_verified_at=2026-09-29T00:05:24+08:00 authority_scope=project source_hash=sha256:ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168 freshness_status=current supersedes=REVIEW658_CORE_FORMAT_AUDIT__r02__20260928.json superseded_by=none -->
