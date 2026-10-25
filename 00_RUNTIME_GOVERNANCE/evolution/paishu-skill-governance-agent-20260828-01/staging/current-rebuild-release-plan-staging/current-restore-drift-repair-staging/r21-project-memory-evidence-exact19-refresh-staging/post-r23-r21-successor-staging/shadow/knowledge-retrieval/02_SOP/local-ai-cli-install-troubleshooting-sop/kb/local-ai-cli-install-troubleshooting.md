# Local AI CLI Install Troubleshooting SOP

## 1. 先判断问题层级

- 官方安装方式是否已过期。
- Node/npm 是否由系统包管理器、nvm、Homebrew 或手工安装混用。
- 报错是权限、cache、网络、缺目录、架构不匹配，还是模型下载失败。
- 是否涉及需要登录、API key、token 或付费授权的工具。

## 2. npm 权限排障顺序

1. 读取当前官方安装文档，不使用旧对话命令。
2. 查看 `node -v`、`npm -v`、`npm config get prefix`。
3. 判断全局 prefix 是否落在系统目录。
4. 优先改用用户级 Node 管理方式或官方推荐安装方式。
5. 避免用 `sudo npm install -g` 作为默认修复。
6. cache 报 root 权限时，先确认 cache 路径和所有者，再决定是否修复。

## 3. setup.md / 模型下载排障

- 先确认 setup.md 的项目来源和版本。
- 区分代码安装、模型权重下载、推理依赖和 demo 资源。
- 大文件下载失败先检查磁盘、网络、权限、镜像源和断点续传。
- 不把第三方模型下载进 PAISHU portable runtime。
- 不记录私有下载 token。

## 4. 交付模板

```text
问题层级：
当前环境：
官方文档版本：
最小复现命令：
报错类别：
建议修复：
不建议动作：
验证方式：
```

## 5. 边界

本 SOP 只沉淀排障顺序。实际安装、联网下载、改 npm 全局配置或删除 cache 都需要当前任务授权和平台权限。
