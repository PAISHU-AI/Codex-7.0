---
name: paihang-ant-design-workbench
description: 用于 Ant Design、Ant Design Pro 与 Ant Design X 的组件选择、设计 token、可访问性、升级与界面实现决策。仅在用户明确使用 Ant Design 或要求处理现有 Ant 项目时触发。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Ant Design Workbench

## 工作边界

先识别 Ant Design 的实际版本、框架、现有 token、组件库和页面状态，再给出最小兼容实现。覆盖组件选择、主题 token、表单/表格/CRUD、SSR、性能、AI 对话界面和迁移；不擅自安装依赖、升级版本或覆盖现有主题。

## 交付顺序

1. 明确用户任务、目标页面和版本约束。
2. 复用语义化 token，保留可见 focus、键盘操作、错误/空/加载状态和移动端布局。
3. 对每个关键组件说明选型理由、状态矩阵和受影响文件。
4. 以现有测试、类型检查和最小视觉验证收口。

## 禁止项

- 不把 Ant 的视觉默认值当作品牌设计；品牌样式由设计系统负责。
- 不在没有审查源码时进行大版本迁移。
- 不用不可访问的纯图标按钮或颜色作为唯一状态提示。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
