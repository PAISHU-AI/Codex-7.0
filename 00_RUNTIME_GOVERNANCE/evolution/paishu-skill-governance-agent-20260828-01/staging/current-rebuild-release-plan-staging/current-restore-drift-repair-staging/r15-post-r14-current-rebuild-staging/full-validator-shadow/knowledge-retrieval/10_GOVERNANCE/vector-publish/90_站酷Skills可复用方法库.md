---
title: "站酷 Skills 可复用方法库"
source_asset: "06_RESEARCH/zk-skills-methods-20260809"
source_id: "zk-skills-methods-20260809"
source_status: "active"
source_owner: "PAISHU CDO + Knowledge Base Architect"
vector_publish_status: "active"
retrieval_policy: "active-default-retrieval"
last_reviewed_at: "2026-08-09T02:14+08:00"
access_tier: "internal"
language: "zh-CN"
---

# 站酷 Skills 可复用方法库

来源资产：`knowledge-retrieval/06_RESEARCH/zk-skills-methods-20260809`

## 00-knowledge-map

# 站酷 Skills 可复用方法库

## Read When

当需要从外部 Skill 集合中检索研究方法、内容/产品/设计/视频的工作框架，或评估这些方法能否以 PAISHU 方式重写时读取。

## Owner

PAISHU CDO + Knowledge Base Architect。

## Update Trigger

88 个外部来源包发生内容哈希变化；相关方法卡被证伪、合并、替换；或权利/风险审核状态改变。

## Validation

检查 `source/source-index.md` 与 `00_INBOX/zk-skills-20260809/source-inventory.json` 的 88 条哈希一致；运行知识治理审计和源可回溯的检索抽查。

## 资产定位

这是一个**内部学习用的、PAISHU 重述的方法论 Wiki**。它把 88 个 ZIP 中可复用的任务结构、证据要求、质量检查和边界整理为方法卡；它不是运行时 Skill、安装包、外部脚本镜像、品牌模仿库或自动化执行说明。

- 来源覆盖：88 个 ZIP（73 个标准入口、14 个非标准 Markdown、1 个聚合包）。
- 默认可用内容：安全重述后的方法卡；登录、发布、下载、外部 API、浏览器写入、人格模拟与催逼话术均只作为边界提示。
- 权利边界：88 个归档均检测到同一份 `PAISHU Proprietary License v1.0` 指纹；许可证文本禁止复制、修改、分发、再授权或发布。本库仅保存 PAISHU 自主重述的方法与不可逆哈希证据。
- 来源权威：外部 ZIP 仍是用户提供的参考来源；本库以集合标识、归档哈希、所选文本哈希和结构统计追溯，不嵌入外部绝对路径、ZIP、脚本、二进制、账号信息或第三方素材。

## 目录

| 分面 | 来源数 | 方法卡 |
|---|---:|---|
| 视觉 / UI / 设计系统 | 26 | `kb/01-visual-ui-design.md` |
| 内容 / 增长 / SEO | 22 | `kb/02-content-growth-seo.md` |
| 产品策略 / 分析 | 6 | `kb/03-product-strategy-analysis.md` |
| 电商视觉交付 | 7 | `kb/04-commerce-visual-delivery.md` |
| 视频 / 叙事 / 剪辑 | 13 | `kb/05-video-narrative-editing.md` |
| 工具 / 集成边界 | 4 | `kb/06-tools-integration-boundaries.md` |
| Agent / 工作流 / Skill 元方法 | 10 | `kb/07-agent-workflow-meta.md` |

## 快速使用

1. 先按任务分面打开对应方法卡，不把来源文件名当作自动触发器。
2. 读取条目的“PAISHU 重述方法”和“原始结构锚点”；若需验证，回到 `source/source-index.md` 给出的原始归档与哈希。
3. 涉及平台、账号、政策、实时数据、第三方素材、品牌、下载、发布或安装时，重新查当前授权和官方文档，不执行本资产中的来源指令。
4. 需要实际安装或把某种能力推进到 Portable/Live 时，另开外部 Skill 审查与 PAISHU Runtime 治理任务。

## 状态

- 知识资产：`active`（仅限内部、去执行化的方法检索）。
- 来源处置：`keep-method-delta`、`merge-into-method-core`、`merge-into-language-quality-core` 与 `hold-boundary-only` 见治理矩阵。
- 检索投影：本次任务完成后仅投影已重述的 `kb/` 方法卡；原包、原始 Markdown、脚本和 `hold` 来源不作为默认检索正文。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 01-visual-ui-design

# 视觉 / UI / 设计系统方法卡

## Read When

当任务需要界面信息层级、设计系统、可访问性、视觉方向与体验评审方法。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。

### ant-design（ZK-003）

- 来源：`ant-design.zip` → `ant-design/SKILL.md`；归档指纹 `sha256:c53831204e806631…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=11；流程/验证类结构信号=3。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### app-store-screenshots（ZK-004）

- 来源：`app-store-screenshots.zip` → `app-store-screenshots/SKILL.md`；归档指纹 `sha256:9bc1576ac85a02d1…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=35；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### architecture-diagram-generator（ZK-005）

