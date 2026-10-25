# Reference - 🔧 工具能力清单 · Tool Capabilities

> **用途**:本 Skill 所依赖的"能力原语"清单。按能力描述(平台无关),附带原平台工具名映射(Claude Artifacts 环境)。
> 跨平台使用本 Skill 时,用"能力"理解任务需要什么;原平台使用时,可对照工具名精确调用。

---

## 一、文件操作能力

### 1.1 读文件
| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 读文本 | 读项目文件内容,UTF-8 | `read_file(path)` |
| 读二进制 | 读图片/PDF等二进制 | `readFileBinary(path)` |
| 读图片 | 渲染图片给 AI 看 | `view_image(path)` |
| 读图片元数据 | 尺寸、格式、透明度、动画帧数 | `image_metadata(path)` |
| 列目录 | 列出目录内容 | `list_files(path, depth)` |
| 搜索内容 | regex 搜全项目 | `grep(pattern, path)` |
| 跨项目读 | 读其它项目文件(只读) | `/projects/<projectId>/<path>` |

### 1.2 写文件
| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 写文件 | 创建或覆盖 | `write_file(path, content, asset?)` |
| 编辑文件 | 字符串替换 | `str_replace_edit(path, old, new)` |
| 复制文件 | 单/多文件复制 | `copy_files([{src, dest}])` |
| 删除文件 | 删除文件或目录 | `delete_file([paths])` |

### 1.3 资产注册
| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 注册为资产 | 写入时 `asset` 参数,或后续 | `register_assets([{path, asset, group}])` |
| 取消注册 | 移除资产登记 | `unregister_assets([{asset/path}])` |

---

## 二、展示能力

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 在自己 iframe 中打开 | AI 预览,不影响用户 | `show_html(path)` |
| 在用户 tab 打开 | 让用户看到 | `show_to_user(path)` |
| 交付完成 | 打开 + 检查 errors(HTML 专用) | `done(path)` |
| 下载文件 | 生成下载链接 | `present_fs_item_for_download(path)` |
| 公开 URL | 短期可访问链接 | `get_public_file_url(path)` |
| 打印 | 新 tab 打开准备 PDF | `open_for_print(path)` |

---

## 三、验证与反馈能力

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 查 console logs | 自己 iframe 的 | `get_webview_logs()` |
| 截屏自己的 iframe | PNG/JPG | `save_screenshot(path, steps)` |
| 多张截屏 | 不同状态 | `multi_screenshot(path, steps)` |
| 在自己 iframe 跑 JS | 探测 DOM / state | `eval_js(code)` 或类似 |
| 截屏用户视图 | 用户正看到什么 | `screenshot_user_view()` |
| 在用户视图跑 JS | 探测用户看到的 | `eval_js_user_view(code)` |
| 等待 | 让动画/异步结束 | `sleep(seconds)` |
| 派发验证 Agent | 后台深度检查 | `fork_verifier_agent(task?)` |

---

## 四、Starter 组件加载

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 复制 starter 组件 | 把 deck_stage / canvas / frame / animations 拷到项目 | `copy_starter_component(kind)` |

`kind` 合法值(必须含扩展名):
- `deck_stage.js`
- `design_canvas.jsx`
- `ios_frame.jsx`
- `android_frame.jsx`
- `macos_window.jsx`
- `browser_window.jsx`
- `animations.jsx`

---

## 五、问答能力

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 结构化问卷 | radio/checkbox/slider/file/freeform | `questions_v2(title, questions)` |
| (问卷发出后) | 等用户答,不阻塞 | 结束回合 |

---

## 六、导出能力

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 生成 PPTX | editable/screenshots 两模式 | `gen_pptx(slides, ...)` |
| 脚本执行 | 在 sandbox 跑 JS | `run_script(code)` |
| 打包 standalone | HTML + 所有资产内联 | `super_inline_html(input, output)` |

---

## 七、网络 / 外部数据能力

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| Web 搜索 | 只限时效性信息 | `web_search(query)` |
| Web 抓取 | 只限用户/工具给的 URL | `web_fetch(url)` |

⚠️ web_fetch 返回纯文本,不是 HTML/layout。"像这个网站那样设计"的场景应该让用户提供截图。

---

## 八、项目级能力

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 项目改名 | 识别出产品 / 品牌名后改 | `set_project_title(title)` |
| 存为模板 | 保存当前项目作为模板 | `save_as_template(title, ...)` |

---

## 九、GitHub 能力

| 能力 | 描述 | 工具名(需连接) |
|------|------|-----------------|
| 触发连接提示 | 让用户授权 | `connect_github()` |
| 列仓库 | 用户自己的 | `github_list_repos()` |
| 读 tree | 目录/文件名(不是内容) | `github_get_tree(owner, repo, ref, path_prefix)` |
| 读单文件 | 不入项目 | `github_read_file(owner, repo, ref, path)` |
| 导入文件 | 把文件抓到当前项目 | `github_import_files([paths])` |

**关键**:读完 tree 还得 import + read_file,否则只看到文件名就瞎编 UI。

---

## 十、对话管理

| 能力 | 描述 | 原平台工具名 |
|------|------|------------|
| 任务清单 | 多步任务跟踪 | `update_todos([...])` |
| 标记消息可删 | 上下文压力时清理 | `snip(from_id, to_id)` |
| 加载子技能 | 加载平台内置 skill | `invoke_skill(name)` |

---

## 十一、AI 内嵌能力

在 HTML artifact 里调 Claude:
```js
const text = await window.claude.complete("...");
```
- 模型:Haiku 级
- 上限:1024 tokens
- 速率限制:每用户

---

## 十二、跨平台迁移指引

把本 Skill 用到其它平台时:
1. 按能力名找对应平台工具
2. 如果某能力缺失,降级方案:
   - 无 `done` → 用 `show_to_user` 手动检查
   - 无 `fork_verifier_agent` → 跳过深度验证
   - 无 `copy_starter_component` → 手动从本 Skill 的 examples/ 复制 starter 代码
   - 无 `gen_pptx` → 截图 + Python `python-pptx` 手动组装
3. 核心方法论(engines/ + shared/)不受影响

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
