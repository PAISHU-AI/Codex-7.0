# Agent 工作约定

## 项目说明

这个目录是 `paihang-social-card-skill` 的 Skill 本体，用来给 Claude Code / Codex 等 Agent 提供"<UserName>风"社交图文生成能力。

它面向的产出包括：

- 小红书 / Rednote 3:4 图文组图。
- 微信公众号 21:9 头图 + 1:1 分享卡封面对。
- 文章封面、产品更新卡片、截图说明图、教程拆页等静态信息流视觉内容。

这个仓库的根目录应该保持为 Skill 可安装、可维护的结构。根目录主要放：

- `SKILL.md`
- `README.md` / `README.en.md`
- `references/`
- `assets/`
- `agents/`
- `validate-social-deck.mjs`
- `package.json` / `package-lock.json`
- 授权、产品说明、交接等项目级文档

不要把一次性的生成案例、渲染输出、临时素材、调试脚本或下载图片直接放在 Skill 根目录。

## 产物放置规则

安装到 Codex / Claude Code 的 Skill 根目录应保持只读。执行用户任务时，所有生成产物都放到当前项目或用户指定输出目录：

```text
<project-or-output-folder>/<case-name>/
```

每个任务目录可以包含自己的 `index.html`、`render.cjs` / `render.mjs`、`assets/`、`output/`、`SOURCES.md` 等文件。例如：

```text
<project-or-output-folder>/social-card-example/
<project-or-output-folder>/social-card-example/index.html
<project-or-output-folder>/social-card-example/render.cjs
<project-or-output-folder>/social-card-example/assets/
<project-or-output-folder>/social-card-example/output/
```

原则：

- 试跑 HTML 放在 `<project-or-output-folder>/<case-name>/`。
- 渲染出来的 PNG/JPEG/WebP 放在 `<project-or-output-folder>/<case-name>/output/`。
- 下载或临时使用的图片、截图、素材放在 `<project-or-output-folder>/<case-name>/assets/`。
- 一次性调试脚本放在对应测试目录里；只有通用校验或 Skill 本体需要的脚本才放根目录。
- 如果要把某个测试案例升级为正式示例，先明确它属于项目文档、参考资料还是发布资产，再移动到合适位置；不要默认留在根目录。

如果维护的是 Skill 源码仓库而不是已安装运行时，可以在源码仓库内使用 gitignored `local-tests/` 做本地维护测试；这不是用户任务的默认输出位置。保持这个边界，能避免 Skill 本体再次混入大量一次性文件。
