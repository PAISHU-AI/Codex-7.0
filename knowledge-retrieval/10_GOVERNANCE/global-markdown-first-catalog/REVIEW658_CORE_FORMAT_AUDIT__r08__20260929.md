# 658 项当前知识正文格式审计 r08 — 2026-09-29

- 负责人 PAISHU；以[现行队列 r09](REVIEW658_SINGLE_PASS_TASK_QUEUE__r09__20260929.json)真 SHA `sha256:0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a` 为导航。旧 r07 审计保留为历史前态。
- 按现行字节实测：直接 SOURCE YAML 前缀 **235→227**；未命中 **364→372**；既有安全 hold **59** 份不读正文。
- 精确 8 个当前 MD 路径/哈希发生变化；其余 650 个 review 路径/哈希未变。未命中前缀不等于整文、隐私、权利或现时适用性通过。
- 正式状态、访问级别、SOURCE、活动向量未因本次格式复核变化。剩余 227 份直贴信号待具体来源与风险治理。

<!-- PAISHU_META updated_at=2026-09-29T21:15:02+08:00 last_verified_at=2026-09-29T21:15:02+08:00 authority_scope=project source_hash=sha256:0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a freshness_status=current supersedes=REVIEW658_CORE_FORMAT_AUDIT__r07__20260929.json superseded_by=none -->
