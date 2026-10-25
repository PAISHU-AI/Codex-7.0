thread_id: 019f23b4-8170-7c23-93f2-1f496a01b298
updated_at: 2026-07-07T17:55:54+00:00
rollout_path: /Users/hinchamtsang/.codex/sessions/2026/07/03/rollout-2026-07-03T00-41-00-019f23b4-8170-7c23-93f2-1f496a01b298.jsonl
cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE 

# 安装 `gpt-image-2-ppt-expert` skill 并同步便携源、路由与记忆

Rollout context: 用户上传了 `gpt-image-2-ppt-expert.zip`（桌面路径），要求“安装这个skill”。本次实际执行遵循了之前已建立的长期规则：先把原始包保存到 `GPT Codex PAISHU HONE` 的便携源，再从项目副本安装到 live `$HOME/.codex/skills`，同时同步 portable mirror、路由索引、治理 manifests 和交付记忆。过程中发现并记录了一个既有的 live/portable 漂移，但它不是本次安装造成的。

## Task 1: Install `gpt-image-2-ppt-expert`

Outcome: success

Preference signals:
- 用户前置要求是“先把这个 zip 保存进 `GPT Codex PAISHU HONE` 的便携源目录，再从项目副本安装到 `$CODEX_HOME/skills`，不直接从桌面临时路径安装” -> 以后收到拖入/上传的 `.skill`，默认先落盘到项目便携源，再安装，而不是直接从 Downloads/Desktop/聊天附件安装。
- 用户随后明确要求“以后我拖进来的skill，你需要保存在‘GPT Codex PAISHU HONE’然后再安装，这个你也要保存在长记忆中” -> 这是一条跨会话长期偏好，应该默认记住为 skill 导入流程。
- 用户这次给出的是一个 PPT/deck 相关 skill（`gpt-image-2-ppt-expert`）-> 以后遇到 deck / PPT / GPT-image-2 视觉脚本类 skill，优先放入 Office / Creative Route 并更新相应路由表。

Key steps:
- 先把桌面 zip 保存到 `office-creative-skills/gpt-image-2-ppt-expert.skill`，作为便携源。
- 解包到 `skill_staging/` 做只读审查，确认 `SKILL.md`、`agents/openai.yaml` 和 `references/` 结构正常。
- 跑 `scripts/audit_skill_lifecycle.py`，本 skill 本身通过，`0 blocking / 0 warning`。
- 安装到 live `/Users/hinchamtsang/.codex/skills/gpt-image-2-ppt-expert`，并同步到 `portable-runtime/.codex/skills/gpt-image-2-ppt-expert`。
- 更新 Office / Creative 路由索引，把 `gpt-image-2-ppt-expert` 加入 PPT / decks 入口。
- 刷新 `generate_skill_source_review.py`、`generate_runtime_governance_manifests.py` 和 post-delivery closeout，生成 live / portable / staged 记忆。

Failures and how to do differently:
- 一开始把保存文件和解压并行做了，导致一次临时的 `unzip: End-of-central-directory signature not found` 假报错；重试后通过 `file` / `unzip -t` 证实是竞态，不是 zip 损坏。未来对新 skill 包应先完成复制再解压检查。
- `pwsh` 不可用，所以旧的 PowerShell 校验脚本无法直接跑；在这台机器上应优先用现成的 Python 审计脚本。
- `audit_portable_runtime.py` 暴露了既有 live/portable 漂移：live 212 skills、portable 141 skills、live memories 80、portable memories 74。这个漂移不是本次安装造成，但说明后续若要把 portable 变成“完整新鲜镜像”，需要单独整改，不要把它误判成本次 skill 安装问题。

Reusable knowledge:
- `.skill` 包里顶层目录名不一定等于最终安装名；本次安装的关键识别点是 `SKILL.md` frontmatter `name`，不是 zip 文件名或顶层目录名。
- 这个 skill 的 `SKILL.md` 声明它是“PPT/deck planning + GPT-image-2 visual art direction”，默认应归入 Office / Creative Route 的 PPT/deck 路由行。
- 本次安装后，live / portable / source 三处都应能找到 `gpt-image-2-ppt-expert/SKILL.md`，而且 source review 里会同时记录 `office-creative-skills/gpt-image-2-ppt-expert.skill` 与 `portable-runtime/.codex/skills/gpt-image-2-ppt-expert`。
- 运行时仍应以 `$HOME/.codex/skills/<skill-name>/SKILL.md` 为真正在用的安装目录；项目里的 `office-creative-skills/` 只作为便携源包。

References:
- [1] 便携源与导入偏好长期记忆：`/Users/hinchamtsang/.codex/memories/extensions/ad_hoc/notes/20260703-skill-import-portable-source.md`，其中明确写了“先保存到 `GPT Codex PAISHU HONE` 再安装”。
- [2] 本次交付记忆：`/Users/hinchamtsang/.codex/memories/extensions/ad_hoc/notes/20260708-015440-安装-gpt-image-2-ppt-expert-skill.md`，以及对应 staged 记忆 `memory_staging/post-delivery/20260708-015440-安装-gpt-image-2-ppt-expert-skill.md`。
- [3] 安装成功的直接证据：`
  - `source_live_portable_ok`
  - `audit_skill_lifecycle.py` 对单 skill 返回 `ok: true, blocking_count: 0, warning_count: 0`
  - `audit_portable_runtime.py` 里 `gpt_image_2_skill: true`
- [4] 路由与 source review 已刷新：`00_RUNTIME_GOVERNANCE/manifests/installed-skills-manifest.md`、`00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md`。
- [5] 便携源与 live 安装路径：`office-creative-skills/gpt-image-2-ppt-expert.skill`、`/Users/hinchamtsang/.codex/skills/gpt-image-2-ppt-expert/SKILL.md`、`portable-runtime/.codex/skills/gpt-image-2-ppt-expert/SKILL.md`。
