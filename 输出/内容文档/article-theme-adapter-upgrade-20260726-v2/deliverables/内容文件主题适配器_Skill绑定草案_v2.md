# 内容文件主题适配器 Skill 绑定草案 v2

本文件不是已安装 Skill，不写入 Portable / Live runtime。它是进入正式 Skill 演进前的冻结评估材料。

## 为什么要绑定 skill

上一版问题不在单个 HTML，而在生成链路没有把主题、载体、QA 三件事绑定成可执行协议。主题适配器必须输出结构合同，而不只是 CSS 颜色变量。

## 建议绑定链

1. `paishu-content-file-design`：唯一文件输出标准，决定 A1-A24 主题、三层页面模型、字体和载体 QA。
2. `html-design-artisan` + `design-html`：生成语义 HTML 母版，要求反模板化、系统先行、真实文本重排。
3. `pdf` / Chrome headless route：从 HTML 母版打印 PDF，不走 ReportLab。
4. `documents`：将 HTML 语义块映射为 DOCX 原生标题、段落、表格和分页保护。
5. `ppt-master` → `paishu-ppt-skill` → `html-to-editable-pptx`：PPTX 不直接从长文 HTML 硬转，而是先生成独立 deck HTML 源，再转为可编辑 PPTX。

## 质量门槛

- HTML：结构归一化必须按主题分组；不得 24 个主题只有 1 个结构组。
- PDF：必须从 HTML 源导出，抽查页面不白边、不空页、标题和首段不断。
- DOCX：必须可抽取正文，标题 `keepNext`，正文 `widowControl`，表格 `cantSplit`。
- PPTX：每页一个完整判断；标题、正文、形状为可编辑层；不得以截图替代整页正文。

## v2 样张

- A16 作战手册：HTML / PDF / DOCX / PPTX / Deck HTML 源均在同目录生成。
- A23 品牌大片：HTML / PDF / DOCX / PPTX / Deck HTML 源均在同目录生成。