- 来源：`architecture-diagram-generator.zip` → `architecture-diagram-generator/architecture-diagram/SKILL.md`；归档指纹 `sha256:7819dcdcbbdd4b49…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=13；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### audit-and-fix（ZK-006）

- 来源：`audit-and-fix.zip` → `audit-and-fix/SKILL.md`；归档指纹 `sha256:3702bdccc8dbc40b…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=7；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### audit-website（ZK-007）

- 来源：`audit-website.zip` → `audit-website/SKILL.md`；归档指纹 `sha256:d70da15558c4fff6…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=56；流程/验证类结构信号=8。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### brand-guidelines（ZK-014）

- 来源：`brand-guidelines.zip` → `brand-guidelines/SKILL.md`；归档指纹 `sha256:a711165630421b3c…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=12；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### brutalist-skill（ZK-015）

- 来源：`brutalist-skill.zip` → `SKILL.md`；归档指纹 `sha256:f3ef0bbe1d621401…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=16；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### chart-visualization（ZK-016）

- 来源：`chart-visualization.zip` → `chart-visualization/SKILL.md`；归档指纹 `sha256:1b6e8ad83e678f9e…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=6；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### clone-website（ZK-017）

- 来源：`clone-website.zip` → `clone-website/SKILL.md`；归档指纹 `sha256:328e934a9086e122…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=46；流程/验证类结构信号=5。
- PAISHU 重述方法：保留研究页面信息架构、交互状态与验收的办法；禁止复制第三方品牌、内容、资产或绕过权限。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### critique（ZK-022）

- 来源：`critique.zip` → `critique/SKILL.md`；归档指纹 `sha256:2da1ba63ce17a808…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=6；流程/验证类结构信号=6。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### extract-design-system（ZK-033）

- 来源：`extract-design-system.zip` → `extract-design-system/SKILL.md`；归档指纹 `sha256:8e2de5ccd2367ad0…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=4；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### frontend-design（ZK-037）

- 来源：`frontend-design.zip` → `frontend-design/SKILL.md`；归档指纹 `sha256:3484da0c48676aea…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=2；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### impeccable（ZK-043）

- 来源：`impeccable.zip` → `impeccable/SKILL.md`；归档指纹 `sha256:3309237ec634d8e5…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=15；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### interaction-design（ZK-044）

- 来源：`interaction-design.zip` → `interaction-design/SKILL.md`；归档指纹 `sha256:014f8eb7f04a36f5…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=19；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### landing-page-design（ZK-047）

- 来源：`landing-page-design.zip` → `landing-page-design/SKILL.md`；归档指纹 `sha256:50e3b483e3eecfe8…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=27；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### make-interfaces-feel-better（ZK-048）

- 来源：`make-interfaces-feel-better.zip` → `make-interfaces-feel-better/SKILL.md`；归档指纹 `sha256:c16cd975ec29b5da…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=24；流程/验证类结构信号=2。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### minimalist-skill（ZK-052）

- 来源：`minimalist-skill.zip` → `minimalist-skill.md`；归档指纹 `sha256:7b742eb60eba29f4…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=9；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### redesign-skill（ZK-066）

- 来源：`redesign-skill.zip` → `redesign-skill.md`；归档指纹 `sha256:c7e539cb11fa16f6…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=19；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### send-to-figma（ZK-068）

- 来源：`send-to-figma.zip` → `Send to figma SKILL.md`；归档指纹 `sha256:b7a98f88e8564d57…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=13；流程/验证类结构信号=2。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### sleek-design-mobile-apps（ZK-073）

- 来源：`sleek-design-mobile-apps.zip` → `design-mobile-apps.md`；归档指纹 `sha256:42f11bfb7449e382…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=25；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### stitch-design（ZK-076）

- 来源：`stitch-design.zip` → `stitch-design/SKILL.md`；归档指纹 `sha256:83fd3d14a2586586…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=10；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### taste-skill（ZK-078）

- 来源：`taste-skill.zip` → `SKILL.md`；归档指纹 `sha256:9071ac848d8f4aa4…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=30；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### theme-factory（ZK-079）

- 来源：`theme-factory.zip` → `theme-factory/SKILL.md`；归档指纹 `sha256:4bda58050d038c65…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=7；流程/验证类结构信号=1。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ui-ux-pro-max（ZK-080）

- 来源：`ui-ux-pro-max.zip` → `ui-ux-pro-max/SKILL.md`；归档指纹 `sha256:db6734c5d7b76654…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=50；流程/验证类结构信号=8。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ux-designer（ZK-081）

- 来源：`ux-designer.zip` → `ux-designer/SKILL.md`；归档指纹 `sha256:4bd62b419742e7e6…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=31；流程/验证类结构信号=3。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### web-design-guidelines（ZK-087）

- 来源：`web-design-guidelines.zip` → `web-design-guidelines/SKILL.md`；归档指纹 `sha256:c95aab4b6f742535…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=4；流程/验证类结构信号=0。
- PAISHU 重述方法：先界定用户、任务与信息层级，再选择可访问且可维护的视觉规则；把视觉风格当作可替换的表达层，不把第三方品牌或页面外观当作可复制资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`、`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 02-content-growth-seo

