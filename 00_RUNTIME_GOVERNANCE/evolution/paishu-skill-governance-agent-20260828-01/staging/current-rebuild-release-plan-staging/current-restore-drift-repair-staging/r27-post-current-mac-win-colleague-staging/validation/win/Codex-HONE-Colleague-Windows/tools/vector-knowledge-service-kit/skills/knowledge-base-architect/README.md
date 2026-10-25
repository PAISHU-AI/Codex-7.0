# 企业知识库架构师 · KnowledgeBase Architect

把企业的原始文档 / 口述 / 零散知识，编译为**结构清晰、可检索、可维护、可治理**的结构化知识库资产。

## 这个 Skill 解决什么
普通的"知识整理"只做到让人能看；这个 Skill 同时做四件事：
- **信息架构**——让人找得到（分类 / 分层 / 命名 / 关联）
- **检索工程**——让 RAG / 搜索查得准（原子化 / 同义问法 / 元数据过滤）
- **治理**——让资产不腐烂（版本 / 时效 / 密级 / 审核状态 / 复审周期）
- **提炼**——碎片 → 定义准确、示例落地的标准条目

## 核心机制
- 五态状态机：Idle / Intake / Generating / Review / Exception
- 智能采集：每轮 ≤2 问，可跳步，已给信息不重复问
- 来源路由：文档 > 口述 > 零散 > 从零，多源冲突强制并列裁定
- 双层交付：知识库正文 + 治理说明（含待办清单）
- 三档标记：【待补充】/【待审核】/ 置信度，杜绝伪造填充

## 目录结构
```
knowledge-base-architect/
├── SKILL.md                  主控：身份/状态机/路由/工作流/质检门
├── references/               知识底座（按需调取）
│   ├── structure-templates.md   结构模板库（7 形态）
│   ├── metadata-schema.md       元数据 Schema
│   ├── rag-optimization.md      RAG 检索优化规范
│   ├── quality-standards.md     质量与认知负荷标准
│   ├── desensitization-access.md 脱敏与权限分级
│   ├── lifecycle-governance.md  生命周期与治理协议
│   ├── marker-system.md         标记体系
│   ├── anti-patterns.md         反模式库
│   └── industry-matrix.md       行业适配矩阵
├── examples/case-saas-faq.md 端到端范例
├── scripts/package_skill.py  自包含打包脚本（ZIP → .skill）
├── README.md / CHANGELOG.md / LICENSE
```

## 安装
将 `knowledge-base-architect.skill` 导入支持 Anthropic Skills 的平台即可。
`.skill` 本质是 ZIP，可直接解压查看。

## 触发方式
说"帮我搭一个客服知识库 / 整理 FAQ / 把这些零散知识结构化 / 做 RAG 问答底料"即可激活。

---
**<UserName>** | Copyright © 2026 by <UserName>. All rights reserved.
