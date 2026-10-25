# Reference - 🐙 GitHub 集成 · 代码库设计 Recon

> **核心原则**:tree 是菜单,不是食物。只看文件名 = 没读代码 = 回到 AI 平均审美。完整链路必须是 `get_tree → import_files → read_file`。

---

## 一、使用场景

### 1.1 用户贴 github.com URL
- 单个 repo / 目录 / 文件 URL
- 示例:`github.com/OWNER/REPO`、`github.com/OWNER/REPO/tree/main/src/components`

### 1.2 GitHub 未连接时
- 调 `connect_github()` 提示用户授权
- 然后**结束回合**等用户
- 授权成功后 `github_*` 工具才可用

---

## 二、URL 解析

### 2.1 URL 格式

```
github.com/OWNER/REPO                            ← 仓库根
github.com/OWNER/REPO/tree/REF/PATH              ← 目录
github.com/OWNER/REPO/blob/REF/PATH              ← 单文件
```

### 2.2 bare repo URL 的默认分支

`github.com/OWNER/REPO` 没带 branch / ref 时:
1. 调 `github_list_repos()` 或类似
2. 查 `default_branch`
3. 用它作 ref(通常是 `main` 或 `master`)

---

## 三、推荐的 Recon 链路(重建/复刻 UI 专用)

当用户说"根据这个 repo 的代码库设计 / 复刻其 UI / 做风格一致的扩展":

### Step 1: `github_get_tree(path_prefix)`
看菜单 —— 知道 repo 里有什么文件,哪些看起来像主题 / 组件 / 样式。

### Step 2: 识别关键文件
靶向:
- 主题文件:`theme.ts` / `theme.js` / `tokens.css` / `_variables.scss` / `tailwind.config.js`
- 全局样式:`globals.css` / `app.css` / `index.css`
- 组件入口:`components/` / `ui/` / `design-system/`
- 布局脚手架:`layouts/` / `_app.tsx` / `Root.tsx`
- 用户明确 mention 的文件 / 组件

### Step 3: `github_import_files([paths])`
**把这些文件抓到当前项目**。文件会落在项目根目录。

**不要**偷懒跳过这步直接凭 tree 里的文件名来设计。

### Step 4: `read_file(imported_path)`
**真读内容**。每个 imported 文件都要读:
- 读 tokens / variables → 提取精确值
- 读组件 → 理解结构、prop、状态
- 读布局 → 理解 grid / spacing / responsiveness

### Step 5: 提取并内化
- hex codes / rgb / hsl / oklch
- spacing scale(精确 px / rem)
- font stack(精确字体族名)
- border radii 分档
- shadow token 层级
- 动效 duration / easing

### Step 6: 构建(E02 / E07 / E08)
**基于提取的精确值**复刻,而不是靠记忆复刻"大概 Stripe 风"。

---

## 四、单文件 URL 的快捷路径

如果用户给 `github.com/OWNER/REPO/blob/REF/PATH`:
- 直接 `github_read_file(owner, repo, ref, path)`
- 不需要导入到项目就能读
- 或者 import 父目录,一次性拿几个相关文件

---

## 五、Recon 完毕后的总结

内化完代码库后,**明确告知用户**你提取到了什么:

```
✨ 我从 OWNER/REPO 提取到的设计语言:

色彩:
- Primary: #3B82F6 (blue-500)
- Neutral:从 #F9FAFB 到 #111827 共 9 档
- Danger: #EF4444

字体:
- Heading: 'Bricolage Grotesque', sans-serif
- Body: 'Inter', sans-serif

Spacing scale: 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 px

组件风格:
- 所有 card 用 12px radius,subtle shadow
- Button 有 sm/md/lg,用 4 个 variant
- Input 左对齐 label,14px 字号

我会基于这些值做设计。
```

让用户**看到**你提取的东西,一方面证明你真读了,另一方面给他确认修正的机会。

---

## 六、反模式

### ❌ 只看 tree 就开始写
"我看到目录里有 Button.tsx / Card.tsx,我来做一个 Button/Card 对应的风格"
→ 纯瞎编。Button.tsx 里写什么你根本不知道.

### ❌ 凭"我知道这个 repo"的记忆复刻
即使训练数据里见过这个 repo,**必须**读当前的源码。repo 在迭代,记忆会过期。

### ❌ 大批量 import 无关文件
import 10+ 文件但只用 2 个 = 浪费项目空间。靶向 import。

### ❌ import 后不读,直接凭文件名猜
抓过来不读 = 没抓。

---

## 七、实战样例流

用户:"帮我做个 hero 页,风格参考 github.com/vercel/ai-chatbot"

```
Step 1: 意图判断
   - 这是 "基于 GitHub repo 复刻风格" 的任务

Step 2: 连接 GitHub(如未连接)
   - connect_github() → 结束回合等用户

Step 3: 解析 URL
   - owner=vercel, repo=ai-chatbot
   - ref=default_branch(调 github_list_repos 查)

Step 4: get_tree
   - 看目录结构,识别:
     - app/globals.css
     - tailwind.config.ts  
     - components/ui/
     - lib/themes.ts(假设)

Step 5: import_files([
     "app/globals.css",
     "tailwind.config.ts",
     "components/ui/button.tsx",
     "components/ui/card.tsx",
     "lib/themes.ts"
   ])

Step 6: read 每个 imported 文件
   - 提取色彩 token
   - 提取字体
   - 理解 Button / Card 的 variant 和 size

Step 7: 向用户总结提取
   - "我提取到了 XX 色彩 / XX 字体 / XX 组件模式"

Step 8: E07 构建 Hero
   - 基于提取的精确值做设计
```

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