# 内容 / 增长 / SEO方法卡

## Read When

当任务需要内容策略、文案质量、平台表达、搜索与增长方法。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。

### baoyu-article-illustrator（ZK-008）

- 来源：`baoyu-article-illustrator.zip` → `baoyu-article-illustrator/SKILL.md`；归档指纹 `sha256:af6c126e250065b5…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=20；流程/验证类结构信号=8。
- PAISHU 重述方法：把文章论点与读者理解障碍映射为插图位置，再统一插图类型、风格和色彩；真实生成仍遵循当前 GPT-Image-2 治理。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### baoyu-cover-image（ZK-009）

- 来源：`baoyu-cover-image.zip` → `baoyu-cover-image/SKILL.md`；归档指纹 `sha256:5e670bad9f351a91…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=21；流程/验证类结构信号=8。
- PAISHU 重述方法：将封面目标拆为主题、调色、表现方式、文字与情绪五个可讨论维度；不复制第三方图库或字体资产。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### baoyu-image-cards（ZK-010）

- 来源：`baoyu-image-cards.zip` → `baoyu-image-cards/SKILL.md`；归档指纹 `sha256:ef7fe68ea4c41d89…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=27；流程/验证类结构信号=6。
- PAISHU 重述方法：把长内容拆成可独立理解的轮播卡，并用信息密度、顺序、版式和可读性复核；只保留方法，不保留平台自动发布操作。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### baoyu-infographic（ZK-011）

- 来源：`baoyu-infographic.zip` → `baoyu-infographic/baoyu-infographic.md`；归档指纹 `sha256:1d0dd8cfab727872…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=22；流程/验证类结构信号=8。
- PAISHU 重述方法：先将内容变成结构化信息，再选择信息布局与视觉风格；信息正确性优先于画面复杂度。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### baoyu-post-to-wechat（ZK-012）

- 来源：`baoyu-post-to-wechat.zip` → `baoyu-post-to-wechat/SKILL.md`；归档指纹 `sha256:2dfe0f8c3629aa0b…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=19；流程/验证类结构信号=7。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### content-strategy（ZK-019）

- 来源：`content-strategy.zip` → `content-strategy/SKILL.md`；归档指纹 `sha256:bdc7a30ef7c3e974…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=41；流程/验证类结构信号=1。
- PAISHU 重述方法：先评估业务背景、受众研究、现有内容和竞争环境，再建立可搜索/可分享的内容支柱与主题集群。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### copy-editing（ZK-020）

- 来源：`copy-editing.zip` → `copy-editing/SKILL.md`；归档指纹 `sha256:2ecd7796d6704c3b…`；处置 `merge-into-language-quality-core`。
- 结构统计：frontmatter=是；标题层级=44；流程/验证类结构信号=1。
- PAISHU 重述方法：用清晰度、语气、受众价值、证据、具体性、情绪与风险七类检查逐段修订；不得用润色掩盖事实不足。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### copywriting（ZK-021）

- 来源：`copywriting.zip` → `copywriting/SKILL.md`；归档指纹 `sha256:c7c2aaa604572e75…`；处置 `merge-into-language-quality-core`。
- 结构统计：frontmatter=是；标题层级=37；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众任务、价值主张、证据、反对意见和行动路径组织文案；无来源的性能或收益主张必须降级为待审核。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### daily-ai-news（ZK-023）

- 来源：`daily-ai-news.zip` → `daily-ai-news/SKILL.md`；归档指纹 `sha256:5baa2dbecf303cb3…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=28；流程/验证类结构信号=5。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### douyin-creator（ZK-024）

- 来源：`douyin-creator.zip` → `douyin-creator/SKILL.md`；归档指纹 `sha256:a37bd9a275f7827b…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=28；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### good-mp-post（ZK-038）

- 来源：`good-mp-post.zip` → `good-mp-post/SKILL.md`；归档指纹 `sha256:e76e3234f0ee74a5…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=28；流程/验证类结构信号=3。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### humanizer-zh（ZK-040）

- 来源：`humanizer-zh.zip` → `Humanizer-zh/SKILL.md`；归档指纹 `sha256:c03ba546fb6152fb…`；处置 `merge-into-language-quality-core`。
- 结构统计：frontmatter=是；标题层级=43；流程/验证类结构信号=2。
- PAISHU 重述方法：只保留中文表达的清晰、节奏和口语化修订方法；不承诺规避检测或伪造人类作者身份。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### humanizer（ZK-041）

- 来源：`humanizer.zip` → `humanizer/SKILL.md`；归档指纹 `sha256:64195096d358feab…`；处置 `merge-into-language-quality-core`。
- 结构统计：frontmatter=是；标题层级=40；流程/验证类结构信号=2。
- PAISHU 重述方法：只保留可读性、自然表达与机械语言诊断；不承诺规避检测、不模仿个人风格，也不改变事实或证据边界。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### jackyshen-gen-short-video-script（ZK-045）

- 来源：`jackyshen-gen-short-video-script.zip` → `jackyshen-gen-short-video-script/SKILL.md`；归档指纹 `sha256:fd48ed7b8630a36d…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=36；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### marketing-ideas（ZK-049）

