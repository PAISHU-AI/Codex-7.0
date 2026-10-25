# Codex HONE 同事白标安装包（Windows）

此包是安装时白标衍生包。安装脚本会先询问姓名或品牌名，再把 `<UserName>`、固定结尾和角色显示名写入目标项目副本，并把包内 portable runtime 安装到当前用户的 Codex runtime 镜像。

## 安装

解压后在本目录运行：

```bash
powershell -ExecutionPolicy Bypass -File .\install_windows.ps1
```

目标目录：

```text
D:\GPT Codex <UserName> HONE
```

## 角色命名

- 快速模式：使用内置通用角色名，例如 `小灵（任务入口与路由专家）`、`总控官（任务编排与交付专家）`、`规则官（运行时治理专家）`。
- 高级模式：逐个输入每个角色的显示名，职责括号保持不变。

## 边界

- 安装脚本会创建项目落盘文件夹、替换白标占位符，并写入当前用户的 Codex runtime 镜像。
- Runtime 写入目标为当前用户的 `.codex/skills`、`.codex/agents` 和 `.agents/skills`；同事包不写入 `.codex/memories`。
- 写入前会检查同路径冲突；目标已存在且内容不同会失败退出，不删除、不覆盖冲突文件。
- 安装脚本不会复制 secrets、OAuth、浏览器登录态、插件缓存或源方 personal custom Agents；它只用个人化脚本生成目标用户自己的模板 Agents。
- 安装后重新打开 Codex，并运行包内验证或只读 global audit。

## 满血能力框架

包内包含 `tools/colleague-full-framework/` 和
`tools/personalize/create_personal_codex_capabilities.py`。主安装器会用目标
用户输入的姓名/品牌名与英文能力前缀执行 `--agent-set full`，生成：

- 16 个目标用户自有 Custom Agent 模板：CEO、12 个 C-Level、Cleaner、Content Design、Field Delivery；
- 空 `knowledge-retrieval/` 结构；
- 目标用户自己的 capability-builder Skill；
- 干净的 `AGENTS.md` 与治理规则；
- `docs/design/visual-layout-rules.md` 与
  `docs/design/content-file-output-rules.md`，用于承接通用视觉、排版和正式
  文件输出标准。

这些规则是白标模板，不包含源方长记忆原文、私人案例、项目证据、知识库正文、
数据库或凭据。

## 向量知识库

包内已包含 `tools/vector-knowledge-service-kit/` 和个人能力初始化脚本
`tools/personalize/create_personal_codex_capabilities.py`。主安装完成后，
Codex runtime 会拥有向量知识库 Skill；本地服务部署仍需在目标电脑单独
执行包内安装器，默认先 dry-run，apply 时使用目标用户自己的
`SILICONFLOW_API_KEY`，再摄取他自己的知识目录。
