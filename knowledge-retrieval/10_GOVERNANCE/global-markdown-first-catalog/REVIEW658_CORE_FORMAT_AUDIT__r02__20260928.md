# 658 项当前知识正文格式审计 r02 — 2026-09-28

- 负责人 PAISHU；以[现行队列 r03](REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__20260928.json)真 SHA `sha256:7d6476e77e670058344e1e08490941756c4a58467692977ec7af625c975bb8bf` 为导航。本版取代[旧格式审计](REVIEW658_CORE_FORMAT_AUDIT__20260928.json)的当前路径结论，旧审计仍作 r17 前态证据。
- 66 份来源行位限定的 review MD 已换版，按现行字节实测：直接来源 YAML 前缀 **491→425**，未命中前缀 **108→174**；既有安全 hold **59** 份在本审计不读正文。其余 **599** 份只是前缀检查，不等于隐私清除或整文整理通过。
- 全 658 review ID 与现行队列精确同集；只有 66 个当前 MD 路径/指纹发生变化，其余记录仍指向同一文件。正式状态、访问级别、来源与活动向量未因本次格式复核变化。
- 剩余 425 份直贴信号须按具体来源命题和安全边界治理；不能因为新卡未命中此模式就标为 active。

<!-- PAISHU_META updated_at=2026-09-28T23:46:54+08:00 last_verified_at=2026-09-28T23:46:54+08:00 authority_scope=project source_hash=sha256:7d6476e77e670058344e1e08490941756c4a58467692977ec7af625c975bb8bf freshness_status=current supersedes=REVIEW658_CORE_FORMAT_AUDIT__20260928.json superseded_by=none -->