- 来源：`marketing-ideas.zip` → `marketing-ideas/SKILL.md`；归档指纹 `sha256:d79fa25376d50139…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=16；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### marketing-psychology（ZK-050）

- 来源：`marketing-psychology.zip` → `marketing-psychology/SKILL.md`；归档指纹 `sha256:5442f69dd973eefc…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=83；流程/验证类结构信号=0。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### polish（ZK-060）

- 来源：`polish.zip` → `polish/SKILL .md`；归档指纹 `sha256:8cbc73571af0fb81…`；处置 `merge-into-language-quality-core`。
- 结构统计：frontmatter=是；标题层级=19；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### pricing-strategy（ZK-061）

- 来源：`pricing-strategy.zip` → `SKILL.md`；归档指纹 `sha256:89d2d6f736e725f2…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=31；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### product-marketing-context（ZK-062）

- 来源：`product-marketing-context.zip` → `product-marketing-context/SKILL.md`；归档指纹 `sha256:63d803f203e9a9d8…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=32；流程/验证类结构信号=5。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### programmatic-seo（ZK-064）

- 来源：`programmatic-seo.zip` → `programmatic-seo/SKILL.md`；归档指纹 `sha256:79312d381ad2037e…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=26；流程/验证类结构信号=2。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### seo-audit（ZK-069）

- 来源：`seo-audit.zip` → `seo-audit/SKILL.md`；归档指纹 `sha256:a6613ab98f6ae83e…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=35；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### social-content（ZK-074）

- 来源：`social-content.zip` → `social-content/SKILL.md`；归档指纹 `sha256:c28e05f08d50097d…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=41；流程/验证类结构信号=1。
- PAISHU 重述方法：以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。
- 关联现有资产：`knowledge-retrieval/09_RAG_MATERIALS/writing-skills/`、`knowledge-retrieval/09_RAG_MATERIALS/shu-copywriting-method/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 03-product-strategy-analysis

# 产品策略 / 分析方法卡

## Read When

当任务需要需求拆解、竞品比较、产品评审、PRD 与策略分析。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

先固定目标用户、问题、证据和约束，再用可复核的比较维度提出机会、优先级和验收标准；结论必须区分事实、推断与待验证假设。

### page-prd-writer（ZK-055）

- 来源：`page-prd-writer.zip` → `page-prd-writer/SKILL.md`；归档指纹 `sha256:a49a2ffdf17de7a3…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=5；流程/验证类结构信号=2。
- PAISHU 重述方法：先固定目标用户、问题、证据和约束，再用可复核的比较维度提出机会、优先级和验收标准；结论必须区分事实、推断与待验证假设。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/`、`knowledge-retrieval/06_RESEARCH/business-format-and-value-chain-boundary/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### pm-competitive-compare（ZK-056）

- 来源：`pm-competitive-compare.zip` → `pm-competitive-compare/SKILL.md`；归档指纹 `sha256:398343519b80ef89…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=9；流程/验证类结构信号=2。
- PAISHU 重述方法：先固定目标用户、问题、证据和约束，再用可复核的比较维度提出机会、优先级和验收标准；结论必须区分事实、推断与待验证假设。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/`、`knowledge-retrieval/06_RESEARCH/business-format-and-value-chain-boundary/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### pm-design-review（ZK-057）

- 来源：`pm-design-review.zip` → `pm-design-review/SKILL.md`；归档指纹 `sha256:e9d924727ecefec6…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=9；流程/验证类结构信号=2。
- PAISHU 重述方法：先固定目标用户、问题、证据和约束，再用可复核的比较维度提出机会、优先级和验收标准；结论必须区分事实、推断与待验证假设。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/`、`knowledge-retrieval/06_RESEARCH/business-format-and-value-chain-boundary/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### pm-feature-teardown（ZK-058）

- 来源：`pm-feature-teardown.zip` → `pm-feature-teardown/SKILL.md`；归档指纹 `sha256:dba51d06716b4000…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=9；流程/验证类结构信号=2。
- PAISHU 重述方法：先固定目标用户、问题、证据和约束，再用可复核的比较维度提出机会、优先级和验收标准；结论必须区分事实、推断与待验证假设。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/`、`knowledge-retrieval/06_RESEARCH/business-format-and-value-chain-boundary/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### pm-product-analysis-report（ZK-059）

- 来源：`pm-product-analysis-report.zip` → `pm-product-analysis-report/SKILL.md`；归档指纹 `sha256:f229fbcd20fac09b…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=11；流程/验证类结构信号=2。
- PAISHU 重述方法：先固定目标用户、问题、证据和约束，再用可复核的比较维度提出机会、优先级和验收标准；结论必须区分事实、推断与待验证假设。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/`、`knowledge-retrieval/06_RESEARCH/business-format-and-value-chain-boundary/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### product-strategy（ZK-063）

- 来源：`product-strategy.zip` → `product-strategy/SKILL.md`；归档指纹 `sha256:92bfbbe33fda20bc…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=71；流程/验证类结构信号=1。
- PAISHU 重述方法：先固定目标用户、问题、证据和约束，再用可复核的比较维度提出机会、优先级和验收标准；结论必须区分事实、推断与待验证假设。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/business-format-strategy-workbench/`、`knowledge-retrieval/06_RESEARCH/business-format-and-value-chain-boundary/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 04-commerce-visual-delivery

