# 自动剪辑 Skill 已验证

- 日期：2026-07-12
- 事实：已创建 `auto-video-editing` skill，定位为 ChatCut + FFmpeg 的自动剪辑编排层。
- portable canonical：`/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/skills/auto-video-editing/`
- live mirror：`/Users/hinchamtsang/.codex/skills/auto-video-editing/`
- 能力边界：负责需求解析、素材导入编排、高光/节奏规划、ChatCut 可编辑时间线、结构与视觉验证、导出交付；不替代 ChatCut 的 asset-import、transcription、export、verification 等底层 skills。
- 验证：`scripts/audit_portable_runtime.py` 通过；frontmatter 无错误；active route 为唯一 `PAISHU Source Route`；portable/live skill parity 为 true。
- 复用规则：用户提出自动剪辑、访谈高光、短视频粗剪、字幕与多版本输出时，优先使用 `$auto-video-editing`；最终剪辑优先保留 ChatCut 可编辑时间线，FFmpeg 只用于本地技术检查或用户明确要求的本地压平输出。