# 电商视觉交付方法卡

## Read When

当任务需要商品事实到详情页、卖点图组与渠道规格的交付框架。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

把商品事实、受众任务、卖点证据、画面模块与渠道规格分层；渠道或品类只改变参数，不改变事实校验和合规边界。

### ecom-amazon-baby-care-pdp-renderer（ZK-026）

- 来源：`ecom-amazon-baby-care-pdp-renderer.zip` → `ecom-amazon-baby-care-pdp-renderer/SKILL.md`；归档指纹 `sha256:1466952cbea39191…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-jd-consumer-electronics-selling-point-renderer（ZK-027）

- 来源：`ecom-jd-consumer-electronics-selling-point-renderer.zip` → `ecom-jd-consumer-electronics-selling-point-renderer/SKILL.md`；归档指纹 `sha256:275f1fead91d8451…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-taobao-tmall-haircare-hero-renderer（ZK-028）

- 来源：`ecom-taobao-tmall-haircare-hero-renderer.zip` → `ecom-taobao-tmall-haircare-hero-renderer/SKILL.md`；归档指纹 `sha256:d4bf6b2886acf9a8…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-taobao-tmall-skincare-hero-renderer（ZK-029）

- 来源：`ecom-taobao-tmall-skincare-hero-renderer.zip` → `ecom-taobao-tmall-skincare-hero-renderer/SKILL.md`；归档指纹 `sha256:b42c3fdc6c054356…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-xiaohongshu-shop-cosmetics-hero-renderer（ZK-030）

- 来源：`ecom-xiaohongshu-shop-cosmetics-hero-renderer.zip` → `ecom-xiaohongshu-shop-cosmetics-hero-renderer/SKILL.md`；归档指纹 `sha256:6dc107aaac623201…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-xiaohongshu-shop-pet-care-campaign-renderer（ZK-031）

- 来源：`ecom-xiaohongshu-shop-pet-care-campaign-renderer.zip` → `ecom-xiaohongshu-shop-pet-care-campaign-renderer/SKILL.md`；归档指纹 `sha256:373dfd151e84ca0c…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### image2-ecommerce-detail-pages（ZK-042）

- 来源：`image2-ecommerce-detail-pages.zip` → `image2-ecommerce-detail-pages/SKILL.md`；归档指纹 `sha256:e6b8bd5055a505ce…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=11；流程/验证类结构信号=0。
- PAISHU 重述方法：从商品事实、目标人群、卖点证据到模块化详情页叙事；事实缺口必须显式标待补充。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 05-video-narrative-editing

# 视频 / 叙事 / 剪辑方法卡

## Read When

当任务需要分镜、导演思维、视频分析、剪辑与交付验证。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。

### ai-storyboard（ZK-002）

- 来源：`ai-storyboard.zip` → `ai-storyboard/ai-storyboard.md`；归档指纹 `sha256:97d6748feca7dc15…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=22；流程/验证类结构信号=6。
- PAISHU 重述方法：将故事目标、角色/场景资产、镜头序列和视频提示词分层；分镜用作创意规划，不构成对任何现有作品的复刻许可。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### drama-analyzer（ZK-025）

- 来源：`drama-analyzer.zip` → `drama-analyzer/SKILL.md`；归档指纹 `sha256:6d2ff47ef6280ebc…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=10；流程/验证类结构信号=1。
- PAISHU 重述方法：把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ffmpeg（ZK-035）

- 来源：`ffmpeg.zip` → `ffmpeg/SKILL.md`；归档指纹 `sha256:030a29c25fd44ffa…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=85；流程/验证类结构信号=3。
- PAISHU 重述方法：把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### jianying-editor（ZK-046）

- 来源：`jianying-editor.zip` → `jianying-editor/SKILL.md`；归档指纹 `sha256:1af1bfa2aab1ddb1…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=11；流程/验证类结构信号=0。
- PAISHU 重述方法：把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### motion-designer（ZK-053）

- 来源：`motion-designer.zip` → `motion-designer/SKILL.md`；归档指纹 `sha256:c1ea64bc008d0e0b…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=22；流程/验证类结构信号=1。
- PAISHU 重述方法：把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### slack-gif-creator（ZK-072）

- 来源：`slack-gif-creator.zip` → `slack-gif-creator/SKILL.md`；归档指纹 `sha256:01c32280c80e94f3…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=39；流程/验证类结构信号=2。
- PAISHU 重述方法：把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### storyboard-creation（ZK-077）

- 来源：`storyboard-creation.zip` → `ai-storyboard/references/video-prompt-guide.md`；归档指纹 `sha256:65c575e46d377856…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=否；标题层级=56；流程/验证类结构信号=0。
- PAISHU 重述方法：保留文生/图生视频提示词的镜头、时长、声音和素材引用语义；与分镜总方法合并管理，避免重复知识卡。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### vectcut（ZK-082）

- 来源：`vectcut.zip` → `vectcut/SKILL.md`；归档指纹 `sha256:3be0d6c8bb90ecea…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=32；流程/验证类结构信号=5。
- PAISHU 重述方法：把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### video-directing（ZK-083）

- 来源：`video-directing.zip` → `video-directing/SKILL.md`；归档指纹 `sha256:a5b891e4c6cc58a8…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=4；流程/验证类结构信号=0。
- PAISHU 重述方法：用叙事目标、情绪节奏、镜头构图和镜头顺序指导视频计划；不模仿或归属特定导演的个人风格。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### video-editing（ZK-084）

- 来源：`video-editing.zip` → `video-editing.md`；归档指纹 `sha256:1ecf775913afabd7…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=40；流程/验证类结构信号=1。
- PAISHU 重述方法：把现有素材的整理、确定性剪切、可编程合成、音频与成片检查拆分；不将素材下载或第三方服务登录写成默认步骤。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### video-expert-analyzer（ZK-085）

- 来源：`video-expert-analyzer.zip` → `video-expert-analyzer/SKILL.md`；归档指纹 `sha256:3d652d6692254b53…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=63；流程/验证类结构信号=1。
- PAISHU 重述方法：把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### video-processing-editing（ZK-086）

- 来源：`video-processing-editing.zip` → `video-processing-editing/SKILL.md`；归档指纹 `sha256:a88d583eb121f4ab…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=24；流程/验证类结构信号=2。
- PAISHU 重述方法：保留精确剪切、编解码、色彩、音画同步、字幕与平台导出的工程检查；任何实际文件处理必须按当前用户素材和授权执行。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### yt-dlp-downloader（ZK-088）

- 来源：`yt-dlp-downloader.zip` → `yt-dlp-downloader/SKILL.md`；归档指纹 `sha256:1ad925b76889c42a…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=37；流程/验证类结构信号=2。
- PAISHU 重述方法：仅记录媒体获取涉及来源权利、授权范围、格式与存储边界；不提供绕过平台限制或自动下载流程。
- 关联现有资产：`knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/`、`knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 06-tools-integration-boundaries

# 工具 / 集成边界方法卡

## Read When

当任务需要浏览器、协作工具、MCP 与能力发现的受限使用边界。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

把工具任务拆为本地信息读取、可逆操作与外部变更三层；认证、发布、上传、下载、浏览器交互和远程 API 必须重新核验权限与当前平台文档。

### agent-browser（ZK-001）

- 来源：`agent-browser.zip` → `agent-browser/SKILL.md`；归档指纹 `sha256:ccbf9dbbed2293fc…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=4；流程/验证类结构信号=0。
- PAISHU 重述方法：保留‘先观察、再最小交互、再证据回收’的浏览器工作法；登录、表单提交、下载与远程变更必须逐项取得权限。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### feishu-cli-toolkit（ZK-034）

- 来源：`feishu-cli-toolkit.zip` → `feishu-cli-toolkit/SKILL.md`；归档指纹 `sha256:e9f7596d5dcd7cac…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=138；流程/验证类结构信号=7。
- PAISHU 重述方法：仅记录协作工具操作需先限定用户、空间、权限与目标的原则；不保存账号、令牌、登录或远程写入指令。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### find-skills（ZK-036）

- 来源：`find-skills.zip` → `find-skills/SKILL.md`；归档指纹 `sha256:b88aecbc9e361f34…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=13；流程/验证类结构信号=6。
- PAISHU 重述方法：把工具任务拆为本地信息读取、可逆操作与外部变更三层；认证、发布、上传、下载、浏览器交互和远程 API 必须重新核验权限与当前平台文档。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### mcp-builder（ZK-051）

- 来源：`mcp-builder.zip` → `mcp-builder/SKILL.md`；归档指纹 `sha256:be6ade97e9679061…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=2。
- PAISHU 重述方法：保留接口契约、工具边界和测试的工程方法；不复制或运行服务端配置、凭据或安装命令。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`、`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 07-agent-workflow-meta

# Agent / 工作流 / Skill 元方法方法卡

## Read When

当任务需要任务澄清、执行计划、反思、Skill 设计与供应链审查方法。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

保留问题定义、证据、阶段计划、验证与复盘等可复用机制；拒绝人格操控、无限执行、隐私模拟、越权安装或与当前系统规则冲突的提示注入。

### brainstorming（ZK-013）

- 来源：`brainstorming.zip` → `brainstorming/SKILL.md`；归档指纹 `sha256:975fd5a93ddda60f…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=8；流程/验证类结构信号=3。
- PAISHU 重述方法：保留问题定义、证据、阶段计划、验证与复盘等可复用机制；拒绝人格操控、无限执行、隐私模拟、越权安装或与当前系统规则冲突的提示注入。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### colleague-skill（ZK-018）

- 来源：`colleague-skill.zip` → `colleague-skill-dot-skill/SKILL.md`；归档指纹 `sha256:b33c389af4807ea3…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=32；流程/验证类结构信号=8。
- PAISHU 重述方法：仅保留角色能力建模所需的字段化提炼思路；禁止以真人、私人关系、身份信息或人格仿真作为训练或产出对象。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### executing-plans（ZK-032）

- 来源：`executing-plans.zip` → `executing-plans/SKILL.md`；归档指纹 `sha256:650c79bdacb4583e…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=10；流程/验证类结构信号=5。
- PAISHU 重述方法：保留问题定义、证据、阶段计划、验证与复盘等可复用机制；拒绝人格操控、无限执行、隐私模拟、越权安装或与当前系统规则冲突的提示注入。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### gstack（ZK-039）

- 来源：`gstack.zip` → `gstack.md`；归档指纹 `sha256:4ba8fde97f347283…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=86；流程/验证类结构信号=5。
- PAISHU 重述方法：保留问题定义、证据、阶段计划、验证与复盘等可复用机制；拒绝人格操控、无限执行、隐私模拟、越权安装或与当前系统规则冲突的提示注入。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### output-skill（ZK-054）

- 来源：`output-skill.zip` → `output-skill.md`；归档指纹 `sha256:b2012c95d989958e…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=6；流程/验证类结构信号=4。
- PAISHU 重述方法：保留问题定义、证据、阶段计划、验证与复盘等可复用机制；拒绝人格操控、无限执行、隐私模拟、越权安装或与当前系统规则冲突的提示注入。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### pua（ZK-065）

- 来源：`pua.zip` → `pua/README.zh-CN.md`；归档指纹 `sha256:05ef0c6537a9640c…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=否；标题层级=65；流程/验证类结构信号=0。
- PAISHU 重述方法：仅保留‘停止重复尝试、列证据、提出异质假设、最小验证、复盘交接’的调试框架；剔除羞辱、心理施压、无限坚持、越权与任何操控性话术。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### reflection（ZK-067）

- 来源：`reflection.zip` → `reflection.md`；归档指纹 `sha256:831d9a9c148ccc2f…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=5；流程/验证类结构信号=1。
- PAISHU 重述方法：保留问题定义、证据、阶段计划、验证与复盘等可复用机制；拒绝人格操控、无限执行、隐私模拟、越权安装或与当前系统规则冲突的提示注入。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### skill-creator（ZK-070）

- 来源：`skill-creator.zip` → `skill-creator/SKILL.md`；归档指纹 `sha256:4c8861cd7da19d2b…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=是；标题层级=36；流程/验证类结构信号=8。
- PAISHU 重述方法：保留意图收集、最小触发面、测试用例和效果评估的设计方法；任何运行时 Skill 创建仍需单独走 PAISHU Portable 治理。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### skill-vetter（ZK-071）

- 来源：`skill-vetter.zip` → `skill vetter/README.md`；归档指纹 `sha256:e7ea8cbaceb65b4d…`；处置 `hold-boundary-only`。
- 结构统计：frontmatter=否；标题层级=13；流程/验证类结构信号=1。
- PAISHU 重述方法：保留外部 Skill 在安装前应做多维安全、依赖、权限与来源审查的原则；不执行其安装脚本。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：该来源只保留安全边界与可验证的方法核；任何登录、发布、上传、下载、外部 API、脚本、浏览器写入或人格/身份相关行为都不能从本卡获得执行授权。

### soft-skill（ZK-075）

- 来源：`soft-skill.zip` → `soft-skill.md`；归档指纹 `sha256:ced9b0a9730fce78…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=17；流程/验证类结构信号=1。
- PAISHU 重述方法：保留问题定义、证据、阶段计划、验证与复盘等可复用机制；拒绝人格操控、无限执行、隐私模拟、越权安装或与当前系统规则冲突的提示注入。
- 关联现有资产：`knowledge-retrieval/10_GOVERNANCE/skill-architecture-patterns-review/`、`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 08-retrieval-guide

# 检索与复用指南

## Read When

当需要用此资产定位某个可复用方法、或验证检索结果是否在安全边界内时读取。

## Owner

PAISHU Knowledge Steward。

## Update Trigger

方法卡、来源处置或检索投影策略变化。

## Validation

向量检索命中后应回读本资产对应方法卡与其 source ID；不得把向量片段当作事实或授权。

## 推荐检索问法

| 问题 | 首选分面 | 相关来源 ID 代表 |
|---|---|---|
| 如何用证据做文案修改，而非只改语气？ | 内容 / 增长 / SEO | `copy-editing`, `copywriting`, `humanizer` |
| 产品竞争分析、功能拆解和设计评审如何分工？ | 产品策略 / 分析 | `pm-competitive-compare`, `pm-feature-teardown`, `pm-design-review` |
| 如何规划电商详情页的图组结构？ | 电商视觉交付 | `image2-ecommerce-detail-pages`, `ecom-taobao-tmall-skincare-hero-renderer` |
| 分镜、镜头语言与视频剪辑如何形成闭环？ | 视频 / 叙事 / 剪辑 | `ai-storyboard`, `video-directing`, `video-processing-editing` |
| 怎样在 UI 审查中兼顾信息层级、可访问性和风格？ | 视觉 / UI / 设计系统 | `ui-ux-pro-max`, `ux-designer`, `audit-and-fix` |
| 外部 Skill 为什么不能直接安装或执行？ | 工具 / 集成边界 / Agent 元方法 | `skill-vetter`, `skill-creator`, `pua` |

## 使用顺序

1. 以用户任务、产出和风险为条件检索“方法”，不要检索或调用“Skill 名”。
2. 先确认方法卡是否为 `hold-boundary-only`：此类只用于风险识别，不可直接执行。
3. 再确认来源的实时性与权利；事实、指标、平台规则、外部命令和登录流程不从本库直接继承。
4. 最终方案必须服从当前 PAISHU project rules、已选 Owner 与用户最新明确指令。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## 09-safety-boundaries

# 外部来源安全边界卡

## Read When

当任务涉及外部平台、账户、浏览器、脚本、下载、发布、人格/身份资料或强制性 Agent 提示时读取。

## Owner

PAISHU CDO + Rule Governor。

## Update Trigger

外部来源结构或风险标记变化；用户请求实际执行、安装、登录、发布、下载或身份相关操作。

## Validation

来源 ID、风险标记与治理矩阵一致；任何实际外部动作均另行检查平台权限、当前规则与用户授权。

以下来源没有进入默认“可执行”知识。它们只贡献安全边界、证据方法或待审问题。

| ID | 来源 | 风险标记 | 保留的安全方法 |
|---|---|---|---|
| ZK-001 | `agent-browser.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 保留‘先观察、再最小交互、再证据回收’的浏览器工作法；登录、表单提交、下载与远程变更必须逐项取得权限。 |
| ZK-012 | `baoyu-post-to-wechat.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-017 | `clone-website.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 保留研究页面信息架构、交互状态与验收的办法；禁止复制第三方品牌、内容、资产或绕过权限。 |
| ZK-018 | `colleague-skill.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, identity-persona-privacy, license-review-required, never-adopt-verbatim | 仅保留角色能力建模所需的字段化提炼思路；禁止以真人、私人关系、身份信息或人格仿真作为训练或产出对象。 |
| ZK-023 | `daily-ai-news.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-024 | `douyin-creator.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-034 | `feishu-cli-toolkit.zip` | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 仅记录协作工具操作需先限定用户、空间、权限与目标的原则；不保存账号、令牌、登录或远程写入指令。 |
| ZK-036 | `find-skills.zip` | external-action-or-sensitive-pattern, external-source, license-review-required | 把工具任务拆为本地信息读取、可逆操作与外部变更三层；认证、发布、上传、下载、浏览器交互和远程 API 必须重新核验权限与当前平台文档。 |
| ZK-038 | `good-mp-post.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 以受众、任务、证据和渠道约束先行；把选题、结构、文案、分发与复盘拆开，所有效果、平台规则和实时数据均回到当前来源核验。 |
| ZK-046 | `jianying-editor.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。 |
| ZK-051 | `mcp-builder.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 保留接口契约、工具边界和测试的工程方法；不复制或运行服务端配置、凭据或安装命令。 |
| ZK-065 | `pua.zip` | bundled-script-not-reviewed-or-executed, coercive-prompting, external-action-or-sensitive-pattern, external-source, license-review-required, never-adopt-verbatim, nonstandard-structure-review | 仅保留‘停止重复尝试、列证据、提出异质假设、最小验证、复盘交接’的调试框架；剔除羞辱、心理施压、无限坚持、越权与任何操控性话术。 |
| ZK-070 | `skill-creator.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 保留意图收集、最小触发面、测试用例和效果评估的设计方法；任何运行时 Skill 创建仍需单独走 PAISHU Portable 治理。 |
| ZK-071 | `skill-vetter.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required, nonstandard-structure-review | 保留外部 Skill 在安装前应做多维安全、依赖、权限与来源审查的原则；不执行其安装脚本。 |
| ZK-082 | `vectcut.zip` | external-action-or-sensitive-pattern, external-source, license-review-required | 把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。 |
| ZK-085 | `video-expert-analyzer.zip` | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | 把故事意图、镜头语言、素材选择、节奏声音和成片验收串成可复核链路；涉及素材下载、账号、编辑器或生成服务时只保留决策边界，不复制执行指令。 |
| ZK-088 | `yt-dlp-downloader.zip` | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | 仅记录媒体获取涉及来源权利、授权范围、格式与存储边界；不提供绕过平台限制或自动下载流程。 |

## 共通红线

- 不复用来源中的辱骂、催逼、心理操控、人格仿真或“无条件持续执行”规则。
- 不保存/复现账号、密码、Token、浏览器状态、联系人、私人身份或第三方素材。
- 不把发布、上传、下载、爬取、远程 API、CLI、MCP、登录或安装指令变成自动化流程。
- 不把未核验的电商、SEO、新闻、平台政策、收益或效果数字用于 PAISHU 对外主张。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->
